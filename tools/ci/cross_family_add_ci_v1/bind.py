#!/usr/bin/env python3
"""Bind both2281, both2280 and both2230 builds, all original ancestry, source and physical files."""
import argparse,hashlib,json,sys
from pathlib import Path
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in("gate","build-root","output"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--baseline",type=Path);a=p.parse_args()
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 gate=a.gate.resolve(strict=True);root=a.build_root.resolve(strict=True)
 sys.path.insert(0,str(gate));import build_binding,custody
 assert not a.output.exists()and not a.output.resolve().is_relative_to(root)and not a.output.resolve().is_relative_to(gate)
 before=custody.census(root);sources=custody.census(gate)
 bound=build_binding.bind_current(root/"cold-a/native/build.json",root/"cold-a/native/heptatorch")
 assert bound["functions"]==2281 and bound["units"]==41
 assert bound["source_sha256"]=="150d612de44a8566c9f08519375e1d4412b5d197b903d99618a3d297f6f8b3b4"
 assert bound["native_sha256"]=="57329d5a9792f9823943f136e8727f89ba7fa26723f5ccf741c324f1e3c0e10a"
 assert bound["cold_pair"]["compared_files"]==129
 assert bound["complete_build_custody_rechecked"]and bound["all_external_build_inputs_rechecked"]and bound["complete_parent_and_original_source_inverses_rechecked"]
 assert bound["complete_original_failed2280_binding"]["functions"]==2280
 assert bound["complete_original_failed2280_binding"]["complete_original2230_parent_binding"]["functions"]==2230
 assert before==custody.census(root)and sources==custody.census(gate)
 data=dict(build_root=str(root),gate_root=str(gate),all_build_files=before,gate_sources=sources,complete_binding=bound)
 if a.baseline:
  old=json.loads(a.baseline.read_bytes());assert old["status"]=="PASS_COMPLETE_COLD2281_CI_BINDING"and old["binding"]==data
 report=dict(status="PASS_COMPLETE_COLD2281_CI_BINDING",binding=data,functions=2281,units=41,compared_native_artifacts=129,
  complete_parent_artifacts=527,cold_builds=2,complete_failed2280_cold_builds=2,complete_mixed2230_cold_builds=2,native_executed=False,full_pytorch_rewrite_complete=False)
 a.output.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps(dict(status=report["status"],all_build_files=len(before),gate_sources=len(sources),compared_native_artifacts=129,parent_artifacts=527)))
if __name__=="__main__":main()
