"""Run: python tools/paint_pilot.py [slug] or --test. Requires numpy, Pillow, numba, scipy.
Uses oriented raw masters; writes only to pilot/. Comparison: original above, pilot below.
"""
import argparse
import io

import numpy as np
from numba import njit
from PIL import Image
from scipy.ndimage import distance_transform_edt

import auto_rig
import paint_multiview as mv


@njit
def raster(points, faces, width, height):
    # Coordinates are in pixel-edge units. Nearest surface has largest depth.
    depth = np.full((height, width), -np.inf)
    owner = np.full((height, width), -1, np.int32)
    weights = np.zeros((height, width, 3), np.float32)
    for i in range(len(faces)):
        a, b, c = faces[i]
        x, y, z = points[a]
        u, v, s = points[b]
        p, q, t = points[c]
        det = (u-x)*(q-y) - (p-x)*(v-y)
        if abs(det) < 1e-10:
            continue
        for j in range(max(0, int(min(y,v,q))), min(height, int(max(y,v,q))+1)):
            for k in range(max(0, int(min(x,u,p))), min(width, int(max(x,u,p))+1)):
                dx, dy = k+.5-x, j+.5-y
                f = (dx*(q-y) - dy*(p-x))/det
                g = ((u-x)*dy - (v-y)*dx)/det
                e = 1-f-g
                if min(e,f,g) < -1e-7:
                    continue
                d = e*z + f*s + g*t
                if d > depth[j,k]:
                    depth[j,k] = d
                    owner[j,k] = i
                    weights[j,k,0] = e
                    weights[j,k,1] = f
                    weights[j,k,2] = g
    return depth, owner, weights


def interpolate(data, ids, weights):
    return sum(data[ids[:,i]] * weights[:,i,None] for i in range(3))


def camera(points, direction, center, scale, size):
    d = np.asarray(direction)
    right = np.cross([0.,1.,0.], d)
    rel = (points-center)*scale
    return np.column_stack((size/2 + rel@right, size/2-rel[:,1], rel@d))


def visibility(screen, depth):
    x, y = screen[:,:2].astype(int).T
    front = depth[y,x]
    return np.isfinite(front) & (np.abs(front-screen[:,2]) <= 2.)


def reference_coords(screen, verts, neck, mask, bbox, corr):
    # Stable horizontal fit per anatomical region, not a new warp on every row.
    x0,y0,x1,y1 = bbox
    n = mv.neck_row(mask, bbox)
    top, bottom = verts[:,1].min(), verts[:,1].max()
    if not top < neck < bottom or not y0 < n < y1-1:
        raise ValueError('Invalid neck anchor')
    sy = np.interp(screen[:,1], [top,neck,bottom], [y0,n,y1-1])
    left, right = mv.row_spans(mask)
    fits = []
    for lo, hi, a, b in [(top,neck,y0,n), (neck,bottom,n,y1)]:
        xs = verts[(verts[:,1]>=lo)&(verts[:,1]<=hi),0]
        l,r = np.percentile(xs,[.3,99.7])
        L,R = np.percentile(left[a:b],5), np.percentile(right[a:b],95)
        fits.append((L+R)/2 + (screen[:,0]-(l+r)/2)*(R-L)/max(r-l,1))
    head = np.clip(.5+(neck-screen[:,1])/(.1*(bottom-top)),0,1)
    sx = head*fits[0] + (1-head)*fits[1]
    for coords, mid, span, axis in [(sx,(x0+x1-1)/2,x1-x0,'x'),(sy,(y0+y1-1)/2,y1-y0,'y')]:
        coords[:] = mid+(coords-mid)*corr.get('scale_'+axis,1)+span*corr.get('d'+axis+'_frac',0)
    return sx,sy,head


def sample_view(path, screen, verts, neck, corr):
    image = Image.open(path).convert('RGBA')
    rgba = np.asarray(image, dtype=np.float32)
    rgb = rgba[:,:,:3]
    if rgba[:,:,3].min() < 128:
        mask = rgba[:,:,3] >= 128
        y,x = np.nonzero(mask)
        bbox = x.min(),y.min(),x.max()+1,y.max()+1
    else:
        mask,bbox = mv.foreground_mask(rgb)
    sx,sy,head = reference_coords(screen,verts,neck,mask,bbox,corr)
    valid = (sx>=0)&(sx<=image.width-1)&(sy>=0)&(sy<=image.height-1)
    valid &= mv.bilinear(mask.astype(float),sx,sy) > .995
    return mv.bilinear(rgb,sx,sy),valid,head


def render(texture, view):
    idx, uv = view
    h,w = texture.shape[:2]
    canvas = np.full((*idx.shape,3), 42, np.uint8)
    canvas[idx] = mv.bilinear(texture,uv[:,0]*w-.5,uv[:,1]*h-.5)
    return Image.fromarray(canvas).resize((384,384), Image.Resampling.LANCZOS)


def repaint(pos, normals, uv, faces, original, refs, corrections):
    h,w = original.shape[:2]
    depth,owner,bary = raster(np.column_stack((uv*[w,h],np.zeros(len(uv)))),faces,w,h)
    covered = owner>=0
    ids = faces[owner[covered]]
    weights = bary[covered]
    del owner,bary,depth
    points = interpolate(pos,ids,weights)
    normal = interpolate(normals,ids,weights)
    normal /= np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1e-9)
    total = np.zeros(len(points))
    colors = np.zeros_like(points)
    views = []
    size = 1024
    center = (pos.max(0)+pos.min(0))/2
    scale = (size-8)/np.ptp(pos,axis=0).max()
    neck = size/2-(auto_rig.fit_landmarks(pos)['_neck_y']-center[1])*scale
    for name,(direction,_) in mv.VIEWS.items():
        verts = camera(pos,direction,center,scale,size)
        depth,owner,bary = raster(verts,faces,size,size)
        hit = owner>=0
        views.append((hit,interpolate(uv,faces[owner[hit]],bary[hit])))
        screen = camera(points,direction,center,scale,size)
        dot = normal@np.asarray(direction)
        sel = visibility(screen,depth) & (dot>.2)
        rgb,valid,head = sample_view(refs/(name+'.png'),screen[sel],verts,neck,corrections.get(name,{}))
        weight = valid * np.clip(dot[sel],0,1)**6
        face = head*np.clip((normal[sel,2]-.45)/.3,0,1)
        if name in ('left','right'):
            weight *= 1-.98*face
        colors[sel] += rgb*weight[:,None]
        total[sel] += weight
        print(name, 'contributing pixels:', np.count_nonzero(weight))
    good = total>1e-6
    if not good.any():
        raise ValueError('No valid projections')
    print('Original retained on %.1f%% of covered pixels' % (100*(1-good.mean())))
    out = original.copy()
    inside = out[covered]
    inside[good] = np.rint(colors[good]/total[good,None]).clip(0,255)
    out[covered] = inside
    # Pad outside UV islands only; never propagate paint across hidden geometry.
    dist,near = distance_transform_edt(~covered,return_indices=True)
    pad = (~covered)&(dist<=4)
    out[pad] = out[near[0][pad],near[1][pad]]
    sheet = Image.new('RGB',(384*4,768))
    for i,view in enumerate(views):
        for j,tex in enumerate((original,out)):
            sheet.paste(render(tex,view),(i*384,j*384))
    return out,sheet


def main(slug):
    root = mv.PROJECT
    for path in sorted((root/'assets/models3d/raw').glob('*.glb')):
        if slug and path.stem != slug:
            continue
        refs = root/'assets/models/characters'/path.stem
        if all((refs/(v+'.png')).is_file() for v in mv.VIEWS):
            break
    else:
        raise FileNotFoundError('No matching raw GLB with four references')
    print('Pilot:',path)
    doc,data = mv.load_glb(path)
    if doc.get('skins') or len(doc['meshes'])!=1 or len(doc['meshes'][0]['primitives'])!=1:
        raise ValueError('Expected a single raw mesh primitive')
    prim = doc['meshes'][0]['primitives'][0]
    if prim.get('mode',4)!=4:
        raise ValueError('Expected triangles')
    pos,normals,uv = [mv.read_accessor(doc,data,prim['attributes'][key]) for key in ('POSITION','NORMAL','TEXCOORD_0')]
    indices = mv.read_accessor(doc,data,prim['indices']) if 'indices' in prim else np.arange(len(pos))
    faces = indices.astype(np.int64).reshape(-1,3)
    tex = doc['materials'][prim['material']]['pbrMetallicRoughness']['baseColorTexture']['index']
    img = doc['images'][doc['textures'][tex]['source']]
    idx = img['bufferView']
    bv = doc['bufferViews'][idx]
    start = bv.get('byteOffset',0)
    source = Image.open(io.BytesIO(data[start:start+bv['byteLength']])).convert('RGBA')
    original = np.asarray(source)[:,:,:3]
    corr = root/'astra_corrections.json'
    corrections = mv.load_corrections(corr if corr.exists() else None)
    out,sheet = repaint(pos,normals,uv,faces,original,refs,corrections.get(path.stem,{}))
    dest = root/'pilot'
    dest.mkdir(exist_ok=True)
    sheet.save(dest/(path.stem+'-before-after.png'))
    buf = io.BytesIO()
    result = Image.fromarray(out)
    result.putalpha(source.getchannel('A'))
    result.save(buf,format='PNG')
    img['mimeType'] = 'image/png'
    mv.write_glb(dest/path.name,doc,mv.repack_bin(doc,data,{idx:buf.getvalue()}))


def test():
    pts = np.array([[0.,0,0],[4,0,0],[0,4,0]])
    pts = np.vstack((pts,pts+[0,0,5]))
    for faces in (np.array([[0,1,2],[3,4,5]]),np.array([[5,4,3],[2,1,0]])):
        depth,owner,bary = raster(pts,faces,4,4)
        assert visibility(np.array([[.5,.5,0],[.5,.5,5],[3.5,3.5,5]]),depth).tolist()==[False,True,False]
        hit = owner>=0
        p = interpolate(pts,faces[owner[hit]],bary[hit])
        assert np.allclose(p[0],[.5,.5,5])
    print('Depth, winding, pixel-center tests passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('slug',nargs='?')
    parser.add_argument('--test',action='store_true')
    args = parser.parse_args()
    test() if args.test else main(args.slug)
