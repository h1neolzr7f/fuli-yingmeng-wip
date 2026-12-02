from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools_local" / "cma"))

import render_pov  # noqa: E402
import stage_gate  # noqa: E402


class FuliYingmengCompletionTests(unittest.TestCase):
    def test_stage_gate_and_ngains_resume_validation(self) -> None:
        stage, vec = stage_gate.validate_resume_state({"stage": 2, "x": [0.1] * 320}, 320)
        self.assertEqual(stage, 2)
        self.assertEqual(len(vec), 320)

        with self.assertRaises(ValueError):
            stage_gate.validate_resume_state({"stage": 1, "x": [0.1] * 320}, 332)

        ok, reasons = stage_gate.should_advance_stage({"nohit": 0.35, "edge": 0.12}, min_nohit=0.30, max_edge=0.15)
        self.assertTrue(ok)
        self.assertEqual(reasons, [])

        ok2, reasons2 = stage_gate.should_advance_stage({"nohit": 0.16, "edge": 0.21}, min_nohit=0.30, max_edge=0.15)
        self.assertFalse(ok2)
        self.assertEqual(len(reasons2), 2)

    def test_focus_eval_and_pov_render_pipeline_e2e(self) -> None:
        ckpts = sorted((ROOT / "checkpoints_key").glob("*.json"))
        self.assertTrue(ckpts, "Expected at least one checkpoint in checkpoints_key/")
        ckpt = str(ckpts[0])

        env = {**os.environ, "REFLEX": "1", "FOCUS": "1", "FOCUS_T": "-10"}
        # 1. Verify check.mjs honors FOCUS=1 and reports focusFrac > 0
        proc = subprocess.run(
            ["node", str(ROOT / "tools_local" / "expert" / "check.mjs"), ckpt, "1", "1", "1"],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        rows = json.loads(proc.stdout.split("@@RES@@")[-1])
        self.assertEqual(len(rows), 1)
        self.assertIn("focusFrac", rows[0])
        self.assertGreater(rows[0]["focusFrac"], 0.0)

        # 2. Verify pov_log.mjs + tools/render_pov.py renders valid PNG & GIF
        with tempfile.TemporaryDirectory() as td:
            log_path = Path(td) / "rollout.json"
            png_path = Path(td) / "pov.png"
            gif_path = Path(td) / "pov.gif"
            subprocess.run(
                ["node", str(ROOT / "tools_local" / "v3" / "pov_log.mjs"), ckpt, "1", str(log_path), "60"],
                cwd=ROOT,
                env=env,
                capture_output=True,
                text=True,
                check=True,
            )
            res_png = render_pov.render_pov(log_path, png_path, stride=2, max_frames=20)
            res_gif = render_pov.render_pov(log_path, gif_path, stride=2, max_frames=12, fps=12)
            self.assertTrue(png_path.is_file() and png_path.stat().st_size > 2000)
            self.assertTrue(gif_path.is_file() and gif_path.stat().st_size > 2000)
            self.assertGreater(res_png["rendered_frames"], 5)
            self.assertGreater(res_gif["rendered_frames"], 5)


if __name__ == "__main__":
    unittest.main()
