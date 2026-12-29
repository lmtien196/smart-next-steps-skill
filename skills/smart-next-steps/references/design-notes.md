# Design basis and maintenance

The original research dates to 2026-10-09. This is an independently written personal Codex skill.

## V2 decisions

- [ProAgentBench](https://arxiv.org/abs/2602.04482) distinguishes when to help from what to suggest. Evaluate timing, skill access and answer quality separately. A successful handoff may need zero more actions.
- [Homogenization Effects of Large Language Models on Human Creative Ideation](https://scholarcommons.scu.edu/cseng/87/) studied similarity across users. The local design hypothesis is to diversify outcomes within a recommendation set. Check the hypothesis against actual user jobs. The study does not establish a best number or mix of suggestions.
- [Testing Agent Skills Systematically with Evals](https://developers.openai.com/blog/eval-skills) motivates positive, negative and contextual cases with traces. [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) motivates repeated trials and reviewing environmental failures separately.
- [Composer predictions](https://help.openai.com/en/articles/20001601-composer-predictions) are host functionality. A predicted message in the input box is insufficient evidence of skill activation.

Check that a proposed link between features uses real state. For instance, if Notes selects a tea infusion and the timer always starts at the first duration, propose passing the selected duration into the next fresh start. Verify that pausing and resuming still keeps the remaining time. If only a screenshot is available, describe the connection as a possibility.

When evaluating a UI suggestion, identify the action the user would actually select. A button that moves as prices load warrants a layout-shift investigation. A button that stays put but feels sluggish on press warrants motion tuning. Leave implementation to a separate authorized request.

## Sources and what they support

- [birdsigh/Skills — suggest-next](https://github.com/birdsigh/Skills/blob/main/suggest-next/SKILL.md). The source was read through GitHub's public contents API. It proposes contextual continuations after work or discussion, draws on the full conversation, and discourages generic padding. Its multi-section output differs from the three compact actions requested here. No upstream implementation was installed or copied.
- [Microsoft HAX: Show contextually relevant information](https://www.microsoft.com/en-us/haxtoolkit/guideline/show-contextually-relevant-information/). Supports adapting suggestions to the current task and environment. Here this becomes the context anchor required for each proposal.
- [Microsoft HAX: Support efficient dismissal](https://www.microsoft.com/en-us/haxtoolkit/guideline/support-efficient-dismissal/). Supports keeping unwanted AI assistance easy to ignore. Here it motivates opt-out handling and presenting choices without executing them.
- [Intercom: RICE prioritization](https://www.intercom.com/blog/rice-simple-prioritization-for-product-managers). Separates reach, impact, confidence, and effort. This skill borrows qualitative attention to value, confidence, and effort, not a formal RICE calculation: ordinary chats seldom supply measured reach or trustworthy estimates.
- [Manus: Recommended connectors](https://manus.im/blog/manus-recommended-connectors). A documented adjacent example of recommendations tied to task needs with user confirmation before enabling a connector. It does not document the three-task recommendation mechanism shown in the user's screenshot, so it is not evidence for how that mechanism works.

The user's screenshot establishes the desired presentation: three short action choices connected to recent work. The Codex follow-up syntax comes from this host's supplied artifact-follow-up contract. Exact appearance and automatic skill selection depend on the host; a Markdown skill cannot force a particular visual layout or guarantee invocation on every turn.

## Decision checks for future edits

Use realistic task outcomes, not a generic instruction to recommend improvements. Check:

1. **Relevance:** Can a reviewer point to the completed work or user goal that motivates each task?
2. **Incremental value:** Does each action improve something beyond the completed scope?
3. **Evidence:** Are unknowns visible rather than converted into asserted bugs?
4. **Scope:** Does each choice have one primary outcome and a feasible finish?
5. **Independence:** Can a user select any choice without silently requiring the other choices first?
6. **User control:** Does a narrow request, opt-out, or unfinished obligation suppress suggestions appropriately?
7. **Presentation:** Are there three distinct, concise, actionable choices when justified, with self-contained prompts in the user's language?

Evaluate the content as well as its formatting. Passing a frontmatter validator does not establish useful product judgment.

## Calibration examples

- After adding catalog filters, URL persistence can make results shareable; a recovery action can help when the combination returns no products. Avoid suggesting those again once implemented.
- After a frontend duplicate-submission fix, inspecting server handling of repeated requests is grounded. Asserting that the endpoint is vulnerable without inspecting it is not grounded.
- For a salon frontend prototype with mock appointments, designing the booking API contract is a selectable next task. A separate availability prototype can use existing mock data. Shipping a live backend, staff console, and production deployment in one suggestion is too broad.
- After a requested bug fix whose required regression test still fails, complete the current work instead of offering that test as a new follow-up.
- After a one-word correction with an explicit request for no extras, give only the result.
- After several subscription dashboard ideas, “thoát ý ra đi” should produce materially different activities or business models that still address the request for revenue. Compare each against the common premise of the rejected set.
- For two people considering a shared balcony, ask what both would do on successive visits and what they anticipate beyond watering. A useful answer lets them judge the experience while the build decision is open.
- After packaging Second Steep for Mandarin Desk, verify that the recipient can identify what to send and open. Once those needs are met, close the handoff. An explicit request for next steps still gets an answer.

Use these as calibration, not fixed categories or reusable boilerplate recommendations. Re-run relevant scenarios when editing selection or output rules. Keep test artifacts outside the installed skill to avoid loading evaluation fixtures in normal use.
