# b3ehive loop v2

Repeat one item until master acceptance or lease end. External looper optional.

- `single`: one worker. `relay`: alternate families in fresh sessions; only repo/notes persist. `review`: fresh read-only non-author judges repo each round, not actor summary. `lanes`: parallel; compete selects.
- Declare `grow` (extend), `switch` (mechanism) or `verify` (belief), slice, distance and evidence breadth. One data/measurement repair per lineage, then switch. Cap terminal verdict rounds.
- Iterate `oracle.fast`; submit `oracle.full` receipt + one result. Route by field only: `validated_progress`, `repair_required`, `replan_required`, `user_action_required`, `wait`, `failed`. Only receipted `validated_progress` counts. Unchanged repair = `repair_noop` stall.
- Keep only correct improvements over best accepted; else master/ratchet revert. Low-fidelity or untrusted replay = `observed_only`: retain, neither rank nor reject.
- Log each rejected hypothesis with its measurement; retry it only on new evidence.
- Two stalls: hash trigger into replan obligation ID. Clear only with evidence outside stalled window; repetition = `replan_noop`. Third stall: pause, explain. Resume requires new budget AND strategy.
- Close with successor, `wait` + `resume_when`, or `no_followup`; master reopens gaps.

Ablate separately: `B3_LOOP=full|single|null` (all shapes/single only/one try); `B3_REPLAN_OBLIGATION=off` skips obligation, not third-stall pause.
