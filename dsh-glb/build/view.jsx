import * as T from 'three'
import {OrbitControls} from 'three/addons/controls/OrbitControls.js'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
import en from '../plugin/locale/en.json'
import ru from '../plugin/locale/ru.json'

const id='@local/glb-viewer'
function Cube(){return <svg width="36" height="36" viewBox="0 0 48 48" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="3" strokeLinejoin="round"><path d="M24 3 44 14V34L24 45 4 34V14Z M4 14 24 25 44 14 M24 25V45"/></svg>}
function release(root){
  const resources=new Set()
  root?.traverse(o=>{
    if(o.geometry) resources.add(o.geometry)
    if(o.skeleton) resources.add(o.skeleton)
    for(const m of [].concat(o.material||[])){
      resources.add(m)
      for(const v of Object.values(m)) if(v?.isTexture) resources.add(v)
    }
  })
  for(const item of resources){item.dispose();item.image?.close?.()}
}
async function parse(buffer){
  const header=new DataView(buffer)
  if(header.getUint32(0,true)!==0x46546c67 || header.getUint32(4,true)!==2 || header.getUint32(8,true)!==buffer.byteLength) throw Error()
  const json=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,header.getUint32(12,true))))
  for(const v of [...json.buffers||[],...json.images||[]]) if(v.uri && !/^data:/i.test(v.uri)) throw Error()
  const manager=new T.LoadingManager()
  manager.setURLModifier(url=>{if(!/^(data|blob):/i.test(url)) throw Error();return url})
  return (await new GLTFLoader(manager).parseAsync(buffer,'')).scene
}
function mount(host,model,reset){
  const sphere=new T.Box3().setFromObject(model).getBoundingSphere(new T.Sphere())
  const r=sphere.radius
  if(!(r>0 && Number.isFinite(r))) throw new RangeError('bounds')
  const renderer=new T.WebGLRenderer({alpha:true,antialias:true})
  renderer.setPixelRatio(Math.min(devicePixelRatio,2))
  const canvas=renderer.domElement
  Object.assign(canvas.style,{display:'block',width:'100%',height:'100%'})
  host.append(canvas)
  const scene=new T.Scene(),camera=new T.PerspectiveCamera(40,1,r/1000,r*200)
  const light=new T.DirectionalLight(0xffffff,2.4)
  light.position.set(4,6,5)
  scene.add(model,new T.HemisphereLight(0xffffff,0xb6bfd6,2),light)
  const orbit=new OrbitControls(camera,canvas)
  orbit.minDistance=r*.05; orbit.maxDistance=r*80
  const draw=()=>renderer.render(scene,camera)
  function fit(){
    orbit.target.copy(sphere.center)
    const half=Math.min(1,camera.aspect)*Math.tan(camera.fov*Math.PI/360)
    camera.position.copy(sphere.center).addScaledVector(new T.Vector3(0,.08,1).normalize(),1.06*r/Math.sin(Math.atan(half)))
    orbit.update();draw()
  }
  let first=true
  function resize(){
    const w=host.clientWidth,h=host.clientHeight
    if(!w||!h)return
    camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h,false)
    if(first){first=false;fit()}else draw()
  }
  const observer=new ResizeObserver(resize)
  function dispose(){observer.disconnect();reset.current=null;orbit.removeEventListener('change',draw);orbit.dispose();canvas.remove();renderer.dispose();renderer.forceContextLoss()}
  try{resize();observer.observe(host);orbit.addEventListener('change',draw);reset.current=fit}catch(e){dispose();throw e}
  return dispose
}
const button={border:'1px solid currentColor',borderRadius:12,padding:'8px 12px',font:'inherit',color:'inherit',background:'transparent',cursor:'pointer',minHeight:40}
function Viewer({content,t}){
  const [file,select]=React.useState(null),[state,status]=React.useState('empty')
  const input=React.useRef(),host=React.useRef(),reset=React.useRef()
  const source=content?.data||file
  React.useEffect(()=>{
    if(!source)return
    let gone=false,dispose,model
    status('busy')
    async function load(){
      const buffer=source instanceof File?await source.arrayBuffer():source.slice().buffer
      if(gone)return
      model=await parse(buffer)
      if(gone){release(model);return}
      try{dispose=mount(host.current,model,reset);status('ready')}catch(e){status(e.message==='bounds'?'bad':'gpu')}
    }
    load().catch(()=>{if(!gone)status('bad')})
    return ()=>{gone=true;dispose?.();release(model)}
  },[source])
  return <section style={{display:'flex',flexDirection:'column',height:'100%',minHeight:260,width:'100%',gap:10,padding:12,boxSizing:'border-box',overflow:'auto'}}
    onDragOver={e=>{if(!content)e.preventDefault()}} onDrop={e=>{e.preventDefault();if(!content&&e.dataTransfer.files[0])select(e.dataTransfer.files[0])}}>
    <div style={{display:'flex',flexWrap:'wrap',gap:8}}>
      {!content&&<><input ref={input} type="file" hidden accept=".glb,model/gltf-binary" onChange={e=>{if(e.target.files[0])select(e.target.files[0]);e.target.value=''}}/><button style={button} onClick={()=>input.current.click()}>{t('open')}</button></>}
      {state==='ready'&&<button style={button} onClick={()=>reset.current?.()}>{t('reset')}</button>}
    </div>
    {file&&<div title={file.name} style={{overflow:'hidden',whiteSpace:'nowrap',textOverflow:'ellipsis',flexShrink:0}}>{file.name}</div>}
    <div style={{position:'relative',flex:1,minHeight:140,borderRadius:16,background:'color-mix(in srgb,currentColor 7%, transparent)',overflow:'hidden'}}>
      <div ref={host} style={{position:'absolute',inset:0}}/>
      {state!=='ready'&&<div role="status" style={{position:'absolute',inset:0,display:'flex',flexDirection:'column',alignItems:'center',justifyContent:'center',gap:12,textAlign:'center',padding:12}}><Cube/>{t(state)}</div>}
    </div>
    {state==='ready'&&<small>{t('help')}</small>}
  </section>
}
export function apply(ctx){
  const ns='localGlbViewer'
  ctx.effect(()=>ctx.locale.register(ns,{ru,en}))
  const t=ctx.locale.bind(ns),title=()=>t('meta.title')
  ctx.effect(()=>ctx.sidebarRightTabs.register({id,kind:'glb-viewer',title,keepMounted:true,guide:[{id:'glb',order:45,title,description:()=>t('guide'),icon:Cube}]}))
  const Body=props=><Viewer content={props.content} t={t}/>
  ctx.slots.inject('sidebar.right.pane.tab',()=>ctx.slots.register({name:'sidebar.right.pane.tab',key:id},Body))
  ctx.inject(['documentPreviews'],scope=>{
    scope.effect(()=>scope.documentPreviews.register({id,extensions:['glb'],binaryExtensions:['glb'],title,loading:'bytes-complete',wrap:false}))
    scope.slots.inject('sidebar.right.tab.document',()=>scope.slots.register({name:'sidebar.right.tab.document',key:id},Body))
  })
}
export const inject=['slots','locale','sidebarRightTabs']
