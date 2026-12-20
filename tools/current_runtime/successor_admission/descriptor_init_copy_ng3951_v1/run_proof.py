#!/usr/bin/env python3
import argparse,gzip,hashlib,json,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"source"))
import descriptor_copy_ng as module

parser=argparse.ArgumentParser()
parser.add_argument("--basis",required=True)
parser.add_argument("--output",required=True)
args=parser.parse_args()
basis=Path(args.basis);out=Path(args.output);out.mkdir(parents=True,exist_ok=False)
started=time.monotonic()
paths=[basis/"runtime.hepta",basis/"full-aggregate.hepta",basis/"manifest.json",*sorted((basis/"units").glob("*.hepta")),ROOT/"run_proof.py",*sorted((ROOT/"source").glob("*.py"))]
before=[dict(path=str(p),**module.pin(p.read_bytes()),mode=p.stat().st_mode&0o777) for p in paths]
(out/"inputs-before.json").write_text(json.dumps(before,sort_keys=True,indent=2)+"\n")
for p in paths:
 if p.is_relative_to(ROOT):
  dest=out/"source-inputs"/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes())
try:
 proof=module.prove({p.name:p.read_bytes() for p in (basis/"units").glob("*.hepta")},(basis/"runtime.hepta").read_bytes(),(basis/"full-aggregate.hepta").read_bytes(),(basis/"manifest.json").read_bytes())
 raw=(json.dumps(proof,sort_keys=True,indent=2)+"\n").encode()
 (out/"proof.json").write_bytes(raw)
 (out/"proof.json.gz").write_bytes(gzip.compress(raw,mtime=0))
 after=[dict(path=str(p),**module.pin(p.read_bytes()),mode=p.stat().st_mode&0o777) for p in paths]
 (out/"inputs-after.json").write_text(json.dumps(after,sort_keys=True,indent=2)+"\n")
 assert before==after
 report=dict(status=proof["status"],proof=module.pin(raw),traces=proof["local_trace_count"],lemmas=len(proof["lemmas"]),readonly_functions=proof["read_only_closure"]["functions"],all_inputs_unchanged=True,elapsed_seconds=time.monotonic()-started,native_executed=False,source33_admitted=False,whole_original35_qualified=False)
 (out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps(report,sort_keys=True),flush=True)
except Exception as error:
 report=dict(status="FAIL_SOURCE_READER",error=repr(error),traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-started,native_executed=False,source33_admitted=False)
 (out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 raise
