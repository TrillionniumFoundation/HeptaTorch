"""Portable execution of the frozen half-view source assembler.

Inputs are exact published checkout files plus an explicitly reconstructed half18
assembly. Original absolute paths remain logical evidence keys. Every physical
read resolves through a complete size/SHA256 map; /home/qq is never a fallback.
This entry runs HIA source parsing and original static gates only.
"""
import argparse,ast,copy,hashlib,itertools,json,os,pathlib,re,stat,sys,time,traceback,types

P=pathlib.Path
PREP="tools/current_runtime/half_view_static_preparation_r47_v1"
DRAFT="tools/current_runtime/half_view_capacity_source_r47_v1"
HALF18="tools/current_runtime/lowrank_half_float8_cast_r47_v1"
F64="tools/current_runtime/f64_strided_cast_self_root_r47_v1"
UNION="tools/current_runtime/half_view_composed_source_r47_v1"
FN="rankn_cast_ad_low_scatter_valid_r46_v1"
FIXED={
 PREP+"/PREPARATION_CAPSULE.json":(58909,"1b36dda5f8ffa829d46a8f6736dc75fd8621bf85117f5e4fe28081a61871134c"),
 PREP+"/PREPARE_VIEW32.py":(12972,"4ca165b15201a0a42c515364e82885849bb4f50a2cf894c917ab11c8045af07d"),
 PREP+"/PURE_PREDICATE_PROJECTION.py":(7615,"ddacbd138ce95520527597373a6fd82589816aceb6617260cfc4337f6529935f"),
 PREP+"/REQUEST.json":(4289,"5f9b8cfe1d4f9e57daf800eb5ae5dfa93ca5f90d225e8dc9dc873ccca99fe6ad"),
 DRAFT+"/VIEW32_DRAFT_WITH_WHOLE_FUNCTION_INVERSES.json":(540301,"941024a0a8b44298abd15c4f893ef5db845c419986553b4b2e42b7daf6969b49"),
 HALF18+"/EXPECTED_SOURCE_INDEX.json":(41179,"9727107865e8040f388c5ab149979f3983e7c3510e5a002ebd8ef912702fb62f"),
 F64+"/source/FUNCTION_BEFORE.hepta":(7040,"94660156b29705532c7621635c9a7a09b2e32cf4f63e967004f2bb9532252de9"),
 F64+"/source/FUNCTION_AFTER.hepta":(7239,"319ba5f4dd575bf9e336d42270c14367549c1b0d363a73e8395a843d0a2b23bb"),
 UNION+"/LOW_SCATTER_F64_HALF_UNION.json":(94841,"80c07b2efae9ddb92f891959b7a66c2a6c81fc3c1cc543b1a9eec86291249aea")
}
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))

def need(value,message):
 if not value:raise ValueError(message)
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def pin(raw):
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git_pin(raw):
 return dict(**pin(raw),git_blob_sha1=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,"duplicate JSON key");result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def absolute(path):return P(os.path.abspath(os.fspath(path)))
def relative(name):
 path=pathlib.PurePosixPath(name)
 need(bool(name)and str(path)==name and not path.is_absolute()and".."not in path.parts,"normalized relative member")
 return path
def no_links(path):
 need(not any(p.is_symlink()for p in(path,*path.parents)),"symbolic path "+str(path))
def read_file(path,expected=None):
 path=absolute(path);no_links(path)
 with path.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular file "+str(path));raw=f.read();b=os.fstat(f.fileno())
 c=path.stat()
 need(all(getattr(a,k)==getattr(b,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable file "+str(path))
 if expected is not None:need(pin(raw)==ident(expected),"whole input identity "+str(path))
 return raw
def write_file(path,raw):
 path=absolute(path);no_links(path);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(read_file(path)==raw,"complete output readback")
 return dict(path=str(path),**pin(raw))
def replace_once(raw,before,after):
 need(raw.count(before)==1,"unique exact replacement")
 return raw.replace(before,after,1)
def apply_edits(raw,edits):
 result=raw
 for e in edits:result=replace_once(result,e["before"].encode(),e["after"].encode())
 restored=result
 for e in reversed(edits):restored=replace_once(restored,e["after"].encode(),e["before"].encode())
 need(restored==raw,"whole exact replacement inverse")
 return result
def directory_members(root):
 no_links(root);need(root.is_dir(),"assembly group exists")
 files=set()
 for path in root.rglob("*"):
  no_links(path);mode=path.lstat().st_mode
  need(stat.S_ISREG(mode)or stat.S_ISDIR(mode),"regular assembly member")
  if stat.S_ISREG(mode):files.add(path.relative_to(root).as_posix())
 return files

def verify_root_union(record,before,published):
 b=record["bodies"];f=record["fragments"]
 for row in b.values():need(git_pin(row["whole_utf8"].encode())=={k:row[k]for k in("bytes","sha256","git_blob_sha1")},"whole low-scatter body")
 need(b["common"]["whole_utf8"].encode()==before and b["published_f64"]["whole_utf8"].encode()==published,"fixed published F64 source")
 common=before.decode();joined=b["composed"]["whole_utf8"]
 need(common.replace(f["original"],f["published_f64"],1)==published.decode()and common.count(f["original"])==1,"published predicate forward")
 need(common.replace(f["original"],f["old_half_draft"],1)==b["preserved_old_half_draft"]["whole_utf8"],"old draft forward")
 for mid,key in(("published_f64","published_f64"),("preserved_old_half_draft","old_half_draft")):
  need(replace_once(b[mid]["whole_utf8"].encode(),f[key].encode(),f["composed"].encode())==joined.encode(),"both forward orders")
  undone=replace_once(joined.encode(),f["composed"].encode(),f[key].encode())
  need(replace_once(undone,f[key].encode(),f["original"].encode())==before,"both full inverse orders")
 def program(raw):
  ops=[]
  for line in raw.splitlines():
   m=re.fullmatch(r'  ([A-Za-z_][A-Za-z_0-9]*):u64 = const\(\) \{"value":([0-9]+)\}',line)
   if m:ops.append((m[1],"const",int(m[2]),None));continue
   m=re.fullmatch(r"  ([A-Za-z_][A-Za-z_0-9]*):bool = (compare\.(?:eq|ge|gt|le|lt)|bool\.(?:and|or))\(([A-Za-z_][A-Za-z_0-9]*),([A-Za-z_][A-Za-z_0-9]*)\)",line)
   need(m is not None,"pure root predicate");ops.append(m.groups())
  return ops
 programs={k:program(v)for k,v in f.items()}
 def run(ops,values):
  env=dict(values)
  for dest,op,x,y in ops:
   need(dest not in env,"unique pure SSA")
   if op=="const":need(0<=x<2**64,"u64 literal");env[dest]=x;continue
   need(x in env and y in env,"defined pure operands");a,c=env[x],env[y]
   if op.startswith("compare."):need(type(a)is int and type(c)is int,"integer pure comparison")
   else:need(type(a)is bool and type(c)is bool,"boolean pure operands")
   env[dest]=(a==c)if op=="compare.eq"else(a>=c)if op=="compare.ge"else(a>c)if op=="compare.gt"else(a<=c)if op=="compare.le"else(a<c)if op=="compare.lt"else(a and c)if op=="bool.and"else(a or c)
  need(type(env["frootok"])is bool,"root result");return env["frootok"]
 rows=[];classes={}
 for dtype,node,parent,root in itertools.product((0,3,4,5,6,7,2**64-1),(0,1,2**64-1),(0,1,2**64-1),(0,1,2**64-1)):
  v=dict(fdtype=dtype,ffour=4,fn=node,fparent=parent,froot=root)
  values={k:run(p,v)for k,p in programs.items()}
  need(values["original"]==(root==parent),"old root domain")
  need(values["published_f64"]==(root==parent or(dtype==4 and root==node)),"published F64 domain")
  need(values["old_half_draft"]==(root==parent or(dtype in(5,6)and root==node)),"old half domain")
  need(values["composed"]==(values["published_f64"]or values["old_half_draft"]),"exact safe union")
  key=(dtype==4,dtype in(5,6),root==node,root==parent,node==parent)
  need(key not in classes or classes[key]==values,"complete equality class");classes[key]=values
  rows.append(dict(dtype=str(dtype),node=str(node),parent=str(parent),root=str(root),**values))
 need(len(classes)==15 and len(rows)==189,"complete finite comparison partition")
 need(rows==record["actual_js_validation"]["result"]["observations"],"independent Python recomputation agrees with recorded exact BigInt results")
 negatives=[]
 for label,old,new in(("drop_published_F64_self_root","compare.ge(fdtype,ffour)","compare.gt(fdtype,ffour)"),("drop_original_parent_root","bool.or(froot_parent,froot_supported_self)","bool.and(froot_parent,froot_supported_self)")):
  need(f["composed"].count(old)==1,"unique negative edit")
  broken=program(f["composed"].replace(old,new,1));counterexample=None
  for row in rows:
   v=dict(fdtype=int(row["dtype"]),ffour=4,fn=int(row["node"]),fparent=int(row["parent"]),froot=int(row["root"]))
   if run(broken,v)!=row["composed"]:counterexample={k:row[k]for k in("dtype","node","parent","root")};break
  need(counterexample is not None,"negative root predicate rejected")
  negatives.append(dict(name=label,rejected=True,counterexample=counterexample))
 need(common.replace(f["original"],"<PURE>\n",1)==joined.replace(f["composed"],"<PURE>\n",1),"all other function bytes unchanged")
 return dict(status="PASS_EXACT_ROOT_UNION",representatives=189,classes=15,rows=rows,negative_controls=negatives,HIA_executed=False)

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument("--repository",required=True,type=P)
 ap.add_argument("--base-assembly",required=True,type=P,help="exact reconstructed half18 assembly root containing source82/client14/canonical-client14")
 ap.add_argument("--output",required=True,type=P)
 a=ap.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"invoke python3 -I -S -B without optimization")
 repo=absolute(a.repository);base=absolute(a.base_assembly);out=absolute(a.output);here=absolute(__file__).parent
 for path in(repo,base,here):no_links(path);need(path.is_dir(),"input directory")
 no_links(out);need(not out.exists(),"fresh output")
 for parent in(repo,base,here):
  need(out!=parent and parent not in out.parents and out not in parent.parents,"separate output, checkout and source trees")
 lock=parse(read_file(here/"LOCK.json"));manifest_raw=read_file(here/"PACKAGE_MANIFEST.json",lock["manifest"]);manifest=parse(manifest_raw)
 need(directory_members(here)==set(manifest["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"complete portable package")
 for name,row in manifest["files"].items():read_file(here/relative(name),row)
 checked={}
 for name,(size,digest)in FIXED.items():
  checked[name]=read_file(repo/relative(name),dict(bytes=size,sha256=digest))
 prep=parse(checked[PREP+"/PREPARATION_CAPSULE.json"])
 original_controller=checked[PREP+"/PREPARE_VIEW32.py"]
 original_request=checked[PREP+"/REQUEST.json"]
 original_projection=checked[PREP+"/PURE_PREDICATE_PROJECTION.py"]
 for name,raw in(("PREPARE_VIEW32.py",original_controller),("REQUEST.json",original_request),("PURE_PREDICATE_PROJECTION.py",original_projection)):
  row=prep["files"][name];need(raw==row["whole_utf8"].encode()and pin(raw)==ident(row),"exact published prepared file "+name)
 old_capsule=checked[DRAFT+"/VIEW32_DRAFT_WITH_WHOLE_FUNCTION_INVERSES.json"];C=parse(old_capsule)
 index_raw=checked[HALF18+"/EXPECTED_SOURCE_INDEX.json"];I=parse(index_raw)
 need(C["base_source_index"]["whole_utf8"].encode()==index_raw and pin(index_raw)==ident(C["base_source_index"]),"frozen index exact whole bytes")
 q0=parse(original_request)
 need(pin(original_controller)==ident(q0["controller"])and pin(original_projection)==ident(q0["predicate_projection"])and pin(old_capsule)==ident(q0["capsule"])and pin(index_raw)==ident(q0["parent_source_index"]),"all original input identities")
 need(I["unit_count"]==64 and len(I["limits"])==14 and I["limits"]==q0["limits"],"original64 and14 limits")
 correction=parse(read_file(here/"CAPSULE_CORRECTION.json"));safe_record=parse(checked[UNION+"/LOW_SCATTER_F64_HALF_UNION.json"])
 need(pin(old_capsule)==ident(correction["original"]),"original draft capsule")
 safe_capsule=apply_edits(old_capsule,correction["edits"]);need(pin(safe_capsule)==ident(correction["after"]),"corrected capsule exact bytes")
 CS=parse(safe_capsule);expected=copy.deepcopy(C)
 newrow=CS["product_changes"]["functions"][FN]
 expected["product_changes"]["functions"][FN]=newrow
 need(len(CS["local_byte_checks"])==len(C["local_byte_checks"]),"complete local checks")
 for n,row in enumerate(CS["local_byte_checks"]):
  if row["function"]==FN:expected["local_byte_checks"][n]=row
 need(CS==expected,"only declared one-function draft correction")
 need(CS["base_source_index"]==C["base_source_index"],"frozen index unchanged")
 need(newrow["before_utf8"]==safe_record["bodies"]["common"]["whole_utf8"]and newrow["after_utf8"]==safe_record["bodies"]["composed"]["whole_utf8"],"safe body selection")
 need(newrow["exact_edits"]==[dict(before=safe_record["fragments"]["original"],after=safe_record["fragments"]["composed"])],"exact safe semantic edit")
 root_check=verify_root_union(safe_record,checked[F64+"/source/FUNCTION_BEFORE.hepta"],checked[F64+"/source/FUNCTION_AFTER.hepta"])
 # Check all 110 physical files before creating output or running the assembler.
 rows=[];mapping={}
 def register(row,path,source):
  logical=row["path"];logical_path=pathlib.PurePosixPath(logical)
  need(logical_path.is_absolute()and str(logical_path)==logical and".."not in logical_path.parts,"normalized original logical path")
  path=absolute(path);raw=read_file(path,row)
  need(logical not in mapping,"one exact physical target for each logical input")
  entry=dict(original_path=logical,bytes=row["bytes"],sha256=row["sha256"],physical_path=str(path),source=source)
  mapping[logical]=entry;rows.append(entry);return raw
 for group,directory,count in GROUPS:
  need(len(I[group])==count,"complete frozen group count")
  need(directory_members(base/directory)==set(I[group]),"exact reconstructed group membership "+group)
  for name,row in I[group].items():register(row,base/directory/relative(name),dict(group=group,member=name))
 register(q0["controller"],repo/(PREP+"/PREPARE_VIEW32.py"),dict(checkout=PREP+"/PREPARE_VIEW32.py"))
 register(q0["predicate_projection"],repo/(PREP+"/PURE_PREDICATE_PROJECTION.py"),dict(checkout=PREP+"/PURE_PREDICATE_PROJECTION.py"))
 register(q0["parent_source_index"],repo/(HALF18+"/EXPECTED_SOURCE_INDEX.json"),dict(checkout=HALF18+"/EXPECTED_SOURCE_INDEX.json"))
 # Only these two complete textual edits adapt the original controller.
 edits=[
  dict(before=' path=Path(row["path"])\n',after=' path=Path(_portable_resolve(row))\n'),
  dict(before='q=parse(sys.stdin.buffer.read())\n',after='q=parse(_portable_request_raw)\n')
 ]
 derived=apply_edits(original_controller,edits);ast.parse(derived);ast.parse(original_projection)
 out.mkdir(parents=True);prepared=out/"prepared";actual=out/"static"
 original_index_pin=write_file(prepared/"ORIGINAL_SOURCE_INDEX.json",index_raw)
 original_capsule_pin=write_file(prepared/"ORIGINAL_VIEW_CAPSULE.json",old_capsule)
 safe_capsule_pin=write_file(prepared/"SAFE_VIEW_CAPSULE.json",safe_capsule)
 q=copy.deepcopy(q0);q["capsule"]=safe_capsule_pin;q["output"]=str(actual)
 qraw=enc(q);qback=copy.deepcopy(q);qback["capsule"]=q0["capsule"];qback["output"]=q0["output"]
 need(qback==q0,"only explicit capsule/output request edits")
 original_request_pin=write_file(prepared/"ORIGINAL_REQUEST.json",original_request)
 actual_request_pin=write_file(prepared/"PORTABLE_REQUEST.json",qraw)
 original_controller_pin=write_file(prepared/"ORIGINAL_PREPARE_VIEW32.py",original_controller)
 derived_controller_pin=write_file(prepared/"DERIVED_PREPARE_VIEW32.py",derived)
 controller_inverse=write_file(prepared/"CONTROLLER_FORWARD_REVERSE.json",enc(dict(whole_before_utf8=original_controller.decode(),whole_after_utf8=derived.decode(),edits=edits,whole_forward_reverse=True,original=original_controller_pin,derived=derived_controller_pin)))
 request_inverse=write_file(prepared/"REQUEST_FORWARD_REVERSE.json",enc(dict(whole_before_utf8=original_request.decode(),whole_after_utf8=qraw.decode(),changes=[dict(path=["capsule"],before=q0["capsule"],after=q["capsule"]),dict(path=["output"],before=q0["output"],after=q["output"])],full_object_inverse=True,original_raw_preserved=original_request_pin)))
 write_file(prepared/"CAPSULE_CORRECTION.json",read_file(here/"CAPSULE_CORRECTION.json"))
 root_check_pin=write_file(prepared/"LOW_SCATTER_ROOT_CHECK.json",enc(root_check))
 register(q["capsule"],P(q["capsule"]["path"]),dict(generated="exact safe capsule correction"))
 mapping_pin=write_file(prepared/"ABSOLUTE_INPUT_REBINDING.json",enc(dict(schema="r47.half19.absolute-path-byte-rebinding.v1",scope="original absolute paths are logical keys only",original_source_index=original_index_pin,original_draft=original_capsule_pin,original_request=original_request_pin,rows=rows,unmapped_read_policy="REJECT",host_path_fallback=False)))
 resolved=[]
 def resolve(row):
  logical=row["path"]
  if logical in mapping:
   e=mapping[logical];need(ident(e)==ident(row),"mapped logical identity")
   physical=P(e["physical_path"]);read_file(physical,row)
   resolved.append(dict(logical_path=logical,physical_path=str(physical),**ident(row),kind="explicit_input"))
   return str(physical)
  path=absolute(logical)
  need(str(path)==logical and actual in path.parents,"unmapped input rejected")
  read_file(path,row)
  resolved.append(dict(logical_path=logical,physical_path=logical,**ident(row),kind="new_assembler_output"))
  return logical
 # Original source code may parse and copy files, never execute a native tool.
 def audit(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):
   raise RuntimeError("portable source-static entry forbids native/compiler/network execution")
 sys.addaudithook(audit)
 start=time.time_ns();env={"__name__":"portable_half_view_static","__file__":derived_controller_pin["path"],"_portable_resolve":resolve,"_portable_request_raw":qraw}
 try:
  exec(compile(derived,derived_controller_pin["path"],"exec"),env)
 except BaseException as error:
  failure=dict(status="PORTABLE_SOURCE_STATIC_FAILED",started_time_ns=start,finished_time_ns=time.time_ns(),error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),rebinding=mapping_pin,controller_inverse=controller_inverse,request_inverse=request_inverse,original_H_job_replayed=False,compiler_executed=False,native_executed=False)
  write_file(out/"PORTABLE_FAILURE.json",enc(failure));raise
 need(env["Iraw"]==index_raw,"original complete index retained in actual assembler")
 need(env["q"]==q,"executed explicit request")
 need(env["handoff"]and env["report"]and env["ix"],"assembler actually reached original terminal gates")
 for entry in rows:read_file(P(entry["physical_path"]),entry)
 need(len({r["original_path"]for r in rows})==114,"complete110 and four control/index inputs")
 report=dict(status="PASS_PORTABLE_SOURCE_STATIC_ONLY",scope="exact frozen half18 assembly plus source-view draft and preserved published F64 predicate; not a CDE/retired-parent full composition",started_time_ns=start,finished_time_ns=time.time_ns(),rebinding=mapping_pin,read_log=resolved,controller_original=original_controller_pin,controller_effective=derived_controller_pin,controller_inverse=controller_inverse,original_request=original_request_pin,request=actual_request_pin,request_inverse=request_inverse,original_index=original_index_pin,original_capsule=original_capsule_pin,safe_capsule=safe_capsule_pin,root_union_check=root_check_pin,assembler_handoff=env["handoff"],source_index=env["ix"],original_H_job_replayed=False,compiler_executed=False,native_executed=False,cold_qualification=None,native318_qualification=None,full_SOURCE_admission=None,original14limits=q["limits"])
 result=write_file(out/"PORTABLE_REPORT.json",enc(report))
 print(json.dumps(dict(status=report["status"],report=result,source_index=env["ix"],whole_inverse=env["inverse"]),sort_keys=True),flush=True)
 return 0

if __name__=="__main__":raise SystemExit(main())
