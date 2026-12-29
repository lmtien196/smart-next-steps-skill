# Smart Next Steps v2

A Codex skill for choosing what to do after a task. It offers up to three grounded alternatives by default, ranks the strongest first and respects requests for a different count.

For example, a language app already lets learners hear a sample and record a sentence. A quick win could play both clips back to back. A new practice flow could let learners flag hard sentences for tomorrow. If recordings are retained with consent, a weekly comparison could let learners hear the same phrase in their own voice a week apart.

The skill considers interruptions, recovery and return visits. When appropriate it can read the nearest relevant code or test to check an idea. It uses preferences available in context, writes no personal profile, and can include Aurea UI in a proposed design task. The user decides whether to carry out a suggestion.

## Install in Codex

Ask Codex:

```text
Use skill-installer to install https://github.com/lmtien196/smart-next-steps-skill/tree/main/skills/smart-next-steps
```

The skill will be available on your next turn. If it is already installed, ask Codex to update the existing skill from this repository.

## Use

```text
Dùng $smart-next-steps để đề xuất 3 việc tiếp theo hữu ích, bám sát task vừa hoàn thành.
```

Or in English:

```text
Use $smart-next-steps to suggest three valuable next actions based on the work we just completed.
```

Implicit invocation is enabled. Codex can select the skill after substantial work, but skill selection and clickable follow-up rendering depend on the host. Explicit invocation is the most reliable way to request it.

Try “Giờ làm gì tiếp để người học muốn quay lại vào ngày mai?” in a conversation about a completed lesson feature. If a project needs more predictable routing, the optional [workspace instruction](evals/routing.md) can be added to that project's AGENTS.md. The skill installer does not change workspace instructions.

## What makes a good suggestion?

Ask “chọn một việc đáng làm nhất” for one recommendation with its rationale, or “thêm hai ý tưởng UX khác cho gallery” for fresh alternatives within a named scope. When the conversation changes projects, name the project you want to revisit. The skill uses the history available in that conversation.

- Connect it to a specific result from the completed task.
- Propose one bounded improvement with a clear benefit and completion check.
- Avoid duplicate, already completed, speculative, or generic maintenance tasks.
- Offer three distinct choices when justified; fewer when context is thin.
- Finish the current task first. Do not repackage unfinished obligations as next steps.
- Respect requests for a brief answer or no extra suggestions.
- Never execute suggested work until the user chooses it.

For example, after adding product filters, useful follow-ups might include shareable filter URLs, recovery from empty results, or focused regression coverage for a demonstrated edge case. These are examples, not fixed categories.

## Files

- [Skill instructions](skills/smart-next-steps/SKILL.md)
- [Codex metadata](skills/smart-next-steps/agents/openai.yaml)
- [Research sources and design notes](skills/smart-next-steps/references/design-notes.md)
- [28 evaluation scenarios](evals/cases.json) and [test protocol](evals/README.md)

The skill is independently written. The design notes distinguish verified sources from inspiration; this is not a reproduction of Manus internals.
