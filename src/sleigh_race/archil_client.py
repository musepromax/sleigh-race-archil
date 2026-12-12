"""Small REST client for the documented Archil control plane.

Transport and credential provider are injectable. Public use reads
ARCHIL_API_KEY; a host application may instead supply a transport that adds
credentials outside this process. Disk tokens returned by Create Disk are
deliberately discarded and never logged.
"""
from __future__ import annotations
import json, os, urllib.error, urllib.request

HOSTS = {
 "aws-us-east-1": "control.green.us-east-1.aws.prod.archil.com",
 "aws-eu-west-1": "control.green.eu-west-1.aws.prod.archil.com",
 "aws-us-west-2": "control.green.us-west-2.aws.prod.archil.com",
 "gcp-us-central1": "control.blue.us-central1.gcp.prod.archil.com",
}

class ArchilError(RuntimeError): pass

def urllib_transport(method, url, headers, payload):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=330) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        body = e.read()
        try: return e.code, json.loads(body or b"{}")
        except json.JSONDecodeError: return e.code, {"error": body.decode(errors="replace")[:500]}

class ArchilClient:
    def __init__(self, region="aws-us-east-1", transport=urllib_transport, credential_provider=None):
        if region not in HOSTS: raise ValueError(f"unknown region {region}")
        self.base = f"https://{HOSTS[region]}"; self.transport = transport
        self.credential_provider = credential_provider or (lambda: os.environ.get("ARCHIL_API_KEY"))
    def request(self, method, path, payload=None):
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        key = self.credential_provider()
        if key: headers["Authorization"] = f"Bearer {key}"
        status, body = self.transport(method, self.base + path, headers, payload)
        if status >= 300 or body.get("success") is False:
            safe = {k: v for k, v in body.items() if k not in ("data",)}
            raise ArchilError(f"Archil {method} {path} failed ({status}): {safe}")
        return body.get("data", body)
    def create_disk(self, name):
        data = self.request("POST", "/api/disks", {"name": name})
        return data["diskId"]  # one-time disk token in authorizedUsers is discarded
    def exec_disk(self, disk_id, command, vcpu=1, mem_mib=512, image="python:3.13-slim"):
        if not (1 <= vcpu <= 2 and 256 <= mem_mib <= 4096):
            raise ValueError("demo guardrail: at most 2 vCPU / 4096 MiB per exec")
        data = self.request("POST", f"/api/disks/{disk_id}/exec",
            {"command": command, "baseImage": image, "vcpuCount": vcpu, "memSizeMib": mem_mib})
        if data.get("exitCode") != 0:
            raise ArchilError(f"remote command failed: {data.get('stderr','')[:1000]}")
        return data
    def delete_disk(self, disk_id):
        return self.request("DELETE", f"/api/disks/{disk_id}")
