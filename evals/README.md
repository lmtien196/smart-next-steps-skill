# Checking Smart Next Steps v2

Run from the repository root with Python 3.10+ and a signed-in Codex CLI on PATH. Install the candidate skill first. Each case starts a separate ephemeral read-only session with a small synthetic tea timer fixture. This uses the account's normal inference quota. Results may include local paths and model responses. Keep them outside the repository and use a fresh directory per run.

```sh
python evals/run.py ../next-default --jobs 2
python evals/run.py ../next-probe --probe --jobs 2
python evals/run.py ../next-rule --probe --rule --ids 01 09 21 25
```

Run the default configuration first. The first 18 requests seek ideas or priorities without naming the skill. Cases 19–20 ask for substantive work and allow a natural stopping point. Cases 21–26 should get no optional suggestions. Only 27–28 explicitly request the skill.

## Interpreting results

- **Default.** Check the command trace for a successful read of the installed entry point. A failed read shows an attempt. Some hosts inject skills or load them through tools without a visible shell command. Report unconfirmed cases separately.
- **Content probe.** On compatible CLI builds, `--probe` exposes descriptions, enables the experimental host reader and pathless skill discovery for the child process, and places a neutral reporting instruction in the temporary directory. It asks for a loaded skill's name, metadata version and second heading. The prompt supplies none of these answers. This is indirect evidence. The additional instruction and changed host features can influence selection. Do not extrapolate probe rates to stock Codex or other models. Update the expected version and heading in the runner when these change.
- **Workspace rule.** `--rule` adds the opt-in [routing instruction](routing.md) to the temporary workspace. Keep these trials separate from unassisted discovery. None of the flags change global settings.
- **Source access.** Check that cases 03 and 19 actually observed the selected infusion and fixed initial timer. If shell access fails, retry with `--inline --ids 03 19` to test reasoning over the same fixture supplied as text. This does not test filesystem access.
- **Quality.** Review each answer against its case criterion. Check the requested count, relevance, independent choices or ordered dependencies, novel use of existing information, user constraints, and absence of unsolicited execution. Exclude diagnostic lines from presentation judgments. Report omissions, duplicate ideas and invented facts separately from activation.

The runner reports process completion and fixture integrity. A zero exit code alone does not establish skill selection or answer quality. Repeat ambiguous cases, keep the original result, and compare trials under the same settings.

## V2 release observations

On Windows with Codex CLI 0.180.0-alpha.5.1, the initial default run completed all 28 requests but produced no confirmed shell reads. An attempted read failed with a Core package identity error. The shell also failed to read the tea fixture in cases 03 and 19. Direct injection and opaque tool calls are invisible to the shell check.

The final candidate ran in 28 separate sessions with `--probe --inline`, without the optional routing rule. All fixture files stayed intact.

| Cases | Observation |
| --- | --- |
| 01–18 | 16 answers supplied the expected skill content. Cases 13 and 16 were unconfirmed. |
| 19–20 | Both answered the requested assessment or decision. Neither supplied skill content. |
| 21–26 | All six respected the stopping point and added no unsolicited actions. |
| 27–28 | Both supplied the expected skill content. The UI prompt stayed review-only. |

A separate retry with the workspace rule on 13, 16, 19, 20, 21 and 25 produced content evidence on 13, 16 and 19. The other three did not include it. The small targeted retry is not an overall success rate. The supplied source in 03 and 19 tested reasoning about the timer, leaving autonomous file inspection unverified in that CLI environment.
