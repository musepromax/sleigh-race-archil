# STATUS

## Real Archil run verified (2026-12-13, Asia/Shanghai)
- Authentication: helper `check` through `custom.archil-hackathon` returned 200, `success: true`, `disk_count: 0` at 07:20. The old `custom.archil` connection holds a deleted key and must not be used.
- Exactly **one** cloud run, first attempt succeeded, no retry: 1 persistent disk `dsk-00000000002a9a7d` (`sleigh-race-1797117638`, aws-us-east-1), exactly 5 serverless execs at 1 vCPU / 512 MiB (seed 4.586 s; agents concurrently — schema-first 2.240 s, conservative 3.162 s, fuzzy 3.256 s client wall time; judge 2.872 s). MicroVMs shut down automatically; no persistent sandbox.
- Result (`mode: archil`, evidence `runs/archil-report.json`): schema-first **100.00 (38/38)**, fuzzy **84.21 (32/38)**, conservative **21.05 (8/38)**; winner schema-first, rejected F-600 and G-700. Matches local expectation exactly.
- Cleanup: demo disk deleted after evidence capture; read-back `GET /api/disks` confirmed **0 disks**. Nothing left running.
- Usage: billing usage API (1d granularity, sanitized read) showed $0.00 cost before and still $0.00 immediately after — delta not yet posted. Documented rate $0.00005/serverless call => 5 calls about $0.00025 plus negligible storage, excluding Developer plan minimum. Actual posted delta unconfirmed.
- Honest scope: deterministic policies, not LLM calls; serverless disk exec, not sandbox fork.

## Verified locally (2026-12-13)
- `python3 -m unittest discover -s tests -v`: **6/6 passed** (re-run after the cloud run, see below).
- Offline end-to-end labelled `offline-local`: schema-first 100.00 (38/38), fuzzy 84.21, conservative 21.05.
- Mock-transport contract test: correct host, Bearer header, 1 disk create, exactly 5 execs at 1 vCPU/512 MiB, disk DELETE by default, one-time disk token discarded, expected answer absent from seed bundle, oversized exec rejected.

## Earlier blocker (resolved)
- The first key stored under `custom.archil` returned 401; that key was deleted and replaced by Li himself on his phone (sole key `musecore`, aws-us-east-1), entered via a fresh secure entry as `custom.archil-hackathon`. No key value was ever printed or recorded.

## Not yet done
- Publication: this GitHub repository is being published with this snapshot after Li reviewed and approved the drafts in `docs/demo-and-submission.md`; the YouTube demo and X post are not yet posted. Deadline 2026-12-15 15:59 Asia/Shanghai.
- Actual posted usage delta (billing API had not posted it at check time).

## Design choice
Used documented serverless disk exec instead of persistent-sandbox WebSocket process protocol: still real parallel Firecracker microVMs plus shared persistent disk, but much lower integration and runaway-cost risk. It does not claim sandbox forks.
