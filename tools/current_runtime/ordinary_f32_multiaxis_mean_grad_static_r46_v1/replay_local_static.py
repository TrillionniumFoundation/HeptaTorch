#!/usr/bin/env python3
"""Replay the bounded F32 multi-axis mean gradient source proposal and recorded ELF data."""
import argparse,ast,base64,copy,hashlib,json,os,re,stat,struct,sys,types,zlib
from pathlib import Path,PurePosixPath
TARGET="softmin_protocol_previous_command"
HELPER="f32_multiaxis_reduce_nograd_r46_v1"
OWNERS=("scan3920v1_22","scan3920v1_27")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
 d={}
 for k,v in pairs:
  assert k not in d,("duplicate JSON key",k)
  d[k]=v
 return d
def js(b):return json.loads(b,object_pairs_hook=unique)
def read_regular(p):
 assert not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1
  b=f.read();z=os.fstat(f.fileno())
 assert (a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
 return b
def module(raw,label,filename):
 m=types.ModuleType(label);m.__file__=str(filename);sys.modules[label]=m
 exec(compile(raw,str(filename),"exec"),m.__dict__)
 return m
def elf(raw,wanted):
 assert raw[:6]==b"\x7fELF\x02\x01"and len(raw)>=64
 assert struct.unpack_from("<HH",raw,16)==(1,62)
 off=struct.unpack_from("<Q",raw,40)[0];size,count,names=struct.unpack_from("<HHH",raw,58)
 assert size==64 and count>0 and 0<names<count and off+size*count<=len(raw)
 ss=[struct.unpack_from("<IIQQQQIIQQ",raw,off+i*size)for i in range(count)]
 def payload(i):
  s=ss[i];assert s[4]+s[5]<=len(raw)
  return raw[s[4]:s[4]+s[5]]
 def cstr(b,n):
  assert 0<=n<len(b);end=b.index(b"\0",n)
  return b[n:end].decode("ascii")
 section_names=payload(names);sections=[]
 for i,s in enumerate(ss):
  if s[1]!=8:payload(i)
  sections.append(dict(index=i,name=cstr(section_names,s[0]),type=s[1],flags=s[2],bytes=s[5]))
 text=sum(s[5]for s in ss if s[2]&4);relocations=0;symbols=[]
 for i,s in enumerate(ss):
  if s[1]==4:
   assert s[9]==24 and s[5]%24==0
   relocations+=s[5]//24
  if s[1]!=2:continue
  assert s[9]==24 and s[5]%24==0 and s[6]<len(ss)
  strings=payload(s[6]);table=payload(i)
  for at in range(0,len(table),24):
   no,info,other,sh,value,nbytes=struct.unpack_from("<IBBHQQ",table,at)
   name=cstr(strings,no)
   if any(n in name for n in wanted):symbols.append(dict(name=name,type=info,section=sh,value=value,bytes=nbytes))
 return dict(text_bytes=text,external_relocations=relocations,symbols=symbols,sections=sections)
def sequential_inverse(before,after,edits,old_key,new_key):
 cur=before
 for e in edits:
  at=e[old_key];assert cur[at:at+len(e["before"])]==e["before"]
  cur=cur[:at]+e["after"]+cur[at+len(e["before"]):]
 assert cur==after
 for e in reversed(edits):
  at=e[new_key];assert cur[at:at+len(e["after"])]==e["after"]
  cur=cur[:at]+e["before"]+cur[at+len(e["after"]):]
 assert cur==before
def field_inverse(row):
 before,after=js(row["whole_before"]),js(row["whole_after"]);cur=copy.deepcopy(before)
 for e in row["changes"]:
  k=e["key"];assert(k in cur)==e["before_present"]and cur.get(k)==e["before"]
  if e["after_present"]:cur[k]=e["after"]
  else:del cur[k]
 assert enc(cur)==enc(after)
 for e in reversed(row["changes"]):
  k=e["key"];assert(k in cur)==e["after_present"]and cur.get(k)==e["after"]
  if e["before_present"]:cur[k]=e["before"]
  else:del cur[k]
 assert enc(cur)==enc(before)
def whole_functions(text):
 lines=text.splitlines(keepends=True)
 return{n.name:"".join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
def unpack_data(raw,limit):
 item=js(raw);packed=base64.b64decode(item["base64"],validate=True);assert pin(packed)==item["compressed"]
 d=zlib.decompressobj();out=d.decompress(packed,limit+1)
 assert len(out)<=limit and d.eof and not d.unused_data and not d.unconsumed_tail and pin(out)==item["uncompressed"]
 return out
def apply_edits(text,edits,reverse=False):
 for e in reversed(edits)if reverse else edits:
  pos=e["new_offset"]if reverse else e["old_offset"];a,b=(e["after"],e["before"])if reverse else(e["before"],e["after"])
  assert text[pos:pos+len(a)]==a;text=text[:pos]+b+text[pos+len(a):]
 return text
def field_paths(before,after,rows):
 def apply(value,rev):
  value=copy.deepcopy(value)
  for r in reversed(rows)if rev else rows:
   p=value
   for k in r["path"][:-1]:p=p[k]
   b,a=(r["after"],r["before"])if rev else(r["before"],r["after"])
   assert p[r["path"][-1]]==b;p[r["path"][-1]]=copy.deepcopy(a)
  return value
 assert apply(before,False)==after and apply(after,True)==before
def verify(namespace):
 root=Path(namespace).resolve();lock=js(read_regular(root/"LOCK.json"));members=lock["files"]
 assert lock["schema"]=="heptatorch.f32-multiaxis-mean-grad-local-static.v1"
 assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(members)|{"LOCK.json"}
 files={}
 for rel,row in members.items():
  rp=PurePosixPath(rel);assert not rp.is_absolute()and ".."not in rp.parts and str(rp)==rel
  raw=read_regular(root/rel);assert pin(raw)=={k:row[k]for k in("bytes","sha256")},rel
  assert row["mode"]=="100644"and row["git_blob"]==hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest();raw.decode("utf-8");files[rel]=raw
 M=module(files["proof/build.py"],"_grad_mean_build",root/"proof/build.py")
 P=module(files["proof/READBUF_TYPED_PARSER.py"],"_grad_mean_parser",root/"proof/READBUF_TYPED_PARSER.py")
 OT=module(files["proof/nograd_TRANSFORM.py"],"_grad_mean_old_T",root/"proof/nograd_TRANSFORM.py")
 OV=module(files["proof/nograd_STATIC_VERIFIER.py"],"_grad_mean_old_V",root/"proof/nograd_STATIC_VERIFIER.py")
 T=module(files["proof/TRANSFORM.py"],"_grad_mean_T",root/"proof/TRANSFORM.py")
 V=module(files["proof/STATIC_VERIFIER.py"],"_grad_mean_V",root/"proof/STATIC_VERIFIER.py")
 BS=js(files["proof/ACTUAL4402_SOURCE_INDEX.json"]);PS=js(files["proof/NOGRAD_SOURCE_INDEX.json"]);S=js(files["proof/STATIC_SOURCE_PROOF.json"])
 PD=js(files["proof/NOGRAD_COMPLETE82_14_WHOLE_INVERSE.json"]);D=js(files["proof/COMPLETE82_14_TWO_PARENT_WHOLE_INVERSE.json"])
 assert BS["functions"]==4402 and PS["functions"]==S["functions"]==4403
 assert S["status"]=="PASS_STATIC_F32_MULTIDIM_MEAN_GRAD_COMPOSITION_PROPOSAL"and PS["status"]=="PASS_STATIC_F32_MULTIDIM_MEAN_NOGRAD_PROPOSAL"
 assert BS["limits"]==PS["all_original14limits"]==S["original14limits"]==M.LIMITS
 base={};packedindex=js(files["source82/INDEX.json"])
 assert len(packedindex)==len(BS["after"])==82 and set(packedindex)==set(BS["after"])
 for rel,row in packedindex.items():
  raw=unpack_data(files[row["member"]],67108864);assert pin(raw)==BS["after"][rel];base[rel]=raw
 assert sum(map(len,base.values()))<=134217728
 clients={rel:files["client14/"+rel]for rel in S["client_after"]};assert len(clients)==14
 for rel,b in clients.items():assert pin(b)==S["client_after"][rel]
 cb=files["client/actual4402_tensor.py"].decode();cp=files["client/nograd_tensor.py"].decode();cg=clients["heptatorch/_tensor.py"].decode()
 baseclients=dict(clients);baseclients["heptatorch/_tensor.py"]=cb.encode()
 parentclients=dict(clients);parentclients["heptatorch/_tensor.py"]=cp.encode()
 assert {r:pin(b)for r,b in baseclients.items()}==BS["client_after"]==PS["client_before"]
 assert {r:pin(b)for r,b in parentclients.items()}==PS["client_after"]==S["client_before"]
 assert D["actual14"]==BS["client_after"]and D["parent14"]==PS["client_after"]and D["after14"]==S["client_after"]
 source_prefix="tools/current_runtime/source/";manifest_key=source_prefix+"manifest.json";runtime_key=source_prefix+"runtime.hepta"
 def inspect(mapping):
  manifest=js(mapping[manifest_key]);virtual=root/"local-proof-only"/"source"
  def bound(path,digest):
   relative=Path(path).relative_to(virtual).as_posix();raw=mapping[source_prefix+relative];assert hashlib.sha256(raw).hexdigest()==digest;return raw
  runtime,units,summary=M.check_sources(manifest,virtual,bound)
  byname={e["name"]:(e,raw,p)for e,raw,p in units}
  return runtime,M.parse_source(runtime),byname,summary
 br,bp,bu,bs=inspect(base);assert bp["functions"]==4402
 da,ct,old_helper,old_edits=OT.apply(bp["definitions"][TARGET].decode(),cb)
 assert ct==cp and old_helper==files["functions/before/"+HELPER+".hepta"].decode()
 parent=dict(base);rp=PD["runtime"]["one_function_splice"]
 assert rp["before"]==bp["definitions"][TARGET].decode()and rp["after"]==da
 parent[runtime_key]=(apply_edits(br.decode(),[rp])+old_helper).encode()
 for owner,row in PD["whole_units"].items():
  path=source_prefix+"units/"+owner+".hepta";assert parent[path].decode()==row["whole_before"]
  x=apply_edits(row["whole_before"],row["edits"])
  if row["append_helper"]:x+=old_helper
  assert x==row["whole_after"];parent[path]=x.encode()
 assert base[manifest_key].decode()==PD["manifest"]["whole_before"];parent[manifest_key]=PD["manifest"]["whole_after"].encode()
 assert {p:pin(b)for p,b in parent.items()}==PS["after"]==S["before"]==D["parent82"]
 assert {p:pin(b)for p,b in base.items()}==PS["before"]==D["actual82"]==PD["before82"]
 pr,pp,pu,ps=inspect(parent)
 signatures={}
 for e,raw,p in pu.values():
  for n in p["exports"]:
   assert n not in signatures;signatures[n]=tuple(tuple(x.decode()for x in part)for part in p["signatures"][n])
 bodies={n:b.decode()for n,b in pp["definitions"].items()};base_bodies={n:b.decode()for n,b in bp["definitions"].items()}
 old_proof=OV.verify(P,bp["definitions"][TARGET].decode(),da,old_helper,cb,cp,OT.CLIENT_ADDITION,signatures,base_bodies)
 assert enc(old_proof)==files["proof/NOGRAD_COMPLETE_STATIC_PROOF.json"]
 helper,client,edits=T.apply(old_helper,cp);assert client==cg and helper==files["functions/after/"+HELPER+".hepta"].decode()
 assert enc(edits)==files["proof/TRANSFORM_RESULT.json"]
 final=dict(parent);final[runtime_key]=apply_edits(pr.decode(),[D["whole_runtime_splice"]]).encode()
 ownerkey=source_prefix+"units/scan3920v1_27.hepta";owner=D["whole_owner27"]
 assert parent[ownerkey].decode()==owner["before"];final[ownerkey]=apply_edits(owner["before"],owner["edits"]).encode();assert final[ownerkey].decode()==owner["after"]
 assert parent[manifest_key].decode()==D["whole_manifest"]["before"];final[manifest_key]=D["whole_manifest"]["after"].encode()
 assert {p:pin(b)for p,b in final.items()}==S["after"]==D["after82"]
 fr,fp,fu,fs=inspect(final);assert fp["functions"]==4403 and fs["units_planned"]==64 and fs["module_dependencies"]==ps["module_dependencies"]
 assert {n:e["name"]for e,raw,p in pu.values()if e["name"]not in M.SUPPORT for n in p["definitions"]}=={n:e["name"]for e,raw,p in fu.values()if e["name"]not in M.SUPPORT for n in p["definitions"]}
 assert pp["signatures"]==fp["signatures"]
 assert {n for n in pp["definitions"]if pp["definitions"][n]!=fp["definitions"][n]}=={HELPER}
 assert {n for n in pu if pu[n][1]!=fu[n][1]}=={"scan3920v1_27"}
 assert len(pu["scan3920v1_22"][2]["signatures"])==len(fu["scan3920v1_22"][2]["signatures"])==256
 a,b=pu["scan3920v1_27"][2],fu["scan3920v1_27"][2]
 assert len(a["signatures"])==229 and len(b["signatures"])==234 and a["exports"]==b["exports"]
 assert set(b["imports"])-set(a["imports"])==set(T.IMPORTS)and set(a["definitions"])==set(b["definitions"])
 for n,sig in a["signatures"].items():assert b["signatures"][n]==sig
 assert [n for n in b["imports"]if n in a["imports"]]==list(a["imports"])
 result=V.verify(P,OV,old_helper,helper,cp,cg,T.CLIENT_REMOVAL,signatures,bodies)
 assert enc(result)==files["proof/COMPLETE_GRAD_COMPOSITION_STATIC_PROOF.json"]and result["all31_blocks_typed"]
 inv=dict(final);inv[runtime_key]=apply_edits(fr.decode(),[D["whole_runtime_splice"]],True).encode();inv[ownerkey]=apply_edits(owner["after"],owner["edits"],True).encode();inv[manifest_key]=D["whole_manifest"]["before"].encode();assert inv==parent
 inv[runtime_key]=apply_edits(inv[runtime_key].decode()[:-len(old_helper)],[rp],True).encode()
 for n,row in PD["whole_units"].items():
  text=row["whole_after"]
  if row["append_helper"]:assert text.endswith(old_helper);text=text[:-len(old_helper)]
  inv[source_prefix+"units/"+n+".hepta"]=apply_edits(text,row["edits"],True).encode()
 inv[manifest_key]=PD["manifest"]["whole_before"].encode();assert inv==base
 ce=edits["client"];assert cg[:ce["offset"]]+ce["before"]+cg[ce["offset"]:]==cp
 assert PD["client"]["whole_before"]==cb and PD["client"]["whole_after"]==cp
 scope=js(files["proof/COMPLETE_CALLER_GUARD_LIFETIME_AND_ABI_SCOPE.json"])
 for n,row in scope["contracts"].items():
  raw=files["contracts/"+row["owner"]+"/"+n+".hepta"];assert raw==pp["definitions"][n]==bp["definitions"][n]and pin(raw)=={k:row["whole"][k]for k in("bytes","sha256")}
  head=M.HEADER.match(raw);assert head is not None and head[1].decode()==n
  assert [[x.decode()for x in p]for p in M.signature(head)]==row["typed_ABI"]
 assert len(scope["incoming"])==1 and scope["incoming"][0]["whole"]==fp["definitions"][TARGET].decode()
 for n,rows in scope["new_called_existing_contracts"].items():
  for stage,mapping in(("original",pu),("after",fu)):
   actual=[]
   for unit,(e,raw,p)in mapping.items():
    if unit in M.SUPPORT:continue
    for fn,body in p["definitions"].items():
     lines=[x.decode()for x in body.splitlines()if re.search(rb'\{"function"\s*:\s*"'+re.escape(n.encode())+rb'"\}',x)]
     if lines:actual.append((unit,fn,body.decode(),lines))
   assert sorted(actual)==sorted((r["owner"],r["name"],r["whole"],r["call_lines"])for r in rows[stage])
 ci=js(files["evidence/MEASUREMENT_CONTROL_WHOLE_INVERSE.json"])
 c0=files["evidence/TEMPLATE_MEASUREMENT_CONTROLLER.py"].decode();c1=files["evidence/MEASUREMENT_CONTROLLER.py"].decode()
 assert ci["controller"]["before"]==c0 and ci["controller"]["after"]==c1
 sequential_inverse(c0,c1,ci["controller"]["edits"],"old_offset","new_offset")
 assert whole_functions(c0)==whole_functions(c1)and len(whole_functions(c0))==11
 assert {n.name:ast.get_source_segment(c0,n)for n in ast.parse(c0).body if isinstance(n,ast.FunctionDef)}==ci["eleven_original_functions"]
 for k in("request","launch"):field_paths(ci[k]["before"],ci[k]["after"],ci[k]["changes"])
 mq=ci["request"]["after"];launch=ci["launch"]["after"];assert js(launch["stdin"])==mq and launch["timeout_seconds"]==330 and launch["memory_max_bytes"]==4294967296
 assert mq["limits"]==M.LIMITS and mq["owner"]=="scan3920v1_27"and mq["timeout_seconds_per_tool"]==120
 assert mq["controller"]["sha256"]==pin(c1.encode())["sha256"]
 contract=js(files["evidence/SOURCE_CONTRACT.json"]);mr=js(files["evidence/MEASUREMENT.json"])
 assert mr["status"]=="PASS_TWO_UNIT_ABI_COMPILE_ONLY"and mr["original14_limits"]==contract["limits"]==M.LIMITS
 assert contract["new_imports"]==list(T.IMPORTS)and not contract["new_functions"]and set(contract["changed_functions"])=={HELPER}
 assert contract["symbol_names"]==sorted(a["definitions"])and len(mr["processes"])==2
 results={}
 for i,side in enumerate(("before","after")):
  p=a if side=="before"else b;rawsrc=parent[ownerkey]if side=="before"else final[ownerkey]
  assert rawsrc==files["owners/scan3920v1_27/"+side+".hepta"]
  assert contract[side]=={"whole":pin(rawsrc),"counts":{"functions":p["functions"],"signatures":len(p["signatures"]),"blocks":p["blocks"],"instructions":p["instructions"],"source_bytes":len(rawsrc)}}
  request=mq["requests"][i];assert request["timeout_seconds"]==120 and request["env"]=={"PATH":""}and request["label"]==side and {k:request["stdin"][k]for k in("bytes","sha256")}==pin(rawsrc)
  external=sum(t.decode()in p["imports"]for body in p["definitions"].values()for t in M.CALL.findall(body))
  obj=unpack_data(files["objects/scan3920v1_27/"+side+".elf.zlib.json"],M.LIMITS["object_bytes"]);assert pin(obj)=={k:mr["products"][side]["object"][k]for k in("bytes","sha256")}
  ev=elf(obj,contract["symbol_names"]);assert {"text_bytes":ev["text_bytes"],"symbols":ev["symbols"]}==mr["products"][side]["elf"]
  assert ev["external_relocations"]==external==contract["external_call_sites"][side]==mr["products"][side]["external_relocations"]
  proc=mr["processes"][i];assert proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and proc["stderr_bytes"]==0
  assert pin(obj)=={"bytes":proc["stdout_bytes"],"sha256":proc["stdout_sha256"]}and pin(rawsrc)=={"bytes":proc["input_bytes"],"sha256":proc["input_sha256"]}
  results[side]={"object":pin(obj),**ev}
 assert results["after"]["text_bytes"]-results["before"]["text_bytes"]==mr["text_bytes_delta"]==3669
 assert results["after"]["object"]["bytes"]-results["before"]["object"]["bytes"]==mr["object_bytes_delta"]==5984
 assert results["before"]["external_relocations"]==876 and results["after"]["external_relocations"]==882 and len(mr["exact_subprocess_stdin_FIFO_write_opens"])==2
 reuse=js(files["evidence/EXISTING_OWNER22_AND_PRIOR_OWNER27_BINDING.json"])
 assert reuse["expected_new_before_owner27"]["object"]["sha256"]==results["before"]["object"]["sha256"]
 owner22=parent[source_prefix+"units/scan3920v1_22.hepta"];assert owner22==final[source_prefix+"units/scan3920v1_22.hepta"]
 assert pin(owner22)=={k:reuse["owner22_whole_unchanged"][k]for k in("bytes","sha256")}=={k:reuse["owner22_original_product"]["source"][k]for k in("bytes","sha256")}
 ob22=unpack_data(files["objects/scan3920v1_22/reused-after.elf.zlib.json"],M.LIMITS["object_bytes"])
 assert pin(ob22)=={k:reuse["owner22_original_product"]["object"][k]for k in("bytes","sha256")}and reuse["owner22_not_recompiled"]
 history=js(files["history/STATIC_FAILURE_AND_REPAIR.json"]);oldv=files["history/STATIC_VERIFIER-v1.py"].decode();newv=files["proof/STATIC_VERIFIER.py"].decode();ve=history["verifier_edit"]
 assert oldv.count(ve["before"])==1 and oldv.replace(ve["before"],ve["after"],1)==newv and newv.replace(ve["after"],ve["before"],1)==oldv
 assert history["original_exit_code"]==1 and history["helper_transform_and_client_unchanged"]
 auth=js(files["evidence/ORIGINAL_AUTHORITIES.json"]);expected={"static_v1":1,"static_v2":0,"measurement_preparation":0,"measurement":0}
 assert set(auth)==set(expected)
 for label,code in expected.items():
  row=auth[label];st=row["status"];assert st["exit_code"]==code and st["output_complete"]and st["output_durable"]and st["terminal_publication_confirmed"]and not st["timed_out"]and not st["cancelled"]
  assert set(row["durable_original_files"])=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
  for stream in("stdout","stderr"):assert st["log_bytes"][stream]["stored"]==st["log_bytes"][stream]["seen"]==row["durable_original_files"][stream+".log"]["bytes"]
 parent_index=js(files["parent-evidence/PUBLISHED_EVIDENCE_INDEX.json"]);parent_files=parent_index["selected"]
 for rel,row in parent_files.items():assert pin(files["parent-evidence/"+rel])=={k:row[k]for k in("bytes","sha256")}
 history_parent=js(files["parent-evidence/history/STATIC_FAILURES_AND_REPAIRS.json"])
 assert len(history_parent["repairs"])==3 and history_parent["original_failure_exit_codes"]==[1,1,1]
 for repair in history_parent["repairs"]:
  c0=files["parent-evidence/"+repair["controller_before"]].decode();c1=files["parent-evidence/"+repair["controller_after"]].decode()
  v0=files["parent-evidence/"+repair["verifier_before"]].decode();v1=files["parent-evidence/"+repair["verifier_after"]].decode()
  for before0,after0,changes in((c0,c1,repair["controller_edits"]),(v0,v1,repair["verifier_edits"])):
   x=before0
   for change in changes:assert x.count(change["before"])==1;x=x.replace(change["before"],change["after"],1)
   assert x==after0
   for change in reversed(changes):assert x.count(change["after"])==1;x=x.replace(change["after"],change["before"],1)
   assert x==before0
  assert repair["transform_before"]==repair["transform_after"]==pin(files["proof/nograd_TRANSFORM.py"])
  assert repair["original_exit_code"]==1 and repair["source_HIA_transform_unchanged"]
 assert files["parent-evidence/history/controller-v4.py"]==files["parent-evidence/history/controller-v3.py"]
 assert files["parent-evidence/history/verifier-v4.py"]==files["proof/nograd_STATIC_VERIFIER.py"]
 pa=js(files["parent-evidence/evidence/ORIGINAL_AUTHORITIES.json"])
 pe={"static_v1":1,"static_v2":1,"static_v3":1,"static_v4":0,"numeric_mapping":0,"measurement_preparation":0,"measurement_22":0,"measurement_27":0}
 assert set(pa)==set(pe)
 for label,code in pe.items():
  st=pa[label]["status"];assert st["exit_code"]==code and st["output_complete"]and st["output_durable"]and st["terminal_publication_confirmed"]
  assert all(st["log_synced"].values())and not any(st["log_truncated"].values())and not st["cancelled"]and not st["timed_out"]
  for stream in("stdout","stderr"):assert st["log_bytes"][stream]["stored"]==st["log_bytes"][stream]["seen"]==pa[label]["durable_original_files"][stream+".log"]["bytes"]
 numeric=js(files["parent-evidence/upstream/FIXED_UPSTREAM_NUMERIC_MAPPING.json"]);nr=files["parent-evidence/upstream/test_reductions.py"]
 assert numeric["status"]=="FIXED_UPSTREAM_MEAN_NUMERIC_MAPPING_ONLY_NOT_EXECUTED"and pin(nr)=={k:numeric["whole_test_file"][k]for k in("bytes","sha256")}
 for name,row in numeric["exact_original_methods"].items():
  selected=files["parent-evidence/upstream/methods/"+name+".py.txt"]
  assert selected==nr[row["source_byte_start"]:row["source_byte_end"]]and pin(selected)=={k:row["whole_decorated_method"][k]for k in("bytes","sha256")}
 assert numeric["numeric_reference"]["new_multi_axis_entries"]==[[0,2],[1,3]]and numeric["numeric_reference"]["comparison"]=="self.assertEqual(result, expected, exact_dtype=False)"
 assert numeric["shape_tests_do_not_establish_numeric_correctness"]and numeric["current_numeric_Owner_replay_qualification"]=="NOT_RUN"
 assert "at::sum_out(result_temp, self, opt_dim, keepdim, sum_out_dtype).div_(dim_prod);"in files["parent-evidence/upstream/CPU_mean_out.cpp"].decode()
 gradient=js(files["upstream/FIXED_UPSTREAM_GRADIENT_MAPPING.json"]);test=gradient["selected_original_test"];raw=files["upstream/test_ops.py"]
 assert pin(raw)=={k:test["source_file"][k]for k in("bytes","sha256")}
 method=test["whole_decorator_and_method_utf8"].encode();p=test["whole_method"]
 assert raw[p["byte_start"]:p["byte_end"]]==method and pin(method)=={k:p[k]for k in("bytes","sha256")}
 assert test["device"]=="cpu"and test["requested_existing_dtype"]=="torch.float32"and not test["graph_identity_checks_in_this_method"]
 assert gradient["actual_source"]is None and gradient["actual_cold"]is None and gradient["actual_image"]is None
 return {"status":"PASS_LOCAL_MULTIDIM_MEAN_GRAD_SOURCE_AND_RECORDED_OWNER27","scope":lock["scope"],"files_checked":len(members)+1,"source_parent_pin":S["actual_parent"],"whole_two_parent82_and14_reverse_verified":True,"all82_parent_source_files_included_and_checked":True,"all14_actual_clients_checked":True,"new_helper_blocks":31,"owner22_signatures":256,"owner27_signatures":234,"original14_limits":M.LIMITS,"typed_and_req0_projection_proof_replayed":True,"dependency_contract_check":"whole original bytes and header typed ABI; no new contract body typechecking","recorded_measurements":{"scan3920v1_27":{"text_bytes_delta":3669,"object_bytes_delta":5984,"external_relocations":{"before":876,"after":882},"recorded_objects":results}},"owner22_existing_same_byte_product":pin(ob22),"original_static_failures_preserved":1,"actual_graph":"Div -> Sum; not relabeled as MeanBackward","MeanBackward_and_next_functions_compatibility":False,"gradient_upstream_mapping_only":True,"no_compiler_source_admission_cold_link_native_Torch_executed":True,"no_complete_image_or_numeric_gradient_Owner_qualification":True}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args();assert not sys.flags.optimize
 root=Path(__file__).resolve().parent;out=args.output.absolute()
 assert not out.exists()and out.parent.is_dir()and not out.is_relative_to(root)and not root.is_relative_to(out)
 def audit(event,args):
  if event.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("static-local-only",event))
  if event=="open":
   p,m,f=args;writing=isinstance(m,str)and any(c in m for c in"wax+")or isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
   if writing:assert not isinstance(p,int)and Path(p).absolute().is_relative_to(out)
  if event=="os.mkdir":assert Path(args[0]).absolute().is_relative_to(out)
  if event in("os.remove","os.rmdir","os.rename","os.link","os.symlink"):raise AssertionError(event)
 sys.addaudithook(audit)
 report=verify(root);out.mkdir(parents=True,exist_ok=False);raw=enc(report);(out/"REPORT.json").write_bytes(raw)
 print(json.dumps({"status":report["status"],"report":pin(raw),"recorded_measurements":{n:{k:v[k]for k in("text_bytes_delta","object_bytes_delta","external_relocations")}for n,v in report["recorded_measurements"].items()}},sort_keys=True))
if __name__=="__main__":main()
