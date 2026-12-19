#!/usr/bin/env python3
"""Keep the complete original 88-case producer behind the original full 3815 image gate."""
import argparse,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ("root","output","build-basis","parent","basis-source"):p.add_argument("--"+name,type=Path,required=True)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 inputs={}
 def read(path,want=None):
  path=Path(path);assert path.is_file() and not path.is_symlink();raw=path.read_bytes();actual=pin(raw)
  if want is not None:assert actual==want
  inputs[str(path.resolve())]=actual;return raw
 A=module(HERE.parent/"admission.py","boundary3815_complete_image_gate")
 accepted=A.admit(a.root.resolve(),a.build_basis.resolve(),a.parent.resolve(),a.basis_source.resolve(),read)
 a.output.parent.mkdir(parents=True,exist_ok=True)
 save(a.output.parent/(a.output.name+"-admission-before.json"),dict(admission=accepted,inputs=inputs))
 C=module(HERE/"qualify.py","boundary3815_unchanged_case_producer")
 original=sys.argv;sys.argv=[str(HERE/"qualify.py"),"--binary",str(a.root/"build-v1/native-first/heptatorch"),"--source",str(a.root/"source-v1/aggregate.hepta"),"--output",str(a.output)]
 try:result=C.main()
 finally:sys.argv=original
 A.recheck_modes(accepted)
 for path,want in inputs.items():assert pin(Path(path).read_bytes())==want
 save(a.output.parent/(a.output.name+"-admission-after.json"),dict(admission=accepted,inputs=inputs,all_inputs_unchanged=True,producer_exit=result))
 return result
if __name__=="__main__":raise SystemExit(main())
