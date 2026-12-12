#!/usr/bin/env python3
"""Execute three independent pure source gates, preserving every original bound."""
import hashlib,json,subprocess,sys,time
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_prod_qualification_v2"
O=B/"rankn-i64-prod1425-qualification-source-v2"
CONTRACT="2841b8e5968f4997e4c18b6b39a11c7180093a1ca6f8538062ec6d095e391244"
assert not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
assert hashlib.sha256((Q/"source-contract.json").read_bytes()).hexdigest()==CONTRACT
O.mkdir(exist_ok=False);rows=[]
for stage,script in(("original73","source_controls.py"),("arena45","arena_controls.py"),("growth39","page_growth_controls.py")):
 start=time.monotonic();argv=[sys.executable,"-I","-S","-B",str(Q/script),"--expected-contract-sha256",CONTRACT,"--output",str(O/stage)]
 cp=subprocess.run(argv,cwd=B/"HeptaTorch",env={},capture_output=True,timeout=600)
 (O/(stage+".stdout")).write_bytes(cp.stdout);(O/(stage+".stderr")).write_bytes(cp.stderr)
 rows.append(dict(stage=stage,args=argv,exit_code=cp.returncode,stdout_bytes=len(cp.stdout),stderr_bytes=len(cp.stderr),
   stdout_sha256=hashlib.sha256(cp.stdout).hexdigest(),stderr_sha256=hashlib.sha256(cp.stderr).hexdigest(),seconds=time.monotonic()-start))
 assert cp.returncode==0 and not cp.stderr,(stage,cp.returncode,cp.stderr.decode(errors="replace"))
 report=json.loads((O/stage/"report.json").read_bytes());assert json.loads(cp.stdout.splitlines()[-1])==report
 assert report["native_executed"]is False and report["Torch_executed"]is False
 print(json.dumps(dict(stage=stage,exit_code=0,report_sha256=hashlib.sha256((O/stage/"report.json").read_bytes()).hexdigest())),flush=True)
a=json.loads((O/"original73/report.json").read_bytes());b=json.loads((O/"arena45/report.json").read_bytes())
assert a["negative_count"]==73 and a["counts"]["cases"]==43100 and a["counts"]["geometries"]==1492
assert b["negative_controls"]==45 and b["all_original_135_owner_observations"]==135
assert a["reference_exception_counts"]=={"IndexError":11936,"TypeError":1492} and a["exception_status_map"]=={"IndexError":2,"TypeError":7}
assert a["planned_protocol_refusals"]==154 and a["planned_late_transactions"]==8
c=json.loads((O/"growth39/report.json").read_bytes())
assert c["synthetic_negative_controls"]==39 and c["synthetic_positive_controls"]==3
assert c["maximum_successful_outputs_per_geometry"]==33 and c["geometries_needing_second_page"]==0
result=dict(schema="heptatorch.i64-prod1425.complete-qualification-source.v1",
 status="PASS_ORIGINAL43100_SOURCE73_RECORDED_ARENA45_AND_GROWTH39_CONTROLS_ONLY",
 qualifier=str(Q),source_contract_sha256=CONTRACT,source_sha256="16ac9c87bd63ff7e464b0b56a10d455fa241e8cb5c49cc2ee012d935cf490661",
 native_sha256="adf92450f63eb816dcc9122870a5429190fb860e71aa4e9480e81d1532d5c4ce",
 original_source_controls=73,arena_controls=45,actual_owner_observations=135,
 exception_to_abi={"IndexError":2,"TypeError":7},reference_exception_counts={"IndexError":11936,"TypeError":1492},
 planned_protocol_refusals=154,planned_late_failures=8,
 growth_negative_controls=39,growth_positive_controls=3,exact_non_arena_baseline=True,
 cases=43100,geometries=1492,original_Run_complete_unchanged=True,
 native_executed=False,Torch_executed=False,HIA_interpreted=False,stages=rows)
(O/"report.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print(json.dumps(result,sort_keys=True),flush=True)
