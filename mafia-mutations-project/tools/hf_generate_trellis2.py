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


def save_result(src: str, out: Path, image, space: str) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    if src.startswith(("http://", "https://")):
        import urllib.request
        print(f"Downloading generated GLB from returned URL: {src[:120]}...")
        urllib.request.urlretrieve(src, out)  # noqa: S310 - fixed Space URL
    else:
        if not Path(src).is_file():
            fail(f"returned file path does not exist locally: {src}")
        shutil.copy2(src, out)
    size_kb = out.stat().st_size // 1024
    print(f"DONE: {out} ({size_kb} KiB)")
    print(f"::notice title=Generated::{out} ({size_kb} KiB) via {space}")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(f"\nGenerated: `{out}` ({size_kb} KiB) from `{image}` via {space}\n")


def hunyuan_raw_glb(args, token: str) -> str:
    """Call generation_all via the raw Gradio HTTP API (/call/ protocol).

    tencent/Hunyuan3D-2mini-Turbo's /gradio_api/info returns HTTP 500, which
    breaks gradio_client's Client() constructor. The /call/ endpoints work.
    """
    import json
    import mimetypes
    import secrets
    import urllib.parse
    import urllib.request

    author, name = args.space.split("/", 1)
    base = f"https://{author.lower()}-{name.lower()}.hf.space"
    api = base + "/gradio_api"
    headers = {"Authorization": f"Bearer {token}"}
    # Share cookies across all raw requests: HF Spaces routes by cookie, and
    # the /call/ stream must land on the same replica as the POST.
    import http.cookiejar
    _opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
    )
    urllib.request.urlopen = _opener.open  # noqa: SLF001
    print(f"Hunyuan raw API base: {base}")
    print("::notice title=Hunyuan raw::bypassing broken /gradio_api/info (HTTP 500)")

    def upload(p) -> dict:
        p = Path(p)
        boundary = "----ArenaBoundary" + secrets.token_hex(8)
        mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        body = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="files"; filename="{p.name}"\r\n'
            f"Content-Type: {mime}\r\n\r\n"
        ).encode() + p.read_bytes() + f"\r\n--{boundary}--\r\n".encode()
        last = None
        for url in (api + "/upload", base + "/upload"):
            try:
                req = urllib.request.Request(
                    url, data=body, method="POST",
                    headers={**headers, "Content-Type": f"multipart/form-data; boundary={boundary}"},
                )
                with urllib.request.urlopen(req, timeout=180) as r:
                    paths = json.loads(r.read().decode())
                return {"path": paths[0], "meta": {"_type": "gradio.FileData"}}
            except Exception as e:  # noqa: BLE001
                last = e
                print(f"upload via {url} failed: {type(e).__name__}: {e}")
        raise last

    def mv(p):
        return upload(p) if p else None

    def stage(msg: str) -> None:
        print(f"::notice title=Hunyuan stage::{msg}")

    stage("finding generation_all fn_index via /config")
    cfg, last = None, None
    for url in (api + "/config", base + "/config"):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=120) as r:
                cfg = json.loads(r.read().decode())
            break
        except Exception as e:  # noqa: BLE001
            last = e
            print(f"config via {url} failed: {type(e).__name__}: {e}")
    if cfg is None:
        raise last
    deps = cfg.get("dependencies", [])
    fn_index = next((i for i, d in enumerate(deps) if d.get("api_name") == "generation_all"), None)
    names = [d.get("api_name") for d in deps]
    print(f"config deps ({len(deps)}): {names}")
    stage(f"generation_all fn_index={fn_index}")
    if fn_index is None:
        fail(f"api_name 'generation_all' not in config deps: {names}")

    stage("uploading images")
    data = [
        "", upload(args.image), mv(args.front), mv(args.back), mv(args.left), mv(args.right),
        5, 5.0, int(args.seed), int(args.octree), True, 8000, False,
    ]
    session = secrets.token_hex(16)
    event_id, stream_url = None, None
    # Preferred: /call/ protocol (works even when the app's queue is disabled).
    stage("call generation_all")
    for url in (api + "/call/generation_all", base + "/call/generation_all"):
        try:
            req = urllib.request.Request(
                url,
                data=json.dumps({"data": data, "session_hash": session}).encode(),
                headers={**headers, "Content-Type": "application/json"}, method="POST",
            )
            with urllib.request.urlopen(req, timeout=180) as r:
                event_id = json.loads(r.read().decode())["event_id"]
            stream_url = url + "/" + event_id
            stage(f"call accepted event={event_id}")
            break
        except Exception as e:  # noqa: BLE001
            print(f"call via {url} failed: {type(e).__name__}: {e}")
    if event_id is None:
        stage("queue/join generation_all")
        for url in (api + "/queue/join", base + "/queue/join"):
            try:
                req = urllib.request.Request(
                    url,
                    data=json.dumps({"data": data, "fn_index": fn_index, "session_hash": session}).encode(),
                    headers={**headers, "Content-Type": "application/json"}, method="POST",
                )
                with urllib.request.urlopen(req, timeout=180) as r:
                    event_id = json.loads(r.read().decode())["event_id"]
                stream_url = f"{url[:-len('/queue/join')]}/queue/data?session_hash={session}"
                stage(f"queue accepted event={event_id}")
                break
            except Exception as e:  # noqa: BLE001
                print(f"queue/join via {url} failed: {type(e).__name__}: {e}")
    if event_id is None:
        fail("both /call/ and /queue/join rejected the request (see stage notices)")
    print(f"Hunyuan raw: event_id={event_id}; streaming results...")
    stage(f"waiting for generation (60s GPU), event={event_id}")
    req = urllib.request.Request(stream_url, headers=headers)
    textured, msgs = None, []
    with urllib.request.urlopen(req, timeout=1800) as r:
        for raw_line in r:
            line = raw_line.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            try:
                msg = json.loads(line[5:].strip())
            except Exception:
                continue
            msgs.append(str(msg)[:160])
            if isinstance(msg, dict) and msg.get("msg") == "error":
                fail(f"Hunyuan Space error: {str(msg)[:300]}")
            stack = [msg]
            while stack:
                x = stack.pop()
                if isinstance(x, dict):
                    pth = x.get("path") or ""
                    if isinstance(pth, str) and "textured_mesh" in pth and pth.endswith(".glb"):
                        textured = x
                    stack.extend(x.values())
                elif isinstance(x, list):
                    stack.extend(x)
            if textured and isinstance(msg, dict) and msg.get("msg") in ("process_completed", "complete"):
                break
    print("Last SSE messages:", msgs[-5:])
    if not textured:
        fail(f"textured_mesh GLB not found in stream; last msgs={msgs[-4:]}")
    if textured.get("url"):
        return textured["url"]
    return f"{api}/file={urllib.parse.quote(textured['path'])}"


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

    if "Hunyuan3D-2mini-Turbo" in args.space:
        # Raw HTTP API: this Space's /gradio_api/info 500s (breaks gradio_client).
        try:
            src = hunyuan_raw_glb(args, token)
        except SystemExit:
            raise
        except Exception as e:  # noqa: BLE001
            import traceback
            detail = ""
            try:
                detail = e.read().decode("utf-8", "replace")[:300]
            except Exception:
                pass
            fail(f"{type(e).__name__}: {e} {detail} | {traceback.format_exc()[-600:]}")
        save_result(src, Path(args.output), image, args.space)
        return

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

    save_result(extract_file(result), Path(args.output), image, args.space)


if __name__ == "__main__":
    main()
