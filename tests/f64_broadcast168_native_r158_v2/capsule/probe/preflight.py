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
 for name,relative in (("model.py","tests/f64_binary_ad_v1/model.py"),("derive.py","tests/f64_binary_ad_v1/derive.py")):
  binding.need(binding.identity(HERE/name)==original[relative]==binding.identity(binding.ROOT/relative),"entire unchanged original native observer "+name)
 binding.need(binding.identity(HERE/"basis-sub36-engine.py")==original["tests/f64_binary_ad_v1/engine.py"]==binding.identity(binding.ROOT/"tests/f64_binary_ad_v1/engine.py"),"whole original native engine before the explicit division Saved classification")
 engine_proof=json.loads(binding.read(HERE/"whole-source-inverses.json"))["files"]["engine.py"]
 engine_source,engine_inverse=derive.apply(binding.read(HERE/"basis-sub36-engine.py"),[(e["before"],e["after"],e["count"]) for e in engine_proof["edits"]],"whole original engine plus division Saved classification")
 binding.need(len(engine_proof["edits"])==13 and engine_source.encode()==binding.read(HERE/"engine.py"),"eight original engine adaptations,three proven reference-lifetime additions,and two explicit broadcast-domain admissions")
 prior_single_engine,_=derive.apply(binding.read(HERE/"basis-sub36-engine.py"),[(e["before"],e["after"],e["count"]) for e in engine_proof["edits"][:8]],"whole original single-gradient engine")
 binding.need(prior_single_engine.encode()==binding.read(HERE/"basis-singlemul-engine.py"),"entire original14086-byte engine before lifetime correction")
 prior_linear_engine,_=derive.apply(binding.read(HERE/"basis-sub36-engine.py"),[(e["before"],e["after"],e["count"]) for e in engine_proof["edits"][:11]],"whole corrected160 engine before broadcast scope")
 binding.need(prior_linear_engine.encode()==binding.read(HERE/"basis-corrected-singlelinear160-engine.py"),"entire successful corrected160 engine before two domain additions")
 prior_engine,_=derive.apply(binding.read(HERE/"basis-sub36-engine.py"),[(e["before"],e["after"],e["count"]) for e in engine_proof["edits"][:1]],"complete original division engine")
 binding.need(prior_engine.encode()==binding.read(HERE/"basis-div48-engine.py"),"entire successful division48 engine retained before the seven additions")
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
 mp=json.loads(binding.read(HERE/"basis-model-derivation96.json"));sp=json.loads(binding.read(HERE/"basis-sub36-model-derivation.json"));np=json.loads(binding.read(HERE/"model-derivation.json"))
 dp=json.loads(binding.read(HERE/"basis-div48-model-derivation.json"))
 old_model,old_inverse=derive.apply(model_old,[(e["before"],e["after"],e["count"]) for e in mp["edits"]],"all original96 graph model predicates")
 sub_model,sub_inverse=derive.apply(model_old,[(e["before"],e["after"],e["count"]) for e in sp["edits"]],"original96 model plus subtraction opcode and graph name")
 div_model,div_inverse=derive.apply(model_old,[(e["before"],e["after"],e["count"]) for e in dp["edits"]],"complete successful original div48 model")
 new_model,new_inverse=derive.apply(model_old,[(e["before"],e["after"],e["count"]) for e in np["edits"]],"whole original model plus division opcode graph name and Saved classification")
 binding.need(mp["edits"]==sp["edits"][:-2] and sp["edits"]==dp["edits"][:-3] and dp["edits"]==np["edits"][:-1]
  and derive.pin(old_model.encode())==mp["effective"] and derive.pin(sub_model.encode())==sp["effective"]
  and derive.pin(div_model.encode())==dp["effective"] and derive.pin(new_model.encode())==np["effective"],"exact complete original96 sub36 div48 and single Saved-dependency declaration")
 restored=new_model
 for e in reversed(np["edits"][-1:]):
  binding.need(restored.count(e["after"])==e["count"],"one single-gradient Saved dependency inverse count");restored=restored.replace(e["after"],e["before"])
 binding.need(restored==div_model,"entire effective original div48 model restored")
 for e in reversed(dp["edits"][-3:]):
  binding.need(restored.count(e["after"])==e["count"],"only division operation inverse count");restored=restored.replace(e["after"],e["before"])
 binding.need(restored==sub_model,"entire effective oldsub36 model restored")
 for e in reversed(sp["edits"][-2:]):
  binding.need(restored.count(e["after"])==e["count"],"only subtraction operation inverse count");restored=restored.replace(e["after"],e["before"])
 binding.need(restored==old_model,"entire effective old96 model restored")
 import cases,engine,model,reader
 rows=cases.cases();binding.need(len(rows)==168 and all(r["scope"]=="positive_rank4_broadcast_distinct_leaf" and r["requires_grad"] in ([True,False],[False,True],[True,True]) and not r["shared_parent"] and r["operation"] in ("add","sub","mul","div") and cases.broadcast_domain(r["tensors"][0]["shape"],r["tensors"][1]["shape"]) for r in rows),"all168 bounded broadcast forward and original Saved-lifecycle domain")
 before={str(p):binding.identity(p) for p in binding.source_paths()}
 args=argparse.Namespace(**{k:Path(v) for k,v in C["arguments"].items()})
 cold=binding.bind(args)
 reference_rows,observed,reference=reader.read_reference(Path(C["reference_root"]))
 binding.need(reference_rows==rows and len(observed)==168,"entire actual reference paired by frozen inputs")
 after={str(p):binding.identity(p) for p in binding.source_paths()};binding.need(before==after,"all complete original and new inputs unchanged")
 report=dict(schema="heptatorch.broadcast168.complete-native-source-admission.r158.v1",
  status="PASS_ALL_ORIGINAL_OBSERVER_INVERSES_CURRENT_FIXED215_REFERENCE_AND_PAIRED3405_COLD",
  original277=before,original_clone_to105_inverse=inverse105,original105_to96_inverse=inverse96,
  original96_model_inverse=old_inverse,oldsub36_model_inverse=sub_inverse,olddiv48_model_inverse=div_inverse,new_model_inverse=new_inverse,engine_inverse=engine_inverse,whole_source_inverses=binding.identity(HERE/"whole-source-inverses.json"),
  cases=168,events=480,backwards=444,genuine_saved_errors=15,mutations=24,source_manifest=binding.identity(HERE/"source-index.json"),cold=cold,reference=reference,
  all_inputs_unchanged=True,native_executed=False,Torch_executed=False,old_image_qualification_transferred=False)
 binding.save(a.output,report)
 print(json.dumps({k:report[k] for k in ("status","cases","events","backwards")}),flush=True)
if __name__=="__main__":main()
