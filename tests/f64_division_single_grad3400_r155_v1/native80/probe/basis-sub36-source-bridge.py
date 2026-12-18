"""Recompose all3398 HIA functions and rerun every original source predicate."""
import hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def compose(parent_source):
 C=json.loads((HERE/"runtime-config.json").read_bytes());R=Path(C["cold_root"])
 old=load(R/"cold/original-cold.py","sub36_original_complete_stable_reader");read=old.read
 proof_raw=read(R/"source-out/source-admission.json");proof=json.loads(proof_raw)
 need(pin(proof_raw)==C["cold_files"]["source-out/source-admission.json"],"entire actual source admission")
 inputs={}
 for path,want in proof["inputs"].items():
  need(pin(read(path))==want,"every complete original source input");inputs[path]=want
 producer=load(R/"source/compose.py","sub36_entire_frozen_HIA_producer")
 raw=read(parent_source);need(pin(raw)==producer.PARENT==C["parent"],"whole immediate a38 parent")
 original=producer.functions(raw);current,inverse=producer.derive(original)
 generated=producer.HEADER+b"".join(current.values())
 need(len(original)==3397 and len(current)==3398 and list(current)==[*original,"f64subad_negate_seed"],"entire exact ordered3398 population")
 need(pin(generated)==C["source"] and generated==read(R/"source-out/aggregate.hepta"),"all candidate source bytes actually recomposed")
 inverse_raw=read(R/"source-out/whole-function-inverses.json")
 need(pin(inverse_raw)==proof["whole_function_inverses"] and json.loads(inverse_raw)==inverse,"all complete changed/additional function inverses")
 restored=producer.HEADER+b"".join(inverse[n]["original_text"].encode() if n in producer.CHANGED else current[n] for n in original)
 need(restored==raw and sum(current[n]==body for n,body in original.items())==3393,"all parent bytes and3393 unchanged bodies")
 S=load(R/"source/gates/basis-source-checker.py","sub36_original_complete_SSA")
 A=load(R/"source/gates/basis-call-checker.py","sub36_original_complete_calls")
 P=load(R/"source/gates/basis-dense-parser.py","sub36_original_complete_parser")
 V=load(R/"source/gates/basis-ssa-slot-checker.py","sub36_original_complete_slots")
 provenance=[]
 for name,body in current.items():
  S.check_function(name,body);highest=V.highest_slot(body);need(highest<=2047,"every original slot bound")
  provenance.append(dict(function=name,before=pin(original[name]) if name in original else None,after=pin(body),changed=name not in original or body!=original[name],highest_ssa_slot=highest))
 parsed=P.parse_source(generated);need(parsed["definitions"]==current and not parsed["imports"] and not parsed["exports"],"complete original dense grammar")
 calls=A.check_calls({n:b.decode() for n,b in original.items()},{n:b.decode() for n,b in current.items()})
 provenance_raw=read(R/"source-out/function-provenance.json")
 need(pin(provenance_raw)==proof["function_provenance"] and json.loads(provenance_raw)==provenance,"every complete original function provenance row")
 need({k:parsed[k] for k in ("functions","blocks","instructions")}==proof["strict_original_parser"] and calls==proof["original_call_ABI_and_DAG"] and max(r["highest_ssa_slot"] for r in provenance)==1504,"all complete previously executed source controls repeated")
 need(all(pin(read(path))==want for path,want in inputs.items()),"all source inputs reread unchanged")
 return generated,dict(status="PASS_RECOMPOSED_ALL3398_WITH_COMPLETE_PARENT_INVERSE_AND_ORIGINAL_SOURCE_GATES",
  source=C["source"],parent=C["parent"],actual_source_admission=pin(proof_raw),functions=3398,unchanged_parent_functions=3393,
  whole_function_inverses=pin(inverse_raw),function_provenance=pin(provenance_raw),strict_parser=proof["strict_original_parser"],
  original_call_ABI_and_DAG=calls,complete_inputs=inputs,all_inputs_unchanged=True,native_executed=False,Torch_executed=False)
