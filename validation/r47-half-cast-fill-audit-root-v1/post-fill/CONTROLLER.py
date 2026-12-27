import pathlib,json,hashlib,lzma,re,types,sys
q=json.loads(sys.argv[1])
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p):
 b=pathlib.Path(p["path"]).read_bytes();assert pin(b)=={k:p[k]for k in ("bytes","sha256")};return b
runtime=read(q["runtime"]).decode();model=read(q["model"]);previous=json.loads(read(q["report"]));spec=previous["inputs"]["spec"]
fs={m[1]:m[0]for m in re.finditer(r"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",runtime,re.M|re.S)}
assert len(fs)==4453
for f in spec["functions"]:
 assert fs[f["name"]]==f["before"];fs[f["name"]]=f["after"]
a=spec["added_function"];assert a["name"]not in fs;fs[a["name"]]=a["whole_utf8"]
M=types.ModuleType("_exact_postfill");exec(compile(model,q["model"]["path"],"exec"),M.__dict__)
out={"schema":"r47.half-cast-audit.post-fill-model.v1","inputs":q,"cases":[],"native_executed":False,"compiler_executed":False}
for c in previous["inputs"]["cases"]:
 raw=lzma.decompress(read(c["raw_file"]));vm=M.VM(fs,raw);result=vm.call("u1524_rankn_fill_tensor",[1,c["node"],16384,1]);assert result==1
 after=bytes(vm.memory);expected=next(r["after"]for r in previous["controls"]if r["label"]==str(c["id"])+" complete fill storage and version");assert pin(after)==expected
 states=[]
 for name,want,args in [("so_audit",0,[1]),("normalization_cast_graph_r46_v1",2,[1,c["node"]])]:
  v=M.VM(fs,after);got=v.call(name,args);assert got==want and bytes(v.memory)==after,(c["id"],name,got)
  states.append({"function":name,"result":got,"steps":v.steps,"reads":v.reads,"calls":v.calls,"full_memory_unchanged":True})
 out["cases"].append({"id":c["id"],"before":pin(raw),"after":pin(after),"fill_return":result,"checks":states})
out["status"]="PASS_PRIVATE_MODEL_POST_FILL_AUDIT_AND_GRAPH_ONLY"
root=pathlib.Path(q["output"]);root.mkdir(parents=True,exist_ok=False)
raw=(json.dumps(out,sort_keys=True,indent=2)+"\n").encode();(root/"REPORT.json").write_bytes(raw);(root/"CONTROLLER.py").write_text(sys.orig_argv[-2])
print(json.dumps({"status":out["status"],"cases":[{"id":x["id"],"audit":x["checks"][0]["result"],"graph":x["checks"][1]["result"]}for x in out["cases"]],"report":{"path":str(root/"REPORT.json"),**pin(raw)},"controller":{"path":str(root/"CONTROLLER.py"),**pin((root/"CONTROLLER.py").read_bytes())}}))
