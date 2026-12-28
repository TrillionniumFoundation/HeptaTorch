"""Project all frozen344 cases through the actual command's bounded interpreter.
This proves command selection only; conversion, Owner and native values are not run.
"""
import hashlib,json
DTYPES={"float32":0,"float64":4,"float16":5,"bfloat16":6,"complex64":7,"complex128":8,"complex32":13,"float8_e4m3fn":14,"float8_e4m3fnuz":15,"float8_e5m2":16,"float8_e5m2fnuz":17}
FORMATS={"preserve_format":0,"contiguous_format":1,"channels_last":2,"channels_last_3d":3}
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def verify(model,spec,cases,classification):
 rows=cases["cases"];ids=[c["id"]for c in rows]
 need(ids==cases["original_case_ids"]and len(ids)==344 and len(set(ids))==344,"all original344 identities")
 low,high=cases["low224_ids"],cases["high120_ids"]
 need(len(low)==224 and len(high)==120 and sorted(low+high)==sorted(ids)and not set(low)&set(high),"unchanged complete partition")
 need(classification["partitions"]["low224"]["ids"]==low and classification["partitions"]["high120"]["ids"]==high,"entire recorded classification identities")
 need(classification["counts"]=={"cases":344,"errors":224,"fields":224,"matched":120,"mismatched":224,"observed":344,"values":120},"original observed counts")
 before,after,_=model.inverse_checks(spec);vm=model.load_vm();results=[]
 for case in rows:
  need(case["source"]in("float32","float64")and case["target"]in DTYPES,"frozen physical dtypes")
  need(case["requires_grad"]is True and case["no_grad"]is False and case["copy"]is True,"unchanged original operation flags")
  rank=case["rank"];need(type(rank)is int and rank==len(case["shape"])==len(case["base_shape"]),"complete original rank")
  state=model.changed(source_dtype=DTYPES[case["source"]],target=DTYPES[case["target"]],rank=rank,mode=FORMATS[case["memory_format"]],requires_grad=1,grad_mode=0)
  result=model.compare_case(vm,before,after,state)
  expected="checked_low_rank_real"if case["id"]in low else"original_rankn"
  need(result["after_route"]==expected and result["before_route"]=="original_rankn","exact original case command route")
  results.append(dict(original_case=case,case_id=case["id"],expected_route=expected,bounded_complete_command=result))
 need(sum(r["expected_route"]=="checked_low_rank_real"for r in results)==224,"entire low population routed")
 need(sum(r["expected_route"]=="original_rankn"for r in results)==120,"entire high population original route")
 return dict(schema="r47.public60018.frozen344.command-projection.v1",status="PASS_ALL344_BOUNDED_COMMAND_SELECTION_ONLY",cases=344,low_routed=224,high_legacy=120,results=results,reference_modified=False,comparison_modified=False,compiler_executed=False,native_executed=False,Torch_executed=False,actual_new_native=None,scope="Actual HIA command with bounded callee contracts. Original complete cases are retained. This does not execute conversions, gradients, Owner validation or confirm any of the224 previously failing native cases.")
