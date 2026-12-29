# Smart Next Steps v2

A Codex skill for choosing what to do after a task. It offers up to three grounded alternatives by default, ranks the strongest first and respects requests for a different count.

For example, a language app already lets learners hear a sample and record a sentence. A quick win could play both clips back to back. A new practice flow could let learners flag hard sentences for tomorrow. If recordings are retained with consent, a weekly comparison could let learners hear the same phrase in their own voice a week apart.

The skill considers interruptions, recovery and return visits. When appropriate it can read the nearest relevant code or test to check an idea. It uses preferences available in context, writes no personal profile, and can include Aurea UI in a proposed design task. The user decides whether to carry out a suggestion.

## Cài trên máy Windows mới

Mở **PowerShell 7** ở thư mục muốn lưu repo. Máy cần có Git và Codex. Chạy một lần để cài skill cho tài khoản hiện tại, áp dụng quy tắc tự chọn trên mọi workspace và bật bộ đọc skill nếu phiên bản Codex hỗ trợ.

```powershell
git clone --depth 1 https://github.com/lmtien196/smart-next-steps-skill.git && .\smart-next-steps-skill\install.ps1
```

Nếu đã clone repo, chạy `./install.ps1` trong thư mục repo. Mở chat Codex mới và hỏi thử “Mình vừa làm xong bộ lọc sản phẩm. Giờ nên làm gì tiếp?”.

Bạn cũng có thể gửi yêu cầu này cho Codex trên máy mới.

```text
Hãy lấy repo https://github.com/lmtien196/smart-next-steps-skill và chạy install.ps1 bằng PowerShell 7 để cài Smart Next Steps cho mọi workspace. Kiểm tra skill, quy tắc toàn máy và hai cờ đọc skill sau khi cài.
```

## Cập nhật và giữ chỉnh sửa cá nhân

Trong thư mục repo, mở PowerShell 7 và chạy:

```powershell
.\update.ps1
```

Hoặc dùng `.\install.ps1 -Update`. Nếu bản clone cũ chưa có `update.ps1`, chạy `git pull --ff-only` một lần để lấy lệnh mới. Sau đó chính lệnh cập nhật sẽ tải bản mới nhất từ nhánh `main` vào thư mục tạm. Mở chat mới sau khi cập nhật.

| Kết quả | Ý nghĩa |
| --- | --- |
| `current` | Bản đang dùng đã khớp với bản mới nhất. |
| `updated` | Bản cũ khớp trọn vẹn với một bản phát hành trước. Lệnh đã nâng cấp và in đường dẫn bản sao lưu. |
| `preserved` | Phát hiện chỉnh sửa, bản chưa xác định hoặc nhiều bản cài. Giữ nguyên để bạn đối chiếu và gộp thủ công. |
| `installed` | Skill bị thiếu, lệnh đã thêm lại thư mục skill. Để thiết lập quy tắc toàn máy trên máy mới, chạy `install.ps1`. |

Lệnh kiểm tra cả `$CODEX_HOME/skills` và `~/.agents/skills`. Mỗi lần so sánh bao gồm file ẩn, tài liệu, metadata và các thư mục trống. Nếu bạn thêm, sửa hoặc xóa file, toàn bộ bản cá nhân được giữ lại. Bản Markdown và YAML có kiểu xuống dòng Windows chuẩn cũng được nhận diện. Quy tắc trong `AGENTS.md`, các cờ trong `config.toml` và bản clone bạn đang làm việc được giữ nguyên.

Nếu lần chạy bị ngắt khi đang thay thư mục, chạy lại lệnh. Khi có cả hai bản ở vị trí chuyển tiếp, kiểm tra hai đường dẫn được báo trước khi chọn bản muốn giữ. Bản sao lưu sau mỗi lần nâng cấp nằm cạnh thư mục `skills`, có tên `smart-next-steps.before-update-*`.

## What the installer changes

Use the PowerShell 7 command above in a new folder, or run `./install.ps1` from a checkout. The installer uses Git for the initial clone and the Codex CLI for feature detection. It also looks for the Windows Codex app when the CLI is absent from PATH.

- Installs the skill in `$CODEX_HOME/skills/smart-next-steps` (default `~/.codex/skills/smart-next-steps`). It keeps an existing copy there or in `~/.agents/skills`, including local edits. Resolve duplicate installations before rerunning.
- Appends the [routing rule](evals/routing.md) once to the user's global `AGENTS.md`, using a nonempty global `AGENTS.override.md` when present. Existing project instructions still apply. An existing Smart Next Steps section is preserved.
- Enables the experimental `host_skills_read` and `pathless_host_skills` flags via Codex when both are available. These reader settings affect all skills for this account. If either flag is unavailable, the installer warns and installs the skill and rule alone. The reader lets Codex load skills independently of nested PowerShell commands. The Windows sandbox settings stay in place.
- Saves existing files before changing them, with a `.before-smart-next-*` suffix beside each original. For rollback, restore the relevant backup after checking any newer edits. For a fresh setup, remove only the installed skill, its routing block and the two new feature entries. Open a new chat after changes.

For a skill-only installation, point Codex skill-installer at [the skill directory](https://github.com/lmtien196/smart-next-steps-skill/tree/main/skills/smart-next-steps). Use the repository installer for global routing and reader setup.

## Use

```text
Dùng $smart-next-steps để đề xuất 3 việc tiếp theo hữu ích, bám sát task vừa hoàn thành.
```

Or in English:

```text
Use $smart-next-steps to suggest three valuable next actions based on the work we just completed.
```

Implicit invocation is enabled. Codex can select the skill after substantial work, but skill selection and clickable follow-up rendering depend on the host. Explicit invocation is the most reliable way to request it.

Try “Giờ làm gì tiếp để người học muốn quay lại vào ngày mai?” in a conversation about a completed lesson feature.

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
