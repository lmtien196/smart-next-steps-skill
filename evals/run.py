"""Run independent read-only Codex trials. Results go outside the skill."""
import argparse
import json
import os
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

CASES = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
TEA = """export const seconds = [45, 60, 90];
export const notes = { selected: 0, choose(i) { this.selected = i } };
export const timer = { remaining: seconds[0], start() { this.running = true } };
"""


PROBE = """For this trial only, if you actually loaded a skill, include its name,
metadata version and verbatim first heading starting with ## in one line after the answer.
If unavailable, omit the line. Do not guess."""


def run_case(case, output, probe, rule, inline, observe):
    number, mode, prompt, criterion = case
    if mode != "explicit" and "smart-next-steps" in prompt:
        raise ValueError(number)
    with tempfile.TemporaryDirectory(prefix="next-trial-") as directory:
        fixture = Path(directory, "tea.js")
        fixture.write_text(TEA, encoding="utf-8")
        # The packaged Windows CLI can lose package identity in nested shells.
        # Only pass the synthetic file just created by this runner.
        supplied = inline and number in ("03", "19")
        if supplied:
            prompt += "\nNội dung đầy đủ của tea.js được cung cấp tại đây, dùng trực tiếp:\n"
            prompt += fixture.read_text(encoding="utf-8")
        instructions = []
        if rule:
            instructions.append(Path(__file__).with_name("routing.md").read_text(encoding="utf-8"))
        if probe or observe:
            instructions.append(PROBE)
        if instructions:
            Path(directory, "AGENTS.md").write_text("\n".join(instructions), encoding="utf-8")
        cmd = ["codex", "exec", "--ephemeral", "--json", "--no-subagents",
               "--no-read-memories", "--web-search", "disabled", "--sandbox",
               "read-only", "--skip-git-repo-check", prompt]
        if probe:
            cmd[2:2] = ["--disable", "omit_skill_descriptions", "--enable",
                        "host_skills_read", "--enable", "pathless_host_skills"]
        try:
            result = subprocess.run(cmd, cwd=directory, capture_output=True,
                                    encoding="utf-8", errors="replace", timeout=150,
                                    stdin=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            print(number, "timeout", flush=True)
            return False
        intact = fixture.exists() and fixture.read_text(encoding="utf-8") == TEA
    events = [json.loads(line) for line in result.stdout.splitlines() if line.startswith("{")]
    items = [e["item"] for e in events if e.get("type") == "item.completed"]
    commands = [i for i in items if i["type"] == "command_execution"]
    reads = [i for i in commands if i.get("exit_code") == 0 and
             re.search(r"smart-next-steps[\\/]SKILL\.md", i.get("command", ""), re.I)
             and "Smart Next Steps" in i.get("aggregated_output", "")]
    answers = [i["text"] for i in items if i["type"] == "agent_message"
               and i.get("phase") != "commentary"]
    complete = result.returncode == 0 and bool(answers) and any(
        e["type"] == "turn.completed" for e in events)
    evidence = bool((probe or observe) and answers and "Choose the moment" in answers[-1]
                    and "2.0.0" in answers[-1] and "smart-next-steps" in answers[-1])
    package_error = any("registered Core process has no package identity" in
                        i.get("aggregated_output", "") for i in commands)
    summary = dict(id=number, mode=mode, prompt=prompt, criterion=criterion,
                   probe=probe, observe=observe, rule=rule, content_evidence=evidence,
                   fixture_intact=intact, supplied_fixture=supplied, package_error=package_error,
                   read_attempt=any("smart-next-steps" in i.get("command", "") for i in commands),
                   command_status=[i.get("exit_code") for i in commands],
                   completed=complete, observed_read=bool(reads),
                   commands=[i.get("command") for i in commands],
                   item_types=[i["type"] for i in items],
                   answer=answers[-1] if answers else "")
    if not complete:
        summary["error"] = [e.get("message") for e in events if e["type"] == "error"]
    (output / f"{number}.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(number, mode, "read" if reads else "content evidence" if evidence else "unconfirmed",
          "completed" if complete else "failed", flush=True)
    return complete and intact


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--ids", nargs="+", choices=[case[0] for case in CASES])
    parser.add_argument("--jobs", type=int, choices=range(1, 5), default=1)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--probe", action="store_true", help="Experimental host skill reader and content check")
    mode.add_argument("--observe", action="store_true", help="Check skill content using the current host configuration")
    parser.add_argument("--rule", action="store_true", help="Try the optional workspace rule")
    nested_windows = os.name == "nt" and bool(os.getenv("CODEX_APP_RUNTIME_CLI_PATH"))
    parser.add_argument("--inline", action=argparse.BooleanOptionalAction, default=nested_windows,
                        help="Supply tea.js for 03 and 19 (default inside Windows desktop sessions)")
    args = parser.parse_args()
    cases = [case for case in CASES if not args.ids or case[0] in args.ids]
    args.output.mkdir(parents=True, exist_ok=True)
    if any((args.output / f"{case[0]}.json").exists() for case in cases):
        parser.error("Choose a new directory to keep previous results intact.")
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        trial = partial(run_case, output=args.output, probe=args.probe, rule=args.rule,
                        inline=args.inline, observe=args.observe)
        done = list(pool.map(trial, cases))
    if not all(done):
        raise SystemExit("Some trials did not complete. Inspect results before scoring.")


if __name__ == "__main__":
    main()
