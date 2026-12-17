import ast,base64,hashlib,json,pathlib,sys,types
payload=json.loads(sys.stdin.read());R=pathlib.Path("/data/heptatorch-generator59-desktop-r3-v4")
R.mkdir(parents=True,exist_ok=False);source=R/"source";source.mkdir();out=R/"source-preflight";out.mkdir()
sha=lambda raw:hashlib.sha256(raw).hexdigest()
for row in payload["files"]:
 raw=row["content"].encode();assert len(raw)==row["bytes"] and sha(raw)==row["sha256"]
 p=source/row["name"];p.write_bytes(raw);p.chmod(row["mode"])
(R/"basis-v3-run.py").write_text(payload["basis_v3"]);(R/"whole-v3-inverse.json").write_text(json.dumps(payload["inverse"],sort_keys=True,indent=2)+"\n")
derived=(source/"run.py").read_text();original=derived
for edit in reversed(payload["inverse"]["counted_replacements"]):
 assert original.count(edit["after"])==edit["count"]==1;original=original.replace(edit["after"],edit["before"])
assert original==payload["basis_v3"] and sha(original.encode())==payload["inverse"]["parent_source"]["sha256"]
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
attempts={"process":0,"Torch":0}
def audit(event,args):
 if event in {"subprocess.Popen","os.system","os.exec","os.fork","os.forkpty","os.posix_spawn","os.posix_spawnp"}:
  attempts["process"]+=1;raise RuntimeError("transport source preflight is entirely process-free")
 if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):
  attempts["Torch"]+=1;raise RuntimeError("transport source preflight forbids Torch")
sys.addaudithook(audit)
p=source/"run.py";raw=p.read_bytes();assert sha(raw)=="5e1d1c157bfdf8a98ad3bbfad6cab666424efaf36326d436644645716832d2cd"
M=types.ModuleType("fixed_object_transport_v4");M.__file__=str(p);exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),M.__dict__)
own=M.own("f147c63b32fed14f2875825ad64f1917c57b0611ff05d8405e52acbe6484cc61")
prior,V,O,P,old,oldfailed,oldsources,inverse,v2sources,failed=M.second_failure(pathlib.Path("/data/heptatorch-generator59-desktop-r3-v2"),out)
treepath=pathlib.Path("/data/heptatorch-generator59-desktop-r3-v2-failure-capture-v1/fixed-tree-read/runner.stdout")
tree_raw=treepath.read_bytes();assert len(tree_raw)==4119067 and sha(tree_raw)=="540366f5388cc7c1923bb4305a51d9fee6857780f7f788f6b647e0032415981e"
tree=M.parse_tree(tree_raw);assert len(tree)==30964
cfg=O.CHECKOUT[1];selected=M.selected_members(tree,cfg["patterns"])
D=pathlib.Path("/data/heptatorch-generator59-fixed-support-objects-v1/local-objects")
receipt=json.loads((D/"runner.json").read_bytes());request=json.loads((D/"request.json").read_bytes())
assert receipt["pid"]==3197976 and receipt["exit_code"]==0 and receipt["argv"]==request["argv"] and not receipt["forced_cleanup"] and not receipt["cleanup_errors"] and not receipt["terminated_process_groups"] and not receipt["running_descendants_after_cleanup"]
raw=(D/"runner.stdout").read_bytes();err=(D/"runner.stderr").read_bytes()
assert receipt["stdout_EOF"] and receipt["stderr_EOF"] and len(raw)==receipt["stdout_bytes"]==220708 and len(err)==receipt["stderr_bytes"]==80
assert sha(raw)==receipt["stdout_sha256"]=="b5d563193aa9d3558a6f7b0880a25277929905744d71810a8a26a851ae019135"
assert sha(err)==receipt["stderr_sha256"]=="e9c1e943ba36926d8826ec0e39b9c3ed51ed7e2e7378647493a6f81ccb4c7e01"
assert err==b"warning: This repository uses promisor remotes. Some objects may not be loaded.\n"
local={}
for line in raw.decode().splitlines():
 oid,kind,size=line.split();assert oid not in local;local[oid]=dict(kind=kind,bytes=int(size))
missing={}
for name,row in selected.items():
 if row["blob"] not in local:missing.setdefault(row["blob"],[]).append(name)
 else:assert local[row["blob"]]["kind"]=="blob"
for path in sorted(D.iterdir()):
 body,pin=M.identity(path);(out/("original-inventory-"+path.name)).write_bytes(body)
result=dict(schema="heptatorch.workspace32.object-v4-complete-source-preflight.v1",status="PASS_COMPLETE_V4_SOURCE_INVERSE_TWO_FAILURES_AND_ORIGINAL_FIXED_TREE",source_inputs=own,source_inverse=payload["inverse"],first_original_CI_inverse=inverse,second_failure=failed,original_fixed_support_config=cfg,whole_tree=dict(bytes=len(tree_raw),sha256=sha(tree_raw),entries=len(tree)),selected=selected,selected_files=len(selected),missing=missing,missing_unique=len(missing),original_local_Git_process=receipt,original_diagnostic_outer_failed=True,exact_complete_original_Git_warning_retained=True,attempts=attempts,native_executed=False,Torch_executed=False,Git_network_executed=False,original59_qualified_here=False,original131_qualified=False)
M.save(out/"report.json",result)
assert M.own("f147c63b32fed14f2875825ad64f1917c57b0611ff05d8405e52acbe6484cc61")==own
print(json.dumps(dict(status=result["status"],second_failed_files=failed["files"],selected_files=len(selected),missing_unique=len(missing),attempts=attempts,output=str(out)),sort_keys=True))
