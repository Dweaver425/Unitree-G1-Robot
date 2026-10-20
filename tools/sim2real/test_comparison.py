"""Regression checks using synthetic data only; never connects to hardware."""
import contextlib
import csv
import io
from pathlib import Path
import tempfile
import unittest
import os
import shutil
import subprocess
import sys
import numpy as np
import compare_sim_robot as cmp
from summarize_sim import summarize


class ComparisonTests(unittest.TestCase):
    def setUp(self):
        base = Path(__file__).resolve().parents[2] / "logs" / "tests"
        base.mkdir(parents=True, exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(dir=base)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.source = self.root / "sim.csv"
        self.header = ["wall_time", "elapsed", "phase", "roll", "pitch", "yaw",
                       "gyro_x", "gyro_y", "gyro_z", "pos_x", "pos_y", "pos_z",
                       "vel_x", "vel_y", "vel_z"] + [
                           f"{j}_{k}" for j in cmp.JOINT_NAMES
                           for k in ("q", "dq", "tau", "cmd", "error", "kp", "kd")]
        self.rows = [[1000 + t, t, "DANCING"] + [0.] * 215
                     for t in np.append(np.arange(0, 2.01, .02), 2.015)]
        self.write()

    def write(self, path=None):
        with (path or self.source).open("w", newline="", encoding="utf-8") as out:
            writer = csv.writer(out)
            writer.writerow(self.header)
            writer.writerows(self.rows)

    def compare(self, robot=None):
        with contextlib.redirect_stdout(io.StringIO()):
            return cmp.compare("test", self.source, robot or self.source, self.root / "report")

    def test_identical_and_overlap_boundary(self):
        result = self.compare()
        self.assertEqual(result["verdict"]["mean_q_rmse_rad"], 0)
        self.assertLessEqual(result["compared_seconds"], 2.015)

    def test_invalid_inputs(self):
        for bad in (float("nan"), float("inf"), "not-a-number"):
            with self.subTest(bad=bad), self.assertRaises(SystemExit) as error:
                self.rows[5][3] = bad
                self.write()
                self.compare()
            self.assertEqual(error.exception.code, 3)

    def test_duplicate_time(self):
        self.rows[5][1] = self.rows[4][1]
        self.write()
        with self.assertRaises(SystemExit):
            self.compare()

    def test_schema(self):
        self.header[3] = "wrong"
        self.write()
        with self.assertRaises(SystemExit):
            self.compare()

    def test_split_phase(self):
        self.rows[5][2] = "IDLE"
        self.write()
        with self.assertRaises(SystemExit):
            self.compare()

    def test_sampling_gap(self):
        self.rows = self.rows[:10] + self.rows[20:]
        self.write()
        with self.assertRaises(SystemExit):
            self.compare()

    def test_single_joint_bias_is_not_diluted(self):
        robot = self.root / "robot.csv"
        for row in self.rows:
            row[18] = .1  # first joint command
        self.write(robot)
        self.assertEqual(self.compare(robot)["verdict"]["bias_joints"], [cmp.JOINT_NAMES[0]])

    def test_shorter_recording_warns(self):
        robot = self.root / "robot.csv"
        self.rows = self.rows[:60]
        self.write(robot)
        self.assertTrue(any("95%" in w for w in self.compare(robot)["warnings"]))

    def test_low_gap_does_not_hide_fall(self):
        for row in self.rows:
            row[3] = 2.5
        self.write()
        self.assertTrue(any("Tilt" in w for w in self.compare()["warnings"]))
        self.assertTrue(summarize(self.source, self.root)["tilt_threshold_exceeded"])

    def test_selftest_recovers_noise(self):
        with contextlib.redirect_stdout(io.StringIO()):
            result = cmp.selftest(self.source, self.root / "synthetic")
        self.assertAlmostEqual(result["verdict"]["mean_q_rmse_rad"], .02, delta=.003)

    @unittest.skipUnless(os.name == "posix" and shutil.which("bash"), "requires POSIX Bash")
    def test_shell_syntax_and_remote_help(self):
        suite = Path(__file__).resolve().parent
        for script in suite.glob("*.sh"):
            subprocess.run(["bash", "-n", str(script)], check=True, capture_output=True)
        subprocess.run([sys.executable, str(suite / "remote_trial.py"), "--help"],
                       check=True, capture_output=True)

    @unittest.skipUnless(os.name == "posix" and shutil.which("bash"), "requires POSIX Bash")
    def test_orchestrator_offline_modes_never_call_ssh(self):
        suite = Path(__file__).resolve().parent
        spies = self.root / "bin"
        spies.mkdir()
        marker = self.root / "network_called"
        for command in ("ssh", "scp"):
            spy = spies / command
            spy.write_text('#!/bin/sh\ntouch "$NETWORK_MARKER"\nexit 99\n')
            spy.chmod(0o755)
        env = dict(os.environ, PATH=str(spies) + os.pathsep + os.environ["PATH"],
                   G1_PYTHON=sys.executable, NETWORK_MARKER=str(marker))
        def run(*args):
            return subprocess.run(["bash", str(suite / "run_sim2real_test.sh"), *args],
                                  env=env, capture_output=True, text=True, timeout=30)
        invalid = run("../bad", "--robot")
        self.assertEqual(invalid.returncode, 2)
        invalid = run("B_DadDance", "--robot")
        self.assertEqual(invalid.returncode, 2)
        invalid = run("J_Dance2_Salsa", "--ssh", "-oProxyCommand=bad")
        self.assertEqual(invalid.returncode, 2)
        offline = run("fixture", "--sim-csv", str(self.source), "--robot-csv", str(self.source), "--root", str(self.root))
        self.assertEqual(offline.returncode, 0, offline.stderr)
        moves = self.root / "g1-moves"
        motion = moves / "dance" / "fixture"
        (motion / "training").mkdir(parents=True)
        (motion / "policy").mkdir()
        np.savez(motion / "training" / "fixture.npz", joint_pos=np.zeros((100,29)), fps=np.array([50]))
        (motion / "policy" / "fixture_policy.onnx").touch()
        logger = moves / "sim_compare_logger.py"
        logger.write_text('import sys,shutil,os\nshutil.copyfile(os.environ["SIM_FIXTURE"], sys.argv[sys.argv.index("--csv")+1])\n')
        env["SIM_FIXTURE"] = str(self.source)
        sim = run("fixture", "--root", str(self.root), "--seconds", "2")
        self.assertEqual(sim.returncode, 0, sim.stderr)
        cancelled = subprocess.run(
            ["bash", str(suite / "run_physical_trial.sh"), "J_Dance2_Salsa"],
            input="NO\n", env=env, capture_output=True, text=True, timeout=10)
        self.assertEqual(cancelled.returncode, 0, cancelled.stderr)
        invalid = subprocess.run(
            ["bash", str(suite / "run_physical_trial.sh"), "../bad"],
            env=env, capture_output=True, text=True, timeout=10)
        self.assertEqual(invalid.returncode, 2)
        self.assertFalse(marker.exists(), "offline modes attempted network access")


if __name__ == "__main__":
    unittest.main()
