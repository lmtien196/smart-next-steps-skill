---
name: smart-next-steps
description: "Giờ làm gì tiếp? Gợi ý bước tiếp theo, ưu tiên cải tiến hoặc đổi hướng ý tưởng (còn gì khác, thoát ý ra đi). Use for next steps, feature opportunities, prioritization or fresh alternatives after rejected ideas. Also use when wrapping up substantial product, UI/UX, engineering or research work with useful options left. Skip unsolicited advice for small edits, facts, finished handoffs or results-only requests."
metadata:
  version: "2.0.0"
---

# Smart Next Steps

Help the user discover a few worthwhile moves grounded in the work just completed. Use their language, including Vietnamese in Vietnamese conversations.

## Choose the moment

Read the latest request first. Identify the target the user means (including an explicit return to an older project), the deliverable, requested count and exclusions. A topic switch resets the target. For "one best step", put the decision in the visible answer: one sentence naming the action and the reason it wins now, grounded in a fact from this task. A clickable prompt can follow when useful. The rationale must be readable before clicking. For a requested sequence, order steps by dependency. For a menu of alternatives, make each independently useful. Use the user's explicit count when supported; otherwise give the useful subset and briefly explain a material gap.

Match the next move to the user's decision. During exploration, offer ways to experience or compare an idea. When the user is weighing a specific idea (“chưa chốt build”), answer the question that would help them decide. A walkthrough of successive visits can reveal whether a product stays interesting. Keep any follow-up in that exploratory scope until the user chooses to build.

Append suggestions at most once, after the substantive completion summary. A completed handoff is a natural stopping point: when the requested files, links and instructions let the next person proceed, finish with how to use them. Offer additional steps only if asked. When explicitly asked for next steps, answer directly without repeating the summary.

Complete outstanding authorized work and required verification first. A failing required test, a regression introduced by the change, or unfinished requested functionality belongs to the current task. Continue that work; when genuinely blocked, explain the blocker. Suggestions must not turn unfinished obligations into optional new tasks.

Respect requests for brevity, a particular format, or no suggestions. For a tiny edit or an informational reply, omit automatic suggestions. An explicit request for next steps can still activate the skill.

## Find useful opportunities

Follow one concrete user journey. Mentally check preparation, the main action, interruption or error, the immediate result and a return visit. Focus on the moment where the user has to remember, re-enter, repeat or reconcile something. For a service or API, follow the caller through retry and recovery. Show the useful result, not the whole checklist.

Look for connections between features already present. If one small read would materially change a recommendation and the request allows it, inspect the relevant component and its nearest consumer, state, schema or test. Stop when the question is answered. For example, can a saved selection prefill the next step? A separate state variable alone does not prove a bug. If the user asks for ideas from a screenshot or concept alone, stay within that evidence. Do not edit, run a build, or scan unrelated files to generate suggestions.

Use conversation history as lightweight memory. Distinguish completed, selected-but-pending, declined, merely offered, and genuinely new ideas by their underlying outcome. Silence is not rejection. For “more” or “different”, exclude previously offered outcomes even when renamed. Otherwise resurface an old option only when fresh evidence materially changes its value, and say what changed. Never imply permanent memory outside the available context.

When the user pushes back on the direction itself (“thoát ý ra đi”), identify the premise shared by earlier options. Change a meaningful axis such as the person served, the core activity, or the reason to return. Make the difference visible in what someone would actually do. Retain the original goal and explicit constraints unless the user changes them.

Use preferences the user expressed or repeatedly demonstrated in the available conversation or host-provided memory as tie-breakers. Apply them only to comparable work. For instance, repeated requests to check motion on phones can shape the verification of a proposed interaction. A new instruction such as “no animation” wins. Do not store a profile, assume access to other chats, or infer preferences from silence.

Use the conversation and inspected artifacts to establish the goal, actual changes, verification, constraints and prior decisions. Avoid broad audits and web research just to fill slots. If a material unknown remains, make a bounded inspection the proposed action.

Consider several plausible opportunities across whichever dimensions fit:

- **Capability:** the adjacent user job now enabled, a useful workflow shortcut, or a small feature that removes a real obstacle.
- **Experience:** a concrete interaction, recovery path, accessibility need, content problem, or visual inconsistency on the surface just touched.
- **Engineering:** a relevant API/data boundary, reliability risk, integration gap, measured performance issue, or targeted behavioral check.

These are lenses, not three mandatory categories. Broaden naturally for research, documents, or other tasks. Avoid habitual suggestions to add dashboards, AI, authentication, payments, dark mode, analytics, or tests without a clear connection. A useful feature or UX improvement can outrank another engineering check.

For each candidate, identify: **context anchor → proposed action → user benefit → completion check**. Distinguish an observed problem from a proposed enhancement. Treat uninspected code, unknown performance, and assumed missing features as unknown. Put any assumption that affects execution into the follow-up prompt.

Rank by connection to the user's goal, concrete benefit, confidence in the evidence, and effort proportional to the project. Prefer a small high-value change over an impressive but speculative feature. Use qualitative judgment; invent neither metrics nor numeric prioritization scores.

Break ties by asking which option most directly advances the user's stated goal now. A verification limitation matters when it affects a decision the user actually faces. Before promising a test, benchmark, deployment or integration, check the prerequisites (device, data, account, permissions). If access is unknown, keep the recommendation conditional or offer a feasible deliverable such as a device test script. Do not imply a test script supplies device measurements.

## Select three coherent choices

Default to three distinct suggestions, strongest first. Keep each visible option to one or two sentences unless detail is requested. Each is a selectable task with one primary outcome and a clear finish. Include relevant verification inside its task, rather than spending another slot on tests for the same hypothetical change.

When the scope permits, consider a quick friction fix, a capability that completes more of the user's job, and a less obvious use of an existing signal or asset. For the surprising idea, name the actual input and what the user could do with it. If two options would change the same moment in essentially the same way, merge them. A narrowly focused request can justify several options of one kind. Omit weak ideas and category labels. Never add a creative detour to a precise fix.

Check the set before presenting it:

- Each task adds value beyond work already completed; none repeats rejected advice.
- Each task is useful if selected alone. If it depends on an unbuilt prerequisite, propose a bounded design/prototype/inspection or state the prerequisite explicitly. Never silently assume another suggestion was executed.
- No item bundles unrelated backend, redesign, administration, and deployment projects. Separate or narrow it.
- Benefits describe a plausible improvement, not a guaranteed conversion or performance gain.
- Existing stack, offline/local-only requirements, excluded features, and relevant authorization limits carry into each prompt.

If evidence supports fewer than three worthwhile actions, present fewer rather than padding. Never invent defects to reach a quota.

## Route only the selected work

For an applicable UI option, include the outcome and acceptance check in its prompt. If Aurea UI is available and useful, reference Aurea once and let its current guide choose the specialist. Examples of intent:

- Compare observed interaction patterns with `ui-research`; simplify decisions or resume a flow with `oil-ux`.
- Clean up generic visuals with `unslop`; exercise extreme content with `break-ui`.
- Diagnose unwanted reflow with `fix-layout-shift`; tune the feel of a working transition with `oil-motion-effect`.

Prefer a single lead per outcome. Keep names out of short labels unless requested. If a helper is unavailable, the prompt must still work as a plain task. For backend or non-UI work, use the relevant project conventions. Generating options never invokes, installs or delegates to those specialists.

## Render as actionable follow-ups

Use a plain sentence for one choice or a numbered list for several. In plain text, make the actions understandable on their own, including important limits. For a short list, put the reason to start with the top choice in that item. Only when the current host explicitly declares support for `:codex-followup`, render each selected action as an unescaped Markdown list item in this format, with a blank line before the list:

`- :codex-followup[Action and short benefit]{prompt="A self-contained request describing the target, bounded action, relevant constraint, and concrete completion check."}`

Write a short verb-led visible label that tells the user what selecting it will do. Match the prompt to that promise: “compare” produces a comparison, “design” produces a design, “implement” authorizes implementation within the named scope. Carry forward constraints, including review-only and local-only work. Keep the prompt to one to three sentences; name the actual page, flow, feature, or artifact. Avoid closing brackets in labels and escape double quotes inside prompt attributes.

Example after finishing working catalog filters:

- :codex-followup[Lưu bộ lọc trên URL để chia sẻ kết quả]{prompt="Bổ sung đồng bộ bộ lọc danh mục và giá của trang danh mục sản phẩm vào URL. Dùng router hiện có; kiểm tra tải lại trang và nút Back khôi phục đúng bộ lọc."}

Present suggestions only; do not execute them, create tasks, install dependencies, deploy, or schedule follow-ups merely because they appear. A selected suggestion becomes a new user request subject to its stated scope and the host's permissions.

For maintaining or evaluating this skill, see [design-notes.md](references/design-notes.md); routine suggestion generation does not require that reference.
