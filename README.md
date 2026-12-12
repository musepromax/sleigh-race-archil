# Sleigh Race

**Three repair agents race in parallel Archil microVMs. One persistent Archil disk is their shared evidence locker, and an independent judge picks the best result.**

Built new for the Archil Holiday Hackathon. The task is a messy holiday delivery ledger: duplicate orders, mixed date formats, four currencies, city and status typos, an invalid email, and a negative amount.

## Why Archil is central

1. The runner creates an Archil-managed persistent disk through the REST control plane.
2. A serverless exec seeds the disk with the agent code and task — but not the expected answer.
3. Three agent execs are launched concurrently. Archil runs each command in its own Firecracker microVM with the same disk mounted; each agent writes only to `agents/<name>/result.json`.
4. A fourth, independent exec receives the expected data only after the race, scores every field, and writes `report.json` to the disk.
5. Serverless microVMs shut down automatically. The tiny disk is deleted by default, or can be kept for inspection.

This is the useful pattern behind the demo: try several agent policies at once without letting them overwrite each other, keep all evidence on durable shared storage, then judge from the artifacts rather than from agent claims.

## Agents

- **Conservative** accepts only ISO dates, USD, and already-canonical values.
- **Fuzzy** repairs aliases, dates, currencies, and typos, but keeps the first duplicate and invalid rows.
- **Schema-first** deduplicates by latest update, repairs values, then validates email and amount before submitting.

Each follows inspect → plan → act → verify and records an audit trail. They are deterministic, so the demo is reproducible and needs no model key. The execution and judging layers do not depend on that choice; a model planner can replace a policy later.

## Run offline

Offline mode uses parallel local subprocesses and is explicitly labelled `offline-local`. It is not presented as an Archil run.

```bash
PYTHONPATH=src python3 -m sleigh_race local
python3 -m unittest discover -s tests -v
```

No third-party Python packages are required.

## Run on Archil

Create an API key in the Archil console for `aws-us-east-1`, then:

```bash
export ARCHIL_API_KEY='key-...'   # your own key; never commit it
export ARCHIL_REGION='aws-us-east-1'
PYTHONPATH=src python3 -m sleigh_race archil --keep-disk
```

The client calls `https://control.green.us-east-1.aws.prod.archil.com` with a Bearer key: `POST /api/disks`, five `POST /api/disks/{id}/exec` calls, and optional `DELETE /api/disks/{id}`. Each exec is guarded to 1 vCPU and 512 MiB. Delete a kept disk with:

```bash
PYTHONPATH=src python3 -m sleigh_race delete-disk --disk-id dsk-...
```

The REST transport and credential provider are injectable in `ArchilClient`, so a host application can add credentials outside this process. The one-time disk token returned at creation is discarded and never logged.

## Verified real Archil run (2026-12-13)

One real run in `aws-us-east-1`, evidence in `runs/archil-report.json`: `mode: archil`, disk `dsk-00000000002a9a7d` (`sleigh-race-1797117638`), exactly 5 serverless execs at 1 vCPU / 512 MiB each (seed, three agents concurrently, independent judge). Schema-first **100.00 (38/38)**, fuzzy **84.21 (32/38)**, conservative **21.05 (8/38)** — matching the offline expectation. Agent exec wall time from the client: schema-first 2.240 s, conservative 3.162 s, fuzzy 3.256 s; Archil-reported agent `totalMs` 2489 / 2514 / 1399. The demo disk was deleted after evidence capture and a read-back confirmed 0 disks. The billing usage API (1-day granularity) still showed $0.00 immediately after the run, so the tiny delta had not posted yet; at the documented $0.00005 per serverless call, five calls are about $0.00025 plus negligible kilobyte-scale storage, excluding the plan minimum.

## Limits

The bundled ledger is a small reproducible benchmark, not a production ETL system. Agents are deterministic policies rather than LLM calls. Concurrent writers use separate directories; larger systems should add run IDs, leases for shared indexes, and object-level uploads instead of a small base64 seed bundle.

Official references: [Archil API](https://docs.archil.com/api-reference/introduction), [Create Disk](https://docs.archil.com/api-reference/disks/create-disk), [Execute Command on Disk](https://docs.archil.com/api-reference/serverless-execution/exec-disk).
