# Open-Ended And Blind-Review Modes

On-demand detail for Mode 1 (`open`) and Mode 3 (`blind-review`). Both modes
follow `core v2` and `loop v2`.

## Mode 1: `open` (Open-Ended Optimization)

Mode 1 improves a repository or artifact without a pre-built benchmark or fixed
rubric by running `N` bounded adversarial self-grill rounds:

```text
round r = 1..N:
  self-grill (evidence-backed audit)
    -> patch blueprint (minor-append, preserve [x])
    -> fix (isolated workspace)
    -> verify (item oracle + non-regression gate)
    -> master re-run & ratchet
```

### Procedure

1. **Freeze baseline (`round_0`).** Record the clean base tree SHA and run the
   existing non-regression gate before round 1 starts.
2. **Self-grill (round `r`).** Inspect the live repository, runtime behavior,
   and raw receipts from a hostile user or operator perspective. Never grill
   from a prose summary. Each finding must state:
   - severity (`blocker`, `major`, `minor`);
   - concrete reproduction or exact `path:line` evidence;
   - expected invariant and proposed check.
3. **Patch blueprint (minor-append).** Append each actionable finding as a new
   scoped item (or sub-item) in the authoritative blueprint with `owned_paths`,
   `oracle`, and `non_regression` reference. Never edit, weaken, or reopen
   existing `[x]` items without an explicit major revision.
4. **Fix and verify.** Implement the round's fixes in an isolated workspace,
   run each item oracle and the repository non-regression gate, and submit with
   a receipt.
5. **Master re-run and ratchet.** The master re-runs the oracles on fresh
   inputs and accepts `[x]` only when all round gates pass without regression;
   otherwise the master rejects and reverts to the last accepted state.
6. **Repeat.** Continue until round `N`, a clean grill round with zero new
   actionable findings (`zero_new_findings`), budget exhaustion, or three
   consecutive stalled rounds (`replan_obligation` after two stalls, pause
   after three).

### Ledger (`open_rounds.tsv`)

| Column | Meaning |
|---|---|
| `round` | `0` (baseline) through `N` |
| `tree_sha` | immutable snapshot commit or archive digest |
| `findings` | count of evidence-backed findings (`blocker/major/minor`) |
| `items_added` | blueprint item ids appended in this round |
| `oracle_passed` | `true` or `false` after master re-run |
| `regressed` | `true` if any baseline or prior `[x]` gate regressed |
| `decision` | `accepted`, `reverted`, or `stopped` |
| `receipt` | path to the master verification receipt |

---

## Mode 3: `blind-review` (Post-Hoc Blind-Review Optimization)

Mode 3 runs Mode 1 (`open`) in full first, sealing every round's snapshot, and
starts independent blind review across all rounds **only after the open phase
completes**.

Why defer blind review until after round `N`:
- prevents reviewer phrasing from leaking into later self-grill rounds;
- prevents early-round anchoring from cutting off multi-step refactoring;
- detects late-round over-engineering or complexity drift where an earlier
  round `k < N` outperforms round `N`.

### Phase A: Open-Ended Execution (`r = 1..N`)

1. Run Mode 1 (`open`) for `N` rounds (or until an explicit stop reason).
2. After every round `r` (including `round_0` baseline), seal an immutable
   snapshot (`tree_sha` or clean archive), unified diff from baseline, and raw
   oracle receipt into `rounds_manifest.json`.
3. Do not invoke any blind reviewer during Phase A.
4. When Phase A ends, record `"open_phase_complete": true` and `stop_reason` in
   `rounds_manifest.json`.

### Phase B: Post-Hoc Anonymized Blind Review

1. **Seal and anonymize.** Run:

   ```bash
   bin/b3ehive optimize blind-seal \
     --rounds-manifest rounds_manifest.json \
     --out-dir blind_pack/
   ```

   `blind-seal` fails closed if `open_phase_complete` is not `true`. It shuffles
   `round_0..round_N` into opaque ids (`cand_01..cand_K`), strips round numbers,
   commit timestamps, branch names, and self-grill prose, and writes:
   - `blind_pack/blind_manifest.json` (reviewer-visible inputs only);
   - `blind_pack/master_sealed_map.json` (master-only alias-to-round mapping).

   Each round must name the author and boolean `oracle_passed` and `regressed`.
   The helper emits paths, not files. Keep the pack private. In a separate
   reviewer root, stage the public manifest and read-only copies using the
   private map's source paths and the matching public candidate's aliases
   (`cand_NN/snapshot`, `cand_NN/diff`, `cand_NN/receipt`). Do not use links
   back to the source. Block review on missing inputs or identifying content.

2. **Independent non-author review.** Launch one or more fresh, read-only,
   non-author reviewers (prefer a different model family). Each reviewer
   inspects the anonymized snapshot artifacts and raw oracle receipts, never
   the actor's summaries, and emits typed verdicts (`rank`, `score`, `pass`,
   `rationale`, `cited_evidence`) in `verdicts.json`. Self-votes are void.
   Require a named `reviewer_id`, a finite score and a boolean pass. A second
   vote for the same candidate from the same reviewer invalidates the batch.
   Include `blind_manifest_sha256` from the master in the verdict envelope.
   Each seal has a fresh `seal_id` even when aliases repeat; a mismatched
   digest stops unsealing. Legacy envelopes without a digest are not bound.

3. **Unseal and select.** Run:

   ```bash
   bin/b3ehive optimize blind-unseal \
     --sealed-map blind_pack/master_sealed_map.json \
     --verdicts verdicts.json \
     --out blind_selection.json
   ```

   `blind-unseal` disqualifies any candidate with `oracle_passed=false` or
   `regressed=true`, aggregates independent reviewer verdicts, reveals the true
   round number for each candidate, and flags `over_optimization_detected=true`
   whenever the winning round `k` is strictly earlier than the final round `N`.

4. **Master re-run and accept.** The master checks out the selected round's
   immutable snapshot, re-runs `oracle.full` on fresh inputs, records the final
   receipt, and accepts `[x]` only after the fresh re-run passes.

### Anti-Gaming Checks

- `blind-seal` rejects any manifest whose open phase is incomplete.
- Reviewers never see `master_sealed_map.json`, round indices, or self-grill
  commentary.
- Any candidate whose author matches a reviewer id has that verdict dropped.
- A high blind-review score never overrides a failed oracle or guard regression.
