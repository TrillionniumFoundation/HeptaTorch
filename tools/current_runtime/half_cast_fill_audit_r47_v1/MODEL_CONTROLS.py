import pathlib,json,hashlib,re,sys,lzma,types,traceback
q=json.loads(sys.argv[1])
def read(p):
 b=pathlib.Path(p["path"]).read_bytes();assert len(b)==p["bytes"] and hashlib.sha256(b).hexdigest()==p["sha256"];return b
runtime=read(q["runtime"]).decode();source=read(q["model"]).decode()
old='    elif op=="int.add.wrap":v=(a[0]+a[1])&MASK\n'
new='''    elif op=="buffer.len":need(len(a)==1 and a[0]==1 and typ=="usize","exact whole modeled state buffer");v=len(self.memory)
    elif op=="int.add.checked":v=a[0]+a[1];need(0<=v<=MASK,"checked add overflow")
    elif op=="int.sub.checked":v=a[0]-a[1];need(0<=v<=MASK,"checked sub overflow")
    elif op=="int.mul.checked":v=a[0]*a[1];need(0<=v<=MASK,"checked mul overflow")
'''+old
assert source.count(old)==1;adapted=source.replace(old,new,1)
cast_old='(("u64","usize"),("u8","u64"))'
cast_new='(("u64","usize"),("u8","u64"),("usize","u64"),("u64","u8"))'
assert adapted.count(cast_old)==1;adapted=adapted.replace(cast_old,cast_new,1)
effect_anchor='    m=re.fullmatch(r"(\\w+):(\\w+) = ([\\w.]+)\\(([^)]*)\\)(?: (.*))?",line);need(m is not None,"instruction syntax "+line)\n'
effect_body='''    if line.startswith("_ = buffer."):
     em=re.fullmatch(r"_ = buffer\\.(store|fill_range)\\(([^)]*)\\)",line);need(em is not None,"modeled exact byte write")
     aa=em[2];a=take(aa);names=split(aa);need(a[0]==1 and types[names[0]]=="mutbuf","whole state write buffer")
     if em[1]=="store":
      need(len(a)==3 and types[names[1]]=="usize" and types[names[2]]=="u8","byte store signature")
      need(0<=a[1]<len(self.memory) and 0<=a[2]<=255,"byte store bounds");self.memory[a[1]]=a[2]
     else:
      need(len(a)==4 and types[names[1]]=="usize" and types[names[2]]=="usize" and types[names[3]]=="u8","byte fill signature")
      need(0<=a[1]<=len(self.memory) and 0<=a[2]<=len(self.memory)-a[1] and 0<=a[3]<=255,"byte fill bounds");self.memory[a[1]:a[1]+a[2]]=bytes([a[3]])*a[2]
     continue
'''+effect_anchor

multi_body='''    multi=re.fullmatch(r"(\\w+:\\w+(?:,\\w+:\\w+)+) = call\\(([^)]*)\\) (.*)",line)
    if multi:
     decl=[x.split(":")for x in multi[1].split(",")];result=self.call(json.loads(multi[3])["function"],take(multi[2]))
     need(isinstance(result,tuple) and len(result)==len(decl),"exact multiple result arity")
     for (dest,typ),value in zip(decl,result):
      need(dest not in env and typ in("u8","u64","usize","bool"),"exact multi declaration")
      need((type(value)is bool) if typ=="bool" else (type(value)is int and 0<=value<(1<<{"u8":8,"u64":64,"usize":64}[typ])),"multi result type")
      env[dest]=value;types[dest]=typ
     continue
'''
effect_body=effect_body.replace(effect_anchor,multi_body+effect_anchor,1)
ret_old='v=take(m[1]);need(len(v)==1,"single u64 return");return v[0]'
ret_new='v=take(m[1]);decl=re.search(r" -> \\(([^)]*)\\)",self.functions[name])[1].split(",");need(len(v)==len(decl),"exact declared return arity");return v[0] if len(v)==1 else tuple(v)'
assert adapted.count(ret_old)==1;adapted=adapted.replace(ret_old,ret_new,1)
assert adapted.count(effect_anchor)==1;adapted=adapted.replace(effect_anchor,effect_body,1)

M=types.ModuleType("_root_exact_raw_model");exec(compile(adapted,"<root exact checked-arithmetic model>","exec"),M.__dict__)
functions={m[1]:m[0] for m in re.finditer(r"^fn (\w+)\([^\n]*\) -> \([^\n]*\) effects\([^\n]*\) entry\([^\n]*\)\n.*?^end\n",runtime,re.M|re.S)};assert len(functions)==4453

spec=q["spec"];original=dict(functions);candidate=dict(functions);applied=runtime
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
for f in spec["functions"]:
 assert original[f["name"]]==f["before"] and pin(f["before"].encode())==f["before_pin"] and pin(f["after"].encode())==f["after_pin"]
 t=f["before"]
 for e in f["edits"]:assert t.count(e["before"])==1;t=t.replace(e["before"],e["after"],1)
 assert t==f["after"]
 for e in reversed(f["edits"]):assert t.count(e["after"])==1;t=t.replace(e["after"],e["before"],1)
 assert t==f["before"] and applied.count(f["before"])==1
 candidate[f["name"]]=f["after"];applied=applied.replace(f["before"],f["after"],1)
a=spec["added_function"];assert a["name"] not in original and pin(a["whole_utf8"].encode())=={k:a[k]for k in("bytes","sha256")}
candidate[a["name"]]=a["whole_utf8"];applied+=a["whole_utf8"]
assert len(candidate)==4454 and len([n for n in original if candidate[n]==original[n]])==4451
inverse=applied[:-len(a["whole_utf8"])]
for f in reversed(spec["functions"]):assert inverse.count(f["after"])==1;inverse=inverse.replace(f["after"],f["before"],1)
assert inverse==runtime
builder_raw=read(q["builder"]);B=types.ModuleType("_original_builder");B.__file__=q["builder"]["path"];exec(compile(builder_raw,q["builder"]["path"],"exec"),B.__dict__)
before_parse=B.parse_source(runtime.encode());after_parse=B.parse_source(applied.encode())
assert after_parse["functions"]==before_parse["functions"]+1
out={"schema":"r47.half-cast-audit.raw-owner-controls.v1","inputs":q,"runtime_before":pin(runtime.encode()),"runtime_candidate":pin(applied.encode()),"whole_runtime_inverse":True,"unchanged4451_functions":True,"builder":q["builder"],"counts_before":{k:before_parse[k]for k in("functions","blocks","instructions")},"counts_after":{k:after_parse[k]for k in("functions","blocks","instructions")},"controls":[],"native_executed":False,"compiler_executed":False,"qualification":None}
used=set()
def execute(label,fs,raw,target,args,expect,changes=None,expected_bytes=None):
 v=M.VM(fs,raw)
 if changes:
  for where,value in changes:v.word(where,value)
 snapshot=bytes(v.memory);r=v.call(target,args)
 assert r==expect,(label,target,expect,r)
 if expected_bytes is not None:assert bytes(v.memory)==expected_bytes,(label,"complete modeled write effect")
 else:
  if bytes(v.memory)!=snapshot:
   assert changes and target==spec["added_function"]["name"],(label,"unexpected write outside malformed-input control")
   reference=M.VM(original,snapshot);prior_valid=reference.call("rankn_previous_valid",[1,args[1]])
   assert prior_valid==0,(label,"original validity must reject")
   assert bytes(v.memory)==bytes(reference.memory),(label,"must preserve exact original invalid-state effect")
   used.update(reference.calls)
  else:assert bytes(v.memory)==snapshot
 used.update(v.calls)
 row={"label":label,"target":target,"arguments":args,"expected":expect,"result":r,"steps":v.steps,"reads":v.reads,"calls":v.calls,"before":pin(snapshot),"after":pin(bytes(v.memory))}
 out["controls"].append(row);return v
for c in q["cases"]:
 raw=lzma.decompress(read(c["raw_file"]));assert pin(raw)=={"bytes":c["record"]["length"],"sha256":c["record"]["sha256"]}
 census=json.loads(read(c["census_file"]));v=M.VM(original,raw)
 tables={}
 for kind in range(1,9):
  rows={}
  for index in range(1,v.slots+1):
   at=128+((kind-1)*v.slots+index-1)*64;words=[v.get(at+i*8,True)for i in range(8)]
   if words[1]==1:rows[str((words[0]<<32)|(kind<<24)|index)]=words
  tables[str(kind)]=rows
 nodes={}
 for node in range(1,v.end):
  p=v.node_pointer(node);words=[v.get(p+i*8)for i in range(84)]
  if words[38]==1:nodes[str(node)]=words
 assert tables==census["all_eight_live_tables"] and nodes==census["all_live_descriptors84"]
 node=c["node"];p=v.node_pointer(node);tag=str(c["id"])
 execute(tag+" original full audit rejection",original,raw,"so_audit",[1],9)
 execute(tag+" candidate full audit",candidate,raw,"so_audit",[1],0)
 execute(tag+" candidate no-grad fill admission",candidate,raw,"native_f32_nograd_fill_admit_v1",[1,node,1],1)
 execute(tag+" exact cast scope",candidate,raw,a["name"],[1,node],1)
 dtype=v.get(p+576);assert dtype in(6,13)
 width=2 if dtype==6 else 4;count=v.get(p+8);assert count==6
 storage=v.get(p+216);sr=128+(v.slots+(storage&16777215)-1)*64
 data=v.pool_base+v.get(sr+16,True)+v.get(p+232);payload=(16384).to_bytes(width,"little")*count
 version=v.get(p+224);vr=128+(2*v.slots+(version&16777215)-1)*64
 old_version=v.get(vr+16,True);assert old_version==0
 expected=bytearray(raw);expected[data:data+len(payload)]=payload;version_at=139264+vr+16;expected[version_at:version_at+8]=(old_version+1).to_bytes(8,"little")
 execute(tag+" complete fill storage and version",candidate,raw,"u1524_rankn_fill_tensor",[1,node,16384,1],1,expected_bytes=bytes(expected))
 negative=[("rank",0,5),("dtype",576,0),("requires",32,0),("kind",40,42),("view",664,1),("live",304,0),("self-parent",48,node),("handle-generation",192,v.get(p+192)+(1<<32)),("storage-generation",216,storage+(1<<32)),("version-generation",224,version+(1<<32)),("length",8,7),("shape",96,7),("stride",128,2),("offset",232,1),("public-count",208,v.get(p+208)+1)]
 for label,off,value in negative:execute(tag+" reject "+label,candidate,raw,a["name"],[1,node],0,changes=[(p+off,value)])
 if dtype==13:
  seeds=[int(n)for n,w in nodes.items()if w[72]==13 and w[4]==0 and w[5]==0];assert len(seeds)==1
  sn=seeds[0];sp=v.node_pointer(sn)
  execute(tag+" existing untracked complex-half seed",candidate,raw,a["name"],[1,sn],1)
  for label,off,value in [("rank",0,5),("dtype",576,6),("requires",32,1),("kind",40,64162),("view",664,1),("storage-generation",216,v.get(sp+216)+(1<<32)),("unaligned-offset",232,1)]:
   execute(tag+" seed reject "+label,candidate,raw,a["name"],[1,sn],0,changes=[(sp+off,value)])
out["source_scope"]={"derived":spec["scope"]["derived"],"untracked_complex_half_leaf":spec["scope"]["untracked_complex_half_leaf"]}
out["executed_helper_bodies"]={n:pin(candidate[n].encode())for n in sorted(used)}
out["model_original"]=pin(source.encode());out["model_adapted"]=pin(adapted.encode());out["status"]="PASS_COMPLETE_RAW_MODEL_CONTROLS_ONLY"
root=pathlib.Path(q["output_root"]);root.mkdir(parents=True,exist_ok=False)
files={"SPEC.json":json.dumps(spec,sort_keys=True,indent=2)+"\n","SOURCE_MODEL.original.py":source,"SOURCE_MODEL.extended.py":adapted,"MODEL_CONTROLS.py":sys.orig_argv[-2],"REPORT.json":json.dumps(out,sort_keys=True,indent=2)+"\n"}
ledger={}
for name,text in files.items():
 p=root/name;b=text.encode();p.write_bytes(b);ledger[name]={"path":str(p),**pin(b)}
print(json.dumps({"files":ledger,"controls":len(out["controls"]),"status":out["status"],"counts_before":out["counts_before"],"counts_after":out["counts_after"],"helper_count":len(used)},separators=(",",":")))
