# Multi-Agent Shift-Left Ops

Inspired by Shift-Left agentic engineering as shared by **Lauren Tan ([@poteto](https://x.com/poteto), xAI / Grok engineer)**. I built this toolkit from hands-on work coordinating research, implementation and independent review across agents.

Four offline checks help a controller decide when to pause, which URLs to accept, what to withhold from outgoing text and whether a review still applies. Python 3.12, standard library only.

### Error Pyramid

```mermaid
flowchart TD
    A["Architecture & Types"] --> B["Deterministic Counterexample Tests"]
    B --> C["Runtime Guardrails"]
    C --> D["Author ≠ Reviewer · Red-Team"]
    D --> E["Human Last Resort"]
```

Start with the earliest layer that can prevent recurrence. For example, if an agent follows a redirect to a write endpoint, disable redirects in the transport, test that case, then check the final request before dispatch.

### Quick start

Run from the repository root. The tests exercise all four checks and their CLI commands. The last two commands evaluate synthetic inputs locally.

```sh
python3 -B -m unittest discover -v
python3 -B -m src.shift_left_ops.cli intent-check 1 0
printf 'Quarterly revenue 2.4B USD' | python3 -B -m src.shift_left_ops.cli scan-privacy
```

Expect passing tests, `state-assumption` and `clear`.

For gate commands, exit 0 means explicit permission, 1 means blocked and 2 means invalid arguments, invalid input or help (`-h` or `--help`). Proceed only when the status is 0 and stdout contains exactly the expected decision line. Expect `clear` for privacy and `allow` for the other checks. For intent only, accept `state-assumption` after recording the assumption. Reject unexpected output and all nonzero statuses.

### Integration contract

| Command | Input and decision |
| --- | --- |
| `intent-check A I` | Each score ranges from 0 to 2. Sum 0 allows, 1 requires a stated assumption, 2 or more pauses for `--confirmed`. Impact 2 also requires `--reference` with a decision ID. Supply it at most once. |
| `check-readonly GET URL --allow URL` | Repeat `--allow` for trusted endpoints. GET and HEAD only. Pass `--redirected` to reject a redirected request. |
| `scan-privacy` | Pipe UTF-8 text through standard input. Reports categories only. |
| `verify-review CHANGE RECORD` | Supply a frozen change summary or patch and a JSON review file. Changes to any byte invalidate approval. |

The controller owns the scores, approval evidence, endpoint list and authenticated identities. Keep those inputs outside the proposing agent's control. See the [workflow playbook](docs/WORKFLOW_PLAYBOOK.md) for the review schema and [security boundaries](SECURITY.md) before integration.

### Why move a rule out of AGENTS.md?

| Fragile instruction | Enforceable check | Cost |
| --- | --- | --- |
| “Ask when unsure” | Score ambiguity and impact separately | Someone must calibrate the scores |
| “Only read” | Match the entire request URL before dispatch | Some harmless URLs are excluded |
| “Remove private details” | Normalize Unicode and scan the outgoing text | Ambiguous numbers still need review |
| “Get another opinion” | Bind distinct identities and findings to a digest | Every revision needs another review |

### 中文总览

把容易遗漏的提醒写成可执行检查。控制端先评估歧义和影响，发请求前核对白名单，外发前扫描文本，交付前确认独立复核对应当前版本。四项检查均可离线运行。身份、授权和网络隔离由接入方负责。

[Contributing](CONTRIBUTING.md) · [MIT License](LICENSE)
