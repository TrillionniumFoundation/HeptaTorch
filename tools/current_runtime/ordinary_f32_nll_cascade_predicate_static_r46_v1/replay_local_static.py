#!/usr/bin/env python3
"""Replay the NLL cascade predicate source and recorded owner19 ELF data only."""
import argparse,ast,base64,copy,hashlib,json,os,re,stat,struct,sys,types,zlib
from pathlib import Path,PurePosixPath
TARGET="classnll3410_forward_reduced"
HELPER="capacity_f32_nll_cascade_predicate_r46_v1"
DIMENSIONS="capacity_f32_nll_dimensions_r46_v1"
MASK="classnll3410_batch_mask"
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
def field_inverse(row,count):
 assert len(row["changes"])==count
 before=js(row["whole_before"]);after=js(row["whole_after"]);cur=copy.deepcopy(before)
 def apply(e,reverse=False):
  here=cur
  for k in e["path"][:-1]:here=here[k]
  k=e["path"][-1];old="after"if reverse else"before";new="before"if reverse else"after"
  present=k in here if isinstance(here,dict)else 0<=k<len(here)
  assert present==e[old+"_exists"]
  if present:assert type(here[k])is type(e[old])and here[k]==e[old]
  if e[new+"_exists"]:here[k]=copy.deepcopy(e[new])
  else:del here[k]
 for e in row["changes"]:apply(e)
 assert cur==after
 for e in reversed(row["changes"]):apply(e,True)
 assert cur==before
 for side in("before","after"):assert pin(row["whole_"+side].encode())==row["projected_endpoint_pins"][side]
 return before,after
def verify(namespace):
 root=Path(namespace).resolve();lock=js(read_regular(root/"LOCK.json"));members=lock["files"]
 assert lock["schema"]=="heptatorch.nll-cascade-predicate-local-static.v1"
 assert {p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}==set(members)|{"LOCK.json"}
 files={}
 for rel,row in members.items():
  rp=PurePosixPath(rel);assert not rp.is_absolute()and ".."not in rp.parts and str(rp)==rel
  raw=read_regular(root/rel);assert pin(raw)=={k:row[k]for k in("bytes","sha256")},rel
  assert row["mode"]=="100644"and row["git_blob"]==hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
  raw.decode("utf-8");files[rel]=raw
 I=module(files["proof/READBUF_TYPED_PARSER.py"],"_predicate_parser",root/"proof/READBUF_TYPED_PARSER.py")
 T=module(files["proof/TRANSFORM.py"],"_predicate_transform",root/"proof/TRANSFORM.py")
 V=module(files["proof/INDEPENDENT_VERIFIER.py"],"_predicate_effect",root/"proof/INDEPENDENT_VERIFIER.py")
 M=module(files["proof/build.py"],"_predicate_source_parser",root/"proof/build.py")
 before=files["functions/before/"+TARGET+".hepta"].decode();after=files["functions/after/"+TARGET+".hepta"].decode()
 helper=files["functions/new/"+HELPER+".hepta"].decode();dimensions=files["functions/existing/"+DIMENSIONS+".hepta"].decode();mask=files["functions/existing/"+MASK+".hepta"].decode()
 units={s:files["owner19/"+s+".hepta"]for s in("before","after")};parsed={s:M.parse_source(raw,unit=True)for s,raw in units.items()};b,a=parsed["before"],parsed["after"]
 assert b["definitions"][TARGET].decode()==before and a["definitions"][TARGET].decode()==after
 assert a["definitions"][HELPER].decode()==helper and HELPER not in b["signatures"]
 assert b["definitions"][DIMENSIONS]==a["definitions"][DIMENSIONS]==dimensions.encode()and b["definitions"][MASK]==a["definitions"][MASK]==mask.encode()
 assert set(a["definitions"])==set(b["definitions"])|{HELPER}and list(a["signatures"])==list(b["signatures"])+[HELPER]
 assert all(a["signatures"][n]==v for n,v in b["signatures"].items())
 assert b["imports"]==a["imports"]and list(b["imports"])==list(a["imports"])and a["exports"]==b["exports"]+[HELPER]
 assert {n for n in b["definitions"]if b["definitions"][n]!=a["definitions"][n]}=={TARGET}
 assert all(b["definitions"][n]==a["definitions"][n]for n in b["definitions"]if n!=TARGET)
 inverse=js(files["proof/WHOLE_FUNCTION_AND_OWNER_INVERSE.json"]);calculated,newhelper,delta=T.transform(I,before)
 assert calculated==after and newhelper==helper and enc(delta)==enc(inverse["whole_function"])and len(delta["edits"])==7
 back=after
 for e in reversed(delta["edits"]):
  assert back.count(e["whole_after"])==1;back=back.replace(e["whole_after"],e["whole_before"],1)
 assert back==before
 assert inverse["whole_owner_before"].encode()==units["before"]and inverse["whole_owner_after"].encode()==units["after"]
 assert inverse["owner_before"]==pin(units["before"])and inverse["owner_after"]==pin(units["after"])
 eb=("exports("+",".join(b["exports"])+")\n").encode();ea=("exports("+",".join(a["exports"])+")\n").encode()
 assert inverse["exports_before"].encode()==eb and inverse["exports_after"].encode()==ea and inverse["whole_new_helper"]==helper
 assert units["before"].count(before.encode())==units["after"].count(after.encode())==1 and units["after"].endswith(helper.encode())
 assert units["before"].replace(before.encode(),after.encode(),1).replace(eb,ea,1)+helper.encode()==units["after"]
 assert units["after"][:-len(helper.encode())].replace(ea,eb,1).replace(after.encode(),before.encode(),1)==units["before"]
 signatures={n:tuple(tuple(t.decode()for t in part)for part in sig)for n,sig in a["signatures"].items()}
 effect=V.verify(I,before,after,helper,dimensions,signatures)
 assert enc(effect)==files["proof/COMPLETE23_BLOCK_ORDERED_EFFECTS.json"]
 assert len(effect["blocks"])==23 and effect["opaque_events"]==49 and effect["expanded_events"]==89
 assert len(effect["original10_dimension_sites"])==10 and len(effect["predicate_sites"])==7 and effect["all_double96_reads_independent"]
 contract=js(files["evidence/SOURCE_CONTRACT.json"])
 assert contract["owner"]==OWNER and contract["targets"]==[TARGET]and contract["helper"]==HELPER and contract["existing_helper"]==DIMENSIONS and contract["mask"]==MASK
 assert contract["limits"]==M.LIMITS and len(M.LIMITS)==14 and M.LIMITS["parameters"]==16
 assert contract["no_new_helper"]is False and contract["baseline_kind"]=="frozen_seventh_increment_owner19_only"
 assert contract["definition_set_additions"]==contract["signature_set_additions"]==contract["export_additions"]==[HELPER]
 assert contract["exports_before"].encode()==eb and contract["exports_after"].encode()==ea
 assert contract["all_ordered_call_names_equal"]is False and contract["all_ordered_external_call_names_equal"]
 slots=[dict(name=n,ordinal=i,signature=repr(b["signatures"][n]))for i,n in enumerate(b["signatures"])if n in b["imports"]]
 assert slots==contract["unchanged_external_import_slots"]and contract["old_ABIs"]=={n:repr(v)for n,v in b["signatures"].items()}
 external_sequences={}
 for side,p in parsed.items():
  counts=dict(functions=p["functions"],blocks=p["blocks"],instructions=p["instructions"],signatures=len(p["signatures"]),source_bytes=len(units[side]))
  assert contract[side]["counts"]==counts and contract[side]["whole"]==pin(units[side])
  assert counts==dict(functions=114,blocks=1030,instructions=4629,signatures=226,source_bytes=411324)if side=="before"else counts==dict(functions=115,blocks=1031,instructions=4613,signatures=227,source_bytes=410988)
  sequence=[n.decode()for n in M.CALL.findall(units[side])];external_sequences[side]=[n for n in sequence if n in p["imports"]]
  assert len(external_sequences[side])==contract["external_call_sites"][side]==759
  assert {TARGET:sorted(p["calls"][TARGET])}==contract[side]["target_calls"]
  assert {n:sum(x.decode()in p["imports"]for x in M.CALL.findall(body))for n,body in p["definitions"].items()}==contract["external_calls_by_definition"][side]
  assert {n:external_sequences[side].count(n)for n in sorted(p["imports"])if n in external_sequences[side]}==contract["external_calls_by_callee"][side]
  assert {n:sorted(v)for n,v in p["calls"].items()}==contract["static_call_graph"][side]
  entries={}
  for n in([TARGET]if side=="before"else[TARGET,HELPER]):
   pp=I.parse_whole(p["definitions"][n].decode())
   entries[n]=dict(whole=pin(p["definitions"][n]),header=p["definitions"][n].splitlines()[0].decode(),entry_block=pp["order"][0],parameter_count=len(p["signatures"][n][0]),result_count=len(p["signatures"][n][1]),blocks=len(pp["blocks"]),max_block_parameters=max(len(x["params"])for x in pp["blocks"].values()),instructions=sum(len(x["ops"])for x in pp["blocks"].values()),ordered_calls=[x.decode()for x in M.CALL.findall(p["definitions"][n])])
  assert entries==contract["entry_statistics"][side]
 assert external_sequences["before"]==external_sequences["after"]and pin(enc(external_sequences["before"]))==contract["ordered_external_call_sequence"]
 assert set(a["calls"][TARGET])==set(b["calls"][TARGET])-{MASK}|{HELPER}
 assert a["calls"][HELPER]=={DIMENSIONS,MASK}
 seen=set();todo=[DIMENSIONS,MASK]
 while todo:
  n=todo.pop()
  if n in seen:continue
  seen.add(n);assert n not in(HELPER,TARGET)
  todo.extend(x for x in a["calls"].get(n,())if x in a["definitions"])
 edge=contract["static_stack_edge_change"]
 assert edge["removed_from_target"]==[MASK]and edge["retained_dimensions_edge"]and edge["added_target_to_helper"]
 assert edge["new_helper_to"]==[DIMENSIONS,MASK]and edge["one_extra_call_frame_on_each_predicate_path"]and edge["no_new_recursive_path"]
 assert edge["machine_frames_and_whole_runtime_stack_not_measured"]and edge["stack_path_bytes_limit"]==M.LIMITS["stack_path_bytes"]and edge["stack_bytes_limit"]==M.LIMITS["stack_bytes"]and edge["stack_reserve_bytes"]==M.LIMITS["stack_reserve_bytes"]
 scope=js(files["proof/CURRENT_CALLER_GUARD_SCOPE.json"]);parents=js(files["evidence/FROZEN_PARENT_MEMBERSHIP.json"])
 current=scope["whole_parent_current_scope"];ctor="classnd3595_previous_classnll3410_nll";route="classnll3410_nll"
 def incoming(p,name):
  return{OWNER+"::"+n:dict(call_count=sum(x.decode()==name for x in M.CALL.findall(raw)),typed_ABI=repr(p["signatures"][n]),whole=pin(raw))for n,raw in p["definitions"].items()if name in p["calls"][n]}
 assert incoming(b,TARGET)==incoming(a,TARGET)==scope["global_target_before_and_after"]
 assert incoming(b,ctor)==incoming(a,ctor)==scope["global_constructor_before_and_after"]
 assert incoming(b,DIMENSIONS)==scope["dimensions_incoming_before"]and incoming(a,DIMENSIONS)==scope["dimensions_incoming_after"]
 assert incoming(b,MASK)==scope["mask_incoming_before"]and incoming(a,MASK)==scope["mask_incoming_after"]
 assert incoming(a,HELPER)==scope["new_predicate_incoming"]and not incoming(b,HELPER)
 boundary=contract["dimensions_static_vs_dynamic"]
 assert boundary["current_before_incoming"]==scope["dimensions_incoming_before"]and boundary["current_after_incoming"]==scope["dimensions_incoming_after"]
 assert boundary["target_before_direct_sites"]==10 and boundary["target_after_direct_sites"]==3 and boundary["helper_static_sites"]==1 and boundary["target_to_helper_sites"]==7 and boundary["expanded_original_sites"]==10
 assert boundary["double96_returns_still_independent"]and boundary["all_ordered49_and_expanded89_events_exact"]and boundary["frozen_parent_reference_is_historical_before"]
 assert incoming(b,DIMENSIONS)[OWNER+"::"+TARGET]["call_count"]==10 and incoming(a,DIMENSIONS)[OWNER+"::"+TARGET]["call_count"]==3
 assert incoming(a,DIMENSIONS)[OWNER+"::"+HELPER]["call_count"]==1 and incoming(a,HELPER)[OWNER+"::"+TARGET]["call_count"]==7
 assert len(parents["source82"])==82 and len(parents["client14"])==14 and len(parents["all64_import_names"])==64 and parents["all14_limits"]==M.LIMITS
 assert parents["source82"]["tools/current_runtime/source/units/"+OWNER+".hepta"]==pin(units["before"])
 for names in parents["all64_import_names"].values():assert TARGET not in names and ctor not in names and HELPER not in names
 for name,key in((ctor,"whole_current_constructor"),(route,"whole_current_route"),("r43_local_getw_scan3920v1_19","whole_current_reader")):
  assert files["scope/"+name+".hepta"]==b["definitions"][name]==a["definitions"][name]==current[key].encode()
 assert files["scope/classnll3410_admit.hepta"].decode()==current["whole_current_admit"]
 cp=I.constructor_gate_and_sites(current["whole_current_constructor"],"classnll3410_admit",[TARGET])
 assert enc(cp)==enc(current["constructor_proof"])
 rr=I.parse_whole(current["whole_current_route"]);start=rr["blocks"]["start"];s=start["ops"]
 assert [(o["op"],o["args"],o["attrs"])for o in s]==[("call",["start_s","start_input"],{"function":"valid_f32"}),("const",[],{"value":0}),("compare.ne",[s[0]["dst"],s[1]["dst"]],{})]
 assert start["term"]["condition"]==s[2]["dst"]and[d for d,_ in start["term"]["edges"]]==["rank","zero"]
 rank=rr["blocks"]["rank"];z=rank["ops"]
 assert [(o["op"],o["args"],o["attrs"])for o in z]==[("call",["rank_s","rank_input"],{"function":"dptr"}),("call",["rank_s",z[0]["dst"]],{"function":"r43_local_getw_scan3920v1_19"}),("const",[],{"value":2}),("compare.gt",[z[1]["dst"],z[2]["dst"]],{})]
 assert rank["term"]["condition"]==z[3]["dst"]and[d for d,_ in rank["term"]["edges"]]==["spatial","previous"]
 assert "previous"not in I.reachable_omitting(rr,("start",0))and"previous"not in I.reachable_omitting(rr,("rank",1))
 origins,_=I.entry_origins(rr);prev=rr["blocks"]["previous"]
 assert len(prev["ops"])==1 and prev["ops"][0]["attrs"]=={"function":ctor}
 assert[origins["previous"][n]for n in prev["ops"][0]["args"]]==[{("entry",i)}for i in range(5)]
 ct=I.parse_whole(current["whole_current_constructor"]);co=ct["blocks"]["create"]["ops"];tn=[o for o in co if o["attrs"]=={"function":"tnew"}]
 assert len(tn)==1 and co[-1]["op"]=="compare.ne"and co[-1]["args"][0]==tn[0]["dst"]
 assert ct["blocks"]["create"]["term"]["condition"]==co[-1]["dst"]and[d for d,_ in ct["blocks"]["create"]["term"]["edges"]]==["forward","zero"]
 assert "reduced"not in I.reachable_omitting(ct,("create",0))
 guard=js(files["proof/ORIGINAL_ACCEPTED_GUARD_PROOF.json"])
 assert guard["status"]=="PASS_EXACT_SELF_F32_RANK0_TO4_GUARD_CLOSURE"
 assert len(guard["valid_f32_full_four_return_partitions"])==4 and len(guard["valid_full_eight_return_partitions"])==8 and len(guard["terror_all_status_zero_nonzero_cases"])==2
 assert guard["whole_guards"]["r43_local_getw_scan3920v1_16"].replace("fn r43_local_getw_scan3920v1_16(","fn r43_local_getw_scan3920v1_19(",1)==current["whole_current_reader"]
 for name,body in guard["whole_guards"].items():assert files["scope/guards/"+name+".hepta"]==body.encode()
 input_admit=I.parse_whole(current["whole_current_admit"])
 assert input_admit["blocks"]["start"]["ops"][0]["attrs"]=={"function":"valid_f32"}and input_admit["blocks"]["start"]["ops"][0]["args"]==["start_s","start_input"]
 cql=js(files["evidence/MEASUREMENT_CONTROLLER_WHOLE_INVERSE.json"])
 c0,c1=cql["whole_before"],cql["whole_after"];cur=c0;assert len(cql["changes"])==9
 for e in cql["changes"]:assert cur.count(e["before"])==1;cur=cur.replace(e["before"],e["after"],1)
 assert cur==c1
 for e in reversed(cql["changes"]):assert cur.count(e["after"])==1;cur=cur.replace(e["after"],e["before"],1)
 assert cur==c0
 assert files["evidence/ORIGINAL_PARENT_MEASUREMENT_CONTROLLER.py"].decode()==c0 and files["evidence/MEASUREMENT_CONTROLLER.py"].decode()==c1
 fc0,fc1=whole_functions(c0),whole_functions(c1)
 assert len(fc0)==11 and set(fc1)==set(fc0)|{"derive_cascade_contract"}
 for name in fc0:
  assert fc0[name]==fc1[name]
  assert pin(ast.get_source_segment(c0,next(n for n in ast.parse(c0).body if isinstance(n,ast.FunctionDef)and n.name==name)).encode())==cql["all11_original_functions_byte_identical"][name]
 q0,mq=field_inverse(js(files["evidence/MEASUREMENT_REQUEST_WHOLE_INVERSE.json"]),21)
 l0,launch=field_inverse(js(files["evidence/MEASUREMENT_LAUNCH_WHOLE_INVERSE.json"]),3)
 sc0,sc=field_inverse(js(files["evidence/SOURCE_CONTRACT_WHOLE_INVERSE.json"]),64)
 assert mq==js(files["evidence/MEASUREMENT_REQUEST.json"])and launch==js(files["evidence/MEASUREMENT_LAUNCH.json"])and sc==contract
 assert js(launch["stdin"])==mq and mq["limits"]==M.LIMITS and mq["timeout_seconds_per_tool"]==120
 assert launch["timeout_seconds"]==330 and launch["memory_max_bytes"]==4294967296
 assert [r["label"]for r in mq["requests"]]==["before","after"]
 for r in mq["requests"]:
  assert r["env"]=={"PATH":""}and r["timeout_seconds"]==120 and r["cwd"]==mq["output"]
  assert r["argv"]==[mq["output"]+"/toolchain/stack-module-compiler"]
  assert {k:r["stdin"][k]for k in("bytes","sha256")}==pin(units[r["label"]])
 measurement=js(files["evidence/MEASUREMENT.json"]);results={}
 for side in("before","after"):
  packed=js(files["objects/"+side+".elf.zlib.json"]);compressed=base64.b64decode(packed["base64"],validate=True)
  assert pin(compressed)==packed["compressed"]
  d=zlib.decompressobj();raw=d.decompress(compressed,1048577)
  assert len(raw)<=1048576 and d.eof and not d.unused_data and not d.unconsumed_tail
  wanted=measurement["products"][side];assert pin(raw)==packed["uncompressed"]=={k:wanted["object"][k]for k in("bytes","sha256")}
  value=elf(raw);names=[TARGET]if side=="before"else[TARGET,HELPER]
  assert len(value["symbols"])==len(names)and{v["name"]for v in value["symbols"]}==set(names)
  assert all((v["type"]&15)==2 and v["section"]>0 and v["bytes"]>0 for v in value["symbols"])
  sizes={n:next((v["bytes"]for v in value["symbols"]if v["name"]==n),0)for n in(TARGET,HELPER)}
  assert dict(text_bytes=value["text_bytes"],symbols=value["symbols"],target_and_helper_bytes=sizes,target_plus_helper_text_bytes=sum(sizes.values()))==wanted["elf"]
  assert value["external_relocations"]==wanted["external_relocations"]==759
  assert {k:wanted["source"][k]for k in("bytes","sha256")}==pin(units[side])
  results[side]=dict(object=pin(raw),target_and_helper_bytes=sizes,target_plus_helper_text_bytes=sum(sizes.values()),**value)
 td=results["after"]["text_bytes"]-results["before"]["text_bytes"];od=results["after"]["object"]["bytes"]-results["before"]["object"]["bytes"]
 localdelta=results["after"]["target_plus_helper_text_bytes"]-results["before"]["target_plus_helper_text_bytes"]
 assert td==measurement["text_bytes_delta"]and od==measurement["object_bytes_delta"]and localdelta==measurement["target_plus_helper_text_bytes_delta"]
 assert measurement["external_relocation_delta"]==results["after"]["external_relocations"]-results["before"]["external_relocations"]==0
 assert measurement["candidate_has_measured_text_decrease"]==(td<0)and measurement["candidate_stopped_if_no_text_decrease"]==(td>=0)
 assert measurement["status"]==("PASS_TWO_OWNER19_NLL_CASCADE_PREDICATE_OBJECTS_TEXT_DECREASE"if td<0 else"REJECT_NON_IMPROVING_OWNER19_NLL_CASCADE_PREDICATE_TEXT")
 assert measurement["original14_limits"]==M.LIMITS and len(measurement["processes"])==2
 for r,side in zip(measurement["processes"],("before","after")):
  assert r["name"]==side and r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and r["stderr_bytes"]==0
  assert dict(bytes=r["input_bytes"],sha256=r["input_sha256"])==pin(units[side])
  assert dict(bytes=r["stdout_bytes"],sha256=r["stdout_sha256"])==results[side]["object"]
 assert measurement["compiler"]["sha256"]==M.COMPILER and mq["compiler"]==measurement["compiler"]
 assert all(measurement[k]for k in("no_link_or_native_or_Torch","no_full65_cold_qualification","no_behavior_qualification","no_machine_image_gain_claim"))
 assert measurement["static_stack_edge_change"]==contract["static_stack_edge_change"]and measurement["dimensions_static_vs_dynamic"]==contract["dimensions_static_vs_dynamic"]
 authority=js(files["evidence/ORIGINAL_AUTHORITIES.json"])
 assert set(authority)=={"static_proposal","measurement_preparation","measurement"}
 for label,r in authority.items():
  st=r["status"];assert st["exit_code"]==0 and st["output_complete"]and st["output_durable"]and st["terminal_publication_confirmed"]
  assert not st["cancelled"]and not st["timed_out"]and set(r["durable_original_file_pins"])=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
  assert r["complete_public_stderr"]==""
 provenance=js(files["evidence/PROVENANCE.json"])
 assert provenance["baseline_kind"]=="frozen_seventh_increment_owner19_only"and provenance["full_parent_restore_not_performed"]
 return dict(status="PASS_LOCAL_NLL_CASCADE_PREDICATE_SOURCE_EFFECT_AND_RECORDED_OBJECTS",scope=lock["scope"],files_checked=len(members)+1,
  complete_owner19_and_function_and_helper_and_export_inverse=True,unchanged_old_ABIs=114,unchanged_other_functions=113,unchanged_imports=112,
  typed_blocks=23,changed_blocks=7,unchanged_blocks=16,new_helper_blocks=1,original_target_instructions=111,current_target_instructions=90,new_helper_instructions=5,net_IR_delta=-16,owner_source_bytes_delta=-336,
  ordered_opaque_checked_events=49,expanded_events=89,original_dimensions_execution_sites=10,dimensions_static_vs_dynamic=boundary,
  arbitrary_u64_parameters_and_independent_opaque_results=True,two_offset96_reads_independent=True,source_counts={s:contract[s]["counts"]for s in("before","after")},
  caller_scope=dict(target=incoming(a,TARGET),constructor=incoming(a,ctor),new_predicate=incoming(a,HELPER),same_input_valid_f32_rank_le2_success=True,tnew_nonzero_success=True),
  new_helper_entry=contract["entry_statistics"]["after"][HELPER],static_stack_edge_change=edge,
  recorded_objects=results,text_bytes_delta=td,object_bytes_delta=od,target_plus_helper_text_bytes_delta=localdelta,external_relocations=dict(before=759,after=759),
  candidate_has_measured_text_decrease=td<0,measurement_inverse_counts=dict(controller=9,request=21,launch=3,source_contract=64),original11_FIFO_functions_unchanged=True,
  original14_limits=M.LIMITS,original_compiler_sha256=M.COMPILER,no_source_admission_or_compilation_run=True,no_link_or_native_or_Torch_run=True,
  no_full82_restore_claim=True,no_full65_cold_or_behavior_qualification=True,no_image_gain_claim=True)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
 assert not sys.flags.optimize
 root=Path(__file__).resolve().parent;out=args.output.absolute()
 assert not out.exists()and not out.is_relative_to(root)and not root.is_relative_to(out)
 def audit(event,args):
  if event.startswith(("subprocess.","socket.","os.exec","os.spawn","ctypes."))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("static CLI only",event))
 sys.addaudithook(audit)
 report=verify(root);out.mkdir(parents=True,exist_ok=False);raw=enc(report);(out/"REPORT.json").write_bytes(raw)
 print(json.dumps(dict(status=report["status"],report=pin(raw),text_bytes_delta=report["text_bytes_delta"],object_bytes_delta=report["object_bytes_delta"]),sort_keys=True))
if __name__=="__main__":main()
