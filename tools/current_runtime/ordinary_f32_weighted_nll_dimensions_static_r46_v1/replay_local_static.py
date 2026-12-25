#!/usr/bin/env python3
"""Replay weighted NLL dimension-helper reuse and recorded owner19 ELF data only."""
import argparse,ast,base64,copy,hashlib,json,os,re,stat,struct,sys,types,zlib
from pathlib import Path,PurePosixPath
TARGET="classweight3471_cascade"
HELPER="capacity_f32_nll_dimensions_r46_v1"
OWNER="scan3920v1_19"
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
def elf(raw):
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
   if name in(TARGET,HELPER):symbols.append(dict(name=name,type=info,section=sh,value=value,bytes=nbytes))
 return dict(text_bytes=text,external_relocations=relocations,symbols=symbols,sections=sections)
def whole_text_inverse(row):
 before=row["whole_before"];after=row["whole_after"];out=[];at=0
 for e in row["edits"]:
  p=e["old_offset"];assert p>=at and before[p:p+len(e["before"])]==e["before"]
  out.extend([before[at:p],e["after"]]);at=p+len(e["before"])
 assert "".join(out)+before[at:]==after
 out=[];at=0
 for e in row["edits"]:
  p=e["new_offset"];assert p>=at and after[p:p+len(e["after"])]==e["after"]
  out.extend([after[at:p],e["before"]]);at=p+len(e["after"])
 assert "".join(out)+after[at:]==before
def fields_inverse(before,after,rows,count):
 assert len(rows)==count
 forward=copy.deepcopy(before)
 for r in rows:
  at=forward
  for key in r["path"][:-1]:at=at[key]
  key=r["path"][-1];assert at[key]==r["before"];at[key]=r["after"]
 assert forward==after
 for r in reversed(rows):
  at=forward
  for key in r["path"][:-1]:at=at[key]
  key=r["path"][-1];assert at[key]==r["after"];at[key]=r["before"]
 assert forward==before
def whole_functions(text):
 rows=text.splitlines(keepends=True)
 return {n.name:"".join(rows[n.lineno-1:n.end_lineno])for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
def verify(namespace):
 root=Path(namespace).resolve();lock=js(read_regular(root/"LOCK.json"));members=lock["files"]
 assert lock["schema"]=="heptatorch.weighted-nll-dimensions-local-static.v1"
 actual={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
 assert actual==set(members)|{"LOCK.json"}
 files={}
 for rel,row in members.items():
  rp=PurePosixPath(rel);assert not rp.is_absolute()and ".."not in rp.parts and str(rp)==rel
  b=read_regular(root/rel);assert pin(b)=={k:row[k]for k in("bytes","sha256")},rel
  assert row["mode"]=="100644"and row["git_blob"]==hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
  b.decode("utf-8");files[rel]=b
 I=module(files["proof/READBUF_TYPED_PARSER.py"],"_weighted_nll_parser",root/"proof/READBUF_TYPED_PARSER.py")
 T=module(files["proof/TRANSFORM.py"],"_weighted_nll_transform",root/"proof/TRANSFORM.py")
 V=module(files["proof/INDEPENDENT_EFFECT_VERIFIER.py"],"_weighted_nll_effect",root/"proof/INDEPENDENT_EFFECT_VERIFIER.py")
 G=module(files["proof/INDEPENDENT_EFFECT_VERIFIER.py"]+b"\n"+files["proof/CALLER_SCOPE_VERIFIER.py"],"_weighted_nll_scope",root/"proof/CALLER_SCOPE_VERIFIER.py")
 M=module(files["proof/build.py"],"_weighted_nll_source_parser",root/"proof/build.py")
 before=files["functions/before/"+TARGET+".hepta"].decode()
 after=files["functions/after/"+TARGET+".hepta"].decode()
 helper=files["functions/existing/"+HELPER+".hepta"].decode()
 calculated,splice=T.transform(I,before)
 assert calculated==after and enc(splice)==files["proof/NINE_LITERAL_SPLICES_WHOLE_INVERSE.json"]
 units={k:files["owner19/"+k+".hepta"]for k in("before","after")}
 parsed={k:M.parse_source(b,unit=True)for k,b in units.items()};b,a=parsed["before"],parsed["after"]
 assert b["definitions"][TARGET].decode()==before and a["definitions"][TARGET].decode()==after
 assert b["definitions"][HELPER]==a["definitions"][HELPER]==helper.encode()
 assert set(a["definitions"])==set(b["definitions"])and list(a["signatures"])==list(b["signatures"])
 assert a["signatures"]==b["signatures"]and a["exports"]==b["exports"]
 assert b["imports"]==a["imports"]and list(b["imports"])==list(a["imports"])
 for n in b["definitions"]:
  if n!=TARGET:assert b["definitions"][n]==a["definitions"][n]and b["calls"][n]==a["calls"][n]
 assert {"dptr","r43_local_getw_scan3920v1_19"}<=b["calls"][TARGET]
 assert a["calls"][TARGET]==(b["calls"][TARGET]-{"dptr","r43_local_getw_scan3920v1_19"})|{HELPER}
 assert a["calls"][HELPER]=={"dptr","r43_local_getw_scan3920v1_19"}
 before_callers={n for n,cc in b["calls"].items()if HELPER in cc};after_callers={n for n,cc in a["calls"].items()if HELPER in cc}
 assert before_callers=={"classnll3410_forward_reduced"}and after_callers==before_callers|{TARGET}
 assert units["before"].count(before.encode())==units["after"].count(after.encode())==1
 assert units["before"].replace(before.encode(),after.encode(),1)==units["after"]
 assert units["after"].replace(after.encode(),before.encode(),1)==units["before"]
 effect=V.verify(I,before,after,helper,a["signatures"])
 assert enc(effect)==files["proof/COMPLETE22_BLOCK_ORDERED_EFFECTS.json"]
 assert len(effect["blocks"])==22 and len(effect["sites"])==9 and effect["original_whole_opaque_event_count"]==76
 contract=js(files["evidence/SOURCE_CONTRACT.json"]);assert contract["owner"]==OWNER and M.LIMITS==contract["limits"]
 assert contract["new_helpers"]==0 and contract["exports_before"]==contract["exports_after"]
 for side,p in parsed.items():
  counts=dict(functions=p["functions"],blocks=p["blocks"],instructions=p["instructions"],signatures=len(p["signatures"]),source_bytes=len(units[side]))
  assert contract[side]==dict(counts=counts,whole=pin(units[side]))
 assert contract["unchanged_external_import_slots"]==[dict(name=n,ordinal=i,signature=repr(sig))for i,(n,sig)in enumerate(b["imports"].items())]
 external=lambda p:sum(sum(1 for n in M.CALL.findall(body)if n.decode()in p["imports"])for body in p["definitions"].values())
 assert {"before":external(b),"after":external(a)}==contract["external_call_sites"]==dict(before=787,after=778)
 scope=js(files["proof/COMPLETE_F32_CALLER_GUARD_SCOPE.json"])
 bodies=scope["whole_existing_scope_functions"];guards=scope["whole_accepted_guard_boundaries"]
 external_scope=js(files["evidence/EXTERNAL_SCOPE_OWNERS.json"])
 external_names={"classnd3595_admit","classnd3595_previous_classnll3410_admit","classnll3410_admit"}
 assert set(external_scope["functions"])==external_names
 assert set(bodies)-set(b["definitions"])==external_names
 assert external_scope["source_owner"]=="scan3920v1_15"
 assert external_scope["whole_source_header"]=="hia-asm.v1 hepta.hia.program.v8 scan3920v1_15\n"
 for n,body in bodies.items():
  if n in external_names:
   row=external_scope["functions"][n];assert row["owner"]=="scan3920v1_15"and row["whole_body"]==body
   assert pin(body.encode())==row["pin"]and row["exported"]and n in external_scope["original_exports"]
   p=I.parse_whole(body);assert p["name"]==n
   sig=(tuple(t.encode()for _,t in p["params"]),tuple(t.encode()for t in p["returns"]),tuple(sorted(t.encode()for t in p["effects"])))
   assert repr(sig)==row["typed_ABI"]
   direct=n in {"classnd3595_admit","classnll3410_admit"}
   assert row["direct_owner19_import"]==direct
   if direct:assert b["imports"][n]==a["imports"][n]==sig
   else:
    assert n not in b["imports"]and n not in a["imports"]
    assert set(scope["all_actual_incoming"][n])=={"scan3920v1_15::classnll3410_admit"}
  else:
   assert b["definitions"][n].decode()==body
   if n!=TARGET:assert a["definitions"][n].decode()==body
  if n in(TARGET,HELPER):continue
  assert files["scope/"+n+".hepta"]==body.encode()
 for n,row in guards.items():
  body=files["scope/guards/"+n+".hepta"];assert body==row["whole_body"].encode()and pin(body)==row["pin"]
  p=I.parse_whole(body.decode());assert p["name"]==n
  sig=(tuple(t.encode()for _,t in p["params"]),tuple(t.encode()for t in p["returns"]),tuple(sorted(t.encode()for t in p["effects"])))
  assert repr(sig)==row["typed_ABI"]
 reader=files["scope/r43_local_getw_scan3920v1_19.hepta"]
 assert reader==scope["whole_reader19"].encode()==b["definitions"]["r43_local_getw_scan3920v1_19"]==a["definitions"]["r43_local_getw_scan3920v1_19"]
 assert guards["r43_local_getw_scan3920v1_16"]["whole_body"].replace("fn r43_local_getw_scan3920v1_16(","fn r43_local_getw_scan3920v1_19(",1)==reader.decode()
 rebuilt=G.caller_scope(I,bodies,scope["all_actual_incoming"],guards)
 for key in("accepted_guard_proof","whole_reader19","caller_chain_not_new_public_API"):rebuilt[key]=scope[key]
 assert enc(rebuilt)==files["proof/COMPLETE_F32_CALLER_GUARD_SCOPE.json"]
 caller_records=js(files["proof/ALL_ACTUAL_INCOMING_CALLER_BODIES.json"]);observed={}
 for target,rows in scope["all_actual_incoming"].items():
  for key,row in rows.items():
   owner,name=key.split("::",1);cr=caller_records[key];body=cr["whole_body"].encode()
   assert files["scope/callers/"+owner+"__"+name+".hepta"]==body and pin(body)==row["whole"]==cr["whole"]
   p=I.parse_whole(body.decode());assert p["name"]==name
   sig=(tuple(t.encode()for _,t in p["params"]),tuple(t.encode()for t in p["returns"]),tuple(sorted(t.encode()for t in p["effects"])))
   assert repr(sig)==row["typed_ABI"]==cr["typed_ABI"]
   hits=[o for block in p["blocks"].values()for o in block["ops"]if o["op"]=="call"and o["attrs"]=={"function":target}]
   assert len(hits)==row["call_count"]
   if owner==OWNER:assert body==b["definitions"][name]and(name==TARGET or body==a["definitions"][name])
   observed[key]=pin(body)
 measurement=js(files["evidence/MEASUREMENT.json"]);results={}
 for side in("before","after"):
  packed=js(files["objects/"+side+".elf.zlib.json"]);compressed=base64.b64decode(packed["base64"],validate=True)
  assert pin(compressed)==packed["compressed"]
  dec=zlib.decompressobj();raw=dec.decompress(compressed,1048577)
  assert len(raw)<=1048576 and dec.eof and not dec.unused_data and not dec.unconsumed_tail
  assert pin(raw)==packed["uncompressed"]=={k:measurement["products"][side]["object"][k]for k in("bytes","sha256")}
  value=elf(raw);wanted=measurement["products"][side]
  assert dict(text_bytes=value["text_bytes"],symbols=value["symbols"])==wanted["elf"]
  assert value["external_relocations"]==wanted["external_relocations"]==contract["external_call_sites"][side]
  assert {k:wanted["source"][k]for k in("bytes","sha256")}==pin(units[side])
  results[side]=dict(object=pin(raw),**value)
 assert results["after"]["text_bytes"]-results["before"]["text_bytes"]==measurement["text_bytes_delta"]==-4745
 assert results["after"]["object"]["bytes"]-results["before"]["object"]["bytes"]==measurement["object_bytes_delta"]==-4960
 assert measurement["original14_limits"]==M.LIMITS
 assert measurement["no_link_or_native_or_Torch"]and measurement["no_full65_cold_qualification"]and measurement["no_behavior_qualification"]and measurement["no_machine_image_gain_claim"]
 assert len(measurement["processes"])==2
 for p,side in zip(measurement["processes"],("before","after")):
  assert p["name"]==side and p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0
  assert dict(bytes=p["input_bytes"],sha256=p["input_sha256"])==pin(units[side])
  assert dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"])==results[side]["object"]
 cql=js(files["evidence/MEASUREMENT_CQL_INVERSE.json"])
 for key in("controller","request","launch"):whole_text_inverse(cql[key])
 c0=cql["controller"]["whole_before"];c1=cql["controller"]["whole_after"]
 assert c0==files["evidence/MEASUREMENT_CONTROLLER_V2.py"].decode()
 assert c1==files["evidence/WEIGHTED_MEASUREMENT_CONTROLLER.py"].decode()
 cur=c0;edits=cql["controller_exact_seven_changes"];assert len(edits)==7
 for e in edits:
  assert e["count"]==1 and cur.count(e["before"])==1 and cur.index(e["before"])==e["position"]
  cur=cur.replace(e["before"],e["after"],1)
 assert cur==c1
 for e in reversed(edits):
  pos=e["position"];assert cur[pos:pos+len(e["after"])]==e["after"]
  cur=cur[:pos]+e["before"]+cur[pos+len(e["after"]):]
 assert cur==c0
 funcs0,funcs1=whole_functions(c0),whole_functions(c1)
 assert set(funcs0)==set(funcs1)==set(cql["all11_complete_functions_byte_identical"])and len(funcs0)==11
 for name,row in cql["all11_complete_functions_byte_identical"].items():
  assert funcs0[name]==funcs1[name]==row["whole"]and pin(row["whole"].encode())=={k:row[k]for k in("bytes","sha256")}
 for key,count in(("request",17),("launch",3)):
  fields_inverse(js(cql[key]["whole_before"]),js(cql[key]["whole_after"]),cql[key+"_field_changes"],count)
 mq=js(cql["request"]["whole_after"]);launch=js(cql["launch"]["whole_after"])
 assert mq["limits"]==M.LIMITS and mq["timeout_seconds_per_tool"]==120
 assert launch["timeout_seconds"]==330 and launch["memory_max_bytes"]==4294967296
 assert js(launch["stdin"])==mq
 assert len(mq["requests"])==2 and [x["label"]for x in mq["requests"]]==["before","after"]
 for x in mq["requests"]:
  assert x["env"]=={"PATH":""}and x["timeout_seconds"]==120
  assert {k:x["stdin"][k]for k in("bytes","sha256")}==pin(units[x["label"]])
 history=js(files["evidence/FIFO_MEASUREMENT_REPAIR.json"])
 c0=files["evidence/MEASUREMENT_CONTROLLER_V1.py"].decode();c1=files["evidence/MEASUREMENT_CONTROLLER_V2.py"].decode()
 assert history["whole_before"]==c0 and history["whole_after"]==c1 and len(history["code_patches"])==5
 cur=c0
 for r in history["code_patches"]:
  assert r["count"]==1 and cur.count(r["before"])==1 and cur.index(r["before"])==r["position"]
  cur=cur.replace(r["before"],r["after"],1)
 assert cur==c1
 for r in reversed(history["code_patches"]):
  at=r["position"];assert cur[at:at+len(r["after"])]==r["after"]
  cur=cur[:at]+r["before"]+cur[at+len(r["after"]):]
 assert cur==c0
 assert c0.count(history["original_run_whole_bytes_preserved"])==c1.count(history["original_run_whole_bytes_preserved"])==1
 requests=copy.deepcopy(history["whole_new_request"])
 for r in history["exact8_request_changes"]:
  parent=requests
  for key in r["path"][:-1]:parent=parent[key]
  assert parent[r["path"][-1]]==r["after"];parent[r["path"][-1]]=r["before"]
 assert len(history["exact8_request_changes"])==8 and requests==history["whole_original_request"]
 failure=js(files["evidence/FAILED_MEASUREMENT.json"])
 assert failure["compiler_launch_count"]==0 and failure["error"]=="('open', 4)"and not failure["processes"][0]["started"]
 rh=js(files["evidence/READONLY_SCOPE_FAILURE_AND_REPAIR.json"])
 assert rh["complete_control_forward_reverse"]and len(rh["originals"])==2
 rc0,rc1=rh["whole_before"],rh["whole_after"];change=rh["exact_change"]
 assert rc0.count(change["before"])==rc1.count(change["after"])==1
 assert rc0.replace(change["before"],change["after"],1)==rc1
 assert rc1.replace(change["after"],change["before"],1)==rc0
 assert [x["status"]["exit_code"]for x in rh["originals"]]==[1,0]
 assert "NameError: name 'O' is not defined" in rh["originals"][0]["complete_public_stderr"]
 assert rh["originals"][1]["complete_public_stderr"]==""
 return dict(status="PASS_LOCAL_OWNER19_SOURCE_EFFECT_AND_RECORDED_OBJECT_EVIDENCE",
  scope=lock["scope"],files_checked=len(members)+1,complete_owner19_inverse=True,
  old_ABI_import_slots_and_all_other_local_functions_unchanged=True,
  typed_blocks=22,unchanged_blocks=13,existing_helper_sites=9,dimension_read_events=45,
  all_u64_words_and_addresses=True,two_offset96_returns_independent=True,
  independent_ordered_opaque_effect_exact=True,all_original_opaque_events=76,
  source_counts={k:contract[k]["counts"]for k in("before","after")},
  original_callers=observed,caller_guarded_three_hop_chain_verified=True,
  target_does_not_have_its_own_valid_f32_gate=True,
  recorded_objects=results,text_bytes_delta=-4745,object_bytes_delta=-4960,
  external_relocations=dict(before=787,after=778),
  original_compiler_sha256=measurement["compiler"]["sha256"],original14_limits=M.LIMITS,
  measurement_control_inverse_counts=dict(controller=7,request=17,launch=3),
  no_source_admission_or_compilation_run=True,no_link_or_native_or_Torch_run=True,
  no_full82_restore_claim=True,no_full65_cold_or_behavior_qualification=True,
  no_complete_image_gain_inferred=True,current4402_not_modified=True)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True)
 args=ap.parse_args();assert not sys.flags.optimize
 root=Path(__file__).resolve().parent;out=args.output.absolute()
 assert not out.exists()and not out.is_relative_to(root)and not root.is_relative_to(out)
 report=verify(root);out.mkdir(parents=True,exist_ok=False)
 raw=enc(report);(out/"REPORT.json").write_bytes(raw)
 print(json.dumps(dict(status=report["status"],report=pin(raw),text_bytes_delta=-4745,object_bytes_delta=-4960),sort_keys=True))
if __name__=="__main__":main()
