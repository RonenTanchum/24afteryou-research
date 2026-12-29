"""Run a fresh one-attempt control with the actions from infinite round 3.

Uses AgentArk ReplayAgent. No model calls. Use only your own trusted simulator
record and local environment. Each run needs a fresh output directory.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path

import yaml


def require(condition, message):
    if not condition:
        raise ValueError(message)


def single(path):
    lines = path.read_text().splitlines()
    require(len(lines) == 1, "Expected a single successful case")
    row = json.loads(lines[0])
    require(row["status"] == "ok", "Case did not finish")
    return row


def digest(actions):
    return hashlib.sha256(json.dumps(actions, separators=(",", ":")).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path, help="effective infinite session YAML")
    parser.add_argument("mode", choices=["infinite", "finite"])
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    for key in ("AGENTARK_MOD_PATH", "AGENT_ARK_MOD_PATH", "AGENTARK_TASK107_CONFIG",
                "AGENTARK_TASK107_REFERENCE_DIRECTORY", "AGENTARK_TASK107_CANVAS_OUTPUT",
                "AGENTARK_CANVAS_OUTPUT_DIRECTORY"):
        os.environ[key] = ""
    os.environ.update(AGENTARK_AUTO_LOAD_DOTENV="0", AUTO_LOAD_DOTENV="0",
                      LIBGL_ALWAYS_SOFTWARE="1", GALLIUM_DRIVER="llvmpipe",
                      GALLIUM_NUM_THREADS="2", LP_NUM_THREADS="2")
    from agent_ark.ark_eval.run_replay import extract_replay_action, run_replay

    config = yaml.safe_load(args.config.read_text())
    env = config["env_cfg"]
    overrides = env["env_config_overrides"]
    params = overrides["task_params"]
    require(params["pigment_mode"] == "infinite" and env["runtime_sandbox"]["enabled"],
            "Use the original infinite simulator configuration")
    src = single(Path(config["eval"]["output_path"]))
    require(src["requested_task_name"] == "RobotPainting" and src["requested_group_seed"] == 107,
            "Unexpected source task")
    steps = [step for step in src["steps"] if step["info"]["attempt"]["index"] == 3]
    require(1 <= len(steps) <= 96 and steps[-1]["info"]["attempt"]["done"],
            "Need a complete third attempt")
    commands = [extract_replay_action(step) for step in steps]
    require(all(commands), "Missing command")
    # Use only the original action strings. No prompt or model output is copied.
    record = dict(status="ok", case_id="arcs-fixed-" + args.mode, requested_task_name="RobotPainting",
                  requested_group_seed=107, requested_env_id=0, model_name="fixed-input", max_attempts=1,
                  turns=len(commands), steps=[{"raw_response_by_agent": {"0": {"action_extracted": c}}}
                                               for c in commands])
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=False, mode=0o700)
    source = out / "commands.jsonl"
    source.write_text(json.dumps(record) + "\n")
    env["runtime_sandbox"]["pool_root"] = str(out / "runtime")
    env["base_port"] = 5905 if args.mode == "infinite" else 6005
    params.update(pigment_mode=args.mode, canvas_output_directory=str(out / "paintings"))
    overrides["max_attempts"] = 1
    flags = env["additional_args"]
    flags[flags.index("-logFile") + 1] = str(out / "player.log")
    # This is a new condition. A replay reward comparison to a three-round
    # record is meaningless. Verify the full ordered command array directly.
    result = out / "verification.jsonl"
    cfg = dict(env_cfg=env, replay=dict(
        records_path=str(source), record_index=0, use_record_max_attempts=True, step_delay_s=0,
        require_match=False, stop_on_error=True, output_path=str(result), append=False))
    path = out / "fixed.yaml"
    path.write_text(yaml.safe_dump(cfg, sort_keys=False))
    print("Input", len(commands), digest(commands))
    run_replay(cfg, config_path=str(path))
    executed = [extract_replay_action(step) for step in single(result)["steps"]]
    require(executed == commands, "Replay did not receive the same commands in order")
    print("Verified", len(executed), digest(executed))


if __name__ == "__main__":
    main()
