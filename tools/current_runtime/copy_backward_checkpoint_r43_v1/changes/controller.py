import sys,json,pathlib,hashlib,os,stat,types,traceback
q=json.load(sys.stdin);O=pathlib.Path(q["output"]);O.mkdir(parents=True,exist_ok=False);watch={}
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def read(p,e=None):
 p=pathlib.Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents));s=p.stat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1;f={k:str(getattr(s,k))for k in F};b=p.read_bytes();assert f=={k:str(getattr(p.stat(),k))for k in F};v={**pin(b),"physical":f}
 if e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")}
 assert str(p)not in watch or watch[str(p)]==v;watch[str(p)]=v;return b
def put(name,b):
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);os.chmod(p,0o600);assert read(p)==b;return{"path":name,**pin(b)}
def members(p):return sorted(x.relative_to(p).as_posix()for x in p.rglob("*")if x.is_file())
report={"schema":"heptatorch.copy-paired-composition.r43.v1","status":"RUNNING","native_executed":False,"runtime_qualified":False}
try:
 old=json.loads(read(q["before_contract"]["path"],q["before_contract"]));new=json.loads(read(q["after_contract"]["path"],q["after_contract"]));B=pathlib.Path(q["before"]);A=pathlib.Path(q["after"]);assert members(B)==members(A)==sorted(old["members"])==sorted(new["members"])
 before={n:read(B/n,e)for n,e in old["members"].items()};after={n:read(A/n,e)for n,e in new["members"].items()};assert len(before)==60
 builder=types.ModuleType("copy_composition_builder");builder.__file__=str(B/"tools/current_runtime/build.py");exec(compile(before["tools/current_runtime/build.py"],builder.__file__,"exec"),builder.__dict__)
 runtime="tools/current_runtime/source/runtime.hepta";mp="tools/current_runtime/source/manifest.json";bp=builder.parse_source(before[runtime]);ap=builder.parse_source(after[runtime]);bd=bp["definitions"];ad=ap["definitions"]
 assert list(ad)[:len(bd)]==list(bd);changed=[n for n in bd if bd[n]!=ad[n]];added=[n for n in ad if n not in bd]
 assert set(changed)=={"command","partial_apply_node","gradient_direct","incoming_describe"}and len(added)==15 and bp["functions"]==3969 and ap["functions"]==3984
 assert bd["incoming_merge_edge"]==ad["incoming_merge_edge"]
 proofs=[]
 for name in changed:proofs.append({"function":name,"before":put("functions/"+name+".before.hepta",bd[name]),"after":put("functions/"+name+".after.hepta",ad[name])})
 news=[{"function":name,"text":put("functions/"+name+".added.hepta",ad[name])}for name in added]
 suffix=b"".join(ad[n]for n in added);assert after[runtime].endswith(suffix);recovered=after[runtime][:-len(suffix)]
 for name in reversed(changed):assert recovered.count(ad[name])==1;recovered=recovered.replace(ad[name],bd[name],1)
 assert recovered==before[runtime];reverse=dict(after);reverse[runtime]=recovered
 beforeman=json.loads(before[mp]);afterman=json.loads(after[mp]);assert [x["path"]for x in beforeman["units"]]==[x["path"]for x in afterman["units"]]
 unitrows=[];oldowners={};newowners={}
 for entry in beforeman["units"]:
  name="tools/current_runtime/source/"+entry["path"];b=before[name];a=after[name];pu=builder.parse_source(b,unit=True);nu=builder.parse_source(a,unit=True);bo=list(pu["definitions"]);ao=list(nu["definitions"]);assert ao[:len(bo)]==bo
  oldowners.update({n:entry["name"]for n in bo});newowners.update({n:entry["name"]for n in ao})
  if b==a:continue
  bb=b"".join(pu["definitions"].values());ab=b"".join(nu["definitions"].values());assert b.endswith(bb)and a.endswith(ab)
  prefix0=b[:-len(bb)];prefix1=a[:-len(ab)];body=b"".join(bd.get(n,nu["definitions"][n])for n in bo);value=prefix0+body;assert value==b;reverse[name]=value
  unitrows.append({"unit":entry["name"],"path":name,"before":pin(b),"after":pin(a),"before_order":bo,"after_order":ao,"prefix_before":put("units/"+entry["name"]+".before.hepta",prefix0),"prefix_after":put("units/"+entry["name"]+".after.hepta",prefix1)})
 assert all(newowners[n]==o for n,o in oldowners.items())
 manifest={"path":mp,"before":put("manifest.before.json",before[mp]),"after":put("manifest.after.json",after[mp])};reverse[mp]=before[mp]
 method=q["method"].encode();client=[n for n in before if n.endswith("/_tensor.py")];assert len(client)==1;client=client[0];assert after[client].count(method)==1
 offset=after[client].index(method);assert after[client][:offset]+after[client][offset+len(method):]==before[client];reverse[client]=before[client];clientmethod=put("Tensor.copy_.py",method)
 other=[n for n in before if before[n]!=after[n]and n not in[runtime,mp,client]and n not in[x["path"]for x in unitrows]]
 assert len(other)==1 and other[0].endswith("CLIENT_INPUTS.json");ci=other[0];clientindex={"path":ci,"before":put("CLIENT_INPUTS.before.json",before[ci]),"after":put("CLIENT_INPUTS.after.json",after[ci])};reverse[ci]=before[ci]
 assert reverse==before
 for path in list(watch):read(path)
 report.update(status="PASS_COMPLETE_PAIRED3969_TO_COPY3984_WHOLE60_INVERSE",before={n:pin(v)for n,v in before.items()},after={n:pin(v)for n,v in after.items()},reverse={n:pin(v)for n,v in reverse.items()},source_files=60,changed_files=[n for n in before if before[n]!=after[n]],whole_function_changes=proofs,new_functions=news,new_function_order=added,unit_prefix_inverses=unitrows,manifest=manifest,client_index=clientindex,client_method={"module":client,"insertion_offset":offset,"text":clientmethod,"before":pin(before[client]),"after":pin(after[client])},all_original_function_bodies_except_four_unchanged=True,all_original_function_order_and_owner_positions_unchanged=True,original_incoming_merge_edge_unchanged=True,all_other_12_client_modules_unchanged=True,before_native=old["native"],after_native=new["native"],all_input_nine_fields_unchanged=True)
except BaseException as error:report.update(status="FAIL",error={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()})
r=put("CONTRACT.json",enc(report));put("controller.py",q["controller"].encode());put("REQUEST.json",enc(q));print(json.dumps({"status":report["status"],"contract":{"path":str(O/"CONTRACT.json"),**{k:r[k]for k in("bytes","sha256")}},"files":len(members(O)),"error":report.get("error")}),flush=True);sys.exit(report["status"]=="FAIL")
