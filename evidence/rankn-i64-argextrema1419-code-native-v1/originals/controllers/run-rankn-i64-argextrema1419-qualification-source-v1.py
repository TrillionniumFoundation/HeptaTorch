#!/usr/bin/env python3
"""Execute three independent pure source gates, preserving every original bound."""
import hashlib,json,subprocess,sys,time
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");Q=B/"HeptaTorch/tools/current_runtime/rankn_i64_argextrema_qualification_v1"
O=B/"rankn-i64-argextrema1419-qualification-source-v1"
CONTRACT="87649f69a4e2e58b57722a88d6a2cb431d0a48b128b3bb715815b1513e5b1d4e"
assert not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
assert hashlib.sha256((Q/"source-contract.json").read_bytes()).hexdigest()==CONTRACT
O.mkdir(exist_ok=False);rows=[]
for stage,script in(("original65","source_controls.py"),("arena45","arena_controls.py"),("growth39","page_growth_controls.py")):
 start=time.monotonic();argv=[sys.executable,"-I","-S","-B",str(Q/script),"--expected-contract-sha256",CONTRACT,"--output",str(O/stage)]
 cp=subprocess.run(argv,cwd=B/"HeptaTorch",env={},capture_output=True,timeout=600)
 (O/(stage+".stdout")).write_bytes(cp.stdout);(O/(stage+".stderr")).write_bytes(cp.stderr)
 rows.append(dict(stage=stage,args=argv,exit_code=cp.returncode,stdout_bytes=len(cp.stdout),stderr_bytes=len(cp.stderr),
   stdout_sha256=hashlib.sha256(cp.stdout).hexdigest(),stderr_sha256=hashlib.sha256(cp.stderr).hexdigest(),seconds=time.monotonic()-start))
 assert cp.returncode==0 and not cp.stderr,(stage,cp.returncode,cp.stderr.decode(errors="replace"))
 report=json.loads((O/stage/"report.json").read_bytes());assert json.loads(cp.stdout.splitlines()[-1])==report
 assert report["native_executed"]is False and report["Torch_executed"]is False
 print(json.dumps(dict(stage=stage,exit_code=0,report_sha256=hashlib.sha256((O/stage/"report.json").read_bytes()).hexdigest())),flush=True)
a=json.loads((O/"original65/report.json").read_bytes());b=json.loads((O/"arena45/report.json").read_bytes())
assert a["negative_count"]==65 and a["counts"]["cases"]==85072 and a["counts"]["geometries"]==1462
assert b["negative_controls"]==45 and b["all_original_135_owner_observations"]==135
c=json.loads((O/"growth39/report.json").read_bytes())
assert c["synthetic_negative_controls"]==39 and c["synthetic_positive_controls"]==3
assert c["maximum_successful_outputs_per_geometry"]==68 and c["geometries_needing_second_page"]==0
result=dict(schema="heptatorch.i64-argextrema1419.complete-qualification-source.v1",
 status="PASS_ORIGINAL85072_SOURCE65_RECORDED_ARENA45_AND_GROWTH39_CONTROLS_ONLY",
 qualifier=str(Q),source_contract_sha256=CONTRACT,source_sha256="7d7526ee525d9b328f3fa4fcc0bbf0877f626875310438cec4cb48c58e6c5910",
 native_sha256="0ef1f1459f766336205a768b64249b33ec9f0933f9d29eab74fed956272d013e",
 original_source_controls=65,arena_controls=45,actual_owner_observations=135,
 growth_negative_controls=39,growth_positive_controls=3,exact_non_arena_baseline=True,
 cases=85072,geometries=1462,original_Run_complete_unchanged=True,
 native_executed=False,Torch_executed=False,HIA_interpreted=False,stages=rows)
(O/"report.json").write_text(json.dumps(result,indent=2,sort_keys=True)+"\n")
print(json.dumps(result,sort_keys=True),flush=True)
