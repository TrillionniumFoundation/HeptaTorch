#!/usr/bin/env python3
"""Admit the two complete ScalarType contracts for the exact current110 image."""
import argparse,hashlib,importlib.util,json,os,sys
from pathlib import Path
REPOSITORY=Path(__file__).resolve().parents[3]
SCHEMAS=("can_cast(ScalarType from_, ScalarType to) -> bool",
         "promote_types(ScalarType type1, ScalarType type2) -> ScalarType")
FILES={"native_image":"native.heptatorch","build":"build.zip","build_second":"build-second.zip","execution":"execution.json",
       "reference":"reference.zip","readback":"readback.zip"}
def need(value,message):
 if not value:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def encoded(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def save(path,raw):
 need(not path.exists() and not path.is_symlink(),"create-only qualification artifact")
 with path.open("xb") as stream:
  need(stream.write(raw)==len(raw),"whole qualification write");stream.flush();os.fsync(stream.fileno())
 need(path.read_bytes()==raw,"complete qualification readback")
def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 parser.add_argument("--root",type=Path,required=True)
 parser.add_argument("--output",type=Path,required=True)
 args=parser.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"use Python -I -S -B")
 root=args.root.resolve(strict=True);out=args.output.resolve()
 need(out.is_relative_to(root) and not out.exists(),"fresh qualification output inside the selected source root")
 engine=REPOSITORY/"tools/acceptance_contracts.py"
 spec=importlib.util.spec_from_file_location("_current110_production_checker",REPOSITORY/"tools/check_acceptance.py")
 A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A);api=A.contracts;profile_registry=A.select_registry("current110-scalartype")
 need(A.select_registry() is api.VERIFIERS,"unchanged original R53 default registry object")
 need(set(profile_registry)=={("native",name) for name in SCHEMAS},"exact source-owned explicit current110 production registry required")
 manifest_raw=(root/api.MANIFEST).read_bytes()
 evidence={role:{"path":"evidence/"+name,**pin((root/"evidence"/name).read_bytes())} for role,name in FILES.items()}
 out.mkdir(parents=True,exist_ok=False)
 admitted=[]
 for number,name in enumerate(SCHEMAS):
  verifier=profile_registry["native",name]
  envelope={"schema":"heptatorch.full-contract-evidence.v1","upstream_commit":api.UPSTREAM,
            "contract":{"kind":"native","name":name},"verifier_id":verifier.identifier,
            "verifier_source_sha256":pin(Path(verifier.source_file).read_bytes())["sha256"],
            "admission_engine_sha256":pin(engine.read_bytes())["sha256"],
            "runtime_manifest_sha256":pin(manifest_raw)["sha256"],"files":evidence}
  raw=encoded(envelope);path=out/("claim-%d.json"%number);save(path,raw)
  claim={"path":path.relative_to(root).as_posix(),**pin(raw)}
  admitted.append({"qualification":claim,"accepted":api.admit(root,"native",name,claim,profile_registry)})
 report={"schema":"heptatorch.current110.puretype.production-entry.actual.v1",
         "status":"PASS_TWO_CURRENT110_COMPLETE_NATIVE_CONTRACTS",
         "source_root":str(root),"runtime_manifest":pin(manifest_raw),
         "qualified_native_contracts":admitted,"qualified_native_contract_count":len(admitted),
         "registered_verifier_count":len(profile_registry),"global_ledger_modified":False,
         "full_SOURCE_admission":False,"whole_pytorch_rewrite_complete":False}
 save(out/"REPORT.json",encoded(report));print(json.dumps(report,sort_keys=True))
 return 0
if __name__=="__main__":raise SystemExit(main())
