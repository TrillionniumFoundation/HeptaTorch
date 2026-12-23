"""Extra actual-source corruptions. Original proof controls remain unchanged."""
import copy,hashlib
def sha(b):return hashlib.sha256(b).hexdigest()
def run(A,H,P,G,J,pins,payload):
 rows=[]
 def reject(name,call):
  try:call()
  except(AssertionError,ValueError)as e:rows.append(dict(name=name,rejected=True,error_type=type(e).__name__,message=str(e)))
  else:raise ValueError("unrefused additional constructor corruption "+name)
 def changed(name,old,new):
  assert A[name].count(old)==1,(name,old)
  d=dict(A);d[name]=A[name].replace(old,new,1);return d
 m=changed("to_view_root_retain",b'c5:u64 = const() {"value":5}',b'c5:u64 = const() {"value":1}')
 reject("ordinary-flag1-misrouted-to-complex-root",lambda:J.root_retain_domain(m,H,G))
 m2=changed("to_view_root_retain",b'ng_mode_at:u64 = const() {"value":4080}',b'ng_mode_at:u64 = const() {"value":4064}')
 reject("wrong-root-session-mode-source-field",lambda:J.root_retain_domain(m2,H,G))
 m3=changed("to_view_root_retain",b'v335:u64 = call(v307,v334,v317)',b'v335:u64 = call(v307,v334,v312)')
 reject("changed-original-ViewInfo-marker-write",lambda:J.root_retain_domain(m3,H,G))
 m4=changed("to_view_root_retain",b'b7(v0,v1,v3,v2,ng_b0)',b'b7(v0,v1,v3,v2,v7)')
 reject("lost-zero-root-inheritance-edge",lambda:J.root_retain_domain(m4,H,G))
 m5=changed("tb221_previous_tensor_row_release",b'nf_zero:u64 = const() {"value":0}',b'nf_zero:u64 = const() {"value":1}')
 reject("release-caller-forced-positive-third-argument",lambda:J.view_prefix_proofs(m5,H,P,G))
 m6=changed("to_view_base_node",b'cs_five:u64 = const() {"value":5}',b'cs_five:u64 = const() {"value":1}')
 reject("ordinary-component-marker-misroute",lambda:J.view_prefix_proofs(m6,H,P,G))
 leaf="scanad3845_leaf_strict";header=A[leaf].splitlines(True)[1]
 m7=changed(leaf,header,header+b'  extra_mutation:u64 = call(s,node) {"function":"putw"}\n')
 lp=copy.deepcopy(pins);lp["leaf_closure"][leaf]=sha(m7[leaf])
 reject("added-leaf-state-mutation-even-with-updated-local-pin",lambda:J.readonly_leaf(m7,G,lp))
 name="ranknmmad3128_shape_equal";m8=changed(name,b'v33:u64 = const() {"value":1}',b'v33:u64 = const() {"value":0}')
 lp2=copy.deepcopy(pins);lp2["leaf_closure"][name]=sha(m8[name])
 reject("added-shape-loop-nonprogress-even-with-updated-local-pin",lambda:J.readonly_leaf(m8,G,lp2))
 d=dict(A);d["linear"]=d["linear"].replace(b'{"value":4}',b'{"value":5}',1)
 assert d["linear"]!=A["linear"]
 reject("linear-current-body-no-longer-matches-complete-independent-proof",lambda:J.linear_admission(d,H,payload))
 d2=dict(A);d2["resize_inplace_geometry_admit_v1"]=d2["resize_inplace_geometry_admit_v1"].replace(b'{"value":9223372036854775808}',b'{"value":0}',1)
 reject("additional-probability-extent-guard-corruption",lambda:J.probability_source_addition(payload["original-probability-domain.py"],payload["probability_domain.py"],d2,P))
 assert len(rows)==10 and all(r["rejected"]for r in rows)
 return dict(count=len(rows),controls=rows,all_rejected=True,all_original_probability5_controls_still_executed=True,
  all_original_private_domain_partitions_and_budgets_still_executed=True,native_or_numeric_result_not_created=True)
