#!/usr/bin/env python3
"""Replay the bounded F32 no-grad multi-axis mean source delta and recorded ELF data."""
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
def verify(namespace):
 root=Path(namespace).resolve();lock=js(read_regular(root/"LOCK.json"));members=lock["files"]
 assert lock["schema"]=="heptatorch.f32-multiaxis-mean-local-static.v1"
 assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(members)|{"LOCK.json"}
 files={}
 for rel,row in members.items():
  rp=PurePosixPath(rel);assert not rp.is_absolute()and ".."not in rp.parts and str(rp)==rel
  raw=read_regular(root/rel);assert pin(raw)=={k:row[k]for k in("bytes","sha256")},rel
  assert row["mode"]=="100644"and row["git_blob"]==hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
  raw.decode("utf-8");files[rel]=raw
 M=module(files["proof/build.py"],"_mean_build",root/"proof/build.py")
 P=module(files["proof/READBUF_TYPED_PARSER.py"],"_mean_parser",root/"proof/READBUF_TYPED_PARSER.py")
 T=module(files["proof/TRANSFORM.py"],"_mean_transform",root/"proof/TRANSFORM.py")
 V=module(files["proof/STATIC_VERIFIER.py"],"_mean_verifier",root/"proof/STATIC_VERIFIER.py")
 before=files["functions/before/"+TARGET+".hepta"].decode();after=files["functions/after/"+TARGET+".hepta"].decode();helper=files["functions/new/"+HELPER+".hepta"].decode()
 cb=files["client/before/_tensor.py"].decode();ca=files["client14/heptatorch/_tensor.py"].decode()
 da,ct,ht,te=T.apply(before,cb);assert(da,ct,ht)==(after,ca,helper)
 assert enc(te)==files["proof/TRANSFORM_RESULT.json"]
 index=js(files["proof/STATIC_SOURCE_PROOF.json"]);delta=js(files["proof/COMPLETE82_14_WHOLE_INVERSE.json"]);scope=js(files["proof/COMPLETE_CALLER_ABI_OWNER_AND_SCOPE.json"])
 assert index["status"]=="PASS_STATIC_F32_MULTIDIM_MEAN_NOGRAD_PROPOSAL"and index["functions"]==4403 and index["old_functions"]==4402
 assert len(index["before"])==len(index["after"])==82 and len(index["client_after"])==14
 assert index["before"]==delta["before82"]and index["after"]==delta["after82"]
 assert index["client_before"]==delta["before14"]and index["client_after"]==delta["after14"]
 assert index["all_original14limits"]==M.LIMITS and index["client_changed"]==["heptatorch/_tensor.py"]
 for rel,p in index["client_after"].items():
  assert pin(files["client14/"+rel])==p
  old=files["client/before/_tensor.py"]if rel=="heptatorch/_tensor.py"else files["client14/"+rel]
  assert pin(old)==index["client_before"][rel]
 assert delta["client"]["whole_before"]==cb and delta["client"]["whole_after"]==ca and delta["client"]["edit"]==te["client"]
 assert delta["runtime"]["appended_complete_helper"]==helper
 redit=delta["runtime"]["one_function_splice"];assert redit["before"]==before and redit["after"]==after
 assert delta["runtime"]["inverse_complete_bytes_equal"]and delta["all82_and14_inverse_whole_equal"]
 assert set(index["source_changed"])=={"tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/manifest.json","tools/current_runtime/source/units/scan3920v1_22.hepta","tools/current_runtime/source/units/scan3920v1_27.hepta"}
 parsed={};signatures={}
 for owner in OWNERS:
  raws={s:files["owners/"+owner+"/"+s+".hepta"]for s in("before","after")}
  ps={s:M.parse_source(raw,unit=True)for s,raw in raws.items()};parsed[owner]=ps;b,a=ps["before"],ps["after"]
  key="tools/current_runtime/source/units/"+owner+".hepta"
  for side in("before","after"):assert pin(raws[side])==index[side][key]
  assert all(n in a["signatures"]and a["signatures"][n]==sig for n,sig in b["signatures"].items())
  assert [n for n in a["signatures"]if n in b["signatures"]]==list(b["signatures"])
  assert all(a["imports"][n]==sig for n,sig in b["imports"].items())
  assert [n for n in a["imports"]if n in b["imports"]]==list(b["imports"])
  if owner=="scan3920v1_22":
   assert set(a["definitions"])==set(b["definitions"])and a["exports"]==b["exports"]
   assert set(a["imports"])-set(b["imports"])=={HELPER}and len(a["signatures"])==256
   assert b["definitions"][TARGET].decode()==before and a["definitions"][TARGET].decode()==after
   changed={n for n in b["definitions"]if b["definitions"][n]!=a["definitions"][n]};assert changed=={TARGET}
  else:
   assert set(a["definitions"])==set(b["definitions"])|{HELPER}and a["exports"]==b["exports"]+[HELPER]
   assert set(a["imports"])-set(b["imports"])=={"fromu"}and len(a["signatures"])==229
   assert a["definitions"][HELPER].decode()==helper and all(b["definitions"][n]==a["definitions"][n]for n in b["definitions"])
  inv=delta["whole_units"][owner];assert inv["whole_before"].encode()==raws["before"]and inv["whole_after"].encode()==raws["after"]
  endpoint=inv["whole_after"]
  if inv["append_helper"]:assert endpoint.endswith(helper);endpoint=endpoint[:-len(helper)]
  sequential_inverse(inv["whole_before"],endpoint,inv["edits"],"old_offset","new_offset")
  for n,sig in a["signatures"].items():
   value=tuple(tuple(x.decode()for x in part)for part in sig)
   assert n not in signatures or signatures[n]==value;signatures[n]=value
 assert parsed["scan3920v1_22"]["after"]["imports"][HELPER]==parsed["scan3920v1_27"]["after"]["signatures"][HELPER]
 assert "scan3920v1_27"in scope["old_and_new_module_DAG"]["scan3920v1_22"]and"scan3920v1_05"in scope["old_and_new_module_DAG"]["scan3920v1_27"]
 for side in("before","after"):
  raw=delta["manifest"]["whole_"+side].encode();assert pin(raw)==index[side]["tools/current_runtime/source/manifest.json"]
  mf=js(raw);assert len(mf["units"])==64
  for row in mf["units"]:
   p="tools/current_runtime/source/"+row["path"];assert row["sha256"]==index[side][p]["sha256"]
  assert mf["runtime"]["sha256"]==index[side]["tools/current_runtime/source/runtime.hepta"]["sha256"]
 assert index["before"].keys()==index["after"].keys()
 for rel in index["before"]:
  if rel not in index["source_changed"]:assert index["before"][rel]==index["after"][rel]
 effect=js(files["proof/COMPLETE_STATIC_FUNCTION_AND_ARGUMENT_PROOFS.json"]);bodies={}
 for name,row in scope["contracts"].items():
  body=files["contracts/"+row["owner"]+"/"+name+".hepta"];assert pin(body)=={k:row["body"][k]for k in("bytes","sha256")}
  header=M.HEADER.match(body);assert header is not None and header[1].decode()==name
  assert [[x.decode()for x in part]for part in M.signature(header)]==row["typed_ABI"]
  bodies[name]=body.decode()
 for name,row in effect["command20_argument_contract"]["whole_routing_bodies"].items():
  body=files["routing/"+name+".hepta"];assert body.decode()==row["whole"]and pin(body)==row["pin"]
  assert name not in bodies or bodies[name]==body.decode();bodies[name]=body.decode()
 actual=V.verify(P,before,after,helper,cb,ca,T.CLIENT_ADDITION,signatures,bodies)
 assert enc(actual)==files["proof/COMPLETE_STATIC_FUNCTION_AND_ARGUMENT_PROOFS.json"]
 assert len(actual["new_helper_contract"]["typed_blocks"])==21
 assert actual["new_helper_contract"]["sum_dtype_zero_not_claimed_to_disable_grad"]
 assert scope["operation_8_only"]and scope["requires_grad_input_not_supported_in_new_branch"]and scope["public_handle_never_substituted_with_internal_node"]
 helpers=scope["callers"][HELPER];assert helpers["before"]==[]and len(helpers["after"])==1
 assert helpers["after"][0]["name"]==TARGET and helpers["after"][0]["whole"]==after and len(helpers["after"][0]["actual_call_lines"])==1
 for name,pair in scope["callers"].items():
  for side,rows in pair.items():
   for row in rows:
    body=row["whole"].encode();assert pin(body)==row["pin"]
    if row["owner"]in OWNERS:assert parsed[row["owner"]][side]["definitions"][row["name"]]==body
    calls=[line.decode()for line in body.splitlines()if re.search(rb'\{"function"\s*:\s*"'+re.escape(name.encode())+rb'"\}',line)]
    assert calls==row["actual_call_lines"]
 c0=files["evidence/TEMPLATE_MEASUREMENT_CONTROLLER.py"].decode();c1=files["evidence/MEASUREMENT_CONTROLLER.py"].decode()
 ci=js(files["evidence/CONTROLLER_WHOLE_INVERSE.json"])
 assert ci["whole_before"]==c0 and ci["whole_after"]==c1 and len(ci["edits"])==7
 sequential_inverse(c0,c1,ci["edits"],"before_offset","after_offset")
 f0,f1=whole_functions(c0),whole_functions(c1);assert f0==f1 and len(f0)==11
 assert ci["all11_original_functions_whole_unchanged"]=={n:pin(s.encode())for n,s in f0.items()}
 measurements={}
 for owner,td,od,rb,ra in(("scan3920v1_22",1672,2136,752,754),("scan3920v1_27",7374,8480,863,876)):
  ps=parsed[owner];contract=js(files["evidence/"+owner+"/SOURCE_CONTRACT.json"])
  assert contract["owner"]==owner and contract["limits"]==M.LIMITS
  assert contract["symbol_names"]==sorted(set(ps["before"]["definitions"])|set(ps["after"]["definitions"]))
  slots=[]
  for i,(n,sig)in enumerate(ps["before"]["signatures"].items()):
   if n in ps["before"]["imports"]:slots.append(dict(name=n,ordinal=i,signature=repr(sig)))
  assert slots==contract["unchanged_external_import_slots"]
  ql=js(files["evidence/"+owner+"/REQUEST_LAUNCH_WHOLE_INVERSES.json"])
  field_inverse(ql["request"]);field_inverse(ql["launch"])
  mq=js(ql["request"]["whole_after"]);launch=js(ql["launch"]["whole_after"])
  assert launch["timeout_seconds"]==330 and launch["memory_max_bytes"]==4294967296 and js(launch["stdin"])==mq
  assert mq["owner"]==owner and mq["limits"]==M.LIMITS and mq["timeout_seconds_per_tool"]==120
  assert mq["controller"]["sha256"]==pin(c1.encode())["sha256"]
  assert len(mq["requests"])==2
  mr=js(files["evidence/"+owner+"/MEASUREMENT.json"])
  assert mr["status"]=="PASS_TWO_UNIT_ABI_COMPILE_ONLY"and mr["owner"]==owner and mr["original14_limits"]==M.LIMITS
  results={}
  for n,side in enumerate(("before","after")):
   rawsrc=files["owners/"+owner+"/"+side+".hepta"];p=ps[side]
   assert contract[side]==dict(whole=pin(rawsrc),counts=dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(rawsrc)))
   external=sum(t.decode()in p["imports"]for body in p["definitions"].values()for t in M.CALL.findall(body))
   assert external==contract["external_call_sites"][side]==(rb if side=="before"else ra)
   request=mq["requests"][n];assert request["label"]==side and request["timeout_seconds"]==120 and request["env"]=={"PATH":""}
   assert {k:request["stdin"][k]for k in("bytes","sha256")}==pin(rawsrc)
   packed=js(files["objects/"+owner+"/"+side+".elf.zlib.json"]);compressed=base64.b64decode(packed["base64"],validate=True)
   assert pin(compressed)==packed["compressed"]
   dec=zlib.decompressobj();obj=dec.decompress(compressed,M.LIMITS["object_bytes"]+1)
   assert len(obj)<=M.LIMITS["object_bytes"]and dec.eof and not dec.unused_data and not dec.unconsumed_tail
   assert pin(obj)==packed["uncompressed"]=={k:mr["products"][side]["object"][k]for k in("bytes","sha256")}
   value=elf(obj,contract["symbol_names"])
   assert {"text_bytes":value["text_bytes"],"symbols":value["symbols"]}==mr["products"][side]["elf"]
   assert value["external_relocations"]==mr["products"][side]["external_relocations"]==external
   assert set(p["definitions"])<={s["name"]for s in value["symbols"]if s["section"]!=0}
   proc=mr["processes"][n];assert proc["name"]==side and proc["started"]and proc["exit_code"]==0 and proc["stdout_EOF"]and proc["stderr_EOF"]and proc["stderr_bytes"]==0
   assert dict(bytes=proc["input_bytes"],sha256=proc["input_sha256"])==pin(rawsrc)
   assert dict(bytes=proc["stdout_bytes"],sha256=proc["stdout_sha256"])==pin(obj)
   results[side]={"object":pin(obj),**value}
  assert results["after"]["text_bytes"]-results["before"]["text_bytes"]==mr["text_bytes_delta"]==td
  assert results["after"]["object"]["bytes"]-results["before"]["object"]["bytes"]==mr["object_bytes_delta"]==od
  assert mr["no_link_or_native_or_Torch"]and mr["no_full65_cold_qualification"]and mr["no_behavior_qualification"]and mr["no_machine_image_gain_claim"]
  assert len(mr["exact_subprocess_stdin_FIFO_write_opens"])==2
  measurements[owner]={"text_bytes_delta":td,"object_bytes_delta":od,"external_relocations":{"before":rb,"after":ra},"recorded_objects":results}
 history=js(files["history/STATIC_FAILURES_AND_REPAIRS.json"])
 assert len(history["repairs"])==3 and history["original_failure_exit_codes"]==[1,1,1]
 for r in history["repairs"]:
  c0=files[r["controller_before"]].decode();c1=files[r["controller_after"]].decode()
  v0=files[r["verifier_before"]].decode();v1=files[r["verifier_after"]].decode()
  for before0,after0,edits in((c0,c1,r["controller_edits"]),(v0,v1,r["verifier_edits"])):
   value=before0
   for e in edits:assert value.count(e["before"])==1;value=value.replace(e["before"],e["after"],1)
   assert value==after0
   for e in reversed(edits):assert value.count(e["after"])==1;value=value.replace(e["after"],e["before"],1)
   assert value==before0
  assert r["transform_before"]==r["transform_after"]==pin(files["proof/TRANSFORM.py"])
  assert r["original_exit_code"]==1 and r["source_HIA_transform_unchanged"]
 assert files["history/controller-v4.py"]==files["history/controller-v3.py"]
 assert files["history/verifier-v4.py"]==files["proof/STATIC_VERIFIER.py"]
 authority=js(files["evidence/ORIGINAL_AUTHORITIES.json"])
 expected={"static_v1":1,"static_v2":1,"static_v3":1,"static_v4":0,"numeric_mapping":0,"measurement_preparation":0,"measurement_22":0,"measurement_27":0}
 assert set(authority)==set(expected)
 for label,code in expected.items():
  row=authority[label];s=row["status"]
  assert s["exit_code"]==code and s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["cancelled"]and not s["timed_out"]
  assert set(row["durable_original_files"])=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
  assert all(s["log_synced"].values())and not any(s["log_truncated"].values())
  for stream in("stdout","stderr"):
   assert s["log_bytes"][stream]["stored"]==s["log_bytes"][stream]["seen"]==row["durable_original_files"][stream+".log"]["bytes"]
 numeric=js(files["upstream/FIXED_UPSTREAM_NUMERIC_MAPPING.json"]);raw=files["upstream/test_reductions.py"]
 assert numeric["status"]=="FIXED_UPSTREAM_MEAN_NUMERIC_MAPPING_ONLY_NOT_EXECUTED"
 assert pin(raw)=={k:numeric["whole_test_file"][k]for k in("bytes","sha256")}
 for name,row in numeric["exact_original_methods"].items():
  selected=files["upstream/methods/"+name+".py.txt"]
  assert selected==raw[row["source_byte_start"]:row["source_byte_end"]]and pin(selected)=={k:row["whole_decorated_method"][k]for k in("bytes","sha256")}
 assert numeric["numeric_reference"]["new_multi_axis_entries"]==[[0,2],[1,3]]
 assert numeric["numeric_reference"]["comparison"]=="self.assertEqual(result, expected, exact_dtype=False)"
 assert numeric["shape_tests_do_not_establish_numeric_correctness"]and numeric["current_numeric_Owner_replay_qualification"]=="NOT_RUN"
 assert "at::sum_out(result_temp, self, opt_dim, keepdim, sum_out_dtype).div_(dim_prod);"in files["upstream/CPU_mean_out.cpp"].decode()
 return {"status":"PASS_LOCAL_MULTIDIM_MEAN_SOURCE_AND_RECORDED_UNIT_OBJECTS","scope":lock["scope"],"files_checked":len(members)+1,"variant":"ordinary_f32_nograd_multiaxis_mean_on_actual4402","source_parent_pin":index["actual_parent"],"complete_two_owner_and_client_inverse":True,"old_owner_ABIs_and_import_ordinals_preserved":True,"new_helper_blocks":21,"owner22_signatures":256,"owner27_signatures":229,"original14_limits":M.LIMITS,"complete14_client_files_checked":14,"changed_client":["heptatorch/_tensor.py"],"shape_and_wire_static_proof_replayed":True,"dependency_contract_check":"whole_original_bytes_and_header_typed_ABI_not_new_body_typechecking","numeric_reference_mapping_only":True,"recorded_measurements":measurements,"original_static_failures_preserved":3,"no_complete82_parent_restore_claim":True,"no_compiler_source_admission_cold_link_native_Torch_executed":True,"no_complete_image_or_numerical_qualification":True}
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
