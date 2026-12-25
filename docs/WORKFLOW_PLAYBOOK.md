# Workflow playbook

Use one record per proposed action. The controller fixes the scope and supplies trusted inputs. The author prepares the change and tests. A separate reviewer tries to invalidate the result. The controller rechecks the reviewed bytes at release.

## Confirmation matrix

| Ambiguity ↓ / Impact → | 0 · local and reversible | 1 · bounded change | 2 · external or hard to reverse |
| --- | --- | --- | --- |
| 0 · specified | Proceed | State assumption | Confirm with reference |
| 1 · minor gap | State assumption | Confirm | Confirm with reference |
| 2 · competing interpretations | Confirm | Confirm | Confirm with reference |

Write down the target, assumption, expected effect, expiry and rollback plan. Resolve material ambiguity before asking for approval. Verify the reference against the exact action in a trusted decision log. Reassess when scope changes.

## Review handoff

Freeze a patch or a summary that includes a digest of the artifact. Compute SHA-256 over the exact file bytes, including line endings. The reviewer supplies a JSON object in this shape. Replace the placeholder with the lowercase hex digest.

```json
{
  "author": "researcher",
  "reviewer": "challenger",
  "decision": "approve",
  "findings": ["P2"],
  "sha256": "<digest>"
}
```

Only `approve` passes. Use an empty array for no findings. P0 blocks release. P1, P2 and P3 record decreasing levels of nonblocking concern in this schema. Keep the rationale and remediation owner in the review log. Unknown levels and extra fields fail closed.

Run `python3 -B -m src.shift_left_ops.cli verify-review change.diff review.json` against the frozen files.

## Independent red-team checklist

- [ ] Confirm both identities against the controller's directory and rule out aliases.
- [ ] Reproduce the original issue and test a legitimate neighboring case.
- [ ] Try a redirected request, a disguised contact and an expired approval.
- [ ] Compare the full artifact with the scope and scan the exact outgoing text.
- [ ] Record unresolved findings, evidence and rollback steps.
- [ ] Change one byte in a disposable copy and verify rejection. Recheck the original.
