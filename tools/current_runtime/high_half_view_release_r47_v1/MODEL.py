"""Run finite release routing controls against the complete bound HIA bodies.
Validator returns are explicit model boundaries; this is not native Owner qualification.
"""
import hashlib,json,pathlib,types,sys
P=pathlib.Path
EXTERNAL={"bytes":13055,"sha256":"bf025bb926c110db9f87c8acea269924605a1e081a04cb97aa0dc17f12a0e880"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def verify(S,oldp,newp):
 here=P(__file__).absolute().parent;raw=(here/"EXTERNAL_CONTROLS.original.py").read_bytes();need(pin(raw)==EXTERNAL,"complete fixed branch interpreter")
 E=types.ModuleType("_release_original_branch_controls");E.__file__=str(here/"EXTERNAL_CONTROLS.original.py");exec(compile(raw,E.__file__,"exec"),E.__dict__)
 names=(E.FUNCTION,*E.SELECTORS,*E.CUTPOINTS)
 need(set(S["model_bodies"])==set(names),"exact complete model population")
 before={};after={}
 for n in names:
  before[n]=oldp["definitions"][n].decode();after[n]=newp["definitions"][n].decode()
  need(before[n]==S["model_bodies"][n],"actual original complete model body")
  if n!=E.FUNCTION:need(before[n]==after[n],"unchanged selectors and validator bodies")
 need(after[E.FUNCTION]==S["functions"][E.FUNCTION]["after"]["text"],"actual release postimage")
 result=E.model(before,after);need(result["status"]=="PASS_EXACT_BRANCH_MODEL"and result["case_count"]==56,"all original56 branch controls")
 mutations=[
  ("missing_named_origin","branch named_scope highrank_named_chain(named_s,named_node) corrupt(named_s)","branch named_high highrank_named_chain(named_s,named_node) corrupt(named_s)"),
  ("missing_high_rank","branch named_scope highrank_named_chain(named_s,named_node) corrupt(named_s)","branch named_origin_valid highrank_named_chain(named_s,named_node) corrupt(named_s)"),
  ("zero_depth_accepted","named_valid:bool = compare.gt(named_depth,named_zero)","named_valid:bool = compare.ge(named_depth,named_zero)")
 ]
 rejected=[]
 for name,a,b in mutations:
  body=after[E.FUNCTION];need(body.count(a)==1,"one exact valid mutation");mutant={**after,E.FUNCTION:body.replace(a,b,1)}
  try:E.model(before,mutant)
  except AssertionError as e:need(str(e).startswith("control "),"semantic model rejection");rejected.append(dict(name=name,error_type=type(e).__name__,error=str(e),exact_before=a,exact_after=b))
  else:raise ValueError("routing mutation survived "+name)
 need((here/"EXTERNAL_CONTROLS.original.py").read_bytes()==raw,"original model unchanged")
 return dict(status="PASS_HIGH_HALF_RELEASE_ROUTING_MODEL_ONLY",branch_cases=56,mutants=rejected,
  cutpoints_complete_bodies_unchanged=True,unchanged_success_traces=sum(x["legacy_trace_identical"]for x in result["cases"]),
  original_model=result,complete_body_bindings={n:dict(before=pin(before[n].encode()),after=pin(after[n].encode()))for n in names},
  scope="Only complete release/selectors execute in this model. Legacy validator, full chain validator and previous release are fixed explicit return boundaries; native Owner and wire behavior require separate actual execution.")
