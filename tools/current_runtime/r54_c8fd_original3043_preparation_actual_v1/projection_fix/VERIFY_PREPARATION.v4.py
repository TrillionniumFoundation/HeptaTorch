import ast,copy,hashlib,json,pathlib
root=pathlib.Path("/tmp/heptatorch_sgd_agent_client_factory_v1")
out=root/"original3043_next"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
source=(out/"DERIVE_EXECUTION_PROJECTIONS.v4.py").read_bytes()
inv=json.loads((out/"PROJECTION_FACTORY_WHOLE_INVERSE.v4.json").read_bytes())
assert pin(source)==inv["after"]and source==inv["whole_after_utf8"].encode()
before=inv["whole_before_utf8"];cur=before
for e in inv["edits"]:
 assert cur.count(e["before"])==e["count"];cur=cur.replace(e["before"],e["after"],e["count"])
assert cur.encode()==source
for e in reversed(inv["edits"]):
 assert cur.count(e["after"])==e["count"];cur=cur.replace(e["after"],e["before"],e["count"])
assert cur==before and pin(cur.encode())==inv["before"]
original=(root/"baseline/PREPARE_ORIGINAL3043_C8FD.v1.py").read_bytes()
assert pin(original)=={"bytes":30725,"sha256":"30d6cdfd22469fe0f546c92c1e064b4e0029d017c93cc2c1c9748a66684bb885"}
for s in(source,original):ast.parse(s);compile(s,"<whole-fixed-source>","exec")
scope={"__name__":"_frozen_execution_projection"};exec(compile(source,"<pure-projection>","exec"),scope)
gb=(root/"baseline/ORIGINAL_NO_EFFECTS.py").read_bytes()
assert pin(gb)=={"bytes":2346,"sha256":"54d6a17ddb6eb8eecb42214a22210879580892cd471206210059ac0ecd998ca9"}
g={};exec(compile(gb,"<original-no-effects>","exec"),g)
request=json.loads((out/"EXECUTION_PROJECTION_INPUT.unbound.json").read_bytes())
reads=[]
def denied_read(row):reads.append(row);raise AssertionError("unbound projection attempted read")
results=[]
for label,req in(("ready_false",request),("missing_actual_report",dict(request,ready=True))):
 guard=g["NoEffects"]();failure=None
 with guard:
  try:scope["derive"](denied_read,copy.deepcopy(req))
  except AssertionError as e:failure=str(e)
 assert failure and not reads and not guard.events and not guard.stdout.getvalue()and not guard.stderr.getvalue()
 results.append({"case":label,"rejected_before_io":True,"error":failure})
assert scope["OUTPUT_NAMES"]==("REQUEST.json","COMPLETE_REQUEST_FORWARD_INVERSE.json","LAUNCH.json","COMPLETE_LAUNCH_FORWARD_INVERSE.json","PREFIX_LAUNCH.json","COMPLETE_PREFIX_LAUNCH_INVERSE.json","EXECUTION_DECLARATION.json")
report=dict(status="PASS_LOCAL_COMPLETE_SOURCE_INVERSE_COMPILE_AND_UNBOUND_GATES_ONLY",factory=pin(source),inverse=pin((out/"PROJECTION_FACTORY_WHOLE_INVERSE.v4.json").read_bytes()),whole_inverse_edits=len(inv["edits"]),original30725=pin(original),original30725_executed=False,derive_actual_executed=False,guards=results,read_callbacks=0,side_effect_events=[],H_process_started=False,native_executed=False)
print(json.dumps(report,sort_keys=True,indent=2))
