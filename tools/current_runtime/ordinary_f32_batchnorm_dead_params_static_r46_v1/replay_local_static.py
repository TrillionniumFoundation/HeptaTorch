#!/usr/bin/env python3
"""Replay the bounded BatchNorm dead-parameter increment and its recorded owner19 objects."""
import argparse,ast,base64,copy,hashlib,json,os,stat,struct,sys,types,zlib
from pathlib import Path,PurePosixPath
TARGET="batchnorm_eval"
OWNER="scan3920v1_19"
CONTEXTS=("cold_qualified_6333","current_static_5309")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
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
 keys=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in keys)
 return b
def module(raw,name,path):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec"),m.__dict__)
 return m
def elf(b):
 assert b[:6]==b"\x7fELF\x02\x01"and struct.unpack_from("<HH",b,16)==(1,62)
 off=struct.unpack_from("<Q",b,40)[0];stride,count,si=struct.unpack_from("<HHH",b,58)
 assert stride==64 and off+count*stride<=len(b)and 0<si<count
 ss=[struct.unpack_from("<IIQQQQIIQQ",b,off+i*stride)for i in range(count)]
 def data(i):
  s=ss[i];assert s[4]+s[5]<=len(b);return b[s[4]:s[4]+s[5]]
 def word(t,i):
  assert 0<=i<len(t);return t[i:t.index(b"\0",i)].decode("ascii")
 names=data(si);text=0;relas=0;functions={};sections=[]
 for i,s in enumerate(ss):
  if s[1]!=8:data(i)
  if s[2]&4:text+=s[5];sections.append(dict(name=word(names,s[0]),bytes=s[5]))
  if s[1]==4:assert s[9]==24 and s[5]%24==0;relas+=s[5]//24
  if s[1]==2:
   assert s[9]==24 and s[5]%24==0;strings=data(s[6])
   for p in range(s[4],s[4]+s[5],24):
    no,info,other,idx,value,size=struct.unpack_from("<IBBHQQ",b,p)
    if info&15==2 and idx:
     assert idx<len(ss);sec=ss[idx];assert sec[2]&4 and value+size<=sec[5]
     name=word(strings,no);assert name not in functions
     functions[name]=dict(bytes=size,value=value,section=idx,binding=info>>4,code_sha256=hashlib.sha256(b[sec[4]+value:sec[4]+value+size]).hexdigest())
 return dict(text_bytes=text,object_bytes=len(b),external_relocations=relas,executable_sections=sections,functions=functions)
def verify(namespace):
 root=Path(namespace).resolve();L=js(read_regular(root/"LOCK.json"))
 assert L["schema"]=="heptatorch.batchnorm-dead-params-local-static.v1"
 assert L["local_only"]and not L["compiler_or_native_execution_permitted"]
 actual={p.relative_to(root).as_posix()for p in root.rglob("*")if p.is_file()}
 assert actual==set(L["files"])|{"LOCK.json"}
 F={}
 for rel,row in L["files"].items():
  p=PurePosixPath(rel);assert not p.is_absolute()and ".."not in p.parts and str(p)==rel
  b=read_regular(root/rel);assert pin(b)=={k:row[k]for k in("bytes","sha256")}
  assert row["mode"]=="100644"and row["git_blob"]==hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
  b.decode("utf-8");F[rel]=b
 P=module(F["proof/READBUF_TYPED_PARSER.py"],"_bn3_readbuf_parser",root/"proof/READBUF_TYPED_PARSER.py")
 T=module(F["proof/TRANSFORM.py"],"_bn3_transform",root/"proof/TRANSFORM.py")
 M=module(F["proof/build.py"],"_bn3_original_unit_parser",root/"proof/build.py")
 E=js(F["proof/BOTH_CONTEXTS_TYPED_PROOF.json"])
 def put_fixture(rel,b):
  if isinstance(b,str):b=b.encode()
  assert rel in F and F[rel]==b
  parts=PurePosixPath(rel).parts;assert parts[0]=="functions"and parts[1]in CONTEXTS and parts[2]in("before","after")and parts[3]==TARGET+".hepta"
  expected=E[parts[1]][parts[2]]
  assert pin(b)=={k:expected[k]for k in("bytes","sha256")}
  return copy.deepcopy(expected)
 original=F["proof/ORIGINAL_STATIC_CONTROLLER.py"].decode()
 tree=ast.parse(original)
 functions={n.name:n for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)and n.name in("liveproof","prove")}
 assignments={n.targets[0].id:n for n in ast.walk(tree)if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in("selected","expected_edges")}
 assert set(functions)=={"liveproof","prove"}and set(assignments)=={"selected","expected_edges"}
 selection=js(F["proof/VERIFIER_SELECTION.json"])
 assert selection["whole_original_controller"]==pin(F["proof/ORIGINAL_STATIC_CONTROLLER.py"])
 for name,node in {**functions,**assignments}.items():
  assert pin(ast.get_source_segment(original,node).encode())==selection["selected_original_source_segments"][name]
 env=dict(P=P,T=T,copy=copy,put=put_fixture)
 nodes=[assignments["selected"],assignments["expected_edges"],functions["liveproof"],functions["prove"]]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),"<original-bn3-proof-functions-only>","exec"),env)
 calculated={}
 inverse=js(F["proof/WHOLE_FUNCTION_INVERSE.json"])
 for label in CONTEXTS:
  before=F["functions/"+label+"/before/"+TARGET+".hepta"].decode()
  after=F["functions/"+label+"/after/"+TARGET+".hepta"].decode()
  assert T.transform(before)==after and T.inverse(after)==before
  row=inverse[label];assert row["whole_before"]==before and row["whole_after"]==after and row["exact_reverse"]
  assert enc(row["edits"])==enc(list(T.EDITS))
  calculated[label]=env["prove"](label,before)
 assert enc(calculated)==F["proof/BOTH_CONTEXTS_TYPED_PROOF.json"]
 assert calculated["cold_qualified_6333"]["block_count"]==25 and calculated["cold_qualified_6333"]["operation_count"]==79
 assert calculated["current_static_5309"]["block_count"]==21 and calculated["current_static_5309"]["operation_count"]==62
 guards=js(F["evidence/SCOPE.json"])
 assert guards["geometry_math_allocator_and_all_calls_opaque"]and guards["no_scope_extension"]
 for name,body in guards["whole_guards"].items():
  assert F["scope/"+name+".hepta"].decode()==body and P.parse_whole(body)["name"]==name
 vf=P.parse_whole(guards["whole_guards"]["valid_f32"])
 assert [o["attrs"]["function"]for b in vf["blocks"].values()for o in b["ops"]if o["op"]=="call"]==["valid","tensor_dtype","terror"]
 units={side:F["owner19/"+side+".hepta"]for side in("before","after")}
 U={side:M.parse_source(b,unit=True)for side,b in units.items()};b,a=U["before"],U["after"]
 assert set(b["definitions"])==set(a["definitions"])and len(b["definitions"])==104
 assert b["signatures"]==a["signatures"]and list(b["signatures"])==list(a["signatures"])and len(b["signatures"])==215
 assert b["imports"]==a["imports"]and list(b["imports"])==list(a["imports"])and b["exports"]==a["exports"]and b["calls"]==a["calls"]
 assert {n for n in b["definitions"]if b["definitions"][n]!=a["definitions"][n]}=={TARGET}
 before=F["functions/cold_qualified_6333/before/"+TARGET+".hepta"];after=F["functions/cold_qualified_6333/after/"+TARGET+".hepta"]
 assert b["definitions"][TARGET]==before and a["definitions"][TARGET]==after
 assert units["before"].count(before)==units["after"].count(after)==1
 assert units["before"].replace(before,after,1)==units["after"]and units["after"].replace(after,before,1)==units["before"]
 K=js(F["evidence/SOURCE_CONTRACT.json"]);assert K["owner"]==OWNER and K["target"]==TARGET and K["limits"]==M.LIMITS
 for side,p in U.items():
  counts=dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(units[side]))
  assert K[side]==dict(whole=pin(units[side]),counts=counts)
  assert counts["blocks"]==1100 and counts["instructions"]==5092
  calls=sum(n.decode()in p["imports"]for n in M.CALL.findall(units[side]));assert calls==834
 assert K["unchanged_external_import_slots"]==[dict(name=n,ordinal=i,signature=repr(b["signatures"][n]))for i,n in enumerate(b["signatures"])if n in b["imports"]]
 assert K["external_call_sites"]==834 and K["changed_source_lines"]==7 and K["no_new_helper"]
 R=js(F["evidence/MEASUREMENT.json"]);IR=js(F["evidence/INDEPENDENT_OBJECT_READ.json"]);objects={}
 for side in("before","after"):
  item=js(F["objects/"+side+".elf.zlib.json"]);packed=base64.b64decode(item["base64"],validate=True);assert pin(packed)==item["compressed"]
  z=zlib.decompressobj();raw=z.decompress(packed,1048577)
  assert len(raw)<=1048576 and z.eof and not z.unused_data and not z.unconsumed_tail
  assert pin(raw)==item["uncompressed"]=={k:R["products"][side]["object"][k]for k in("bytes","sha256")}
  e=elf(raw);assert e==IR["products"][side]and set(e["functions"])==set(U[side]["definitions"])
  assert e["text_bytes"]==R["products"][side]["elf"]["text_bytes"]and e["external_relocations"]==R["products"][side]["external_relocations"]==834
  bn=e["functions"][TARGET]
  assert R["products"][side]["elf"]["symbols"]==[dict(name=TARGET,bytes=bn["bytes"],section=bn["section"],type=(bn["binding"]<<4)|2,value=bn["value"])]
  assert pin(units[side])=={k:R["products"][side]["source"][k]for k in("bytes","sha256")}
  objects[side]=dict(pin=pin(raw),metrics=e)
 assert objects["before"]["pin"]=={k:R["baseline_original_object"][k]for k in("bytes","sha256")}=={k:K["original_object"][k]for k in("bytes","sha256")}
 assert objects["after"]["metrics"]["text_bytes"]-objects["before"]["metrics"]["text_bytes"]==R["text_bytes_delta"]==IR["text_delta"]==-235
 assert objects["after"]["pin"]["bytes"]-objects["before"]["pin"]["bytes"]==R["object_bytes_delta"]==IR["object_delta"]==-240
 assert R["original14_limits"]==M.LIMITS and R["no_new_helpers"]and R["no_behavior_qualification"]and R["no_full65_cold_qualification"]and R["no_machine_image_gain_claim"]
 assert len(R["processes"])==len(R["exact_subprocess_stdin_FIFO_write_opens"])==2
 for process,side in zip(R["processes"],("before","after")):
  assert process["name"]==side and process["started"]and process["exit_code"]==0 and process["stdout_EOF"]and process["stderr_EOF"]and process["stderr_bytes"]==0
  assert dict(bytes=process["input_bytes"],sha256=process["input_sha256"])==pin(units[side])
  assert dict(bytes=process["stdout_bytes"],sha256=process["stdout_sha256"])==objects[side]["pin"]
 changed={n:dict(before=old,after=objects["after"]["metrics"]["functions"][n])for n,old in objects["before"]["metrics"]["functions"].items()if old["bytes"]!=objects["after"]["metrics"]["functions"][n]["bytes"]or old["code_sha256"]!=objects["after"]["metrics"]["functions"][n]["code_sha256"]}
 assert changed==IR["changed_function_machine_bytes"]and len(changed)==52
 assert [n for n,v in changed.items()if v["before"]["bytes"]!=v["after"]["bytes"]]==[TARGET]
 history=js(F["evidence/FIFO_WRAPPER_CONTRACT_AND_REQUEST_WHOLE_INVERSE.json"])
 c0=F["evidence/FIFO_TEMPLATE_CONTROLLER.py"].decode();c1=F["evidence/MEASUREMENT_CONTROLLER.py"].decode()
 assert history["whole_before"]==c0 and history["whole_after"]==c1 and len(history["edits"])==5
 cur=c0
 for e in history["edits"]:assert cur.count(e["before"])==1;cur=cur.replace(e["before"],e["after"],1)
 assert cur==c1
 for e in reversed(history["edits"]):assert cur.count(e["after"])==1;cur=cur.replace(e["after"],e["before"],1)
 assert cur==c0
 def top_functions(s):return{n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
 assert top_functions(c0)==top_functions(c1)
 oldq=history["whole_original_request"];newq=history["whole_new_request"];rq=copy.deepcopy(newq)
 assert sorted(k for k in set(oldq)|set(newq)if oldq.get(k)!=newq.get(k))==history["request_changed_fields"]
 for k in history["request_changed_fields"]:rq[k]=copy.deepcopy(oldq[k])
 assert enc(rq)==enc(oldq)
 repair=js(F["evidence/PREPARATION_SIGNATURE_SERIALIZATION_REPAIR.json"])
 cur=repair["whole_new_controller"]
 for e in reversed(repair["code_edits"]):assert cur.count(e["after"])==1;cur=cur.replace(e["after"],e["before"],1)
 assert cur==repair["whole_old_controller"]and repair["whole_controller_reverse_exact"]and not repair["old_product_error"]
 assert repair["original_failure"]["status"]["exit_code"]==1
 provenance=js(F["evidence/PROVENANCE.json"])
 assert provenance["parent82_client14_references_only"]and not provenance["actual4402_changed"]
 return dict(status="PASS_LOCAL_BN3_SOURCE_EFFECT_AND_RECORDED_OBJECT_EVIDENCE",scope=L["scope"],files_checked=len(L["files"])+1,complete_owner19_inverse=True,functions=104,signatures=215,blocks=1100,instructions=5092,changed_source_lines=7,deleted_parameters=3,deleted_edge_arguments=4,context_blocks=[25,21],context_operations=[79,62],all_u64_opaque_events_and_typed_edges=True,all103_other_source_bodies_and_imports_unchanged=True,recorded_objects=objects,text_bytes_delta=-235,object_bytes_delta=-240,changed_machine_function_hashes=52,changed_machine_function_sizes=[TARGET],original14_limits=M.LIMITS,no_new_source_admission_or_compilation=True,no_link_native_or_Torch_execution=True,no_full82_restore_claim=True,no_full65_cold_behavior_or_image_qualification=True,current4402_not_modified=True)
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
 assert not sys.flags.optimize
 root=Path(__file__).resolve().parent;out=args.output.absolute()
 assert not out.exists()and not out.is_relative_to(root)and not root.is_relative_to(out)
 report=verify(root);out.mkdir(parents=True,exist_ok=False);raw=enc(report);(out/"REPORT.json").write_bytes(raw)
 print(json.dumps(dict(status=report["status"],report=pin(raw),text_bytes_delta=-235,object_bytes_delta=-240),sort_keys=True))
if __name__=="__main__":main()
