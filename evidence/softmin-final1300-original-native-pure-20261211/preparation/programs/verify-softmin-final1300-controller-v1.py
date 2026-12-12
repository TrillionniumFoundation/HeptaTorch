#!/usr/bin/env python3
"""Static controller inverse and unchanged actual budgets, without numerical execution."""
import ast,hashlib,json,sys
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");C=B/"continuation-inputs"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,"isolated")
p=C/"run-softmin-final1300-original-native-and-pure-v1.py";raw=p.read_bytes()
dpath=C/"run-softmin-final1300-original-native-and-pure-v1-derivation.json";draw=dpath.read_bytes()
need(sha(raw)=="da316d7d5825195b1181b425f3b1229412d757ecc52cb8245e6fdcd4a8f5d783" and sha(draw)=="5f7c594906e460122b60bea5301325c7be25d75528aa8d20f4799819c425a3c6","entire controller/derivation")
d=json.loads(draw);before=Path(d["original_path"]).read_bytes()
need(sha(before)==d["original_sha256"] and sha(raw)==d["candidate_sha256"],"whole endpoints")
forward=before.decode();reverse=raw.decode()
for e in d["edits"]:
 need(forward.count(e["before"])==e["count"],"forward count")
 forward=forward.replace(e["before"],e["after"])
for e in reversed(d["edits"]):
 need(reverse.count(e["after"])==e["count"],"inverse count")
 reverse=reverse.replace(e["after"],e["before"])
need(forward.encode()==raw and reverse.encode()==before,"whole original controller inverse")
compile(raw,str(p),"exec",dont_inherit=True,optimize=0)
a,b=ast.parse(before),ast.parse(raw)
for name in ("stage","actual_authority","sha","need","dump"):
 x=next(n for n in a.body if isinstance(n,ast.FunctionDef) and n.name==name)
 y=next(n for n in b.body if isinstance(n,ast.FunctionDef) and n.name==name)
 need(ast.get_source_segment(before.decode(),x)==ast.get_source_segment(raw.decode(),y),"entire original helper "+name)
def stages(tree):
 return [(ast.literal_eval(n.args[1]),ast.literal_eval(n.args[3])) for n in ast.walk(tree) if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=="stage"]
need(stages(a)==stages(b)==[("all-native-gates",10800),("complete-physical-and-numeric-replay",7200)],"original stage budgets")
q=Path("/home/qq/.local/state/hepta-runtime-mac-worker/jobs/1a266853781-10ced-a658/request.json").read_bytes()
need(sha(q)=="9a2f794ce764bcc16a40868a82a03be1c4153c135b74a5998adf53d7db5e1711","actual old request")
r=json.loads(q);need(r["timeout_seconds"]==21600 and r["executable"]=="/bin/sh" and r["env"]=={},"actual outer budget")
result=dict(status="PASS_FINAL1300_COMPLETE_CONTROLLER_INVERSE_STATIC_ONLY",runner_sha256=sha(raw),derivation_sha256=sha(draw),original_runner_sha256=sha(before),edits=len(d["edits"]),whole_controller_inverse=True,original_helpers_unchanged=True,producer_budget_seconds=10800,pure_budget_seconds=7200,outer_budget_seconds=21600,original_outer_request_sha256=sha(q),native_executed=False,Torch_executed=False,source_profile_admission_executed=False)
out=B/"softmin-final1300-qualification-draft-v1/controller-static-v1";out.mkdir(parents=True,exist_ok=False)
(out/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True),flush=True)
