import argparse, json
from .runner import run_archil, run_local
from .archil_client import ArchilClient
import os

p = argparse.ArgumentParser(prog="sleigh-race")
p.add_argument("mode", choices=["local", "archil", "delete-disk"])
p.add_argument("--keep-disk", action="store_true", help="keep the tiny demo disk for inspection")
p.add_argument("--disk-id")
a = p.parse_args()
if a.mode == "local": print(json.dumps(run_local(), indent=2))
elif a.mode == "archil": print(json.dumps(run_archil(keep_disk=a.keep_disk), indent=2))
else:
    if not a.disk_id: p.error("--disk-id required")
    ArchilClient(region=os.environ.get("ARCHIL_REGION","aws-us-east-1")).delete_disk(a.disk_id)
    print(json.dumps({"deleted": a.disk_id}))
