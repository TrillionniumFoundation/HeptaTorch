#!/usr/bin/env python3
"""Replay the isolated owner19 AvgPool rank-word source increment and recorded ELF evidence."""
import argparse,base64,copy,hashlib,json,os,re,stat,struct,sys,types,zlib
from pathlib import Path,PurePosixPath
TARGET="avgpool2d_options_r46_v1"
HELPER="capacity_f32_pool_rank_extent_word_r46_v1"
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
def verify(namespace):
 root=Path(namespace).resolve();lock=js(read_regular(root/"LOCK.json"));members=lock["files"]
 assert lock["schema"]=="heptatorch.avgpool-rank-word-local-static.v1"
 actual={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
 assert actual==set(members)|{"LOCK.json"}
 files={}
 for rel,row in members.items():
  rp=PurePosixPath(rel);assert not rp.is_absolute()and ".."not in rp.parts and str(rp)==rel
  b=read_regular(root/rel);assert pin(b)=={k:row[k]for k in("bytes","sha256")},rel
  assert row["mode"]=="100644"and row["git_blob"]==hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
  b.decode("utf-8");files[rel]=b
 I=module(files["proof/READBUF_TYPED_PARSER.py"],"_pool_rank_parser",root/"proof/READBUF_TYPED_PARSER.py")
 T=module(files["proof/TRANSFORM.py"],"_pool_rank_transform",root/"proof/TRANSFORM.py")
 V=module(files["proof/INDEPENDENT_VERIFIER.py"],"_pool_rank_effect",root/"proof/INDEPENDENT_VERIFIER.py")
 M=module(files["proof/build.py"],"_pool_rank_source_parser",root/"proof/build.py")
 before=files["functions/before/"+TARGET+".hepta"].decode()
 after=files["functions/after/"+TARGET+".hepta"].decode()
 helper=files["functions/new/"+HELPER+".hepta"].decode()
 calculated,created,splice=T.transform(I,before)
 assert calculated==after and created==helper
 assert enc(splice)==files["proof/WHOLE_FUNCTION_FIVE_SPLICE_INVERSE.json"]
 units={k:files["owner19/"+k+".hepta"]for k in("before","after")}
 parsed={k:M.parse_source(b,unit=True)for k,b in units.items()}
 b,a=parsed["before"],parsed["after"];assert b["definitions"][TARGET].decode()==before and a["definitions"][TARGET].decode()==after and a["definitions"][HELPER].decode()==helper
 assert set(a["definitions"])==set(b["definitions"])|{HELPER}
 assert b["imports"]==a["imports"]and list(b["imports"])==list(a["imports"])
 assert list(a["signatures"])==list(b["signatures"])+[HELPER]
 assert a["exports"]==b["exports"]+[HELPER]
 for n in b["definitions"]:
  assert b["signatures"][n]==a["signatures"][n]
  if n!=TARGET:assert b["definitions"][n]==a["definitions"][n]and b["calls"][n]==a["calls"][n]
 assert a["calls"][TARGET]==b["calls"][TARGET]|{HELPER}
 assert a["calls"][HELPER]=={"r43_local_getw_scan3920v1_19"}
 assert [n for n,cc in a["calls"].items()if HELPER in cc]==[TARGET]
 old_export=("exports("+",".join(b["exports"])+")\n").encode()
 new_export=("exports("+",".join(a["exports"])+")\n").encode()
 assert units["before"].count(old_export)==units["before"].count(before.encode())==1
 forward=units["before"].replace(old_export,new_export,1).replace(before.encode(),after.encode(),1)+helper.encode()
 assert forward==units["after"]and forward.endswith(helper.encode())
 reverse=forward[:-len(helper.encode())].replace(after.encode(),before.encode(),1).replace(new_export,old_export,1)
 assert reverse==units["before"]
 effect=V.verify(I,before,after,helper,a["signatures"])
 assert enc(effect)==files["proof/COMPLETE43_BLOCK_TYPED_OPAQUE_FIVE_SITE_PROOF.json"]
 contract=js(files["evidence/SOURCE_CONTRACT.json"])
 assert contract["owner"]==OWNER and M.LIMITS==contract["limits"]
 for side,p in parsed.items():
  expected=contract[side];counts=dict(functions=p["functions"],blocks=p["blocks"],instructions=p["instructions"],signatures=len(p["signatures"]),source_bytes=len(units[side]))
  assert expected==dict(counts=counts,whole=pin(units[side]))
 assert contract["unchanged_external_import_slots"]==[dict(name=n,ordinal=i,signature=repr(sig))for i,(n,sig)in enumerate(b["imports"].items())]
 external=lambda p:sum(sum(1 for n in M.CALL.findall(body)if n.decode()in p["imports"])for body in p["definitions"].values())
 assert external(b)==external(a)==contract["external_call_sites"]==787

 scope=js(files["evidence/SCOPE.json"])
 assert scope["target"]==TARGET and scope["owner"]==OWNER and scope["helper"]==HELPER
 assert enc(scope["self_guard_and_origins"])==enc(effect["same_full_guard_prefix_and_input_origins"])
 for n,row in scope["guards"].items():
  body=files["scope/"+n+".hepta"];assert pin(body)==row["pin"]
  p=I.parse_whole(body.decode());assert p["name"]==n
  sig=(tuple(t.encode()for _,t in p["params"]),tuple(t.encode()for t in p["returns"]),tuple(sorted(t.encode()for t in p["effects"])))
  assert repr(sig)==row["typed_ABI"]
 reader=files["scope/r43_local_getw_scan3920v1_19.hepta"]
 assert reader==b["definitions"]["r43_local_getw_scan3920v1_19"]==a["definitions"]["r43_local_getw_scan3920v1_19"]
 r16=files["scope/r43_local_getw_scan3920v1_16.hepta"]
 assert r16.replace(b"fn r43_local_getw_scan3920v1_16(",b"fn r43_local_getw_scan3920v1_19(",1)==reader
 observed={}
 for key,row in scope["complete_original_callers"].items():
  owner,name=key.split("::",1);body=files["scope/"+owner+"__"+name+".hepta"]
  assert pin(body)==row["whole"]and row["all_bytes_unchanged"]
  p=I.parse_whole(body.decode());assert p["name"]==name
  sig=(tuple(t.encode()for _,t in p["params"]),tuple(t.encode()for t in p["returns"]),tuple(sorted(t.encode()for t in p["effects"])))
  assert repr(sig)==row["typed_ABI"]
  hits=[o for block in p["blocks"].values()for o in block["ops"]if o["op"]=="call"and o["attrs"]=={"function":TARGET}]
  assert len(hits)==row["call_count"]==1
  if owner==OWNER:assert b["definitions"][name]==body==a["definitions"][name]
  observed[key]=pin(body)
 assert len(observed)==3
 measurement=js(files["evidence/MEASUREMENT.json"]);results={}
 for side in("before","after"):
  packed=js(files["objects/"+side+".elf.zlib.json"])
  compressed=base64.b64decode(packed["base64"],validate=True)
  assert pin(compressed)==packed["compressed"]
  dec=zlib.decompressobj();raw=dec.decompress(compressed,1048577)
  assert len(raw)<=1048576 and dec.eof and not dec.unused_data and not dec.unconsumed_tail
  assert pin(raw)==packed["uncompressed"]=={k:measurement["products"][side]["object"][k]for k in("bytes","sha256")}
  value=elf(raw);wanted=measurement["products"][side]
  assert dict(text_bytes=value["text_bytes"],symbols=value["symbols"])==wanted["elf"]
  assert value["external_relocations"]==wanted["external_relocations"]==787
  assert {k:wanted["source"][k]for k in("bytes","sha256")}==pin(units[side])
  results[side]=dict(object=pin(raw),**value)
 assert results["after"]["text_bytes"]-results["before"]["text_bytes"]==measurement["text_bytes_delta"]==-380
 assert results["after"]["object"]["bytes"]-results["before"]["object"]["bytes"]==measurement["object_bytes_delta"]==32
 assert measurement["original14_limits"]==M.LIMITS
 assert measurement["no_link_or_native_or_Torch"]and measurement["no_full65_cold_qualification"]and measurement["no_behavior_qualification"]and measurement["no_machine_image_gain_claim"]
 assert len(measurement["processes"])==2
 for p,side in zip(measurement["processes"],("before","after")):
  assert p["name"]==side and p["started"]and p["exit_code"]==0 and p["stdout_EOF"]and p["stderr_EOF"]and p["stderr_bytes"]==0
  assert dict(bytes=p["input_bytes"],sha256=p["input_sha256"])==pin(units[side])
  assert dict(bytes=p["stdout_bytes"],sha256=p["stdout_sha256"])==results[side]["object"]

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
 return dict(status="PASS_LOCAL_OWNER19_SOURCE_EFFECT_AND_RECORDED_OBJECT_EVIDENCE",
  scope=lock["scope"],files_checked=len(members)+1,complete_owner19_inverse=True,
  old_ABI_import_slots_and_all_other_local_functions_unchanged=True,
  typed_blocks=43,changed_blocks=4,helper_sites=5,inlined_word_reads=10,
  all_u64_words_and_addresses=True,independent_ordered_opaque_effect_exact=True,
  source_counts={k:contract[k]["counts"]for k in("before","after")},
  original_callers=observed,recorded_objects=results,text_bytes_delta=-380,object_bytes_delta=32,
  original_compiler_sha256=measurement["compiler"]["sha256"],original14_limits=M.LIMITS,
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
 print(json.dumps(dict(status=report["status"],report=pin(raw),text_bytes_delta=-380,object_bytes_delta=32),sort_keys=True))
if __name__=="__main__":main()
