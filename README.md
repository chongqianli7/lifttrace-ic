# LiftTrace

[Contract](https://explorer-studio.genlayer.com/address/0x3E9aA85F267CA4f875d27f5b284bc7c0B094a582) · [Trip evidence](evidence.json) · [Source](contract.py)

A freight dispatcher receives a few free-form movement requests. A driver needs one reproducible stop order that keeps each load together and respects capacity. LiftTrace separates interpretation, optimization and acknowledgment so that a dispatcher cannot silently substitute a different route after it has been issued.

## Recorded trip

A three-pallet car starts at ground level. The requests are two pallets from 0 to 6, one from 2 to 5 and two from 6 to 3. The [plan](https://explorer-studio.genlayer.com/transactions/0x2d6c3b12147fbd1092ea684268a082bc347bfeb25fad427b1aea285e79647e62) travels nine floors. Dropping at 5 on the first ascent would force a later return from 6 to 3 anyway. The canonical trace uses its specified tie break.

| Cursor | Job | Event | Floor | Onboard |
| ---: | ---: | --- | ---: | ---: |
| 0 | 0 | Pickup | 0 | 2 |
| 1 | 1 | Pickup | 2 | 3 |
| 2 | 0 | Drop | 6 | 1 |
| 3 | 2 | Pickup | 6 | 3 |
| 4 | 1 | Drop | 5 | 2 |
| 5 | 2 | Drop | 3 | 0 |

The assigned address [completed the route](https://explorer-studio.genlayer.com/transactions/0x8e24d888f40e005113cd7ae2291fb74bd0fc5d0fe2ced7dbecb01d6a04e22ef9). A [separate trip](https://explorer-studio.genlayer.com/transactions/0x8b05188796180d20465a981df36f0b143a907b41e6bb4f381e8bfd087ba55edb) reports OVERSIZE and identifies job 0.

## Interface

Deploy the single Python file with no constructor arguments. All public methods return strings. The transaction argument arrays in [evidence.json](evidence.json) are concrete examples.

- `plan(ref, notes_json, capacity, floor, driver)` returns a key made from the lowercase sender, a slash and a unique alphanumeric reference (1–24 characters). Pass a JSON string of 2–5 notes, each 6–180 characters. The car holds 1–99 pallets. Floors run from 0 to 40. The driver must be a different nonzero address.
- `trip(key)` returns JSON or an empty string. Each event contains the zero-based job, operation (0 pickup or 1 drop), floor and post-event load.
- `acknowledge(key, cursor, floor, pallets_onboard)` advances exactly one event from the assigned driver. Stale cursors, skips, incorrect loads and unassigned signers fail. READY becomes MOVING and then COMPLETE. AMBIGUOUS and OVERSIZE are terminal. Corrections need a fresh reference.

## Consensus and optimality

Every validator independently converts each note into an ordered pickup, drop and quantity triple, or null for unresolved scope. Exact agreement is required on every normalized triple, even if different readings would happen to produce the same distance. A single null withholds the entire route. The model cannot select a driver, alter car capacity or choose stops.

The solver's state is the current floor and a vector of waiting, onboard and delivered jobs. Each step advances one job by one phase. The recurrence minimizes absolute floor distance to the next legal event plus the optimal remaining distance. Each complete path has 2n events. Memoization bounds the state space by (2n + 1) × 3ⁿ. Equal costs use lexicographic event order. The final stop has no return requirement.

This model assumes interchangeable pallet spaces and one car. Travel time, weight, door clearance, arrival times and safety checks are outside the model. Signatures attest to reported actions. They cannot prove physical movement or truthful input. Use synthetic or non-sensitive notes on public networks.

## Reproduce the checks

Use Node.js 24 and Python 3.12. Run `npm ci`, then `npm test` for local contract tests. The host double supplies two controlled validator outputs, including disagreement cases. `genvm-lint check contract.py` checks the contract with genvm-linter 0.11.0.

Run `npm run verify` for a read-only check against Stable Studionet (61999). It compares source bytes, signers, target, encoded calls, finality, majority decisions, successful execution and the recorded state. Verification depends on the development network retaining this history.
