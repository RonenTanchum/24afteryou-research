"""Prepare a custom RoboPaintBench session. Only --run starts inference.

Requires the pinned RoboPaintBench and AgentArk checkouts, verified Linux
runtime, Xvfb/Mesa and the path variables printed by install_runtime.py.
"""

import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys

import yaml

from transport import MODEL, complete


BENCH = "67e9adbb487f3816f55c7c93502db86de37a138b"
HERE = Path(__file__).resolve().parent


def configure(checkout, directory, mode):
    git = ["git", "-C", checkout]
    if subprocess.check_output([*git, "rev-parse", "HEAD"], text=True).strip() != BENCH:
        raise ValueError(f"Expected RoboPaintBench at {BENCH}")
    if any(directory.is_relative_to(root) for root in (checkout, HERE.parent)):
        raise ValueError("Keep session files outside both repositories")
    subprocess.run([*git, "diff", "--quiet", "HEAD", "--"], check=True)
    subprocess.run([*git, "diff", "--cached", "--quiet", "HEAD", "--"], check=True)
    directory.mkdir(parents=True, exist_ok=False, mode=0o700)
    source = directory / "benchmark"
    subprocess.run([*git, "checkout-index", "--all", f"--prefix={source}/"], check=True)
    path = source / "benchmarks/golden_gate/eval.yaml"
    cfg = yaml.safe_load(path.read_text())
    cfg["env_cfg"]["env_config_overrides"]["task_params"]["pigment_mode"] = mode
    cfg["eval"]["cases"][0]["case_id"] = f"arcs-{mode}-107"
    cfg["models"] = [dict(name="arc-codex", agent_type="simple", provider="codex", model=MODEL,
                          reasoning_effort="low", temperature=None, max_completion_tokens=20480,
                          max_retries=0, timeout_s=1200, simple_agent=cfg["models"][0]["simple_agent"])]
    path.write_text(yaml.safe_dump(cfg, sort_keys=False))
    sys.path.insert(0, str(source / "scripts"))
    from prepare_run import prepare, parser

    args = ["--case", "golden_gate", "--model", "arc-codex", "--runtime-platform", "linux",
            "--render-mode", "xvfb-software", "--base-port", "5705" if mode == "infinite" else "5805",
            "--output-dir", str(directory / "output"), "--reference-image", str(HERE / "target.png"),
            "--goal-file", str(HERE / "goal.txt")]
    prepared = prepare(parser().parse_args(args))
    # Preserve the prepared manifest and YAML. Only the display size changes.
    effective = yaml.safe_load(prepared.read_text())
    flags = effective["env_cfg"]["additional_args"]
    for key, value in [("-screen-width", "256"), ("-screen-height", "144")]:
        flags[flags.index(key) + 1] = value
    overrides = effective["env_cfg"]["env_config_overrides"]
    settings = overrides["task_params"]
    checks = [(overrides["width"], 960), (overrides["height"], 720),
              (overrides["max_attempts"], 3), (overrides["max_steps_per_attempt"], 96),
              (settings["pigment_mode"], mode), (settings["brush_mode"], "fixed"),
              (settings["board_mode"], "fixed"), (settings["physics_frequency_hz"], 480),
              (effective["eval"]["cases"][0]["group_seed"], 107)]
    if any(actual != expected for actual, expected in checks):
        raise ValueError("Unexpected task settings")
    path = prepared.with_name("session.yaml")
    path.write_text(yaml.safe_dump(effective, sort_keys=False))
    print("Effective configuration", path, hashlib.sha256(path.read_bytes()).hexdigest())
    return source, path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("checkout", type=Path, help="clean, trusted, pinned RoboPaintBench checkout")
    p.add_argument("mode", choices=("infinite", "finite"))
    p.add_argument("directory", type=Path, help="new private directory for one session")
    p.add_argument("--run", action="store_true", help="start simulation and use Codex subscription quota")
    args = p.parse_args()
    source, path = configure(args.checkout.resolve(strict=True), args.directory.resolve(), args.mode)
    if args.run:
        os.chdir(source)
        from run_eval import main as evaluate
        from agent_ark.agent.simple_agent.codex_model import CodexModel
        CodexModel._complete_once = complete
        evaluate(["--config", str(path)])
    else:
        print("Preparation only. Use --run with a fresh directory to start a new session.")


if __name__ == "__main__":
    main()
