"""Explicit model-only references rebuilt from complete final HIA definitions.
No product bytes or original model/specification bytes are changed by these views.
"""
def project(U,M,X,final_runtime,rows,helpers,model_spec):
 need,pin=U.need,U.pin;final=M.parse_source(final_runtime)
 scope=model_spec["functions"];fresh=model_spec["new_functions"];row_map={r["name"]:r for r in rows};helper_map={r["name"]:r for r in helpers}
 need(set(scope)<=set(row_map) and set(fresh)<=set(helper_map),"explicit complete model scope")
 edits={};bindings={}
 for n,r in scope.items():
  a=r["before"]["text"].encode();b=r["after"]["text"].encode();normalized=row_map[n]
  need(X.body(normalized["before"])==a and X.body(normalized["after"])==b and final["definitions"][n]==b,"exact model target equals final complete function")
  x=a.decode()
  for e in r["exact_edits"]:
   need(e["before"]and x.count(e["before"])==1,"unchanged original model preimage");x=x.replace(e["before"],e["after"],1)
  need(x.encode()==b,"unchanged exact model forward")
  for e in reversed(r["exact_edits"]):
   need(e["after"]and x.count(e["after"])==1,"unchanged exact model inverse");x=x.replace(e["after"],e["before"],1)
  need(x.encode()==a,"complete original model inverse")
  edits[n]=(b,a);bindings[n]=dict(before=pin(a),after=pin(b),origin=normalized["origin"],owner=normalized["owner"])
 for n,r in fresh.items():
  b=r["body"].encode()
  need(X.body(helper_map[n])==b and final["definitions"][n]==b,"complete final model helper")
  edits[n]=(b,b"");bindings[n]=dict(before=None,after=pin(b),origin="high196",owner=helper_map[n]["owner"])
 baseline=X.rewrite_whole_functions(M,final_runtime,edits,"explicit model-only final-body inverse")
 parsed=M.parse_source(baseline)
 need(set(parsed["definitions"])==set(final["definitions"])-set(fresh),"complete model-reference definition population")
 for n,b in parsed["definitions"].items():
  expected=scope[n]["before"]["text"].encode()if n in scope else final["definitions"][n]
  need(b==expected,"all unprojected final model functions exactly retained")
 forward={n:(r["before"]["text"].encode(),r["after"]["text"].encode())for n,r in scope.items()}
 rebuilt=X.rewrite_whole_functions(M,baseline,forward,"original complete model forward")
 for n,r in fresh.items():rebuilt+=r["body"].encode()
 # The fixed high196 layer has one appended helper. Requiring whole-runtime
 # equality also fixes its physical definition order; no table-only shortcut.
 need(rebuilt==final_runtime,"unchanged model transform rebuilds exact final runtime bytes")
 return baseline,dict(schema="r47.explicit-model-final-function-view.v1",status="PASS_EXPLICIT_COMPLETE_MODEL_REFERENCE_AND_FINAL_REBUILD_ONLY",final_runtime=pin(final_runtime),model_reference=pin(baseline),function_bindings=bindings,all_other_final_function_bytes_preserved=True,complete_final_rebuild=True,materialized_source_candidate=False,native_qualification=None)
def relate_donors(U,M,original_runtime,final_runtime,all_rows,helpers,names):
 before=M.parse_source(original_runtime)["definitions"];after=M.parse_source(final_runtime)["definitions"]
 row_map={r["name"]:r for r in all_rows};fresh={r["name"]:r for r in helpers};out={}
 for n in sorted(set(names)):
  U.need(n in after,"declared final model donor exists")
  if n in before and before[n]==after[n]:origin="unchanged_original41fa"
  elif n in row_map:
   r=row_map[n];U.need(before[n]==r["before"]["whole_utf8"].encode()and after[n]==r["after"]["whole_utf8"].encode(),"complete model donor component provenance");origin=r["origin"]
  else:
   U.need(n in fresh and n not in before and after[n]==fresh[n]["whole_utf8"].encode(),"explicit added final model donor");origin="high196_new_helper"
  out[n]=dict(before=U.pin(before[n])if n in before else None,after=U.pin(after[n]),origin=origin,whole_final_utf8=after[n].decode())
 return out
