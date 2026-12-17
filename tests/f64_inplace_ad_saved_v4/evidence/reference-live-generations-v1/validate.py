"""Full actual105 identity-lifetime audit and bounded negative controls; no Torch/native."""
import ast,copy,gzip,hashlib,json,runpy,sys,time,resource,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=Path("/workspace/scratch/d5c0a953b5f8/f64-saved105-reference-local-analysis-v1/restored")
FAILURES=json.loads(r'''[{"index":2,"id":"core/scalar/mul/none","error":"actual same private accumulated object leaf","frames":88,"owner_reads":240},{"index":5,"id":"core/singleton/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":8,"id":"core/vector2/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":11,"id":"core/tail3/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":14,"id":"core/tail7/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":17,"id":"core/block8/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":20,"id":"core/tail9/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":23,"id":"core/tail17/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":26,"id":"core/tail31/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":29,"id":"core/block32/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":32,"id":"core/limit256/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":35,"id":"core/dense2/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":38,"id":"core/transpose/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":41,"id":"core/holes/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":44,"id":"core/overlap/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":47,"id":"core/zero_stride/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":50,"id":"core/singleton_zero/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":53,"id":"core/rank3_permute/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":56,"id":"core/rank4_offset/mul/none","error":"every real gradient bit before any metadata refresh","frames":55,"owner_reads":169},{"index":59,"id":"core/empty_vector/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":62,"id":"core/empty_rank4/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":65,"id":"core/singleton_rank4/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":68,"id":"special/bits1/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":71,"id":"special/bits3/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":74,"id":"special/bits8/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":77,"id":"special/bits17/mul/none","error":"actual same private accumulated object leaf","frames":109,"owner_reads":306},{"index":80,"id":"mutation/scalar/mul/left","error":"actual same private accumulated object leaf","frames":111,"owner_reads":314},{"index":84,"id":"mutation/vector2/mul/left","error":"actual same private accumulated object leaf","frames":111,"owner_reads":314},{"index":88,"id":"mutation/holes/mul/left","error":"actual same private accumulated object leaf","frames":111,"owner_reads":314},{"index":91,"id":"freed/scalar/mul/none","error":"actual same private accumulated object leaf","frames":97,"owner_reads":278},{"index":93,"id":"freed/vector2/mul/none","error":"actual same private accumulated object leaf","frames":97,"owner_reads":278},{"index":95,"id":"freed/holes/mul/none","error":"actual same private accumulated object leaf","frames":97,"owner_reads":278}]''')
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(b):return hashlib.sha256(b).hexdigest()
start=time.monotonic()
life=runpy.run_path(str(HERE/"lifetime.py"));cases=runpy.run_path(str(BASE/"shared-producer/cases.py"))["cases"]()
obs=(BASE/"actual105/reference/observations.jsonl.gz").read_bytes();need(sha(obs)=="615acf6ace6c5d3ecf64bc4d4bbdf74e3e7961c2d211db06572fd72d331fa85e","entire original captured observations gzip")
rows=[json.loads(x) for x in gzip.decompress(obs).splitlines()]
need(len(cases)==len(rows)==105,"entire actual reference population")
proofs=[life["plan"](sample,row) for sample,row in zip(cases,rows)]
for name in ("lifetime.py","adapter.py","derived-engine.py"):compile((HERE/name).read_bytes(),str(HERE/name),"exec",dont_inherit=True,optimize=0)
tree=ast.parse((HERE/"adapter.py").read_bytes())
edits=[ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="edits" for t in n.targets)]
need(len(edits)==1,"one exact complete engine derivation")
raw=(BASE/"shared-producer/engine.py").read_bytes();need(sha(raw)==life["ENGINE_SHA"],"full original engine")
text=raw.decode()
for before,after,count in edits[0]:
 need(text.count(before)==count and after not in text,"all source forward cardinalities");text=text.replace(before,after)
need(text.encode()==(HERE/"derived-engine.py").read_bytes(),"whole actual emitted engine identical")
inverse=text
for before,after,count in reversed(edits[0]):
 need(inverse.count(after)==count,"all inverse cardinalities");inverse=inverse.replace(after,before)
need(inverse.encode()==raw,"every original engine byte restored")
positive=[]
for index,proof in enumerate(proofs):
 for witness in proof["retired_constant_reuses"]:
  p=copy.deepcopy(proof);value=witness["new_complete_actual_value"];ptr=witness["pointer"];event=rows[index]["results"][witness["event_index"]]
  known={"constant":dict(public=False,expected=copy.deepcopy(witness["old_complete_actual_value"]))}
  for other,row in witness["all_other_live_actual_objects"].items():
   known[row["name"]]=dict(public=True,expected=dict(identity=dict(tensor_impl=int(other))))
  state=types.SimpleNamespace(known=known)
  same=life["existing_reference_generation"](p,{ptr:"constant"},ptr,value,state,event,witness["event_index"],witness["owner"],True)
  need(same is False,"actual retired constant takes unchanged complete registration branch")
  life["finish"](p)
  positive.append(dict(index=index,id=cases[index]["id"],event_index=witness["event_index"],action=witness["action"],owner=witness["owner"],old_pointer=ptr,new_pointer=ptr,
   old_storage_impl=witness["old_complete_actual_value"]["identity"]["storage_impl"],new_storage_impl=value["identity"]["storage_impl"],
   original_Model_register_and_all_native_Owner_checks_not_executed_or_replaced=True))
identity_failures=[f for f in FAILURES if f["error"]=="actual same private accumulated object leaf"]
need(len(identity_failures)==31 and len(FAILURES)==32,"entire actual native failure categories")
bycase={p["index"]:p for p in positive}
need(all(f["index"] in bycase and bycase[f["index"]]["id"]==f["id"] for f in identity_failures),"all31 native identity failures have complete actual reference generation witnesses")
need(set(bycase)=={f["index"] for f in FAILURES},"only all32 failed cases contain these reference address reuses")
rejected=[]
def reject(label,fn):
 try:fn()
 except (ValueError,AssertionError,KeyError) as e:rejected.append(dict(label=label,error_type=type(e).__name__,error=str(e)));return
 raise ValueError("unrejected corrupted identity witness: "+label)
idx=2;sample=cases[idx];original=rows[idx];original_plan=proofs[idx];w=original_plan["retired_constant_reuses"][0];event_index=w["event_index"]
bad=copy.deepcopy(original);bad["constant_python_reference_released"]=False
reject("missing actual release flag",lambda:life["plan"](sample,bad))
bad=copy.deepcopy(original);bad["held_gradients_after"].pop()
reject("one omitted still-held gradient",lambda:life["plan"](sample,bad))
bad=copy.deepcopy(original);bad["held_gradients_after"][0]["identity"]["storage_impl"]+=1
reject("changed still-live held gradient Storage",lambda:life["plan"](sample,bad))
bad=copy.deepcopy(original);new=bad["results"][event_index]["after"][w["key"]]["identity"];old=w["old_complete_actual_value"]["identity"]
new["storage_impl"]=old["storage_impl"];new["storage_data_ptr"]=old["storage_data_ptr"]
reject("new generation aliases retired scalar Storage",lambda:life["plan"](sample,bad))
bad=copy.deepcopy(original);bad["results"][event_index]["after"][w["key"]]["identity"]["tensor_impl"]=pointer=original["initial"]["leaf"]["identity"]["tensor_impl"]
reject("new gradient displaces the live leaf",lambda:life["plan"](sample,bad))
bad=copy.deepcopy(original);bad["results"][event_index]["after"][w["key"]]["identity"]["tensor_impl"]=original["held_gradients_after"][0]["identity"]["tensor_impl"]
reject("new generation reuses a still-held gradient",lambda:life["plan"](sample,bad))
bad=copy.deepcopy(original);bad["held_seeds_after"]=copy.deepcopy(bad["held_seeds_before"])
if bad["held_seeds_after"]:
 bad["held_seeds_after"][0]["identity"]["tensor_impl"]+=1
 reject("one held seed identity changed",lambda:life["plan"](sample,bad))
def call_mutated(label,change):
 p=copy.deepcopy(original_plan);known={"constant":dict(public=False,expected=copy.deepcopy(w["old_complete_actual_value"]))}
 state=types.SimpleNamespace(known=known);mapping={w["pointer"]:"constant"};released=True
 expected=copy.deepcopy(w["new_complete_actual_value"]);event=original["results"][event_index]
 released=change(known,mapping,expected,released)
 reject(label,lambda:life["existing_reference_generation"](p,mapping,w["pointer"],expected,state,event,event_index,w["owner"],released))
call_mutated("native scalar still public",lambda known,mapping,expected,released:(known["constant"].update(public=True) or released))
call_mutated("reference release absent in native event",lambda known,mapping,expected,released:False)
call_mutated("old mapping belongs to a held seed",lambda known,mapping,expected,released:(mapping.update({w["pointer"]:"seed0"}) or released))
call_mutated("another live native object has same actual identity",lambda known,mapping,expected,released:(known.update(extra=dict(public=True,expected=dict(identity=dict(tensor_impl=w["pointer"])))) or released))
call_mutated("old scalar complete version changed",lambda known,mapping,expected,released:(known["constant"]["expected"]["snapshot"].update(version=99) or released))
call_mutated("new actual numeric bits changed",lambda known,mapping,expected,released:(expected["snapshot"].update(logical_hex="00") or released))
# Unselected identities retain the original branch decision.
need(life["existing_reference_generation"](copy.deepcopy(original_plan),{123:"leaf"},123,{},types.SimpleNamespace(known={}),{},0,"leaf",False) is True,"all unrelated known identities keep original branch")
need(life["existing_reference_generation"](copy.deepcopy(original_plan),{},123,{},types.SimpleNamespace(known={}),{},0,"leaf",False) is False,"all unrelated unseen identities keep original registration branch")
result=dict(schema="heptatorch.f64-saved105.live-generation-validation.v1",status="PASS_COMPLETE_REFERENCE_GENERATIONS_AND_CONTROLS",
 actual_reference_cases=105,reference_pointer_reuse_cases=positive,all31_native_identity_failure_reference_witnesses_verified=True,
 native_failure_category_source="ce220ac0154e46fab03fef880e509c09f7bf5b98/tests/f64_inplace_ad_saved_v3/evidence/actual-native-v3/all32-failures-extract.json",
 old_native_result_still_FAIL_73_PASS32_FAIL=True,exact_native_replay_alignment_pending=True,actual_native_or_Torch_executed=False,
 full_original_engine_inverse=dict(original_sha256=sha(raw),effective_sha256=sha(text.encode()),complete=True,edits=[dict(before=a,after=b,occurrences=n) for a,b,n in edits[0]]),
 negative_controls=rejected,unselected_identity_branches_unchanged=True,
 remaining_case56=dict(id=rows[56]["id"],initial_leaf=rows[56]["initial"]["leaf"],initial_target=rows[56]["initial"]["target"],
  original_first_leaf_gradient=rows[56]["results"][0]["after"]["leaf_gradient"],
  original_first_retained_gradient=rows[56]["results"][0]["after"]["target_gradient"],
  held_seed0=rows[56]["held_seeds_before"][0],actual_native_descriptor_not_yet_read=True),
 complete_pure_lifetime_proof=dict(path=str(HERE/"report-v1.json"),bytes=(HERE/"report-v1.json").stat().st_size,sha256=sha((HERE/"report-v1.json").read_bytes())),
 complete_original_reference_gzip=dict(bytes=len(obs),sha256=sha(obs)),
 sources={name:dict(bytes=(HERE/name).stat().st_size,sha256=sha((HERE/name).read_bytes())) for name in ("lifetime.py","adapter.py","derived-engine.py","analyze.py","validate.py")},
 elapsed_seconds=time.monotonic()-start,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
out=HERE/"validation-v1.json";need(not out.exists(),"fresh validation output");out.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
need((BASE/"actual105/reference/observations.jsonl.gz").read_bytes()==obs,"all original actual reference bytes unchanged")
print(json.dumps(dict(status=result["status"],reference_cases=105,reuse_cases=len(positive),identity_failure_witnesses=31,negative_controls=len(rejected),proof=dict(path=str(out),bytes=out.stat().st_size,sha256=sha(out.read_bytes())),peak_rss_bytes=result["peak_rss_bytes"])))
