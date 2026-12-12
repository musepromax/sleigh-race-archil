import json, sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]/"src"))
from sleigh_race.agents import run_agent
from sleigh_race.archil_client import ArchilClient
from sleigh_race.runner import run_archil, run_local, _bundle
import base64, io, zipfile
ROOT=Path(__file__).parents[1]
TASK=json.loads((ROOT/"data/task.json").read_text())

class Tests(unittest.TestCase):
    def test_schema_agent_exact(self):
        r=run_agent("schema-first",TASK); e=json.loads((ROOT/"data/expected.json").read_text())
        self.assertEqual(r["records"],e["records"]); self.assertEqual(r["rejected"],e["rejected"])
    def test_strategies_differ(self):
        self.assertNotEqual(run_agent("conservative",TASK)["records"],run_agent("fuzzy",TASK)["records"])
    def test_bundle_hides_expected(self):
        names=zipfile.ZipFile(io.BytesIO(base64.b64decode(_bundle()))).namelist()
        self.assertNotIn("expected.json",names); self.assertIn("task.json",names)
    def test_local_end_to_end(self):
        r=run_local(ROOT/"runs/test-local")
        self.assertEqual((r["mode"],r["winner"],r["leaderboard"][0]["score"]),("offline-local","schema-first",100.0))
    def test_archil_rest_contract_and_cleanup(self):
        calls=[]
        def transport(method,url,headers,payload):
            calls.append((method,url,headers,payload))
            if method=="POST" and url.endswith("/api/disks"):
                return 200,{"success":True,"data":{"diskId":"dsk-0123456789abcdef","authorizedUsers":[{"token":"DISCARD-ME"}]}}
            if method=="DELETE": return 200,{"success":True,"data":{}}
            stdout=json.dumps({"mode":"archil","winner":"schema-first","leaderboard":[]}) if "judge" in payload["command"] else "{}"
            return 200,{"success":True,"data":{"exitCode":0,"stdout":stdout,"stderr":"","timing":{"totalMs":1}}}
        c=ArchilClient(transport=transport,credential_provider=lambda:"test-key")
        r=run_archil(c,disk_name="sleigh-test")
        self.assertEqual(r["exec_calls"],5); self.assertNotIn("DISCARD-ME",json.dumps(r))
        self.assertEqual(sum(m=="POST" and u.endswith("/exec") for m,u,h,p in calls),5)
        self.assertEqual(calls[-1][0],"DELETE")
        self.assertTrue(all(u.startswith("https://control.green.us-east-1.aws.prod.archil.com/") for m,u,h,p in calls))
        self.assertTrue(all(h["Authorization"]=="Bearer test-key" for m,u,h,p in calls))
        execs=[p for m,u,h,p in calls if u.endswith("/exec")]
        self.assertTrue(all(p["vcpuCount"]==1 and p["memSizeMib"]==512 for p in execs))
    def test_guardrail(self):
        c=ArchilClient(transport=lambda *a:(200,{}),credential_provider=lambda:None)
        with self.assertRaises(ValueError): c.exec_disk("dsk-0123456789abcdef","true",vcpu=32)
if __name__=="__main__": unittest.main()
