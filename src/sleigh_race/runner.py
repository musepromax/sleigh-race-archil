from __future__ import annotations
import base64, io, json, os, shutil, subprocess, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from .agents import AGENTS
from .archil_client import ArchilClient

ROOT = Path(__file__).resolve().parents[2]

def run_local(out=ROOT/"runs"/"local"):
    """Offline mode: parallel local subprocesses. This is NOT an Archil run."""
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True); shutil.copy(ROOT/"data"/"task.json", out/"task.json")
    env = {**os.environ, "PYTHONPATH": str(ROOT/"src")}
    def one(name):
        return subprocess.run([sys.executable,"-m","sleigh_race.worker","agent",name,str(out)],
                              check=True, capture_output=True, text=True, env=env).stdout
    with ThreadPoolExecutor(max_workers=3) as pool: list(pool.map(one, AGENTS))
    p = subprocess.run([sys.executable,"-m","sleigh_race.worker","judge",str(out),
                        str(ROOT/"data"/"expected.json"),"offline-local"],
                       check=True, capture_output=True, text=True, env=env)
    return json.loads(p.stdout)

def _bundle():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted((ROOT/"src"/"sleigh_race").glob("*.py")):
            z.write(p, f"src/sleigh_race/{p.name}")
        z.write(ROOT/"data"/"task.json", "task.json")  # expected.json intentionally excluded
    if len(buf.getvalue()) > 300_000: raise ValueError("bundle too large for safe control-plane request")
    return base64.b64encode(buf.getvalue()).decode()

def run_archil(client=None, keep_disk=False, disk_name=None):
    """Real Archil mode: one persistent disk; seed + 3 parallel agent execs + judge.

    Each serverless exec is a separate Firecracker microVM with the same disk
    mounted, and Archil shuts it down when the command returns. Exactly five
    small execs are made. The disk is deleted afterwards unless keep_disk.
    """
    client = client or ArchilClient(region=os.environ.get("ARCHIL_REGION", "aws-us-east-1"))
    name = disk_name or f"sleigh-race-{int(time.time())}"
    disk_id = client.create_disk(name)
    try:
        seed = ("mkdir -p /mnt/archil/run && cd /mnt/archil/run && "
                f"python -c \"import base64,zipfile,io; zipfile.ZipFile(io.BytesIO(base64.b64decode('{_bundle()}'))).extractall('.')\"")
        client.exec_disk(disk_id, seed)
        def one(agent):
            return client.exec_disk(disk_id,
                f"cd /mnt/archil/run && PYTHONPATH=src python -m sleigh_race.worker agent {agent} .")
        with ThreadPoolExecutor(max_workers=3) as pool: timings = list(pool.map(one, AGENTS))
        expected = base64.b64encode((ROOT/"data"/"expected.json").read_bytes()).decode()
        judge_cmd = ("cd /mnt/archil/run && "
            f"python -c \"import base64; open('expected.json','wb').write(base64.b64decode('{expected}'))\" && "
            "PYTHONPATH=src python -m sleigh_race.worker judge . expected.json archil")
        report = json.loads(client.exec_disk(disk_id, judge_cmd)["stdout"])
        report.update({"disk_id": disk_id, "disk_name": name, "exec_calls": 5,
                       "agent_timing": [t.get("timing", {}) for t in timings],
                       "disk_kept": keep_disk})
        return report
    finally:
        if not keep_disk: client.delete_disk(disk_id)
