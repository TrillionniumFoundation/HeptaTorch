#!/usr/bin/env python3
"""Repeat whole original observers, inverses, reference custody and both actual cold admissions."""
import argparse,ast,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import binding,derive
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
 binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated whole admission")
 index=binding.source_spec();C=binding.config()
 for name in index["files"]:
  if name.endswith(".py"):compile(binding.read(HERE/name),str(HERE/name),"exec",dont_inherit=True,optimize=0)
 original=json.loads(binding.read(HERE/"original277-source-pins.json"))
 for name,relative in (("engine.py","tests/f64_binary_ad_v1/engine.py"),("model.py","tests/f64_binary_ad_v1/model.py"),("derive.py","tests/f64_binary_ad_v1/derive.py")):
  binding.need(binding.identity(HERE/name)==original[relative]==binding.identity(binding.ROOT/relative),"entire unchanged original native observer "+name)
 clone=binding.read(HERE/"basis-clone-run.py");saved=binding.read(HERE/"basis-saved-run.py");binary=binding.read(HERE/"basis-binary96-run.py")
 binding.need(clone==binding.read(binding.ROOT/"tests/f64_clone_autograd_smoke_v1/run.py")
  and saved==binding.read(binding.ROOT/"tests/f64_inplace_ad_saved_v1/run.py")
  and binary==binding.read(binding.ROOT/"tests/f64_binary_ad_v1/run.py"),"whole original coordinator chain")
 assignments=[n for n in ast.parse(saved).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="edits" for t in n.targets)]
 binding.need(len(assignments)==1 and isinstance(assignments[0].value,ast.Call),"original complete105 edits AST")
 edits=json.loads(ast.literal_eval(assignments[0].value.args[0]))
 effective105,inverse105=derive.apply(clone,edits,"all original105 coordination predicates")
 proof=json.loads(binding.read(HERE/"basis-binary96-run-derivation.json"))
 binding.need(derive.pin(saved)==proof["whole_original_wrapper"] and derive.pin(effective105.encode())==proof["original"],"entire original105 wrapper and effective body")
 effective96,inverse96=derive.apply(effective105.encode(),[(e["before"],e["after"],e["count"]) for e in proof["edits"]],"all original96 coordination predicates")
 binding.need(derive.pin(effective96.encode())==proof["effective"] and effective96.encode()==binding.read(HERE/"basis-effective-run96.py"),"whole original96 reconstructed from both complete ancestors")
 model_old=binding.read(HERE/"basis-model105.py")
 binding.need(model_old==binding.read(binding.ROOT/"tests/f64_inplace_ad_saved_v1/model.py"),"entire original105 model")
 mp=json.loads(binding.read(HERE/"basis-model-derivation96.json"));np=json.loads(binding.read(HERE/"model-derivation.json"))
 old_model,old_inverse=derive.apply(model_old,[(e["before"],e["after"],e["count"]) for e in mp["edits"]],"all original96 graph model predicates")
 new_model,new_inverse=derive.apply(model_old,[(e["before"],e["after"],e["count"]) for e in np["edits"]],"original96 model plus subtraction opcode and graph name")
 binding.need(mp["edits"]==np["edits"][:-2] and derive.pin(old_model.encode())==mp["effective"]
  and derive.pin(new_model.encode())==np["effective"],"only two explicit new SubBackward0/op2 model declarations")
 restored=new_model
 for e in reversed(np["edits"][-2:]):
  binding.need(restored.count(e["after"])==e["count"],"only extra operation inverse count");restored=restored.replace(e["after"],e["before"])
 binding.need(restored==old_model,"entire effective old96 model restored")
 import cases,engine,model,reader
 rows=cases.cases();binding.need(len(rows)==36 and all(r["scope"]=="both_grad_same_shape" and r["operation"]=="sub" for r in rows),"all36 numeric subtraction domain")
 before={str(p):binding.identity(p) for p in binding.source_paths()}
 args=argparse.Namespace(**{k:Path(v) for k,v in C["arguments"].items()})
 cold=binding.bind(args)
 reference_rows,observed,reference=reader.read_reference(Path(C["reference_root"]))
 binding.need(reference_rows==rows and len(observed)==36,"entire actual reference paired by frozen inputs")
 after={str(p):binding.identity(p) for p in binding.source_paths()};binding.need(before==after,"all complete original and new inputs unchanged")
 report=dict(schema="heptatorch.sub36.complete-native-source-admission.r152.v1",
  status="PASS_ALL_ORIGINAL_OBSERVER_INVERSES_CURRENT_FIXED215_REFERENCE_AND_PAIRED3398_COLD",
  original277=before,original_clone_to105_inverse=inverse105,original105_to96_inverse=inverse96,
  original96_model_inverse=old_inverse,new_model_inverse=new_inverse,whole_source_inverses=binding.identity(HERE/"whole-source-inverses.json"),
  cases=36,events=114,backwards=108,source_manifest=binding.identity(HERE/"source-index.json"),cold=cold,reference=reference,
  all_inputs_unchanged=True,native_executed=False,Torch_executed=False,old_image_qualification_transferred=False)
 binding.save(a.output,report)
 print(json.dumps({k:report[k] for k in ("status","cases","events","backwards")}),flush=True)
if __name__=="__main__":main()
