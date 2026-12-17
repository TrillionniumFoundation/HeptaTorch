import ast,contextlib,hashlib,json,pathlib,sys,types
R=pathlib.Path("/data/heptatorch-generator59-desktop-r3-v2-failure-capture-v1")
O=pathlib.Path("/data/heptatorch-generator59-fixed-support-objects-v1")
O.mkdir(parents=True,exist_ok=False)
old=pathlib.Path("/data/heptatorch-generator59-desktop-r3-v1")
raw=(old/"source/run.py").read_bytes();assert hashlib.sha256(raw).hexdigest()=="43e1b1391bc1dfadf3e2181dac82b5e01aac8367d493234c9aa284837d8dc3ee"
node=next(n for n in ast.parse(raw).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="CHECKOUT" for t in n.targets))
cfg=ast.literal_eval(node.value)[1];assert cfg["ref"]=="85e80dee5a72ec6d7dfd897b77e09555f8ca73d1"
tree=(R/"fixed-tree-read/runner.stdout").read_bytes();assert len(tree)==4119067 and hashlib.sha256(tree).hexdigest()=="540366f5388cc7c1923bb4305a51d9fee6857780f7f788f6b647e0032415981e"
exact={line[1:] for line in cfg["patterns"].splitlines() if line.startswith("/") and not line.endswith("/") and line!="/*"}
suffix=tuple(line[2:] for line in cfg["patterns"].splitlines() if line.startswith("!*."))
selected={};excluded=0
for line in tree.split(b"\0")[:-1]:
 meta,name=line.split(b"\t",1);mode,kind,blob=meta.decode().split();name=name.decode()
 choose=("/" not in name or name.startswith("tools/")) and not name.endswith(suffix)
 if name in exact or name.startswith("validation/current-generator131-source/"):choose=True
 if choose:
  assert kind=="blob" and mode in ("100644","100755") and name not in selected
  selected[name]=dict(blob=blob,mode=mode)
 else:excluded+=1
assert selected[".gitattributes"]["blob"]=="fc3868a0673c21e4d75bbc7109b4f7ce00198ce1"
assert selected["validation/current-generator131-source/complete.tar.xz"]["blob"]=="16bf6856dabe9cc3ab79f83abff11dd83e9aaaa7"
p=old/"source/basis-process.py";raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
P=types.ModuleType("original_process");P.__file__=str(p);exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),P.__dict__)
git=json.loads((old/"execution-v1/report.json").read_bytes())["actual_git"]["path"]
command=[git,"-C",str(old/"execution-v1/checkouts/support"),"cat-file","--batch-all-objects","--batch-check=%(objectname) %(objecttype) %(objectsize)"]
d=O/"local-objects";d.mkdir();(d/"request.json").write_text(json.dumps(dict(argv=command,cwd=str(O),timeout_seconds=180),sort_keys=True,indent=2)+"\n")
class Quiet:
 def write(self,value):return len(value)
 def flush(self):pass
with contextlib.redirect_stdout(Quiet()):receipt=P.execute(command,d,180,cwd=O,mirror_stderr=False)
assert receipt["exit_code"]==0 and receipt["stderr_bytes"]==0 and not receipt["forced_cleanup"] and not receipt["cleanup_errors"] and not receipt["terminated_process_groups"]
objects={}
for line in (d/"runner.stdout").read_text().splitlines():
 oid,kind,size=line.split();assert oid not in objects;objects[oid]=dict(kind=kind,bytes=int(size))
missing={}
for name,row in selected.items():
 if row["blob"] in objects:
  item=objects[row["blob"]];assert item["kind"]=="blob";row["local_bytes"]=item["bytes"]
 else:missing.setdefault(row["blob"],[]).append(name)
result=dict(schema="heptatorch.fixed-support-original-sparse-selection.v1",status="PASS_READ_ONLY_ORIGINAL_TREE_AND_LOCAL_OBJECT_INVENTORY",config=cfg,whole_tree_bytes=len(tree),whole_tree_sha256=hashlib.sha256(tree).hexdigest(),whole_tree_entries=30964,selected=selected,selected_count=len(selected),excluded_count=excluded,missing=missing,missing_unique=len(missing),local_selected=sum("local_bytes" in row for row in selected.values()),network_execution=False)
(O/"selection.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:result[k] for k in ("status","selected_count","excluded_count","missing_unique","local_selected","network_execution")},sort_keys=True))
