#!/usr/bin/env python3
"""Freeze and execute the complete computed-gradient Version source join."""
import argparse
import importlib.util
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 p.add_argument("--parent",type=Path,required=True)
 p.add_argument("--repository",type=Path,default=HERE.parents[2])
 p.add_argument("--output",type=Path,required=True)
 a=p.parse_args()
 spec=importlib.util.spec_from_file_location("typed_half_gradient_version_frozen_source",HERE/"compose.py")
 c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
 raw=c.read(a.parent)
 source,proof=c.generate(raw,a.repository)
 lock=json.dumps(c.expected_lock(proof),sort_keys=True,indent=2)+"\n"
 lock_path=HERE/"source-lock.json"
 if lock_path.exists():c.need(c.read(lock_path)==lock.encode(),"complete existing source lock")
 else:lock_path.write_text(lock)
 actual,report=c.compose(a.parent,c.PARENT["sha256"],a.repository)
 c.need(actual==source and c.read(a.parent)==raw,"whole deterministic locked join")
 a.output.mkdir(parents=True,exist_ok=False)
 (a.output/"aggregate.hepta").write_bytes(source)
 (a.output/"source-admission.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 original=HERE/"build.py"
 s=importlib.util.spec_from_file_location("typed_half_gradient_version_frozen_build",original)
 b=importlib.util.module_from_spec(s);s.loader.exec_module(b)
 effective,derivation=b.derive(a.repository)
 (HERE/"build-derivation.json").write_text(json.dumps(derivation,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","source","functions")},sort_keys=True))
if __name__=="__main__":main()
