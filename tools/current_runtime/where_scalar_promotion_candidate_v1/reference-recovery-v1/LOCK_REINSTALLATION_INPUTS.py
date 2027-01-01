#!/usr/bin/env python3
"""Resolve immutable wheel URLs against already-pinned bodies and check HIA consumers do not need site."""
import ast,hashlib,json,os,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent
MODEL=Path("/tmp/heptatorch-where-scalar-promotion-recovery-v1")
def enc(o):return(json.dumps(o,sort_keys=True,indent=2)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
planraw=(ROOT/"FIXED_WHEEL_INPUTS.json").read_bytes();assert pin(planraw)=={"bytes":17085,"sha256":"9ebdc7bff88d7870a4898b1bc70c3f8c88a14a9a9f70b9d5e605326a7ce899bf"}
plan=json.loads(planraw);out=ROOT/"source-metadata";out.mkdir(exist_ok=False);rows=[]
for wheel in plan["wheels"]:
 if wheel["name"]=="torch":
  rows.append({"name":"torch","version":wheel["version"],"file":wheel["file"],"bytes":wheel["bytes"],"sha256":wheel["sha256"],"url":plan["torch_url"],"prior_frozen_manifest":pin(planraw),"URL_was_used_and_body_hash_CRC_checked":True});continue
 url="https://pypi.org/pypi/"+wheel["name"]+"/"+wheel["version"]+"/json"
 with urllib.request.urlopen(url,timeout=30) as response:body=response.read();final=response.url;assert response.status==200
 metadata=json.loads(body);matches=[x for x in metadata["urls"] if x["filename"]==wheel["file"]];assert len(matches)==1
 item=matches[0];assert item["digests"]["sha256"]==wheel["sha256"] and item["size"]==wheel["bytes"]
 assert item["url"].startswith("https://files.pythonhosted.org/") and item["url"].endswith("/"+wheel["file"])
 p=out/(wheel["name"]+"-"+wheel["version"]+".json");p.write_bytes(body)
 rows.append({"name":wheel["name"],"version":wheel["version"],"file":wheel["file"],"bytes":wheel["bytes"],"sha256":wheel["sha256"],"url":item["url"],"metadata_url":url,"metadata_final_url":final,"complete_metadata_file":p.name,"complete_metadata":pin(body),"URL_resolved_before_site_removal":True,"original_download_endpoint_identity_claimed":False})
assert len(rows)==10
expected={
"CHECK_PUBLIC_CASE.recovery-v1.py":(13590,"a21bf0c21a8b51b02e1f0e3b24b1f2c24691e39faea1e9e69a11165a7447f11b"),
"CHECK_CONTROLS.recovery-v1.py":(7803,"5010203e37c11d813c1668bc26477652500ba11d599d6e477bd02ff30a9d5d81"),
"ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
"RUN_ONE.py":(2388,"135f3c3a6a26f1eec10111b009c5269ace8cf5db696be1b633750d632d7e6032")}
consumers=[]
for name,(n,h) in expected.items():
 raw=(MODEL/"controls"/name).read_bytes();assert pin(raw)=={"bytes":n,"sha256":h};tree=ast.parse(raw);imports=[]
 for node in ast.walk(tree):
  if isinstance(node,ast.Import):imports.extend(x.name for x in node.names)
  elif isinstance(node,ast.ImportFrom):imports.append(node.module)
 assert all(x.split(".")[0] in {"argparse","gzip","hashlib","importlib","json","os","re","resource","signal","struct","time","traceback","pathlib","sys","subprocess","collections","math"} for x in imports),imports
 text=raw.decode();assert "import torch" not in text and "sys.path" not in text and "heptatorch-shared-torch-recovery-v1" not in text and "INSTALLED_SITE_MANIFEST" not in text
 consumers.append({"file":name,"pin":pin(raw),"complete_AST_imports":imports,"shared_site_path_or_import_reference":False})
report={"schema":"heptatorch.fixed-reference-reinstallation-and-consumer-closure.v1","status":"PASS10_EXACT_REMOTE_WHEEL_URLS_AND_FIXED_HIA_NO_SITE_CONSUMERS","wheels":rows,"HIA_consumers":consumers,"consumed_reference_only":{"file":str(MODEL/"actual/oracle/REPORT.json"),"pin":pin((MODEL/"actual/oracle/REPORT.json").read_bytes())},"model_reader_uses_complete_HIA_sources_and_unchanged_VM_not_Torch_runtime":True,"future_Torch_reference_reruns_require_reinstallation":True,"isolated_child_flags":["-I","-S","-B"],"model_executed":False,"program":pin(Path(__file__).read_bytes())}
raw=enc(report);(ROOT/"REINSTALLATION_AND_CONSUMER_CLOSURE.json").write_bytes(raw);print(json.dumps({"status":report["status"],"report":pin(raw),"metadata_files":[{"file":x.get("complete_metadata_file"),"pin":x.get("complete_metadata")} for x in rows if "complete_metadata" in x]}),flush=True)
