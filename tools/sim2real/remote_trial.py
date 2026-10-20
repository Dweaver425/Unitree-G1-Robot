#!/usr/bin/env python3
"""Supervise one explicitly approved trial. Never used by simulation-only runs.

Requires the historical logger's fixed /home/unitree/g1_dance layout.
SIGINT/SIGHUP cleanup is best effort and is not a hardware emergency stop.
"""
import argparse
import fcntl
import json
import math
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

WHITELIST = {"J_Dance2_Salsa", "J_Dance7_Party", "J_Dance11_Gnarly", "J_Dance21_Blunt"}


def stop(child):
    if child is not None and child.poll() is None:
        child.send_signal(signal.SIGINT)
        try:
            child.wait(timeout=10)
        except subprocess.TimeoutExpired:
            child.terminate()
            child.wait(timeout=5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--robot-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--dance", choices=sorted(WHITELIST), required=True)
    parser.add_argument("--seconds", type=float, required=True)
    args = parser.parse_args()
    if not math.isfinite(args.seconds) or args.seconds <= 0:
        parser.error("seconds must be finite and positive")
    root = args.robot_dir.resolve()
    if root != Path("/home/unitree/g1_dance"):
        parser.error("legacy logger hardcodes /home/unitree/g1_dance; alternate layouts are unsupported")
    for name in ("g1_dance_logger.py", "run_g1_moves.py"):
        if not (root / name).is_file():
            parser.error(f"missing {name}")
    args.out.mkdir(parents=True, exist_ok=True)
    # A held advisory lock is released by the OS even if this supervisor dies.
    with (root / ".sim2real-trial.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error("another suite trial is running")
        before = set((root / "logs").glob("dance_*.csv"))
        logger = controller = None
        status = {"dance": args.dance, "controller_exit": None, "complete": False}

        def interrupted(signum, _frame):
            raise KeyboardInterrupt(f"signal {signum}")

        for sig in (signal.SIGHUP, signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, interrupted)
        try:
            with (args.out / "robot_logger.out").open("w") as output:
                logger = subprocess.Popen(
                    [sys.executable, "-u", "g1_dance_logger.py", "--interface", "eth0",
                     "--rate", "50", "--duration", str(args.seconds + 300)],
                    cwd=root, stdout=output, stderr=subprocess.STDOUT, start_new_session=True,
                )
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline:
                    if logger.poll() is not None:
                        raise RuntimeError("logger exited during startup")
                    if "LOGGER RUNNING" in (args.out / "robot_logger.out").read_text():
                        break
                    time.sleep(0.2)
                else:
                    raise RuntimeError("logger did not become ready")
                controller = subprocess.Popen(
                    [sys.executable, "run_g1_moves.py", "--dance", args.dance,
                     "--arm", "--seconds", str(args.seconds)], cwd=root,
                )
                deadline = time.monotonic() + args.seconds + 300
                while controller.poll() is None:
                    if logger.poll() is not None:
                        raise RuntimeError("logger exited during controller run")
                    if time.monotonic() > deadline:
                        raise RuntimeError("controller/confirmation exceeded trial deadline")
                    time.sleep(0.2)
                status["controller_exit"] = controller.returncode
                if status["controller_exit"] != 0:
                    raise RuntimeError("controller failed or aborted")
                if logger.poll() is not None:
                    raise RuntimeError("logger exited before trial completed")
                stop(logger)
                if logger.returncode != 0:
                    raise RuntimeError("logger did not shut down cleanly")
                fresh = set((root / "logs").glob("dance_*.csv")) - before
                if len(fresh) != 1:
                    raise RuntimeError(f"expected one new CSV, found {len(fresh)}; refusing stale/ambiguous logs")
                shutil.copyfile(fresh.pop(), args.out / "robot.csv")
                status["complete"] = True
        except (RuntimeError, KeyboardInterrupt) as exc:
            status["error"] = str(exc)
        finally:
            # Ignore repeated signals while giving the owned children a chance to exit.
            for sig in (signal.SIGHUP, signal.SIGTERM, signal.SIGINT):
                signal.signal(sig, signal.SIG_IGN)
            try:
                stop(controller)
                stop(logger)
            finally:
                (args.out / "status.json").write_text(json.dumps(status, indent=2), encoding="utf-8")
        return 0 if status["complete"] else 5


if __name__ == "__main__":
    sys.exit(main())
