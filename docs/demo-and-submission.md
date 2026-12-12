# Demo video and submission drafts

This GitHub repository is being published with this snapshot; the YouTube demo and X post are not yet posted.

Real run evidence: `runs/archil-report.json` (2026-12-13, aws-us-east-1, disk dsk-00000000002a9a7d, 5 execs, schema-first 100.00 / fuzzy 84.21 / conservative 21.05, disk deleted, 0 disks read back).

Demo video: to be posted on YouTube (link to be added); the video file is not included in this repository. It was built from the real run evidence (slides + terminal-style evidence), no keys, no personal information, no billing details. Agents are deterministic policies, not LLM calls; no sandbox-fork claim.

# GitHub draft

Repository name: `sleigh-race-archil`
Description: Three data-repair agents race in parallel Archil serverless microVMs, share one persistent disk as an evidence locker, and an independent judge scores their artifacts field by field. Built for the Archil Holiday Hackathon.

# YouTube draft

Title: Sleigh Race — 3 Repair Agents Race in Parallel Archil MicroVMs

Description:
Sleigh Race sends three data-repair agents into concurrent Archil serverless microVMs. They share one persistent Archil disk, write isolated results and audit trails, and an independent judge scores every field after the race.

Real run (2026-12-13, aws-us-east-1): 1 disk, 5 execs at 1 vCPU / 512 MiB. Schema-first 100.00 (38/38), fuzzy 84.21, conservative 21.05. Disk deleted after evidence capture. Agents are deterministic and reproducible — no model key needed.

Built new for the Archil Holiday Hackathon.
GitHub: https://github.com/musepromax/sleigh-race-archil
#ArchilHolidayHack

# X draft

Built Sleigh Race for #ArchilHolidayHack: 3 repair agents race in parallel @archildata microVMs, share one persistent disk as an evidence locker, and an independent judge scores their artifacts field by field. Real run: 100.00 vs 84.21 vs 21.05.

Code: https://github.com/musepromax/sleigh-race-archil
Demo: <YOUTUBE_URL>
