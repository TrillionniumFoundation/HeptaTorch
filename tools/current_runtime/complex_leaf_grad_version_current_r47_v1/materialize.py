"""Apply the published direct complex-leaf version fix to the exact current generic source.
This entry executes source checks only; it never invokes the compiler, native, or Torch.
"""
import argparse,ast,base64,hashlib,json,os,re,stat,sys,time,traceback,types,zlib
from pathlib import Path
RT="tools/current_runtime/source/runtime.hepta"
OW="tools/current_runtime/source/units/complex_ad_high_r46_v1.hepta"
MF="tools/current_runtime/source/manifest.json"
NAME="complex_ad_backward_r46_v1"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return {k:e[k] for k in("bytes","sha256")}
def unique(pairs):
 out={}
 for k,v in pairs:need(k not in out,"duplicate JSON key");out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
INPUTS={}
ARCHIVED={}
ARCHIVE_PIN=None
def read(p,e=None):
 p=Path(p)
 if str(p) in ARCHIVED:
  row=ARCHIVED[str(p)];b=row["utf8"].encode();need(pin(b)==ident(row),"complete archived source contract")
  if e is not None:need(pin(b)==ident(e),"exact archived input "+str(p))
  INPUTS[str(p)]=dict(path=str(p),**pin(b));return b
 need(p.is_absolute() and not any(x.is_symlink() for x in(p,*p.parents)),"absolute ordinary input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link input");b=f.read();c=os.fstat(f.fileno())
 d=p.lstat();need(all(getattr(a,k)==getattr(c,k)==getattr(d,k) for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 if e is not None:need(pin(b)==ident(e),"exact input "+str(p))
 need(str(p) not in INPUTS or ident(INPUTS[str(p)])==pin(b),"one input identity")
 INPUTS[str(p)]=dict(path=str(p),**pin(b));return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 need(not any(x.is_symlink() for x in(p,*p.parents)),"ordinary output path")
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole output readback")
 return dict(path=str(p),**pin(b))
def module(p,e,name):
 m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
 exec(compile(read(p,e),str(p),"exec"),m.__dict__);return m
def members(p):
 result=set()
 for f in p.rglob("*"):
  need(not f.is_symlink(),"no symlink member")
  mode=f.lstat().st_mode;need(stat.S_ISREG(mode) or stat.S_ISDIR(mode),"ordinary member")
  if stat.S_ISREG(mode):result.add(f.relative_to(p).as_posix())
 return result
def constant_projection(old,current,removed,kept,literal):
 text=old.decode();lines=text.splitlines(True)
 removal="  "+removed+':u64 = const() {"value":'+str(literal)+"}\n"
 keeper="  "+kept+':u64 = const() {"value":'+str(literal)+"}\n"
 need(lines.count(removal)==lines.count(keeper)==1,"one declared old literal and dominating keeper")
 ri=lines.index(removal);ki=lines.index(keeper);need(ki<ri,"earlier definition")
 block=lambda i:max(j for j in range(i+1)if lines[j].startswith("block "))
 need(block(ri)==block(ki),"same basic block")
 end=next((j for j in range(ri+1,len(lines))if lines[j].startswith("block ")or lines[j]=="end\n"),len(lines))
 token=re.compile(r"(?<![A-Za-z_0-9])"+re.escape(removed)+r"(?![A-Za-z_0-9])")
 references=[];out=[]
 for i,line in enumerate(lines):
  if i==ri:continue
  op,sep,attrs=line.partition(" {")
  if token.search(op):
   need(ri<i<end,"all rewritten operands dominated in same block")
   need(not line.startswith(("fn ","block ")),"do not replace definitions or labels")
   references.append(dict(line=i+1,before=line,after=token.sub(kept,op)+sep+attrs))
   line=token.sub(kept,op)+sep+attrs
  out.append(line)
 result="".join(out).encode();need(result==current and len(references)==1,"exact one-literal projection of whole function")
 return dict(before=pin(old),after=pin(current),removed=removed,kept=kept,type="u64",literal=literal,block=lines[block(ri)].strip(),references=references,whole_exact=True)
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--base-assembly",required=True,type=Path);ap.add_argument("--base-index",required=True,type=Path);ap.add_argument("--output",required=True,type=Path)
 a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"python -I -S -B without optimization")
 here=Path(__file__).absolute().parent;base=a.base_assembly.absolute();ip=a.base_index.absolute();out=a.output.absolute()
 need(base.is_dir() and not out.exists() and out!=base and base not in out.parents and out not in base.parents and out!=here and here not in out.parents and out not in here.parents,"fresh separate candidate")
 cfg=parse(read(here/"INPUTS.json"))
 lock=parse(read(here/"LOCK.json"));manifest_raw=read(here/"PACKAGE_MANIFEST.json",lock["manifest"]);manifest=parse(manifest_raw)
 need(members(here)==set(manifest["files"])|{"PACKAGE_MANIFEST.json","LOCK.json"},"exact complete package membership")
 for n,e in manifest["files"].items():read(here/n,e)
 global ARCHIVED,ARCHIVE_PIN
 transport=read(here/"SOURCE_CONTRACTS.json.zlib.b64",cfg["source_contract_archive"]["transport"]);need(transport.endswith(b"\n") and b"\n" not in transport[:-1],"one canonical base64 line")
 packed=base64.b64decode(transport[:-1],validate=True);need(pin(packed)==cfg["source_contract_archive"]["packed"],"exact compressed contract stream");dc=zlib.decompressobj();decoded=dc.decompress(packed)+dc.flush()
 need(dc.eof and not dc.unused_data and not dc.unconsumed_tail and pin(decoded)==cfg["source_contract_archive"]["decoded"],"single exact archived contract stream")
 archive=parse(decoded);need(archive["schema"]=="r47.current-complex-source-contract-bytes.v1","explicit contract record archive")
 ARCHIVED=archive["files"];ARCHIVE_PIN=dict(path=str(here/"SOURCE_CONTRACTS.json.zlib.b64"),**pin(transport),packed=pin(packed),decoded=pin(decoded))
 for n,e in ARCHIVED.items():need(Path(n).is_absolute() and pin(e["utf8"].encode())==ident(e),"complete logical archived input")
 frozen=parse(read(here/"FROZEN_PARENT_INDEX.json",cfg["source_index"]));expected=parse(read(here/"FROZEN_CANDIDATE_INDEX.json",cfg["expected_candidate_index"]))
 rawI=read(ip);I=parse(rawI)
 for group in("source82","client14","canonical_client14"):need({n:ident(e)for n,e in I[group].items()}=={n:ident(e)for n,e in frozen[group].items()},"exact frozen parent member identities")
 need(all(I[k]==frozen[k]for k in("schema","functions","blocks","instructions","external_calls","unit_count","limits")),"exact frozen parent source profile")
 actual_parent_index=dict(path=str(ip),**pin(rawI))
 need(I["schema"]==cfg["source_schema"] and I["unit_count"]==64 and len(I["limits"])==14 and I["limits"]==cfg["limits"],"exact current generic64/14")
 groups=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14));raws={}
 for group,directory,count in groups:
  need(len(I[group])==count and members(base/directory)==set(I[group]),"whole input population "+group)
  raws[group]={n:read(base/directory/n,e)for n,e in I[group].items()}
  if group!="source82":
   for n,b in raws[group].items():ast.parse(b,n)
 before=raws["source82"];B=module(base/"source82"/"tools/current_runtime/build.py",cfg["builder"],"_current_complex_original_builder")
 need(B.LIMITS==I["limits"],"original builder fourteen limits")
 T=module(here/"donor/TRANSFORM.py",cfg["donor"]["TRANSFORM.py"],"_published_complex_transform")
 V=module(here/"donor/INDEPENDENT_VERIFIER.py",cfg["donor"]["INDEPENDENT_VERIFIER.py"],"_published_complex_verifier")
 A=module(here/"donor/APPLY_FUNCTION_INCREMENT.py",cfg["donor"]["APPLY_FUNCTION_INCREMENT.py"],"_published_complex_apply")
 old=B.parse_source(before[RT]);need({k:old[k]for k in("functions","blocks","instructions")}=={k:I[k]for k in("functions","blocks","instructions")},"parent aggregate counts")
 need(old["definitions"][NAME]==read(here/"donor/FUNCTION_BEFORE.hepta",cfg["donor"]["FUNCTION_BEFORE.hepta"]),"complete unrepaired preimage")
 intake=parse(read(cfg["intake"]["path"],cfg["intake"]));contract_rows={};cse=[]
 cse_rules={"complex_ad_leaf_state_r44_v1":("sz","f1",8),"typed_descriptor":("v13","v11",0),"unifiedhalf2876_previous_typed_descriptor":("v10","v8",0)}
 need(set(intake["changed_contracts"])==set(cse_rules) and len(intake["contracts"])==61,"fixed61 complete native contracts")
 for name,row in intake["contracts"].items():
  current=read(row["current"]["path"],row["current"]);original=read(row["original"]["path"],row["original"])
  need(old["definitions"][name]==current,"current full contract "+name)
  if name in cse_rules:cse.append(dict(name=name,**constant_projection(original,current,*cse_rules[name])))
  else:need(original==current,"unchanged original contract "+name)
  contract_rows[name]=dict(current=row["current"],original=row["original"],whole_equal=original==current)
 reverse_runtime=before[RT]
 for row in cse:
  n=row["name"];r=intake["contracts"][n];reverse_runtime=reverse_runtime.replace(read(r["current"]["path"],r["current"]),read(r["original"]["path"],r["original"]),1)
 restored=B.parse_source(reverse_runtime)
 need(restored["signatures"]==old["signatures"] and restored["instructions"]==old["instructions"]+3 and restored["blocks"]==old["blocks"],"three original pure constants and whole runtime ABI")
 need({n for n in old["definitions"]if old["definitions"][n]!=restored["definitions"][n]}==set(cse_rules),"only exact three dependency constant projections")
 refs={}
 for n,e in intake["official_headers"].items():
  need(not e.get("missing"),"fixed official source present")
  raw=read(e["file"]["path"],e["file"]);original=e["original"]
  need(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==original["git_blob"],"official fixed full Git blob")
  need(original["fixed_commit"]==cfg["fixed_torch_commit"],"fixed Torch source revision")
  refs[n]=e
 need(b"clone_obey_contract(new_grad, variable)"in read(refs["accumulate_grad.h"]["file"]["path"],refs["accumulate_grad.h"]["file"]),"fixed original clone branch")
 need(b".copy_(new_grad)"in read(refs["grad_layout_contract.h"]["file"]["path"],refs["grad_layout_contract.h"]["file"]),"fixed dense gradient copy")
 root=base/"source82/tools/current_runtime/source"
 after,proof=A.apply(before,B,T,V,root,I["limits"])
 need(after[RT].count(read(here/"donor/FUNCTION_AFTER.hepta",cfg["donor"]["FUNCTION_AFTER.hepta"]))==1,"exact published repaired body")
 need(A.inverse(after,before,B,T,V,root,I["limits"])==before,"original apply full inverse")
 parsed=B.parse_source(after[RT]);changed={n for n in before if before[n]!=after[n]}
 need(changed=={RT,OW,MF},"exact three changed files")
 need(parsed["functions"]==I["functions"] and parsed["blocks"]==I["blocks"]+2 and parsed["instructions"]==I["instructions"]+12,"one function12 instructions2 blocks")
 bads={
 "wrong_leaf":T.apply(old["definitions"][NAME]).replace(b"compare.eq(civ_kind,civ_zero)",b"compare.ne(civ_kind,civ_zero)",1),
 "wrong_binding":T.apply(old["definitions"][NAME]).replace(b"compare.eq(civ_grad,civ_empty)",b"compare.ne(civ_grad,civ_empty)",1),
 "wrong_bump_target":T.apply(old["definitions"][NAME]).replace(b"call(civ2_s,civ2_in)",b"call(civ2_s,civ2_node)",1),
 "accept_failed_bump":T.apply(old["definitions"][NAME]).replace(b"compare.eq(civ_bumped,civ_one)",b"compare.ne(civ_bumped,civ_one)",1)}
 negative={}
 for name,bad in bads.items():
  try:V.verify(old["definitions"][NAME],bad,old["signatures"])
  except(AssertionError,ValueError,KeyError)as e:negative[name]=dict(rejected=True,error_type=type(e).__name__,text=str(e),body=pin(bad))
  else:raise AssertionError("accepted invalid control "+name)
 need(len(negative)==4,"four mutation rejections")
 out.mkdir(parents=True)
 oldpins={n:pin(b)for n,b in before.items()};newpins={n:pin(b)for n,b in after.items()}
 inverse=dict(schema="r47.current-generic.complex-leaf.complete82-client28.v1",parent_index=actual_parent_index,before82=oldpins,after82=newpins,changed={n:dict(before_utf8=before[n].decode(),after_utf8=after[n].decode(),before=pin(before[n]),after=pin(after[n]))for n in sorted(changed)},client14={n:pin(b)for n,b in raws["client14"].items()},canonical_client14={n:pin(b)for n,b in raws["canonical_client14"].items()},all28_unchanged=True)
 fwd=dict(before);rev=dict(after)
 for n,e in inverse["changed"].items():fwd[n]=e["after_utf8"].encode();rev[n]=e["before_utf8"].encode()
 need(fwd==after and rev==before,"whole82 bidirectional byte equality")
 ir=enc(inverse);packed=zlib.compress(ir,9);dc=zlib.decompressobj();decoded=dc.decompress(packed)+dc.flush();need(dc.eof and not dc.unused_data and decoded==ir,"one complete inverse stream")
 inv=put(out/"COMPLETE_SOURCE82_CLIENT28_INVERSE.json.zlib",packed)
 proof.update(current_contracts=contract_rows,current_dependency_constant_projections=cse,fixed_official_sources=refs,negative_controls=negative,old_native_qualification_transferred=False)
 pp=put(out/"INDEPENDENT_PROOF.json",proof)
 indices={}
 for group,directory,count in groups:
  selected=after if group=="source82"else raws[group]
  indices[group]={n:put(out/"candidate"/directory/n,b)for n,b in sorted(selected.items())}
 newI=dict(I);newI.update(schema="r47.current-generic.complex-leaf-version-source.v1",status="PASS_STATIC_SOURCE_CANDIDATE_NATIVE_NOT_RUN",parent_index=actual_parent_index,source82=indices["source82"],client14=indices["client14"],canonical_client14=indices["canonical_client14"],blocks=parsed["blocks"],instructions=parsed["instructions"],external_calls=I["external_calls"]+4,actual_source=None,actual_cold=None,actual_native=None)
 for group,directory,count in groups:
  need(members(out/"candidate"/directory)==set(indices[group]),"complete final group")
  for n,e in indices[group].items():need(pin(Path(e["path"]).read_bytes())==ident(e),"whole final member")
 for group,_,_ in groups:need({n:ident(e)for n,e in newI[group].items()}=={n:ident(e)for n,e in expected[group].items()},"exact recorded candidate complete member bytes")
 for k in("schema","functions","blocks","instructions","external_calls","unit_count","limits"):need(newI[k]==expected[k],"exact recorded candidate source profile")
 for p,e in list(INPUTS.items()):read(p,e)
 finalI=put(out/"STATIC_SOURCE_INDEX.json",newI)
 R=dict(schema="r47.current-generic.complex-leaf-version-source-report.v1",status="PASS_CURRENT_GENERIC_COMPLEX_LEAF_SOURCE_ONLY",parent_index=actual_parent_index,index=finalI,changed_functions=[NAME],changed_files=sorted(changed),counts_before={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},counts_after={k:newI[k]for k in("functions","blocks","instructions","external_calls","unit_count")},limits=B.LIMITS,complete82_forward_inverse=True,complete28_unchanged=True,all64_original14_passed=True,proof=pp,inverse=dict(file=inv,decoded=pin(ir)),all_inputs=list(INPUTS.values()),compiler_executed=False,native_executed=False,Torch_executed=False,actual_cold=None,actual_native=None,full_SOURCE_admission=None,old_native_qualification_transferred=False,finished_time_ns=time.time_ns())
 R.update(historical_physical_input_identity_inherited=False,recorded_static_source=cfg["recorded_static_source"],frozen_parent_index=cfg["source_index"],historical_contract_archive=ARCHIVE_PIN,new_native_executed=False)
 rp=put(out/"REPORT.json",R);hp=put(out/"HANDOFF.json",dict(schema=R["schema"],status=R["status"],index=finalI,report=rp,inverse=R["inverse"],proof=pp,compiler_executed=False,native_executed=False,actual_cold=None,actual_native=None))
 print(json.dumps(dict(status=R["status"],handoff=hp,index=finalI,counts=R["counts_after"]),sort_keys=True),flush=True)
 return 0
if __name__=="__main__":raise SystemExit(main())
