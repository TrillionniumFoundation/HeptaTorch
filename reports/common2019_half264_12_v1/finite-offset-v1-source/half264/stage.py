import ast,hashlib,json,os,sys
from pathlib import Path
P=json.loads(sys.stdin.read());R=Path("/home/qian-qi/heptatorch-1b03-half264-finite-offset-source-v1")
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
D=P["derivation"]
for key,pin in(("source","new"),("upstream","upstream"),("half_driver","half_driver")):assert len(P[key].encode())==D["pins"][pin]["bytes"]and hashlib.sha256(P[key].encode()).hexdigest()==D["pins"][pin]["sha256"]
x=P["upstream"]
for e in D["edits"]:assert x.count(e["before"])==e["count"];x=x.replace(e["before"],e["after"])
assert x==P["source"]
for e in reversed(D["edits"]):assert x.count(e["after"])==e["count"];x=x.replace(e["after"],e["before"])
assert x==P["upstream"]
def body(raw,name):
 n=next(n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name);return "".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
for name in("finite_fields","controls","Inputs"):assert body(P["source"],name)==body(P["upstream"],name)
for name in("census","sources","reference_check"):assert body(P["source"],name)==body(P["half_driver"],name)
ns={"LIMIT":1073741824};nodes=[n for n in ast.parse(P["source"]).body if isinstance(n,ast.FunctionDef)and n.name in("finite_fields","controls")];assert len(nodes)==2
exec(compile(ast.Module(body=nodes,type_ignores=[]),"<exact-original-additional-domain-controls>","exec"),ns);control=ns["controls"]()
state=P["native_outer_status"].get("structuredContent")or json.loads(next(x["text"]for x in P["native_outer_status"]["content"]if x["type"]=="text"))
assert state["job_id"]=="1a27b613cf4-10ced-1e782"and state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["terminal_publication_confirmed"]
os.umask(0o022);R.mkdir(exist_ok=False)
for name,key in(("producer.py","source"),("upstream-bf16-supplement.py","upstream"),("original-half-driver.py","half_driver")):(R/name).write_text(P[key])
(R/"derivation.json").write_text(json.dumps(D,sort_keys=True,indent=2)+"\n");(R/"stage.py").write_text(sys.argv[1]);(R/"authority.json").write_text(json.dumps({"native_outer_status":P["native_outer_status"]},sort_keys=True,indent=2)+"\n")
proof=dict(status="PASS_HALF264_SCOPE_AST_WHOLE_INVERSE_AND_UNCHANGED_ORIGINAL_FUNCTIONS",source=D["pins"]["new"],whole_upstream_inverse_exact=True,unchanged_common_functions=["finite_fields","controls","Inputs"],unchanged_original_Half_functions=["census","sources","reference_check"],field_controls=control,native_executed=False,Torch_executed=False,full_original_Half_replay_executed=False)
(R/"source-admission.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n");print(json.dumps(proof,sort_keys=True))
