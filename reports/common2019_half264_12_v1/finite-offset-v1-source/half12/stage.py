import ast,hashlib,json,os,stat,sys
from pathlib import Path
P=json.loads(sys.stdin.read());R=Path("/home/qian-qi/heptatorch-1b03-half12-finite-offset-source-v1")
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
U=Path("/home/qian-qi/heptatorch-1b03-half264-finite-offset-source-v1/producer.py").read_text();assert U==P["upstream"]
D=P["derivation"]
for key in("source","upstream"):assert len(P[key].encode())==D["pins"][key]["bytes"]and hashlib.sha256(P[key].encode()).hexdigest()==D["pins"][key]["sha256"]
x=U
for e in D["edits"]:assert x.count(e["before"])==e["count"];x=x.replace(e["before"],e["after"])
assert x==P["source"]
for e in reversed(D["edits"]):assert x.count(e["after"])==e["count"];x=x.replace(e["after"],e["before"])
assert x==U
source_ast=ast.parse(P["source"]);old_ast=ast.parse(U)
def body(raw,name):
 node=next(n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name);return "".join(raw.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
names=("finite_fields","controls","Inputs","census","sources","reference_check")
for name in names:assert body(U,name)==body(P["source"],name),name
state=P["authority"]["native_outer_status"].get("structuredContent")or json.loads(next(x["text"]for x in P["authority"]["native_outer_status"]["content"]if x["type"]=="text"))
assert state["job_id"]=="1a27b810149-10ced-1e856"and state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]
ns={"LIMIT":1073741824};nodes=[n for n in source_ast.body if isinstance(n,ast.FunctionDef)and n.name in("finite_fields","controls")];exec(compile(ast.Module(body=nodes,type_ignores=[]),"<unchanged-controls>","exec"),ns);control=ns["controls"]()
os.umask(0o022);R.mkdir(exist_ok=False)
for name,key in(("producer.py","source"),("upstream-half264.py","upstream")):(R/name).write_text(P[key])
(R/"stage.py").write_text(sys.argv[1]);(R/"derivation.json").write_text(json.dumps(D,sort_keys=True,indent=2)+"\n");(R/"authority.json").write_text(json.dumps(P["authority"],sort_keys=True,indent=2)+"\n")
proof=dict(status="PASS_HALF12_COMPLETE_SCOPE_SOURCE_INVERSE_AND_ORIGINAL_FUNCTIONS",source=D["pins"]["source"],unchanged_functions=list(names),field_controls=control,complete_original_cases=12,whole_reference_members=375,whole_upstream_inverse_exact=True,original_600_second_complete_gate_reused_only_after_actual_PASS=True,new_complete_Owner_verifier_claimed=False,native_executed=False,Torch_executed=False,additional_physical_replay_executed=False)
(R/"source-admission.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n");print(json.dumps(proof,sort_keys=True))
