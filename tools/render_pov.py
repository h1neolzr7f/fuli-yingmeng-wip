#!/usr/bin/env python3
"""Self-contained Pillow POV & Connectome Telemetry Renderer for pov_log.mjs rollouts.

Replaces external /workspace/pov/render_*.py dependencies so anyone can render
split-screen danmaku + fruit-fly connectome activity snapshots (PNG) or replays (GIF)
directly from JSON logs produced by `node tools_local/v3/pov_log.mjs`.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw


FIELD_W, FIELD_H = 480, 640
PANEL_W = 300
CANVAS_W, CANVAS_H = FIELD_W + PANEL_W, FIELD_H


def render_frame(rec: dict[str, Any], trail: list[tuple[float, float]]) -> Image.Image:
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), (12, 14, 24))
    draw = ImageDraw.Draw(img)

    # Playfield background + subtle border
    draw.rectangle([0, 0, FIELD_W - 1, FIELD_H - 1], fill=(16, 18, 34), outline=(58, 70, 110))

    # Boss + HP bar
    bx, by, hp, max_hp = rec.get("boss", [FIELD_W / 2, 100, 0, 1])
    hp_ratio = max(0.0, min(1.0, (hp / max_hp) if max_hp else 0.0))
    draw.rectangle([20, 12, FIELD_W - 20, 22], fill=(40, 22, 32), outline=(120, 60, 80))
    draw.rectangle([20, 12, 20 + int((FIELD_W - 40) * hp_ratio), 22], fill=(235, 72, 110))
    draw.ellipse([bx - 16, by - 16, bx + 16, by + 16], fill=(210, 60, 120), outline=(255, 190, 210))

    # Player bullets
    for px, py in rec.get("pb", []):
        draw.rectangle([px - 2, py - 6, px + 2, py + 6], fill=(120, 220, 255))

    # Enemy bullets
    for b in rec.get("b", []):
        x, y, vx, vy, r = b[0], b[1], b[2], b[3], max(2.5, float(b[4]))
        draw.line([x - vx * 2.5, y - vy * 2.5, x, y], fill=(170, 70, 120), width=1)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=(255, 110, 150), outline=(255, 235, 240))

    # Player trajectory trail
    if len(trail) >= 2:
        for i in range(1, len(trail)):
            c = int(70 + 160 * (i / len(trail)))
            draw.line([trail[i - 1], trail[i]], fill=(60, c, 220), width=2)

    # Player + focus indicator + velocity arrow
    px, py = rec.get("p", [FIELD_W / 2, FIELD_H * 0.8])
    is_inv = bool(rec.get("inv"))
    is_focus = bool(rec.get("focus"))
    if is_focus:
        draw.ellipse([px - 14, py - 14, px + 14, py + 14], outline=(110, 240, 180), width=2)
    p_color = (255, 220, 90) if is_inv else (80, 245, 180)
    draw.ellipse([px - 6, py - 6, px + 6, py + 6], fill=p_color, outline=(255, 255, 255))
    mx, my = rec.get("m", [0, 0])
    draw.line([px, py, px + mx * 18, py + my * 18], fill=(255, 255, 120), width=2)

    # Right telemetry & connectome dashboard
    x0 = FIELD_W + 14
    draw.text((x0, 14), f"FULI YINGMENG POV  F={rec.get('f', 0)}", fill=(220, 235, 255))
    draw.text(
        (x0, 36),
        f"LIVES:{rec.get('lives', 0)}  HITS:{rec.get('hits', 0)}  GRAZE:{rec.get('graze', 0)}",
        fill=(180, 210, 230),
    )
    draw.text(
        (x0, 56),
        f"SCORE:{rec.get('score', 0)}  FOCUS:{'ON' if is_focus else 'OFF'}  BULLETS:{len(rec.get('b', []))}",
        fill=(160, 225, 190) if is_focus else (170, 185, 205),
    )

    # 16 Descending Neuron firing bars
    draw.text((x0, 88), "Descending Neurons (DN activity)", fill=(200, 215, 245))
    dn = rec.get("dn", [])[:16]
    for idx, val in enumerate(dn):
        y = 108 + idx * 14
        bar_w = int(max(0.0, min(1.0, float(val))) * 220)
        draw.rectangle([x0 + 36, y, x0 + 256, y + 10], fill=(28, 32, 48))
        draw.rectangle([x0 + 36, y, x0 + 36 + bar_w, y + 10], fill=(95, 190, 255))
        draw.text((x0, y - 1), f"D{idx:02d}", fill=(140, 160, 190))

    # LC / connectome activity 20x10 heatmap
    draw.text((x0, 350), "Lobula Columnar (LC) Activity Grid", fill=(200, 215, 245))
    lc = rec.get("lc", [])[:200]
    cols = 20
    cell = 12
    for idx, val in enumerate(lc):
        r, c = divmod(idx, cols)
        v = max(0.0, min(1.0, float(val)))
        color = (int(25 + 220 * v), int(30 + 140 * v), int(65 + 185 * (1 - v)))
        rx = x0 + c * (cell + 1)
        ry = 372 + r * (cell + 1)
        draw.rectangle([rx, ry, rx + cell, ry + cell], fill=color)

    # Motor scores readout
    sc = rec.get("sc", [0, 0, 0, 0])
    labels = ["LEFT", "RIGHT", "UP", "DOWN"]
    draw.text((x0, 520), "Motor Readout Scores", fill=(200, 215, 245))
    for i, lab in enumerate(labels):
        val = float(sc[i]) if i < len(sc) else 0.0
        y = 542 + i * 20
        norm = max(-1.0, min(1.0, val / 3.0))
        mid = x0 + 150
        x_end = mid + int(norm * 100)
        draw.rectangle([x0 + 50, y, x0 + 250, y + 12], fill=(28, 32, 48))
        draw.rectangle([min(mid, x_end), y, max(mid, x_end), y + 12], fill=(110, 235, 160) if norm >= 0 else (240, 110, 110))
        draw.text((x0, y), lab, fill=(170, 185, 205))

    return img


def render_pov(log_path: Path, out_path: Path, *, stride: int = 2, max_frames: int = 120, fps: int = 15) -> dict[str, Any]:
    records = json.loads(log_path.read_text(encoding="utf-8"))
    if not records:
        raise ValueError(f"Empty POV log: {log_path}")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    selected = records[:: max(1, stride)][: max(1, max_frames)]
    trail: list[tuple[float, float]] = []
    frames: list[Image.Image] = []
    for rec in selected:
        p = rec.get("p", [FIELD_W / 2, FIELD_H * 0.8])
        trail.append((float(p[0]), float(p[1])))
        if len(trail) > 30:
            trail.pop(0)
        frames.append(render_frame(rec, trail))

    suffix = out_path.suffix.lower()
    if suffix == ".gif":
        frames[0].save(
            out_path,
            save_all=True,
            append_images=frames[1:],
            duration=max(20, int(1000 / max(1, fps))),
            loop=0,
        )
    else:
        frames[-1].save(out_path, format="PNG")

    return {
        "input_records": len(records),
        "rendered_frames": len(frames),
        "output": str(out_path),
        "size": [CANVAS_W, CANVAS_H],
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Render POV + connectome telemetry PNG/GIF from pov_log.mjs output.")
    ap.add_argument("log_json", type=Path, help="Input JSON log from tools_local/v3/pov_log.mjs")
    ap.add_argument("-o", "--out", type=Path, required=True, help="Output .gif or .png path")
    ap.add_argument("--stride", type=int, default=2, help="Frame sampling stride")
    ap.add_argument("--max-frames", type=int, default=120, help="Max rendered frames")
    ap.add_argument("--fps", type=int, default=15, help="GIF frame rate")
    args = ap.parse_args(argv)

    summary = render_pov(args.log_json, args.out, stride=args.stride, max_frames=args.max_frames, fps=args.fps)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
