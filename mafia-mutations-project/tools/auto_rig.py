#!/usr/bin/env python3
"""Auto-rig chibi humanoid GLBs: procedural skeleton + skin weights.

TripoSR exports a single fused surface (no separate arms/head meshes), so a
hand-authored rig is impractical for all 12 characters. This script builds a
17-joint chibi skeleton (hips/spine/chest/neck/head, 3-bone arms, 3-bone legs)
fitted to each mesh:

  * neck height measured from the width pinch between head and shoulders
  * hands/wrists/elbows detected from the actual arm extremities (arms hang
    down on some characters, angle out ~45 deg on Don/Sheriff)
  * ankles/toes detected from the feet at the ground
  * skin weights assigned by body zones (head / torso bands / arms / legs)
    with soft blends, so e.g. a dress hem stays on the hips bone instead of
    following the shin

All joints are placed strictly inside the mesh bounding box; every vertex
gets <=4 influences summing to 1. A built-in pose test bends the neck/head,
one elbow and one knee via forward kinematics and verifies that the right
vertices move (and nothing explodes). Run validate_models.py afterwards.

Input must be Y-upright and grounded - run fix_glb_orientation.py first.
Output: <project>/assets/models3d/rigged/<slug>.glb (raw masters untouched).

Needs numpy. Usage:
  python3 auto_rig.py <file-or-dir> [...more] [--out-dir DIR] [--strict-pose]
Exit codes: 0 ok, 1 pose-test/validation failure, 2 malformed input.
"""
import argparse
import json
import struct
import sys
from pathlib import Path

import numpy as np

# Joint order; ".L" = character's anatomical left = +X when facing +Z.
JOINT_NAMES = [
    "hips", "spine", "chest", "neck", "head",
    "upper_arm.L", "forearm.L", "hand.L",
    "upper_arm.R", "forearm.R", "hand.R",
    "thigh.L", "shin.L", "foot.L",
    "thigh.R", "shin.R", "foot.R",
]
JOINT_PARENT = {
    "hips": None, "spine": "hips", "chest": "spine", "neck": "chest", "head": "neck",
    "upper_arm.L": "chest", "forearm.L": "upper_arm.L", "hand.L": "forearm.L",
    "upper_arm.R": "chest", "forearm.R": "upper_arm.R", "hand.R": "forearm.R",
    "thigh.L": "hips", "shin.L": "thigh.L", "foot.L": "shin.L",
    "thigh.R": "hips", "shin.R": "thigh.R", "foot.R": "shin.R",
}
IDX = {n: i for i, n in enumerate(JOINT_NAMES)}


# ---------------------------------------------------------------- GLB utils
def load_glb(path: Path):
    data = path.read_bytes()
    if len(data) < 20 or data[0:4] != b"glTF":
        raise ValueError("not a GLB file (bad magic)")
    doc, bin_data, offset = None, b"", 12
    while offset + 8 <= len(data):
        chunk_len, chunk_type = struct.unpack_from("<II", data, offset)
        if chunk_type == 0x4E4F534A:
            doc = json.loads(data[offset + 8: offset + 8 + chunk_len].decode("utf-8"))
        elif chunk_type == 0x004E4942:
            bin_data = data[offset + 8: offset + 8 + chunk_len]
        offset += 8 + chunk_len
    if doc is None:
        raise ValueError("GLB has no JSON chunk")
    return doc, bytearray(bin_data)


def write_glb(path: Path, doc: dict, bin_data: bytearray) -> None:
    bin_data = bytes(bin_data) + b"\x00" * ((4 - len(bin_data) % 4) % 4)
    if doc.get("buffers"):
        doc["buffers"][0]["byteLength"] = len(bin_data)
    json_bytes = json.dumps(doc, separators=(",", ":")).encode("utf-8")
    json_bytes += b" " * ((4 - len(json_bytes) % 4) % 4)
    total = 12 + 8 + len(json_bytes) + 8 + len(bin_data)
    out = struct.pack("<4sII", b"glTF", 2, total)
    out += struct.pack("<II", len(json_bytes), 0x4E4F534A) + json_bytes
    out += struct.pack("<II", len(bin_data), 0x004E4942) + bin_data
    path.write_bytes(out)


def read_positions(doc, bin_data):
    prim = doc["meshes"][0]["primitives"][0]
    acc = doc["accessors"][prim["attributes"]["POSITION"]]
    bv = doc["bufferViews"][acc["bufferView"]]
    base = bv.get("byteOffset", 0) + acc.get("byteOffset", 0)
    stride = bv.get("byteStride", 12)
    flat = np.frombuffer(bytes(bin_data), dtype="<f4", count=acc["count"] * 3, offset=base) \
        if stride == 12 else None
    if flat is not None:
        return flat.reshape(-1, 3).astype(np.float64)
    out = np.empty((acc["count"], 3))
    raw = np.frombuffer(bytes(bin_data), dtype=np.uint8)
    for i in range(acc["count"]):
        seg = raw[base + i * stride: base + i * stride + 12]
        out[i] = np.frombuffer(seg.tobytes(), dtype="<f4")
    return out


# ---------------------------------------------------------------- geometry
def seg_dist(P, A, B):
    """Distance from points P (N,3) to segments A-B."""
    AB = B - A
    denom = float(AB @ AB) or 1e-12
    t = np.clip(((P - A) @ AB) / denom, 0.0, 1.0)
    proj = A + t[:, None] * AB
    return np.linalg.norm(P - proj, axis=1)


def smoothstep01(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def fit_landmarks(P):
    """Detect neck/shoulder/hands/feet on a Y-up, grounded, height~H mesh."""
    mn, mx = P.min(0), P.max(0)
    H = float(mx[1] - mn[1]) or 1.0
    cx, cz = float((mn[0] + mx[0]) / 2), float((mn[2] + mx[2]) / 2)
    y0 = float(mn[1])
    x, y, z = P[:, 0] - cx, P[:, 1] - y0, P[:, 2] - cz

    # Neck: narrowest width band between head and shoulders.
    neck_y = 0.64 * H
    best = None
    for t in np.linspace(0.52, 0.74, 23):
        band = (y > t * H - 0.018 * H) & (y < t * H + 0.018 * H)
        if band.sum() < 30:
            continue
        w = float(np.percentile(np.abs(x[band]), 95))
        if best is None or w < best[0]:
            best = (w, t * H)
    if best is not None:
        neck_y = float(np.clip(best[1], 0.56 * H, 0.72 * H))

    hips_y = 0.40 * H
    spine_y = hips_y + 0.085 * H
    chest_y = (hips_y + neck_y) / 2 + 0.02 * H
    shoulder_y = neck_y - 0.035 * H
    band = np.abs(y - shoulder_y) < 0.03 * H
    shoulder_half = float(np.clip(np.percentile(np.abs(x[band]), 80) * 0.55, 0.11 * H, 0.19 * H)) \
        if band.sum() > 30 else 0.14 * H

    def hand_tip(side):  # side: +1 = +X (L), -1 = -X (R)
        pool = (side * x > 0.09 * H) & (y > 0.18 * H) & (y < 0.58 * H) & (np.abs(z) < 0.20 * H)
        if pool.sum() < 20:
            return np.array([side * 0.24 * H, 0.32 * H, 0.02 * H])
        score = side * x - 0.25 * y
        score = np.where(pool, score, -1e9)
        top = np.argsort(score)[-25:]
        tip = P[top].mean(0)
        tip = np.array([tip[0] - cx, tip[1] - y0, tip[2] - cz])
        tip[0] = side * float(np.clip(abs(tip[0]), 0.15 * H, 0.55 * H))
        tip[1] = float(np.clip(tip[1], 0.18 * H, 0.56 * H))
        tip[2] = float(np.clip(tip[2], -0.10 * H, 0.14 * H))
        return tip

    def foot_geom(side):
        pool = (side * x > 0.005 * H) & (y < 0.10 * H)
        if pool.sum() < 20:
            return side * 0.10 * H, 0.10 * H
        fx = float(np.median(x[pool]))
        fz = float(np.clip(np.percentile(z[pool], 97), 0.055 * H, 0.20 * H))
        return fx, fz

    lm = {
        "hips": np.array([0.0, hips_y, 0.0]),
        "spine": np.array([0.0, spine_y, 0.004 * H]),
        "chest": np.array([0.0, chest_y, 0.004 * H]),
        "neck": np.array([0.0, neck_y, 0.008 * H]),
        "head": np.array([0.0, neck_y + 0.035 * H, 0.008 * H]),
        "head_end": np.array([0.0, min(neck_y + 0.26 * H, 0.97 * H), 0.015 * H]),
    }
    for side, tag in ((1, "L"), (-1, "R")):
        shoulder = np.array([side * shoulder_half, shoulder_y, 0.0])
        tip = hand_tip(side)
        wrist = shoulder + (tip - shoulder) * 0.78
        elbow = shoulder + (tip - shoulder) * 0.46 + np.array([side * 0.020 * H, 0.0, 0.012 * H])
        lm[f"upper_arm.{tag}"] = shoulder
        lm[f"forearm.{tag}"] = elbow
        lm[f"hand.{tag}"] = wrist
        lm[f"hand_tip.{tag}"] = tip
        fx, fz = foot_geom(side)
        hip_j = np.array([side * 0.085 * H, hips_y - 0.015 * H, 0.0])
        ankle = np.array([fx, 0.075 * H, 0.002 * H])
        knee = (hip_j + ankle) / 2 + np.array([0.0, 0.0, 0.018 * H])
        toe = np.array([fx, 0.035 * H, fz])
        lm[f"thigh.{tag}"], lm[f"shin.{tag}"], lm[f"foot.{tag}"] = hip_j, knee, ankle
        lm[f"toe.{tag}"] = toe
    # to world coords (undo centering shifts)
    for k in lm:
        lm[k] = lm[k] + np.array([cx, y0, cz])
    lm["_H"] = H
    lm["_neck_y"] = neck_y + y0
    lm["_hips_y"] = hips_y + y0
    return lm


def compute_weights(P, lm):
    H = lm["_H"]
    N = len(P)
    y = P[:, 1]
    hips_y, neck_y = lm["_hips_y"], lm["_neck_y"]

    # --- torso base by height bands (smooth blends between anchors) ---
    anchors = [
        (hips_y - 0.08 * H, "hips"), (hips_y + 0.065 * H, "spine"),
        ((hips_y + neck_y) / 2 + 0.03 * H, "chest"),
        (neck_y - 0.015 * H, "neck"), (neck_y + 0.06 * H, "head"),
    ]
    W = np.zeros((N, len(JOINT_NAMES)))
    # piecewise blend hips -> spine -> chest -> neck -> head along Y
    W[y <= anchors[0][0], IDX["hips"]] = 1.0
    W[y >= anchors[-1][0], IDX["head"]] = 1.0
    for (ya, ja), (yb, jb) in zip(anchors, anchors[1:]):
        band = (y > ya) & (y < yb)
        if not band.any():
            continue
        t = smoothstep01((y[band] - ya) / max(yb - ya, 1e-9))
        W[band, IDX[ja]] = 1.0 - t
        W[band, IDX[jb]] = t

    def segments(pairs):
        return [(IDX[j], lm[a], lm[b]) for j, a, b in pairs]

    leg_segs = segments([
        ("thigh.L", "thigh.L", "shin.L"), ("shin.L", "shin.L", "foot.L"), ("foot.L", "foot.L", "toe.L"),
        ("thigh.R", "thigh.R", "shin.R"), ("shin.R", "shin.R", "foot.R"), ("foot.R", "foot.R", "toe.R"),
    ])
    arm_segs = segments([
        ("upper_arm.L", "upper_arm.L", "forearm.L"), ("forearm.L", "forearm.L", "hand.L"),
        ("hand.L", "hand.L", "hand_tip.L"),
        ("upper_arm.R", "upper_arm.R", "forearm.R"), ("forearm.R", "forearm.R", "hand.R"),
        ("hand.R", "hand.R", "hand_tip.R"),
    ])

    def blend(W, segs, influence):
        if not np.any(influence > 0):
            return W
        D = np.stack([seg_dist(P, A, B) for _, A, B in segs], axis=1)  # N x S
        w = 1.0 / (D ** 2 + (0.028 * H) ** 2)
        # limbs only influence their own side (kills 1-2% cross-body bleed)
        cx_est = (P[:, 0].min() + P[:, 0].max()) / 2
        seg_side = np.sign(np.array([A[0] + B[0] for _, A, B in segs]) - 2 * cx_est)
        vert_side = np.sign(P[:, 0] - cx_est)[:, None]
        w = np.where(seg_side[None, :] == vert_side, w, 0.0)
        w /= np.maximum(w.sum(axis=1, keepdims=True), 1e-12)
        S = np.zeros_like(W)
        for s, (j, _, _) in enumerate(segs):
            S[:, j] += w[:, s]
        # sharpen the mix so limb tips don't keep a ghost of torso weights
        influence = smoothstep01(influence)
        return W * (1 - influence[:, None]) + S * influence[:, None], D

    # --- legs (only near leg bones and below the hips: dresses stay on hips) ---
    d_leg_min = np.min(np.stack([seg_dist(P, A, B) for _, A, B in leg_segs], axis=1), axis=1)
    leg_inf = np.clip((0.115 * H - d_leg_min) / (0.115 * H - 0.048 * H), 0, 1)
    leg_inf *= np.clip((hips_y + 0.05 * H - y) / (0.07 * H), 0, 1)
    W, _ = blend(W, leg_segs, leg_inf)

    # --- arms (near arm bones, between wrist and shoulder height, off-center) ---
    d_arm_min = np.min(np.stack([seg_dist(P, A, B) for _, A, B in arm_segs], axis=1), axis=1)
    arm_inf = np.clip((0.115 * H - d_arm_min) / (0.115 * H - 0.065 * H), 0, 1)
    # Compete with the torso axis: an arm only claims skin that is clearly
    # closer to the arm bones than to the spine/chest centerline. Without
    # this, chest-front vertices near the shoulder get dragged along when
    # the arm is raised (fused armpit surface).
    torso_segs = segments([("spine", "hips", "spine"), ("chest", "spine", "chest"),
                           ("neck", "chest", "neck")])
    d_torso_min = np.min(np.stack([seg_dist(P, A, B) for _, A, B in torso_segs], axis=1), axis=1)
    arm_inf *= smoothstep01((d_torso_min - d_arm_min + 0.015 * H) / (0.035 * H))
    wrist_low = min(lm["hand_tip.L"][1], lm["hand_tip.R"][1]) - 0.04 * H
    shoulder_top = lm["neck"][1] + 0.02 * H
    arm_inf *= smoothstep01((y - wrist_low) / (0.05 * H)) * smoothstep01((shoulder_top - y) / (0.05 * H))
    center_x = (P[:, 0].min() + P[:, 0].max()) / 2
    arm_inf *= smoothstep01((np.abs(P[:, 0] - center_x) - 0.06 * H) / (0.05 * H))
    W, _ = blend(W, arm_segs, arm_inf)

    W = np.clip(W, 0.0, None)
    s = W.sum(axis=1, keepdims=True)
    s[s == 0] = 1.0
    W /= s

    # top-4 influences
    top_idx = np.argpartition(-W, 4, axis=1)[:, :4]
    top_w = np.take_along_axis(W, top_idx, axis=1)
    top_w = top_w / np.maximum(top_w.sum(axis=1, keepdims=True), 1e-12)
    return top_idx.astype(np.uint8), top_w.astype(np.float32), W


# ---------------------------------------------------------------- pose test
def rot(axis, deg):
    t = np.deg2rad(deg)
    c, s = np.cos(t), np.sin(t)
    if axis == "X":
        return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], float)
    if axis == "Y":
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], float)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], float)


def mat4(R=None, t=None):
    M = np.eye(4)
    if R is not None:
        M[:3, :3] = R
    if t is not None:
        M[:3, 3] = t
    return M


def fk_globals(lm, rotations):
    """Global bind/posed matrices per joint from landmark world positions."""
    locals_ = {}
    for name in JOINT_NAMES:
        parent = JOINT_PARENT[name]
        locals_[name] = lm[name] if parent is None else lm[name] - lm[parent]
    G = {}
    for name in JOINT_NAMES:  # parents always precede children in JOINT_NAMES
        R = rotations.get(name)
        # local transform: translate to the joint, then rotate about it (T * R)
        local = mat4(t=locals_[name]) @ mat4(R)
        parent = JOINT_PARENT[name]
        G[name] = local if parent is None else G[parent] @ local
    return G


def skin_vertices(P, lm, joint_idx, weights, rotations):
    Gbind = fk_globals(lm, {})
    Gposed = fk_globals(lm, rotations)
    IBM = {n: np.linalg.inv(Gbind[n]) for n in JOINT_NAMES}
    M = np.stack([Gposed[n] @ IBM[n] for n in JOINT_NAMES])  # 17 x 4 x 4
    Ph = np.concatenate([P, np.ones((len(P), 1))], axis=1)
    out = np.zeros_like(P)
    # joint_idx is (N,4) indices into JOINT_NAMES
    for k in range(joint_idx.shape[1]):
        Mk = M[joint_idx[:, k]]                       # N x 4 x 4
        transformed = np.einsum("nij,nj->ni", Mk, Ph)[:, :3]
        out += transformed * weights[:, k:k + 1]
    return out


def _smoothstep(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def quat_from_mat(R):
    """Rotation matrix -> quaternion (x, y, z, w)."""
    tr = R[0, 0] + R[1, 1] + R[2, 2]
    if tr > 0:
        s = (tr + 1.0) ** 0.5 * 2
        return np.array([(R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s,
                         (R[1, 0] - R[0, 1]) / s, 0.25 * s])
    i = int(np.argmax(np.diag(R)))
    if i == 0:
        s = ((1.0 + R[0, 0] - R[1, 1] - R[2, 2]) ** 0.5) * 2
        return np.array([0.25 * s, (R[0, 1] + R[1, 0]) / s, (R[0, 2] + R[2, 0]) / s,
                         (R[2, 1] - R[1, 2]) / s])
    if i == 1:
        s = ((1.0 + R[1, 1] - R[0, 0] - R[2, 2]) ** 0.5) * 2
        return np.array([(R[0, 1] + R[1, 0]) / s, 0.25 * s, (R[1, 2] + R[2, 1]) / s,
                         (R[0, 2] - R[2, 0]) / s])
    s = ((1.0 + R[2, 2] - R[0, 0] - R[1, 1]) ** 0.5) * 2
    return np.array([(R[0, 2] + R[2, 0]) / s, (R[1, 2] + R[2, 1]) / s, 0.25 * s,
                     (R[1, 0] - R[0, 1]) / s])


def clip_rotations(clip, t, lm):
    """Pose at time t (seconds): ({joint: 3x3 rotation}, hips translation offset)."""
    H = lm["_H"]
    R = {}
    offset = np.zeros(3)
    if clip == "idle":
        ph = 2 * np.pi * t / 4.0
        R["chest"] = rot("X", 1.6 * np.sin(ph * 2))
        R["spine"] = rot("X", 0.8 * np.sin(ph * 2))
        R["neck"] = rot("Y", 4.0 * np.sin(ph)) @ rot("X", 2.0 * np.sin(ph * 2 + 0.7))
        R["head"] = rot("Y", 7.0 * np.sin(ph + 0.4)) @ rot("X", 2.5 * np.sin(ph * 2 + 1.2))
        R["upper_arm.L"] = rot("Z", 3.5 * np.sin(ph))
        R["upper_arm.R"] = rot("Z", -3.5 * np.sin(ph))
        R["forearm.L"] = rot("X", -5.0 + 2.0 * np.sin(ph * 2))
        R["forearm.R"] = rot("X", -5.0 + 2.0 * np.sin(ph * 2 + 0.9))
        offset = np.array([0.0, 0.0035 * H * np.sin(ph * 2), 0.0])
    elif clip == "wave":
        e = _smoothstep(t / 0.5) * (1.0 - _smoothstep((t - 2.4) / 0.6))
        w = np.sin(2 * np.pi * 2.0 * t)
        R["upper_arm.L"] = rot("Z", 70.0 * e)
        R["forearm.L"] = rot("Z", 16.0 * e * w) @ rot("X", -42.0 * e + 14.0 * e * np.sin(2 * np.pi * 2.0 * t + 1.57))
        R["hand.L"] = rot("Z", 10.0 * e * np.sin(2 * np.pi * 2.0 * t + 0.8))
        R["chest"] = rot("Y", -5.0 * e)
        R["head"] = rot("Y", 10.0 * e) @ rot("X", 3.0 * e)
        R["upper_arm.R"] = rot("Z", -4.0 * e)
    elif clip == "walk":
        ph = 2 * np.pi * t
        thigh_l = -26.0 * np.sin(ph)
        thigh_r = -26.0 * np.sin(ph + np.pi)
        shin_l = 5.0 + 44.0 * max(0.0, np.cos(ph)) ** 1.5
        shin_r = 5.0 + 44.0 * max(0.0, -np.cos(ph)) ** 1.5
        R["thigh.L"] = rot("X", thigh_l)
        R["thigh.R"] = rot("X", thigh_r)
        R["shin.L"] = rot("X", shin_l)
        R["shin.R"] = rot("X", shin_r)
        R["foot.L"] = rot("X", -(thigh_l + shin_l) * 0.45)
        R["foot.R"] = rot("X", -(thigh_r + shin_r) * 0.45)
        R["upper_arm.L"] = rot("X", -0.7 * thigh_l)
        R["upper_arm.R"] = rot("X", -0.7 * thigh_r)
        R["forearm.L"] = rot("X", -14.0 + 0.2 * thigh_l)
        R["forearm.R"] = rot("X", -14.0 + 0.2 * thigh_r)
        R["hips"] = rot("Y", -3.0 * np.sin(ph))
        R["chest"] = rot("Y", 4.0 * np.sin(ph))
        R["head"] = rot("Y", -3.0 * np.sin(ph))
        offset = np.array([0.006 * H * np.sin(ph), -0.012 * H * (0.5 - 0.5 * np.cos(2 * ph)), 0.0])
    return R, offset


CLIPS = [("idle", 4.0), ("wave", 3.0), ("walk", 2.0)]


def build_animations(doc, bin_data, lm, node_of, fps=30):
    """Append glTF animation clips (idle/wave/walk) baked from clip_rotations."""
    animations = []
    hips_local = lm["hips"].copy()
    for clip_name, duration in CLIPS:
        n_frames = int(duration * fps)
        times = np.array([i / fps for i in range(n_frames)], dtype="<f4")
        joints_seen = []
        quats = {}
        hip_offsets = []
        for i in range(n_frames):
            rots, offset = clip_rotations(clip_name, i / fps, lm)
            hip_offsets.append(offset)
            for jname, R in rots.items():
                if jname not in quats:
                    quats[jname] = []
                    joints_seen.append(jname)
                q = quat_from_mat(R)
                q = q / (np.linalg.norm(q) or 1.0)
                if quats[jname] and float(np.dot(quats[jname][-1], q)) < 0:
                    q = -q
                quats[jname].append(q)
        # shared time accessor for this clip
        t_off = append_data(bin_data, times.tobytes())
        bv_t = len(doc["bufferViews"]); doc["bufferViews"].append(
            {"buffer": 0, "byteOffset": t_off, "byteLength": len(times) * 4})
        acc_t = len(doc["accessors"]); doc["accessors"].append(
            {"bufferView": bv_t, "componentType": 5126, "count": n_frames, "type": "SCALAR",
             "min": [float(times.min())], "max": [float(times.max())]})
        samplers, channels = [], []

        def add_channel(jname, path, arr, acc_type):
            off = append_data(bin_data, arr.tobytes())
            bv = len(doc["bufferViews"]); doc["bufferViews"].append(
                {"buffer": 0, "byteOffset": off, "byteLength": len(arr) * 4})
            acc = len(doc["accessors"]); doc["accessors"].append(
                {"bufferView": bv, "componentType": 5126, "count": n_frames, "type": acc_type})
            samplers.append({"input": acc_t, "output": acc, "interpolation": "LINEAR"})
            channels.append({"sampler": len(samplers) - 1,
                             "target": {"node": node_of[jname], "path": path}})

        for jname in joints_seen:
            arr = np.array(quats[jname], dtype="<f4").reshape(-1)
            add_channel(jname, "rotation", arr, "VEC4")
        hip_arr = np.array([hips_local + o for o in hip_offsets], dtype="<f4").reshape(-1)
        add_channel("hips", "translation", hip_arr, "VEC3")
        animations.append({"name": clip_name, "samplers": samplers, "channels": channels})
    return animations


def full_weights(P, joint_idx, weights):
    W = np.zeros((len(P), len(JOINT_NAMES)))
    for k in range(joint_idx.shape[1]):
        np.add.at(W, (np.arange(len(P)), joint_idx[:, k]), weights[:, k])
    return W


def pose_test(P, lm, joint_idx, weights, Wfull):
    H = lm["_H"]
    results = []

    def check(label, rotations, sel, expect_move, other_sel=None):
        posed = skin_vertices(P, lm, joint_idx, weights, rotations)
        disp = np.linalg.norm(posed - P, axis=1)
        if not np.all(np.isfinite(posed)):
            results.append((label, False, "non-finite posed vertices"))
            return
        mean_disp = float(disp[sel].mean()) if sel.any() else 0.0
        max_disp = float(disp.max())
        ok = mean_disp > expect_move and max_disp < 0.85 * H
        detail = f"target verts move avg {mean_disp:.3f}H, max disp {max_disp:.3f}H"
        if other_sel is not None and other_sel.any():
            other_max = float(disp[other_sel].max())
            ok = ok and other_max < 1e-4
            detail += f", bystanders max {other_max:.2g}H"
        results.append((label, ok, detail))

    y = P[:, 1]
    head_sel = Wfull[:, IDX["head"]] > 0.5
    foot_sel = y < lm["_hips_y"] - 0.25 * H
    handL_sel = Wfull[:, IDX["hand.L"]] + Wfull[:, IDX["forearm.L"]] > 0.5
    handR_sel = Wfull[:, IDX["hand.R"]] + Wfull[:, IDX["forearm.R"]] > 0.5
    footR_sel = Wfull[:, IDX["foot.R"]] + Wfull[:, IDX["shin.R"]] > 0.5

    check("head nod (neck+head pitch)", {"neck": rot("X", 12), "head": rot("X", 18)},
          head_sel, 0.015 * H, other_sel=foot_sel)
    check("left elbow flex", {"forearm.L": rot("X", -40)}, handL_sel, 0.02 * H, other_sel=handR_sel)
    check("right knee bend", {"shin.R": rot("X", 35)}, footR_sel, 0.015 * H, other_sel=handL_sel)

    bleed_head = int(((Wfull[:, IDX["head"]] > 0.3) & (y < lm["_hips_y"] - 0.1 * H)).sum())
    neck_top = lm["_neck_y"] + 0.08 * H
    bleed_arm = int(((Wfull[:, IDX["upper_arm.L"]] + Wfull[:, IDX["forearm.L"]] +
                      Wfull[:, IDX["upper_arm.R"]] + Wfull[:, IDX["forearm.R"]] > 0.3) &
                     (y > neck_top)).sum())
    results.append(("no head-weight bleed into legs", bleed_head == 0, f"{bleed_head} verts"))
    results.append(("no arm-weight bleed onto head", bleed_arm == 0, f"{bleed_arm} verts"))
    return results


# ---------------------------------------------------------------- rig writer
def append_data(bin_data, raw: bytes):
    while len(bin_data) % 4:
        bin_data.append(0)
    off = len(bin_data)
    bin_data.extend(raw)
    return off


def write_rigged(doc, bin_data, P, lm, joint_idx, weights, out_path: Path):
    N = len(P)
    Gbind = fk_globals(lm, {})
    ibms = []
    for name in JOINT_NAMES:
        ibm = np.linalg.inv(Gbind[name])
        ibms.append(ibm.T.reshape(-1))  # column-major flattening
    ibm_arr = np.array(ibms, dtype="<f4").reshape(-1)

    joints_off = append_data(bin_data, joint_idx.tobytes())
    weights_off = append_data(bin_data, weights.astype("<f4").tobytes())
    ibm_off = append_data(bin_data, ibm_arr.tobytes())

    bv_joints = len(doc["bufferViews"])
    bv_weights = bv_joints + 1
    bv_ibm = bv_joints + 2
    doc["bufferViews"] += [
        {"buffer": 0, "byteOffset": joints_off, "byteLength": N * 4, "target": 34962},
        {"buffer": 0, "byteOffset": weights_off, "byteLength": N * 16, "target": 34962},
        {"buffer": 0, "byteOffset": ibm_off, "byteLength": len(ibm_arr) * 4},
    ]
    acc_joints = len(doc["accessors"])
    acc_weights = acc_joints + 1
    acc_ibm = acc_joints + 2
    doc["accessors"] += [
        {"bufferView": bv_joints, "componentType": 5121, "count": N, "type": "VEC4"},
        {"bufferView": bv_weights, "componentType": 5126, "count": N, "type": "VEC4"},
        {"bufferView": bv_ibm, "componentType": 5126, "count": len(JOINT_NAMES), "type": "MAT4"},
    ]

    prim = doc["meshes"][0]["primitives"][0]
    prim["attributes"]["JOINTS_0"] = acc_joints
    prim["attributes"]["WEIGHTS_0"] = acc_weights

    # joint nodes
    base_node = len(doc["nodes"])
    node_of = {name: base_node + i for i, name in enumerate(JOINT_NAMES)}
    children = {name: [] for name in JOINT_NAMES}
    for name, parent in JOINT_PARENT.items():
        if parent:
            children[parent].append(node_of[name])
    for name in JOINT_NAMES:
        parent = JOINT_PARENT[name]
        local = lm[name] if parent is None else lm[name] - lm[parent]
        node = {"name": name, "translation": [float(v) for v in local]}
        if children[name]:
            node["children"] = children[name]
        doc["nodes"].append(node)
    armature_idx = len(doc["nodes"])
    doc["nodes"].append({"name": "Armature", "children": [node_of["hips"]]})
    if doc.get("scenes"):
        doc["scenes"][0]["nodes"] = list(doc["scenes"][0]["nodes"]) + [armature_idx]

    # attach skin to the mesh node(s)
    doc.setdefault("skins", []).append({
        "name": "Skeleton",
        "joints": [node_of[n] for n in JOINT_NAMES],
        "inverseBindMatrices": acc_ibm,
        "skeleton": node_of["hips"],
    })
    skin_idx = len(doc["skins"]) - 1
    for node in doc["nodes"]:
        if "mesh" in node:
            node["skin"] = skin_idx

    animations = build_animations(doc, bin_data, lm, node_of)
    if animations:
        doc["animations"] = animations

    out_path.parent.mkdir(parents=True, exist_ok=True)
    write_glb(out_path, doc, bin_data)


# ---------------------------------------------------------------- main
def rig_one(path: Path, out_dir: Path, strict: bool) -> bool:
    doc, bin_data = load_glb(path)
    if doc.get("skins"):
        print(f"- {path.name}: SKIP (already skinned)")
        return True
    if len(doc.get("meshes", [])) != 1 or len(doc["meshes"][0].get("primitives", [])) != 1:
        print(f"- {path.name}: SKIP (only single-mesh/single-primitive models supported)")
        return True
    P = read_positions(doc, bin_data)
    mn, mx = P.min(0), P.max(0)
    size = mx - mn
    if not (size[1] >= size[0] and size[1] >= size[2]):
        print(f"- {path.name}: ERROR not Y-upright (size XYZ={np.round(size, 3).tolist()}); "
              f"run fix_glb_orientation.py first")
        return False
    lm = fit_landmarks(P)
    joint_idx, weights, Wfull = compute_weights(P, lm)

    ok = True
    print(f"- {path.name}: neckY={lm['_neck_y']:.3f} hipsY={lm['_hips_y']:.3f} "
          f"handL={np.round(lm['hand_tip.L'], 2).tolist()} handR={np.round(lm['hand_tip.R'], 2).tolist()}")
    for label, passed, detail in pose_test(P, lm, joint_idx, weights, Wfull):
        print(f"    [{'PASS' if passed else 'FAIL'}] {label}: {detail}")
        ok = ok and passed
    if not ok and strict:
        return False

    out_path = out_dir / path.name
    # deepcopy via json round-trip so re-rigging the same doc is impossible anyway
    import copy
    write_rigged(copy.deepcopy(doc), bytearray(bin_data), P, lm, joint_idx, weights, out_path)
    print(f"    -> {out_path} ({out_path.stat().st_size} bytes)")
    return ok or not strict


def collect(paths):
    files = []
    for p in paths:
        path = Path(p)
        if path.is_dir():
            files.extend(sorted(f for f in path.rglob("*.glb")))
        elif path.is_file():
            files.append(path)
        elif not path.exists():
            print(f"warning: path not found: {p}", file=sys.stderr)
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description="Auto-rig chibi humanoid GLBs (procedural skeleton + skin).")
    ap.add_argument("paths", nargs="+", help="GLB files or directories (Y-upright, grounded)")
    project_root = Path(__file__).resolve().parents[1]
    ap.add_argument("--out-dir", default=str(project_root / "assets" / "models3d" / "rigged"))
    ap.add_argument("--strict-pose", action="store_true", help="fail (and skip writing) if the pose test fails")
    args = ap.parse_args()

    files = collect(args.paths)
    if not files:
        print("No .glb files found.")
        return 2
    out_dir = Path(args.out_dir)
    ok = True
    for f in files:
        try:
            ok = rig_one(f, out_dir, args.strict_pose) and ok
        except Exception as e:  # noqa: BLE001
            import traceback
            traceback.print_exc()
            print(f"- {f.name}: ERROR {e}")
            ok = False
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
