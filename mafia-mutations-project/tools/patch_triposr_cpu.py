#!/usr/bin/env python3
"""Replace torchmcubes marching cubes with scikit-image (pure CPU) in TripoSR.

TripoSR's density field is laid out (x, y, z) (meshgrid indexing="ij"), and
torchmcubes returns verts in reverse axis order, hence the [..., [2, 1, 0]]
swap in isosurface.py. scikit-image returns verts in array-axis order, i.e.
already (x, y, z), so we drop the swap. This avoids compiling the torchmcubes
C++ extension, which is fragile on CPU-only runners.

NOTE on axes: TripoSR's volume is (front, lateral, up) - its GLBs come out
Z-up with the face toward +X, while glTF/Godot expect Y-up (face +Z). The
generation workflow runs tools/fix_glb_orientation.py on the exported GLBs
to rotate them upright; validated by tools/validate_models.py.
"""
import sys
from pathlib import Path


def main() -> int:
    p = Path(sys.argv[1])
    src = p.read_text()

    old_imp = "from torchmcubes import marching_cubes"
    new_imp = '''def marching_cubes(volume, level_value):
    """scikit-image marching cubes with a torchmcubes-like (verts, faces) API."""
    from skimage.measure import marching_cubes as _sk_mc

    verts, faces, _normals, _values = _sk_mc(
        volume.detach().cpu().numpy().astype(np.float64), level=float(level_value)
    )
    return (
        torch.from_numpy(verts.astype(np.float32)),
        torch.from_numpy(faces.astype(np.int64)),
    )
'''
    assert old_imp in src, "torchmcubes import not found (TripoSR changed?)"
    src = src.replace(old_imp, new_imp)

    old_swap = "v_pos = v_pos[..., [2, 1, 0]]"
    assert old_swap in src, "axis-swap line not found (TripoSR changed?)"
    src = src.replace(old_swap, "v_pos = v_pos  # scikit-image: axes already (x, y, z)")

    p.write_text(src)
    print(f"patched {p}")
    print("::notice title=TripoSR patch::torchmcubes -> scikit-image (CPU)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
