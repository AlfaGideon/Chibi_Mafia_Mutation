#!/usr/bin/env python3
"""Generate a GLB from one reference image via the microsoft/TRELLIS.2 Space.

Uses HF_TOKEN from the environment (GitHub Actions secret). The token is
passed to gradio_client only and is never printed.

Usage:
  HF_TOKEN=... python3 hf_generate_trellis2.py \
      --image assets/models/items/revolver.png \
      --output generated/revolver.glb \
      --resolution 1024 --decimation-target 300000
"""
import argparse
import os
import shutil
import sys
from pathlib import Path


def fail(msg: str) -> None:
    flat = " ".join(str(msg).split())
    print(f"::error title=TRELLIS.2 generation failed::{flat[:500]}")
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def extract_file(result) -> str:
    """gradio_client returns a local path for file outputs; be liberal anyway."""
    if isinstance(result, (list, tuple)):
        if not result:
            fail("empty result from Space")
        return extract_file(result[-1])
    if isinstance(result, dict):
        for key in ("path", "url"):
            if result.get(key):
                return str(result[key])
        fail(f"cannot find file in result dict keys={list(result.keys())}")
    return str(result)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True, help="input PNG/JPG reference")
    ap.add_argument("--output", required=True, help="output .glb path")
    ap.add_argument("--space", default="trellis-community/TRELLIS")
    ap.add_argument("--resolution", default="1024", choices=["512", "1024", "1536"])
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--decimation-target", type=int, default=300000)
    ap.add_argument("--texture-size", type=int, default=2048)
    ap.add_argument("--front", default=None, help="multi-view FRONT image (Hunyuan MV mode)")
    ap.add_argument("--back", default=None, help="multi-view BACK image")
    ap.add_argument("--left", default=None, help="multi-view LEFT image")
    ap.add_argument("--right", default=None, help="multi-view RIGHT image")
    ap.add_argument("--octree", type=int, default=256, help="Hunyuan octree resolution (196/256/384)")
    args = ap.parse_args()

    token = os.environ.get("HF_TOKEN", "")
    if not token:
        fail("HF_TOKEN env var is empty")
    image = Path(args.image)
    if not image.is_file():
        fail(f"input image not found: {image}")

    try:
        from gradio_client import Client, handle_file
    except ImportError:
        fail("gradio_client is not installed (pip install gradio_client)")

    print(f"Connecting to Space: {args.space}")
    try:
        import inspect
        params = inspect.signature(Client.__init__).parameters
        kwargs = {}
        auth_mode = "env-HF_TOKEN"
        if "hf_token" in params:
            kwargs["hf_token"] = token
            auth_mode = "hf_token kwarg"
        elif "token" in params:
            kwargs["token"] = token
            auth_mode = "token kwarg"
        elif "headers" in params:
            kwargs["headers"] = {"Authorization": f"Bearer {token}"}
            auth_mode = "Authorization header"
        if "verbose" in params:
            kwargs["verbose"] = False
        print(f"gradio_client auth mode: {auth_mode}; Client params: {sorted(params)[:12]}")
        # Retry: single-replica ZeroGPU Spaces may 500 on /gradio_api/info
        # while restarting/waking. Connection failures cost no GPU quota.
        client = None
        last_err = None
        for attempt in range(1, 7):
            try:
                client = Client(args.space, **kwargs)
                break
            except Exception as e:  # noqa: BLE001
                last_err = e
                print(f"Connect attempt {attempt} failed: {type(e).__name__}: {str(e)[:200]}")
                print(f"::notice title=Connect retry::attempt {attempt} for {args.space}: {type(e).__name__}")
                import time as _time
                _time.sleep(30)
        if client is None:
            raise last_err
    except Exception as e:  # noqa: BLE001
        import traceback
        fail(f"connect failed: {type(e).__name__}: {e} | {traceback.format_exc()[-600:]}")
    print("Connected to Space, endpoints:", getattr(client, "endpoints", "n/a"))

    print(f"Generating GLB from {image} via {args.space} ...")
    try:
        if "Hunyuan3D-2mini-Turbo" in args.space:
            # generation_all: shape+texture in ONE @spaces.GPU(duration=60) call.
            # inputs: [caption, image, mv_front, mv_back, mv_left, mv_right,
            #          num_steps, cfg_scale, seed, octree, rembg, num_chunks, randomize]
            # outputs: [white_file, textured_file, html, stats, seed]
            try:
                api = client.view_api(return_format="dict")
                names = sorted(api.get("named_endpoints", {}).keys())
                print("Endpoints:", names)
                print(f"::notice title=Hunyuan endpoints::{','.join(names)}")
            except Exception as e:  # noqa: BLE001
                print(f"view_api failed (continuing): {type(e).__name__}: {e}")

            def _mv(p):
                return handle_file(p) if p else None

            print("Hunyuan: generating textured GLB (60s GPU)...")
            hun = client.predict(
                "",                              # caption (image mode: empty)
                handle_file(str(image)),         # image
                _mv(args.front), _mv(args.back), _mv(args.left), _mv(args.right),
                5,                               # num_steps (Turbo UI default)
                5.0,                             # cfg_scale (UI default)
                int(args.seed),                  # seed
                int(args.octree),                # octree_resolution
                True,                            # check_box_rembg
                8000,                            # num_chunks (UI default)
                False,                           # randomize_seed
                api_name="/generation_all",
            )
            result = hun[1]  # textured GLB (index 0 = white mesh)
        elif "stable-fast-3d" in args.space:
            # SF3D flow: /run_button with "Remove Background" first (opaque input),
            # then /run_button with "Run" using the processed state.
            try:
                api = client.view_api(return_format="dict")
                print("Endpoints:", sorted(api.get("named_endpoints", {}).keys()))
            except Exception as e:  # noqa: BLE001
                print(f"view_api failed (continuing): {type(e).__name__}: {e}")
            img = handle_file(str(image))
            print("SF3D: removing background...")
            res = client.predict(
                "Remove Background", img, None, 0.85, "None", -1, 1024,
                api_name="/run_button",
            )
            state = extract_file(res[2])
            print("SF3D: generating mesh...")
            result = client.predict(
                "Run", img, handle_file(state), 0.85, "None", -1, 1024,
                api_name="/run_button",
            )
        elif args.space.endswith("TRELLIS.2"):
            result = client.predict(
                handle_file(str(image)),          # image
                float(args.seed),                 # seed
                args.resolution,                  # resolution
                7.5, 0.7, 12, 5.0,                # ss guidance/rescale/steps/t
                7.5, 0.5, 12, 3.0,                # shape slat guidance/rescale/steps/t
                1.0, 0.0, 12, 3.0,                # tex slat guidance/rescale/steps/t
                float(args.decimation_target),    # decimation_target
                float(args.texture_size),         # texture_size
                api_name="/generate_glb",
            )
        else:
            # trellis-community/TRELLIS: background-removal preprocessing first,
            # then one generate call (GPU duration requested by the Space: 120s).
            try:
                client.predict(api_name="/start_session")
                print("Session started (server tmp dir created)")
            except Exception as e:  # noqa: BLE001
                print(f"start_session call failed (continuing): {type(e).__name__}: {e}")
            print("Preprocessing image (background removal)...")
            pre = client.predict(handle_file(str(image)), api_name="/preprocess_image")
            processed = extract_file(pre)
            print("Preprocessed image ready, generating GLB...")
            result = client.predict(
                handle_file(processed),         # image
                [],                             # multiimages (single-image mode)
                int(args.seed),                 # seed (UI sends int)
                7.5, 12,                        # ss guidance / steps
                3.0, 12,                        # slat guidance / steps
                "stochastic",                   # multiimage_algo
                0.0,                            # mesh_simplify: ratio of faces to REMOVE (0 = keep full-res mesh, >100k tris)
                int(args.texture_size),         # texture_size (UI sends int)
                api_name="/generate_and_extract_glb",
            )
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        import traceback
        fail(f"{type(e).__name__}: {e} | {traceback.format_exc()[-600:]}")

    src = extract_file(result)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)

    if src.startswith("http://") or src.startswith("https://"):
        import urllib.request
        print(f"Downloading generated GLB from returned URL: {src[:120]}...")
        urllib.request.urlretrieve(src, out)  # noqa: S310 - fixed Space URL
    else:
        if not Path(src).is_file():
            fail(f"returned file path does not exist locally: {src}")
        shutil.copy2(src, out)

    size_kb = out.stat().st_size // 1024
    print(f"DONE: {out} ({size_kb} KiB)")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(f"\nGenerated: `{out}` ({size_kb} KiB) from `{image}` via {args.space}\n")


if __name__ == "__main__":
    main()
