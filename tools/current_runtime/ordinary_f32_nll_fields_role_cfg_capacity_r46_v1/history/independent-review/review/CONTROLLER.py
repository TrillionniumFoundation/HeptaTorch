import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)


import re,collections
q=json.load(sys.stdin);R=Path(q["output"]);R.mkdir(parents=True,exist_ok=False)
put(R/"CONTROLLER.py",q["program"].encode());put(R/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def j(e):return json.loads(read(e["path"],e))
def module(e,name):
 b=read(e["path"],e);m=types.ModuleType(name);m.__file__=e["path"]
 exec(compile(b,e["path"],"exec"),m.__dict__);return m
def tree(S):
 C=Path(S["candidate"]);T=Path(S["client14"])
 a={r:read(C/r,p)for r,p in S["after"].items()};c={r:read(T/r,p)for r,p in S["client_after"].items()}
 assert len(a)==82 and len(c)==14
 assert {p.relative_to(C).as_posix()for p in C.rglob("*")if p.is_file()}==set(a)
 assert {p.relative_to(T).as_posix()for p in T.rglob("*")if p.is_file()}==set(c)
 return a,c
H=j(q["handoff"]);Q=j(H["source_admission_request"]);S=j(H["source"]);D=j(H["derivation"]);K=j(H["cold"])
PS=j(Q["parent"]["source"]);PK=j(Q["parent"]["cold"]);PD=j(Q["transform"]["derivation"]);E=j(Q["transform"]["proof"]);PR=j(Q["transform"]["report"])
assert H["status"]=="PASS_SOURCE_AND_COLD65_ONLY" and not H["behavior_qualification_inherited"]
assert S["status"]=="PASS_SOURCE_ONLY" and not S["behavior_qualified"] and S["functions"]==4370 and PS["functions"]==4368
assert S["parent_source"]==Q["parent"]["source"] and D["parent"]==Q["parent"] and D["transform"]==Q["transform"]
old,oldclient=tree(PS);new,newclient=tree(S);assert newclient==oldclient and S["client_after"]==PS["client_after"]==S["client_before"]
RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json";BR="tools/current_runtime/build.py";PX="tools/current_runtime/source/"
assert new[BR]==old[BR]
M=module(dict(path=str(Path(PS["candidate"])/BR),**PS["after"][BR]),"independent_frozen_builder")
assert M.LIMITS==PS["limits"]==S["limits"]==Q["limits"]==q["limits"]
def parse(S,files):
 mf=json.loads(files[MR]);raw,units,summary=M.check_sources(mf,Path(S["candidate"])/PX,read)
 assert raw==files[RR] and summary==S["source_summary"]
 p=M.parse_source(raw);owners={};by={}
 for entry,b,u in units:
  by[entry["name"]]=(entry,b,u)
  if entry["name"]not in M.SUPPORT:
   for n in u["definitions"]:assert n not in owners;owners[n]=entry["name"]
 return mf,p,owners,by,summary
om,op,oo,ou,osummary=parse(PS,old);nm,np,no,nu,nsummary=parse(S,new)
assert len(op["definitions"])==4368 and len(np["definitions"])==4370 and len(ou)==len(nu)==64
changed=set(D["functions"]);added=set(D["new_functions"])
assert len(changed)==5 and added=={"nll_saved_constant_fields32_r46_v1","nll_saved_role_metadata32_r46_v1"}
assert set(np["definitions"])==set(op["definitions"])|added
for n,b in op["definitions"].items():
 assert np["signatures"][n]==op["signatures"][n] and no[n]==oo[n]
 if n not in changed:assert np["definitions"][n]==b and np["calls"][n]==op["calls"][n]
for n in added:assert no[n]=="layernorm_interface_r46_v1"
actual_changed={n for n in op["definitions"]if op["definitions"][n]!=np["definitions"][n]};assert actual_changed==changed
for n,row in D["functions"].items():
 assert row["owner"]==oo[n] and read(row["before"]["path"],row["before"])==op["definitions"][n] and read(row["after"]["path"],row["after"])==np["definitions"][n]
 assert H["whole_functions"][n]==row
for n,row in D["new_functions"].items():assert row["owner"]==no[n]and read(row["path"],row)==np["definitions"][n]
assert D["module_edges_before"]==D["module_edges_after"]==osummary["module_dependencies"]==nsummary["module_dependencies"]
assert S["changed_units"]==["layernorm_interface_r46_v1","scan3920v1_15"]
external=0
for name,(entry,b,p)in nu.items():
 oe,ob,prior=ou[name]
 assert p["imports"]==prior["imports"] and all(p["signatures"][n]==v for n,v in prior["signatures"].items())
 assert p["exports"]==prior["exports"]+[n for n in D["new_functions"]if no[n]==name]
 if name not in S["changed_units"]:assert b==ob
 for body in p["definitions"].values():external+=sum(t.decode()in p["imports"]for t in M.CALL.findall(body))
assert external==S["external_calls_after"]==K["external_calls"]==H["external_calls"]==24143
inverse=dict(new)
for n in reversed(list(D["new_functions"])):
 b=np["definitions"][n];ur=PX+ou[no[n]][0]["path"]
 for r in (RR,ur):assert inverse[r].endswith(b)and inverse[r].count(b)==1;inverse[r]=inverse[r][:-len(b)]
for r,change in D["export_header_delta"].items():
 assert inverse[r].count(change["after"].encode())==1
 inverse[r]=inverse[r].replace(change["after"].encode(),change["before"].encode(),1)
for n in changed:
 before=op["definitions"][n];after=np["definitions"][n];ur=PX+ou[oo[n]][0]["path"]
 for r in (RR,ur):assert inverse[r].count(after)==1;inverse[r]=inverse[r].replace(after,before,1)
im=copy.deepcopy(nm);im["name"]=om["name"];im["runtime"]=om["runtime"];im["units"]=om["units"];im.pop("expected_native_sha256",None)
if "expected_native_sha256"in om:im["expected_native_sha256"]=om["expected_native_sha256"]
inverse[MR]=enc(im);assert inverse==old
assert set(D["inverse82"])==set(old)and set(D["inverse14"])==set(oldclient)
for r,b in old.items():assert read(D["inverse82"][r]["path"],D["inverse82"][r])==b
for r,b in oldclient.items():assert read(D["inverse14"][r]["path"],D["inverse14"][r])==b
roundtrip=dict(inverse)
for n in changed:
 ur=PX+ou[oo[n]][0]["path"]
 for r in (RR,ur):roundtrip[r]=roundtrip[r].replace(op["definitions"][n],np["definitions"][n],1)
for r,change in D["export_header_delta"].items():roundtrip[r]=roundtrip[r].replace(change["before"].encode(),change["after"].encode(),1)
for n in D["new_functions"]:
 ur=PX+ou[no[n]][0]["path"]
 for r in (RR,ur):roundtrip[r]+=np["definitions"][n]
roundtrip[MR]=new[MR];assert roundtrip==new
mods={n:module(e,"independent_"+n)for n,e in Q["transform"]["modules"].items()}
G=module(Q["transform"]["module"],"independent_composed_effects")
for n,e in PD["module_originals"].items():assert read(e["path"],e)==read(Q["transform"]["modules"][n]["path"],Q["transform"]["modules"][n])
for e in PD["independent_handoffs"].values():read(e["path"],e)
before={n:op["definitions"][n].decode()for n in changed}
root=j(Q["transform"]["root_proof"]);rootbefore=read(root["before"]["path"],root["before"]);rootafter=read(root["after"]["path"],root["after"])
assert before[G.ROOT].encode()==rootbefore and np["definitions"][G.ROOT]==rootafter
produced,newhelpers,recomputed,stats=G.produce(before,mods["fields"],mods["role"],mods["cfg"],rootafter.decode())
assert enc(recomputed)==read(Q["transform"]["proof"]["path"],Q["transform"]["proof"])==read(D["proof"]["path"],D["proof"])
assert stats==PD["stats"]==PR["cfg_stats"]==H["transform_proof"]["cfg_stats"]
assert produced=={n:np["definitions"][n].decode()for n in changed}
assert newhelpers=={n:np["definitions"][n].decode()for n in added}
rootmod=module(root["transform"],"independent_original_pure");rproof=rootmod.verify_pair(rootbefore.decode(),rootafter.decode())
assert enc(rproof)==read(root["proof"]["path"],root["proof"])
for k in ("delta","inverse","original_scope","valid_f32_definition"):read(root[k]["path"],root[k])
for n,row in PD["functions"].items():
 assert row["whole_before"]==before[n]and row["whole_after"]==produced[n]
 assert read(row["before"]["path"],row["before"]).decode()==before[n]and read(row["after"]["path"],row["after"]).decode()==produced[n]
cfg=mods["cfg"];fields=mods["fields"];role=mods["role"]
stages=recomputed["stages"];assert stages["original"]==before and stages["final"]==produced and stages["new_helpers_after_cfg"]==newhelpers
pathproof=recomputed["role_subgraph"];assert len(pathproof["all8_complete_symbolic_paths_equal"])==8 and not fields.Model().checked
assert len(pathproof["before_paths_with_block_trails"])==len(pathproof["after_paths_with_block_trails"])==8
for name,p in recomputed["whole_cfg"].items():
 seq=[p[k]for k in ("forwarding","constant_parameters","pure_constant_cleanup","liveness1","terminal_blocks","liveness2")]
 start=stages["after_role"].get(name,stages["new_helpers_before_cfg"].get(name));end=produced.get(name,newhelpers.get(name))
 assert seq[0]["whole_before"]==start and seq[-1]["whole_after"]==end
 cur=end
 for step in reversed(seq):assert step["whole_after"]==cur;cur=step["whole_before"]
 assert cur==start
 for step0,step1 in zip(seq,seq[1:]):assert step0["whole_after"]==step1["whole_before"]
table_audit={}
for name,p in recomputed["fixed_fields"]["functions"].items():
 count=p["count"];assert count in (6,8,19)
 words=p["packed_words"];actual=[]
 for i in range(count):
  group=i//5;lane=i%5;shift=12*lane;assert 0<=group<=3 and shift in (0,12,24,36,48)
  pair=(words[group]>>shift)&4095;actual.append([(pair&127)*8,pair>>7])
 assert actual==p["decoded_complete_table"]
 which={6:"owner",8:"metadata",19:"private"}[count];assert actual==fields.TABLES[which]
 assert len(p["new_total_checked_operations"])==4*count
 if count==19:assert p["new_total_checked_operations"]==p["original_total_checked_operations"]
 else:assert p["original_total_checked_operations"]==[]
 for rec in p["new_total_checked_operations"]:
  x,y=rec["operands"];assert rec["op"]in ("int.div.checked","int.rem.checked","int.shr.checked")
  if rec["op"]=="int.div.checked":assert y==5 and rec["result"]==x//y
  elif rec["op"]=="int.rem.checked":assert y==5 and rec["result"]==x%y
  else:assert y<64 and rec["result"]==x>>y
 table_audit[name]=dict(count=count,packed_words=words,ordered_fields=actual,checked_operations=len(p["new_total_checked_operations"]),all_input_read_values_symbolic=True)
assert np["calls"][fields.HELPER]=={"getw"}
actual_helper_callers=sorted(n for n,c in np["calls"].items()if fields.HELPER in c)
assert actual_helper_callers==sorted(fields.EXPECTED)
assert [n for n,c in np["calls"].items()if role.HELPER in c]==[G.OWNER]
callsite_constants=[]
for name in actual_helper_callers:
 for bn,params,ls in cfg.split_function(produced[name])[1]:
  constants={}
  for line in ls[1:-1]:
   dst,ty,op0,args,attrs,_=cfg.instruction(line)
   if op0=="const":constants[dst]=attrs["value"]
   if op0=="call"and attrs.get("function")==fields.HELPER:
    assert len(args)==8
    values=[constants[a]for a in args[2:7]];count,*words=values
    assert count in (6,8,19) and words==fields.packed(fields.TABLES[{6:"owner",8:"metadata",19:"private"}[count]])
    callsite_constants.append(dict(function=name,block=bn,count=count,words=words))
assert sorted(r["count"]for r in callsite_constants)==[6,8,19]
def bodyblocks(text):return {n:ls for n,ps,ls in cfg.split_function(text)[1]}
def reach_without(text,cut):
 header,rows=cfg.split_function(text);entry=re.search(r" entry\((\w+)\)$",header)[1]
 edges={n:cfg.parse_terminator(ls[-1]).get("edges",[])for n,ps,ls in rows};seen=set();todo=[entry]
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);todo.extend(d for d,a in edges[n]if (n,d)!=cut)
 return seen
scope_report={}
for label,e in PD["sources"].items():
 ss=j(e);ff,cc=tree(ss);sm,sp,so,su,summary=parse(ss,ff);scope=PD["scope"][label]
 assert scope["source"]==e and scope["summary"]==summary
 for n,row in scope["complete_support"].items():assert sp["definitions"][n]==read(row["path"],row)and so[n]==row["owner"]
 for n in changed:
  callers=sorted(a for a,cs in sp["calls"].items()if n in cs);assert callers==scope["actual_callers"][n]
  assert sp["definitions"][n]==op["definitions"][n]
 blocks=fields.blocks(sp["definitions"][G.OWNER].decode())[1]
 assert blocks["select"]["text"]==scope["owner_gate"]==fields.blocks(produced[G.OWNER])[1]["select"]["text"]
 for line in ('nv24:u64 = const() {"value":63270}','nv26:u64 = const() {"value":0}','nv25:bool = compare.eq(nv20,nv24)','nv27:bool = compare.eq(nv23,nv26)','nv28:bool = bool.and(nv25,nv27)'):assert line in scope["owner_gate"]
 assert not {"parents","roles","role","metadata","guard","contracts"}&reach_without(sp["definitions"][G.OWNER].decode(),("select","slots"))
 rb=fields.blocks(sp["definitions"][G.ROOT].decode())[1];assert rb["nll_contiguous_start"]["text"]==scope["classnll_guard"]
 assert not set(G.ROOT_BLOCKS)&reach_without(sp["definitions"][G.ROOT].decode(),("nll_contiguous_start","nll_order_outer"))
 guard=scope["classnll_guard"]
 for line in ('nv16:u64 = const() {"value":63270}','nv18:u64 = const() {"value":0}','nv20:u64 = const() {"value":4}','nv17:bool = compare.eq(nv4,nv16)','nv19:bool = compare.eq(nv12,nv18)','nv21:bool = compare.eq(nv9,nv20)','nv23:bool = compare.ne(nv15,nv22)','nv26:bool = bool.and(nv25,nv23)'):assert line in guard
 scope_report[label]=dict(source=e,functions=ss["functions"],source82=True,client14=True,actual_callers=scope["actual_callers"],support_count=len(scope["complete_support"]),owner_gate=scope["owner_gate"],classnll_guard=guard,all_changed_blocks_dominated_by_original_F32_gate=True)
beforeblocks=bodyblocks(before[G.ROOT]);afterblocks=bodyblocks(produced[G.ROOT])
assert {n for n in beforeblocks if beforeblocks[n]!=afterblocks[n]}==set(G.ROOT_BLOCKS)
def sections(b):
 assert b[:4]==b"\x7fELF" and b[4:6]==bytes((2,1))
 off=struct.unpack_from("<Q",b,40)[0];stride,count,si=struct.unpack_from("<HHH",b,58)
 assert stride==64 and off+stride*count<=len(b)and si<count
 out=[struct.unpack_from("<IIQQQQIIQQ",b,off+i*stride)for i in range(count)]
 for row in out:
  if row[1]!=8:assert row[4]+row[5]<=len(b)
 return out
def elfinfo(b,wanted):
 sh=sections(b);textsize=sum(s[5]for s in sh if s[2]&4);relas=sum(s[5]//24 for s in sh if s[1]==4);symbols=[]
 for row in sh:
  if row[1]==4:assert row[9]==24 and row[5]%24==0
  if row[1]!=2:continue
  assert row[9]==24 and row[5]%24==0 and row[6]<len(sh);st=sh[row[6]];tab=b[st[4]:st[4]+st[5]]
  for at in range(row[4],row[4]+row[5],24):
   no,typ,other,section,value,size=struct.unpack_from("<IBBHQQ",b,at)
   assert no<len(tab);end=tab.find(b"\0",no);assert end>=0;name=tab[no:end].decode()
   if any(n in name for n in wanted):symbols.append(dict(name=name,bytes=size,value=value,section=section,type=typ))
 return dict(text_bytes=textsize,symbols=symbols),relas
def cold(e,K,S,files):
 B=j(K["build"]);base=Path(K["build"]["path"]).parent;mf=json.loads(files[MR]);entries={x["name"]:x for x in mf["units"]}
 assert K["status"]=="PASS_NATIVE_BUILD_ONLY"and K["source"]==e and B["status"]=="PASS_NATIVE_BUILD_ONLY"
 assert B["functions"]==S["functions"]and B["units_planned"]==64 and len(B["units"])==64 and len(B["processes"])==65 and not B["objects_reused"]and B["limits"]==S["limits"]
 assert B["complete_core_bodies_matched"]==S["functions"]
 assert read(base/"runtime.hepta")==files[RR]and read(base/"manifest.json")==files[MR]
 records={r["name"]:r for r in B["processes"]};assert len(records)==65;objects={};ordered=[];relocations=0
 for u in B["units"]:
  name=u["name"];key=name+".o";raw=read(K["products"][key]["path"],K["products"][key])
  assert pin(raw)==dict(bytes=u["object_bytes"],sha256=u["object_sha256"])and read(base/key)==raw
  source=files[PX+entries[name]["path"]];assert read(base/(name+".hepta"))==source
  r=records[name];assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 and read(base/(name+".stderr"))==b""
  assert r["stdout_bytes"]==len(raw)and r["stdout_sha256"]==pin(raw)["sha256"]and r["input_bytes"]==len(source)and r["input_sha256"]==pin(source)["sha256"]
  _,ra=elfinfo(raw,[]);relocations+=ra;objects[key]=raw;ordered.append(raw)
 link=b"HIACGS01"+struct.pack("<3Q",64,4,0)+b"step"+b"".join(struct.pack("<Q",len(b))+b for b in ordered)
 assert read(base/"link.request.bin")==link and len(link)<=S["limits"]["link_bytes"]
 image=read(K["native"]["path"],K["native"]);assert read(base/"heptatorch")==image and pin(image)==dict(bytes=B["native_bytes"],sha256=B["native_sha256"])and len(image)<=S["limits"]["image_bytes"]
 assert image[:4]==b"\x7fELF"and image[4:6]==bytes((2,1));r=records["link"];assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0 and read(base/"link.stderr")==b""
 assert r["input_bytes"]==len(link)and r["input_sha256"]==pin(link)["sha256"]and r["stdout_bytes"]==len(image)and r["stdout_sha256"]==pin(image)["sha256"]
 assert K["products"]["heptatorch"]==K["native"]and len(K["products"])==65 and relocations==S["external_calls_after"]==K["external_calls"]
 proc=j(K["process"]);assert proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and read(proc["stderr"]["path"],proc["stderr"])==b""
 read(proc["stdout"]["path"],proc["stdout"])
 return dict(source=e,native=K["native"],products=65,processes=65,external_calls=relocations,build=K["build"],link_request=dict(path=str(base/"link.request.bin"),**pin(link)),all_original_inputs_processes_ELF_products_verified=True),objects
cold_parent,po=cold(Q["parent"]["source"],PK,PS,old);cold_new,co=cold(H["source"],K,S,new)
rows=[];wanted=list(S["changed_functions"])+list(S["new_functions"])
for key in co:
 a,_=elfinfo(po[key],wanted);b,_=elfinfo(co[key],wanted)
 row=dict(object=key,before=PK["products"][key],after=K["products"][key],whole_equal=po[key]==co[key],before_elf=a,after_elf=b,text_delta=b["text_bytes"]-a["text_bytes"])
 if key[:-2]not in S["changed_units"]:assert row["whole_equal"]
 rows.append(row)
assert rows==K["object_measurements"] and len([r for r in rows if r["whole_equal"]])==62
measurements=j(H["measurements"])
measure_rows=[{k:r[k]for k in ("object","before","after","whole_equal","text_delta")}for r in rows]
assert set(measurements)=={"all64_objects","changed_objects","image_delta","native","parent_native","text_delta","all62_other_objects_unchanged"}
assert measurements["all64_objects"]==measure_rows and measurements["changed_objects"]==[r for r in measure_rows if not r["whole_equal"]]
assert measurements["native"]==K["native"]and measurements["parent_native"]==PK["native"]and measurements["all62_other_objects_unchanged"] is True
assert sum(r["text_delta"]for r in rows)==K["total_text_delta"]==H["total_text_delta"]==measurements["text_delta"]==-3078
assert K["native"]["bytes"]-PK["native"]["bytes"]==K["native_bytes_delta_against_parent"]==H["actual_image_delta"]==measurements["image_delta"]==-4096
assert K["image_headroom"]==S["limits"]["image_bytes"]-K["native"]["bytes"]==4096
authorities={}
for label,info in H["all3_H_full_authorities_preserved"].items():
 a=j(info["authority"]);page=j(info["page"]);assert a["job_id"]==info["job_id"]and a["launch_nonce"]==info["launch_nonce"]
 assert a["exit_code"]==0 and a["output_complete"]and a["output_durable"]and a["terminal_publication_confirmed"]and not a["cancelled"]and not a["timed_out"]
 for key in ("stdout","stderr"):
  b=read(info["streams"][key]["path"],info["streams"][key]);st=page[key]
  assert st["offset"]==0 and st["eof"]and st["size"]==st["next_offset"]==len(b)==a["log_bytes"][key]["stored"]and bytes.fromhex(st["bytes_hex"])==b and st["text"]==b.decode()
 compile(read(info["controller"]["path"],info["controller"]),info["controller"]["path"],"exec")
 req=j(info["request"]);authorities[label]=dict(authority=info["authority"],job_id=a["job_id"],nonce=a["launch_nonce"],full_streams=info["streams"])
 if label=="cold65":
  assert req["source"]==H["source"]
  for name,x in req["tools"].items():
   snap="stack-module-compiler"if name=="compiler"else"stack-linker-session"
   assert read(Path(K["build"]["path"]).parent/"toolchain"/snap,x)==read(x["path"],x)
for e in (H["source_admission"],H["all_inputs"],PR["all_inputs"]):read(e["path"],e)
prior=j(q["previous_intake"]);assert prior["documents"]["source"]["candidate"]==S["candidate"]
prev=j(q["previous_intake_failure"])
assert prev["authority"]["exit_code"]==1 and "IndexError: list index out of range"in prev["streams"]["stderr"]["text"]

previous_review=q["previous_review"];a=previous_review["authority"];p=previous_review["streams"]
assert a["job_id"]==p["job_id"]=="job-46fbe078c55fd262" and a["exit_code"]==1 and a["output_complete"]and a["output_durable"]and a["terminal_publication_confirmed"]
assert "assert measurements[\"all64_objects\"]==rows"in p["stderr"]["text"]
for k in ("stdout","stderr"):
 assert p[k]["offset"]==0 and p[k]["eof"] and p[k]["size"]==p[k]["next_offset"]==a["log_bytes"][k]["stored"]==len(bytes.fromhex(p[k]["bytes_hex"]))and bytes.fromhex(p[k]["bytes_hex"]).decode()==p[k]["text"]
assert read(previous_review["controller_path"]).decode()==q["previous_controller"]
assert read(previous_review["request_path"])==enc(q["previous_request"])
failurepin=put(R/"PREVIOUS_REVIEW_ATTEMPT.json",enc(previous_review))
previouscodepin=put(R/"PREVIOUS_REVIEW_CONTROLLER.py",q["previous_controller"].encode())
schema_raw=q["measurement_schema_text"].encode();assert len(schema_raw)==88808
schema_read=json.loads(schema_raw);assert schema_read["all64_len"]==schema_read["cold_len"]==64 and schema_read["same_membership"]and schema_read["order_measure"]==schema_read["order_cold"]
for pair in schema_read["differences"].values():
 assert pair["measured"]=={k:pair["cold"][k]for k in ("object","before","after","whole_equal","text_delta")}
schemapin=put(R/"MEASUREMENT_SCHEMA_READ.json",schema_raw)

proofpin=put(R/"RECOMPUTED_EFFECT_EQUIVALENCE.json",enc(recomputed))
scopepin=put(R/"SCOPE.json",enc(scope_report));measurepin=put(R/"MEASUREMENTS.json",enc(rows))
for p,v in list(watch.items()):read(p,v)
inputs=put(R/"ALL_INPUTS.json",enc(watch))
report=dict(schema="heptatorch.nll-fields-role-cfg.independent-cast-review.r46.v1",status="PASS_INDEPENDENT_SOURCE_AND_EXISTING_COLD65_REVIEW",handoff=q["handoff"],source=H["source"],derivation=H["derivation"],cold=H["cold"],native=K["native"],functions=4370,old_functions=4368,units=64,source_files=82,client_files=14,external_calls=24143,all_parent82_forward_and_inverse_exact=True,all_parent14_clients_exact=True,all4368_old_ABIs_owners_preserved=True,other4363_old_bodies_unchanged=True,two_new_same_owner_helpers=D["new_functions"],all_original_imports_and_14limits_and_module_edges_unchanged=True,complete_stateless_transforms_rerun=True,all_stage_whole_inverses_replayed=True,effect_proof=proofpin,role_paths=8,field_read_order_and_new_checked_totality=table_audit,actual_helper_calls=callsite_constants,scope=scopepin,unchanged_F32_gates_dominate_all_changes=True,actual_cold_parent=cold_parent,actual_cold_current=cold_new,all65_original_products_inputs_processes_and_link_reread=True,all62_other_objects_unchanged=True,measurements=measurepin,text_delta=-3078,image_delta=-4096,image_headroom=4096,original_authorities=authorities,previous_readonly_intake_failure=q["previous_intake_failure"],previous_readonly_review_failure=failurepin,previous_review_controller=previouscodepin,measurement_schema_inspection=schemapin,summary_measurement_projection_fields=["object","before","after","whole_equal","text_delta"],no_recursive_admission_executed=True,no_native_Torch_compiler_linker_execution=True,no_production_sources_changed=True,common4388_qualification_not_transferred=True,behavior_qualification=False,all_inputs=inputs)
rp=put(R/"REPORT.json",enc(report))
print(json.dumps(dict(report=rp,effects=proofpin,scope=scopepin,measurements=measurepin,functions=4370,units=64,external_calls=24143,text_delta=-3078,image_delta=-4096,headroom=4096),sort_keys=True))
