#!/usr/bin/env python3
"""Reuse the complete frozen17 admission without changing its producer or predicates."""
import argparse,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT=HERE.parent/"softmin_f32_qualification_exact1247_v1"
PARENT_CONTRACT="8bfad0829847cc58e0d2274faa1463fb728d317bcb6b3fe3756b9e21b0a58091"
PARENT_PRODUCER="aca9f9eb64159322b25e0a4a5528a3bbdc0b32a265c0918d22cf0ad27a7e4056"
def admit(args,common):
 common.runtime_guard()
 raw=(HERE/"source-contract.json").read_bytes()
 common.need(common.sha(raw)==args.expected_source_contract_sha256,"whole external supplement contract")
 contract=json.loads(raw)
 common.need(contract["schema"]=="heptatorch.softmax-axis36.native-and-pure-inputs.v1" and
  contract["candidate_source_sha256"]=="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6" and
  contract["candidate_functions"]==1247 and contract["parent_contract_sha256"]==PARENT_CONTRACT and
  contract["local_inputs"]["qualify.py"]==args.expected_qualifier_sha256 and
  common.sha((HERE/"qualify.py").read_bytes())==args.expected_qualifier_sha256,
  "one fixed original36 supplement producer, source and original17 parent")
 for name,pin in contract["local_inputs"].items():
  common.need(common.sha((HERE/name).read_bytes())==pin,"whole fixed supplement input "+name)
 parent=common.load(PARENT/"qualify.py","axis36_original_complete_admission",PARENT_PRODUCER)
 converted=argparse.Namespace(**vars(args));converted.expected_qualifier_sha256=PARENT_PRODUCER
 converted.expected_source_contract_sha256=PARENT_CONTRACT
 state=parent.admit(converted)
 sources=state["sources"];output=args.output
 def bind(path,expected=None):
  path=Path(path).resolve(strict=True);raw=path.read_bytes();digest=common.sha(raw)
  common.need(expected is None or digest==expected,"complete additional fixed source "+str(path))
  row=dict(bytes=len(raw),sha256=digest,snapshot="source-inputs/"+digest+".bin",mode=stat.S_IMODE(path.stat().st_mode))
  common.need(str(path)not in sources or sources[str(path)]==row,"one stable complete supplement input")
  target=output/row["snapshot"]
  if target.exists():common.need(target.read_bytes()==raw,"entire duplicate snapshot")
  else:
   with target.open("xb")as stream:stream.write(raw)
   target.chmod(0o400)
  sources[str(path)]=row
  return raw
 for name,pin in contract["local_inputs"].items():bind(HERE/name,pin)
 bind(HERE/"source-contract.json",args.expected_source_contract_sha256)
 def local(name):return common.load(HERE/(name+".py"),"axis36_"+name,contract["local_inputs"][name+".py"])
 gate=local("gate");reference=local("reference")
 rows=reference.read(bind,contract,gate)
 state.update(axis_gate=gate,axis_reference=rows,supplement_contract=contract)
 common.dump(output/"source-input-manifest.json",sources)
 common.dump(output/"axis-input.json",[row["specification"]for row in rows])
 return state
