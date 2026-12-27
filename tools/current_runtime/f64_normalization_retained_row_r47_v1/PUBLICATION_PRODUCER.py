import sys,os,stat,json,hashlib,pathlib,types,zlib,tempfile,traceback,ast,lzma,base64
from pathlib import Path
raw=sys.stdin.buffer.read();q=json.loads(raw);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
P=O/"repository"/q["namespace"];P.mkdir(parents=True)
watch={}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(e):return{k:e[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct original")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single original file");b=f.read();z=os.fstat(f.fileno())
 need(all(getattr(a,k)==getattr(z,k)==getattr(p.lstat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable original")
 need(pin(b)==ident(e),"full original pin "+str(p));watch[str(p)]=dict(path=str(p),**pin(b));return b
def put(path,b):
 if not isinstance(b,bytes):b=enc(b)
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:need(f.write(b)==len(b),"whole output");f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==b,"whole output readback");return dict(path=str(path),**pin(b))
def write(n,b):
 p=pathlib.PurePosixPath(n);need(not p.is_absolute()and".."not in p.parts,"package member");return put(P/n,b)
def gitblob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def gittree(rows):
 tree={}
 for n,e in rows.items():
  parts=n.split("/");at=tree
  for p in parts[:-1]:at=at.setdefault(p,{})
  need(parts[-1]not in at,"unique Git member");at[parts[-1]]=e["git_blob_sha1"]
 def go(node):
  body=[]
  for name,value in sorted(node.items(),key=lambda x:(x[0]+("/"if isinstance(x[1],dict)else"")).encode()):
   mode="40000"if isinstance(value,dict)else"100644";digest=go(value)if isinstance(value,dict)else value
   body.append(mode.encode()+b" "+name.encode()+b"\0"+bytes.fromhex(digest))
  data=b"".join(body);return hashlib.sha1(b"tree "+str(len(data)).encode()+b"\0"+data).hexdigest()
 return go(tree)
put(O/"REQUEST.raw.json",raw)
try:
 final=json.loads(read(q["final_handoff"]));H=json.loads(read(final["original384_handoff"]));R=json.loads(read(final["report"]));SH=json.loads(read(final["static_handoff"]));I=json.loads(read(final["source_index"]));BI=json.loads(read(SH["parent_index"]))
 need(final["summary"]==dict(original_cases=384,original_before_passed=272,actual_passed=384,fixed_cleanup_cases=112,regressions=0,frames=349152,owner_reads=1760,native_processes=768),"finite exact original result")
 need(final["full3918_on_this_image"]is None and final["full_SOURCE_admission"]is None,"open broader qualifications")
 parent=Path(q["parent_root"]);parentrows={};provider={};provider_bytes={}
 for n,e in q["parent_files"].items():
  b=read(dict(path=str(parent/n),**e));parentrows[n]=dict(**pin(b),git_blob_sha1=gitblob(b))
  key=(len(b),pin(b)["sha256"]);provider.setdefault(key,dict(kind="parent_package",member=n));provider_bytes.setdefault(key,b)
 need(len(parentrows)==52 and{p.relative_to(parent).as_posix()for p in parent.rglob("*")if p.is_file()}==set(parentrows),"complete fixed combined52 membership")
 source_groups={};endpoints={}
 for side,index in(("before",BI),("after",I)):
  source_groups[side]={};endpoints[side]={}
  for g in("source82","client14","canonical_client14"):
   source_groups[side][g]={n:read(e)for n,e in index[g].items()};endpoints[side][g]={n:pin(b)for n,b in source_groups[side][g].items()}
   need(len(source_groups[side][g])==(82 if g=="source82"else 14),"whole source populations")
   for n,b in source_groups[side][g].items():
    key=(len(b),pin(b)["sha256"]);provider[key]=dict(kind="assembly",side=side,group=g,member=n);provider_bytes[key]=b
 for g in("client14","canonical_client14"):need(source_groups["before"][g]==source_groups["after"][g],"whole28 clients unchanged")
 Traw=read(final["transform"]);Vraw=read(final["verifier"])
 T=types.ModuleType("publication_exact_transform");exec(compile(Traw,final["transform"]["path"],"exec"),T.__dict__)
 need(T.forward(source_groups["before"]["source82"])==source_groups["after"]["source82"]and T.inverse(source_groups["after"]["source82"])==source_groups["before"]["source82"],"full82 source forward/inverse")
 write("source/TRANSFORM.py",Traw);write("source/INDEPENDENT_VERIFIER.py",Vraw);write("source/FUNCTION_BEFORE.hepta",T.BEFORE);write("source/FUNCTION_AFTER.hepta",T.AFTER)
 write("materialize.py",q["reader"].encode());compile(q["reader"],str(P/"materialize.py"),"exec")
 write("PUBLICATION_PRODUCER.py",read(q["controller"]))
 write("PARENT.json",dict(schema="r47.f64-normalization-retention.parent.v1",namespace=q["parent_namespace"],commit=q["parent_commit"],tree=gittree(parentrows),files={n:ident(e)for n,e in parentrows.items()}))
 spec=dict(schema="r47.f64-normalization-retention.endpoints.v1",before=endpoints["before"],after=endpoints["after"],limits=I["limits"],counts={k:I[k]for k in("functions","blocks","instructions","external_calls","unit_count")},native=final["native"],actual_source_index=final["source_index"],actual_parent_index=SH["parent_index"],changed_functions=[T.NAME],unchanged_clients=28)
 write("SOURCE_ENDPOINTS.json",spec)
 paths={};unique={};included={}
 def add(e):
  b=read(e);key=e["sha256"]+":"+str(e["bytes"]);paths[e["path"]]=key;included[e["path"]]=dict(path=e["path"],**ident(e))
  if key not in unique:
   v=dict(**pin(b))
   try:v["utf8"]=b.decode("utf-8")
   except UnicodeDecodeError:v["base64"]=base64.b64encode(b).decode()
   unique[key]=v
  return b
 def add_generated(path,b):
  e=dict(path=str(path),**pin(b));return add(e),e
 for e in(q["final_handoff"],final["original384_handoff"],H["report"],final["source_index"],final["static_handoff"],SH["parent_index"],SH["report"],SH["proof"],SH["request"],SH["controller"],final["collector_actual_authority"],final["collector_preparation_authority"],H["original_four_controls"],H["all_inputs"],H["all_output_artifacts"],H["complete_before_after"]["file"],H["complete_verification"]["file"],q["collector_controller"],q["collector_request"]):add(e)
 for e in R["preserved_originals"]:add(e)
 for e in H["all_actual_authorities"].values():add(e)
 cold=json.loads(add(final["cold_handoff"]))
 for k in("report","original65","controller","request"):add(cold[k])
 NH=json.loads(add(H["original_four_controls"]));coldA=NH["actual_authorities"]["candidate-cold"];add(coldA)
 for g in NH["groups"]:
  for k in("controller","request","launch","complete_inverse","original_request","original_launch","context","source"):add(g[k])
  cq=json.loads(add(g["request"]))
  for e in(cq["controls"]["plan"],cq["controls"]["reference"],cq["controls"]["worker"],cq["comparator"]):add(e)
  for e in cq["owner_dependencies"]:add(e)
  old=json.loads(read(g["complete_inverse"]));add(json.loads(old["before_request_utf8"])["source"])
 # The original full archive CLI has already fully recomputed all raw wire/Owner evidence.
 public_job=q["full_cli_job"];D=Path("/home/qq/.local/state/hepta-runtime-mac-worker/jobs")/public_job;files={};whole={}
 for name in("request.json","stdout.log","stderr.log","exit.json","exit.witness.json"):
  b=(D/name).read_bytes();e=dict(path=str(D/name),**pin(b));need(read(e)==b,"complete public CLI durable input");files[name]=e;whole[name]=b.decode()
 need(not(D/"stdin.bin").exists()and"stdin"not in q["full_cli_launch"],"original declared CLI has no stdin")
 rt=json.loads(whole["request.json"]);ex=json.loads(whole["exit.json"]);wi=json.loads(whole["exit.witness.json"]);api=q["full_cli_api_status"];streams=q["full_cli_api_streams"];L=q["full_cli_launch"]
 need(rt["job_id"]==ex["job_id"]==wi["job_id"]==api["job_id"]==streams["job_id"]==public_job and rt["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==api["launch_nonce"],"exact completed CLI identity")
 need(rt["args"]==L["args"]and rt["executable"]==L["executable"]and rt["env"]==L["env"]and rt["cwd"]==L.get("cwd")and rt["timeout_seconds"]==300 and rt["memory_max_bytes"]==2147483648,"original unchanged CLI resources")
 need(wi["exit_sha256"]==files["exit.json"]["sha256"],"original CLI witness")
 for x in(ex,api):need(x["exit_code"]==0 and not x["timed_out"]and not x["cancelled"]and x["output_complete"]and x["output_durable"],"actual full CLI passed")
 for stream in("stdout","stderr"):
  e=streams[stream];b=whole[stream+".log"].encode();need(e["offset"]==0 and e["eof"]and e["size"]==e["next_offset"]==len(b)and e["text"].encode()==bytes.fromhex(e["bytes_hex"])==b,"complete API stream")
 need(whole["stderr.log"]=="","full archive CLI stderr")
 fullR=json.loads(whole["stdout.log"]);rp=Path(q["full_cli_report_path"]);rb=rp.read_bytes();need(json.loads(rb)==fullR and fullR["recorded_actual_passed"]==384 and fullR["all_original_comparisons_owner_wire_recomputed"],"original complete archive result")
 reportpin=dict(path=str(rp),**pin(rb));add(reportpin)
 auth=dict(schema="r47.complete-original-public-cli-authority.v1",job_id=public_job,nonce=rt["launch_nonce"],five=files,whole_five_utf8=whole,stdin_absent=True,api_status=api,api_streams=streams,expected_launch=L,expected_exit_code=0)
 ap=put(O/"FULL_ARCHIVE_CLI_ACTUAL_AUTHORITY.json",auth);add(ap)
 add(q["full_package_handoff"])
 table=dict(schema="r47.lossless-complete-selected-records.v1",paths=paths,records=unique)
 rawtable=enc(table);xz=lzma.compress(rawtable,format=lzma.FORMAT_XZ,preset=9);de=lzma.LZMADecompressor();need(de.decompress(xz)==rawtable and de.eof and not de.unused_data,"complete lossless record compression")
 b64=base64.b64encode(xz);parts=[]
 for j,start in enumerate(range(0,len(b64),48000)):
  name="evidence/records-"+str(j).zfill(4)+".b64";part=b64[start:start+48000];write(name,part);parts.append(dict(path=name,**pin(part)))
 write("RECORDS.json",dict(schema=table["schema"],parts=parts,packed=pin(xz),decoded=pin(rawtable),source_paths=len(paths),records=len(unique)))
 refs=dict(final_handoff=q["final_handoff"],collector_controller=q["collector_controller"],collector_request=q["collector_request"],cold_authority=coldA,full_archive_cli_authority=ap,full_archive_cli_report=reportpin,full_archive_handoff=q["full_package_handoff"])
 write("RECORDED.json",refs)
 originalinputs=json.loads(read(H["all_inputs"]));external={n:dict(path=n,**ident(e))for n,e in originalinputs.items()if n not in paths}
 ep=put(O/"EXTERNAL_ORIGINAL_RAW_RECORD_INDEX.json",external)
 write("EXTERNAL_EVIDENCE.json",dict(scope="All original paths are provenance keys. This source reader does not fetch those external files. Complete raw wire/Owner contents remain in the independently verified full archive.",complete_original_input_index=H["all_inputs"],complete_actual_output_index=H["all_output_artifacts"],full_archive=q["full_package_handoff"],full_archive_actual_cli=ap,raw_members_not_embedded=len(external),all_embedded_original_records={n:included[n]for n in sorted(included)},full_SOURCE=None,full3918_on_this_image=None))
 write("README.md",q["readme"].encode())
 write("QUALIFICATION.json",dict(native=final["native"],source_index=final["source_index"],actual_summary=final["summary"],original_matching_population=384,original14limits=I["limits"],original64cold=True,raw_wire_owner_external=True,whole_raw_wire_owner_verified_by_actual_collector=True,whole_raw_wire_owner_recomputed_by_full_archive_cli=True,source_reader_recomputes_original_numerical_comparisons=True,compiler_executed_by_reader=False,native_executed_by_reader=False,full3918=None,full_SOURCE=None))
 rows={}
 for f in sorted(P.rglob("*")):
  if f.is_file():b=f.read_bytes();rows[f.relative_to(P).as_posix()]=dict(**pin(b),git_blob_sha1=gitblob(b))
 manifest=dict(schema="r47.f64-normalization-retention.package.v1",namespace=q["namespace"],files={n:ident(e)for n,e in rows.items()});mp=write("PACKAGE_MANIFEST.json",manifest);lp=write("LOCK.json",dict(schema="r47.f64-normalization-retention.lock.v1",manifest=ident(mp)))
 for n in("PACKAGE_MANIFEST.json","LOCK.json"):b=(P/n).read_bytes();rows[n]=dict(**pin(b),git_blob_sha1=gitblob(b))
 index=put(O/"PHYSICAL_FILES_INDEX.json",dict(namespace=q["namespace"],package_root=str(P),files=rows,count=len(rows),bytes=sum(e["bytes"]for e in rows.values()),namespace_tree=gittree(rows)))
 L=dict(host="ai395",executable="/usr/bin/python3",args=["-I","-S","-B",str(P/"materialize.py"),"--parent-package",str(parent),"--output",q["cli_output"]],env={},nice=0,timeout_seconds=300,memory_max_bytes=2147483648,idempotency_key="r47-f64-normalization-retained-row-lean-default-cli-v1")
 launch=put(O/"DECLARED_CLI.json",L)
 hp=put(O/"HANDOFF.json",dict(status="PASS_F64_NORMALIZATION_RETAINED_ROW_LEAN_SOURCE_PREPARATION",namespace=q["namespace"],package_root=str(P),parent_root=str(parent),parent_namespace=q["parent_namespace"],files=len(rows),bytes=sum(e["bytes"]for e in rows.values()),namespace_tree=gittree(rows),manifest=mp,lock=lp,physical_index=index,reader=dict(path=str(P/"materialize.py"),**pin(q["reader"].encode())),declared_cli=launch,record_files=len(paths),unique_record_files=len(unique),compressed_records=pin(xz),recorded_actual_summary=final["summary"],source_index=final["source_index"],native=final["native"],full_archive=q["full_package_handoff"],full_archive_actual_cli=ap,external_raw_index=ep,original_actual_handoff=q["final_handoff"],actual_cli=None,native_executed=False,compiler_executed=False,Torch_executed=False,full3918=None,full_SOURCE=None))
 put(O/"ALL_READ_INPUTS.json",watch)
 print(json.dumps(dict(status="PASS_F64_NORMALIZATION_RETAINED_ROW_LEAN_SOURCE_PREPARATION",handoff=hp,physical_index=index,files=len(rows),bytes=sum(e["bytes"]for e in rows.values()),namespace_tree=gittree(rows),declared_cli=launch),sort_keys=True),flush=True)
except BaseException as e:
 put(O/"FAILURE.json",dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()));traceback.print_exc();raise SystemExit(1)
