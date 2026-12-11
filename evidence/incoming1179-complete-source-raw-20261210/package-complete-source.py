#!/usr/bin/env python3
"""Archive the complete incoming1179 source qualification and preserve its original failed controls."""
import argparse,ast,hashlib,importlib.util,io,json,lzma,os,shutil,stat,sys,tarfile,time,traceback
from pathlib import Path,PurePosixPath
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime"
PUB=B/"publication-incoming1179-complete-source-v1"
SOURCE_DIR=B/"input4-incoming-cache1179-source-v2/formal-v1"
PRODUCTION=T/"integrated_activation1179_incoming_cache_v2"
OLD=B/"input4-incoming-cache1179-source-v1/formal-v2"
ORIGINAL_PRODUCTION=T/"integrated_activation1179_incoming_cache"
RESTORER=B/"continuation-inputs/restore-incoming1179-complete-source-v1.py"
RESTORER_SHA="243227b1dd48d1e2936c26d8d5c349b944657c9578181527da640e66abc7d5e0"
ORIGINS=B/"continuation-inputs/incoming1179-complete-source-archive-helper-origins-v1.json"
ORIGINS_SHA="cc2a7329cf78faa6d88d916b4a78ea548ec0b86679584321308f54f6a8efc039"
SOURCE="2f97263d65a3766dbcd6a5035d0fe6074e31287b7105ba1839999720b119a4bc"
PARENT="9e65a4c25fd460a340ff76867eb41c07ae8d00bc1a04f8c4c5bd77ad73d6fe36"
PROJECT="b16f8040b50ee782c4d4470151b9b38c0d6a73e14547503475858c7ed48602f8"
CONTRACT="92edf8ddae1c558e7a5eede38e54385e0dbb2da35c1519c6363be85ba3b1e727"
CHUNK=1048576
SHARED_ORIGINAL={}
ROOTS=[
 ("complete-successful-source-qualification",SOURCE_DIR),
 ("original-source-control-construction-failure",OLD),
 ("complete-production-source-v2",PRODUCTION),
 ("complete-original-production-source",ORIGINAL_PRODUCTION)]
EXTRA=[
 B/"input4-incoming-cache1179-source-v2/aggregate.hepta",
 B/"continuation-inputs/run-input4-incoming-cache1179-source-v2.py",
 B/"continuation-inputs/run-input4-incoming-cache1179-source-v3.py",
 B/"publication-github/incoming1179-f12afc50-actual-github-receipts-v1.json"]

def need(v,m):
 if not v:raise AssertionError(m)

def sha(b):return hashlib.sha256(b).hexdigest()

def canonical(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def key(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)

def read(path,pin=None):
 path=Path(path);a=path.lstat()
 need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode) and a.st_nlink==1,"canonical entire regular input "+str(path))
 with path.open("rb") as f:
  need(key(os.fstat(f.fileno()))==key(a),"same opened full input");raw=f.read()
  need(key(os.fstat(f.fileno()))==key(a),"stable opened full input")
 need(key(path.lstat())==key(a) and len(raw)==a.st_size and (pin is None or sha(raw)==pin),"complete immutable input "+str(path))
 return raw

def save(path,value):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);raw=canonical(value)
 with path.open("xb") as f:f.write(raw)
 return dict(path=str(path),bytes=len(raw),sha256=sha(raw))

def emit(stage,**kw):print(json.dumps(dict(stage=stage,**kw),sort_keys=True),flush=True)

def tooldata(v):
 if isinstance(v,dict) and "job_id" in v:return v
 need(isinstance(v,dict),"actual tool object")
 return v.get("structuredContent") or json.loads(next(x["text"] for x in v["content"] if x["type"]=="text"))

def authority(terminal,output,job,exit_code):
 t=tooldata(terminal);need(t["job_id"]==job and t["exit_code"]==exit_code and t["state"]==("succeeded" if exit_code==0 else "failed")
  and t["output_complete"] and t["output_durable"] and t["terminal_publication_confirmed"]
  and not t["timed_out"] and not t["cancelled"] and not t["automatic_retry"],"original actual authoritative terminal "+job)
 if isinstance(output,dict) and "pages" in output:
  need(output["job_id"]==job,"original paginated identity");pages=output["pages"]
 else:pages=[output]
 parts={"stdout":[],"stderr":[]};offsets={"stdout":0,"stderr":0}
 for item in pages:
  v=tooldata(item);need(v["job_id"]==job,"same authoritative log identity")
  for stream in ("stdout","stderr"):
   row=v[stream];raw=bytes.fromhex(row["bytes_hex"])
   need(row["offset"]==offsets[stream] and raw==row["text"].encode()
    and row["next_offset"]==row["offset"]+len(raw)
    and row["size"]==t["log_bytes"][stream]["stored"],"full contiguous actual log "+stream)
   offsets[stream]=row["next_offset"];parts[stream].append(raw)
 for stream in parts:
  last=tooldata(pages[-1])[stream]
  need(last["eof"] and offsets[stream]==t["log_bytes"][stream]["stored"]==t["log_bytes"][stream]["seen"]
   and not t["log_truncated"][stream] and t["log_synced"][stream] and t["log_errors"][stream] is None,"every authoritative log byte and EOF")
 return {"job_id":job,"state":t["state"],"exit_code":exit_code,"stdout_bytes":offsets["stdout"],
  "stderr_bytes":offsets["stderr"],"stdout_sha256":sha(b"".join(parts["stdout"])),"stderr_sha256":sha(b"".join(parts["stderr"])),
  "no_timeout_or_cancel":True,"complete_durable_terminal_and_logs":True}

def test_restorer(m,restorer_raw):
 out=PUB/"restorer-controls";out.mkdir()
 dirs=[dict(path="home",original_path="/home",mode=0o755),
  dict(path="home/archive-test",original_path="/home/archive-test",mode=0o700),
  dict(path="home/archive-test/evidence",original_path="/home/archive-test/evidence",mode=0o750),
  dict(path="home/archive-test/evidence/empty",original_path="/home/archive-test/evidence/empty",mode=0o711)]
 payloads={"a.bin":bytes(range(256)),"copy.bin":bytes(range(256)),"empty.dat":b"","note.txt":b"complete evidence\n"}
 rows=[dict(path="home/archive-test/evidence/"+n,original_path="/home/archive-test/evidence/"+n,
  bytes=len(v),sha256=sha(v),mode=0o640 if n=="copy.bin" else 0o600) for n,v in sorted(payloads.items())]
 objects={sha(v):v for v in payloads.values()}
 root=dict(name="toy",original_path="/home/archive-test/evidence",archive_path="home/archive-test/evidence",mode=0o750,
  **m.root_catalog("home/archive-test/evidence",rows,dirs))
 base=dict(schema=m.SCHEMA,roots=[root],files=rows,directories=dirs,qualification_basis={},source_scripts={},scope={"toy_only":True},
  counts=dict(original_files=len(rows),original_directories=len(dirs),original_bytes=sum(r["bytes"] for r in rows),
   unique_objects=len(objects),unique_object_bytes=sum(map(len,objects.values()))))
 def make(name,catalog,changed=None):
  raw=canonical(catalog);members=[("MANIFEST.json",raw,tarfile.REGTYPE,0o444,""),("RESTORE.py",restorer_raw,tarfile.REGTYPE,0o444,"")]
  members.extend(("objects/sha256/"+h,v,tarfile.REGTYPE,0o444,"") for h,v in sorted(objects.items()))
  if changed:members=changed(members)
  path=out/(name+".tar.xz")
  with lzma.open(path,"xb",format=lzma.FORMAT_XZ,preset=1) as stream,tarfile.open(fileobj=stream,mode="w|",format=tarfile.USTAR_FORMAT) as tf:
   for spelling,data,kind,mode,link in members:
    entry=tarfile.TarInfo(spelling);entry.size=len(data) if kind==tarfile.REGTYPE else 0;entry.type=kind;entry.mode=mode;entry.uid=entry.gid=0;entry.mtime=0;entry.linkname=link
    tf.addfile(entry,io.BytesIO(data) if kind==tarfile.REGTYPE else None)
  return path,sha(path.read_bytes()),sha(raw)
 path,ap,mp=make("positive",base);positive=m.restore(path,ap,out/"positive-restored",mp)
 need(positive["original_files"]==4 and positive["unique_objects"]==3 and positive["complete_closed_root_censuses_verified"],"real restorer positive all bytes and modes")
 import copy
 mutants=[]
 def catalog_mutant(label,fn):
  v=copy.deepcopy(base);fn(v);mutants.append((label,v,None,None,None))
 catalog_mutant("duplicate-original-path",lambda v:v["files"].append(copy.deepcopy(v["files"][0])))
 catalog_mutant("undeclared-parent",lambda v:v["files"][0].update(path="missing/file",original_path="/missing/file"))
 catalog_mutant("mismatched-original-path",lambda v:v["files"][0].update(original_path="/other/path"))
 catalog_mutant("boolean-file-size",lambda v:v["files"][0].update(bytes=True))
 catalog_mutant("unknown-catalog-field",lambda v:v.update(extra="not accepted"))
 catalog_mutant("wrong-closed-root-census",lambda v:v["roots"][0].update(census_sha256="0"*64))
 catalog_mutant("wrong-total-byte-count",lambda v:v["counts"].update(original_bytes=v["counts"]["original_bytes"]+1))
 catalog_mutant("duplicate-directory",lambda v:v["directories"].append(copy.deepcopy(v["directories"][0])))
 mutants.extend([
  ("missing-object",base,lambda x:x[:-1],None,None),
  ("extra-object",base,lambda x:x+[("objects/sha256/"+sha(b"unreferenced"),b"unreferenced",tarfile.REGTYPE,0o444,"")],None,None),
  ("duplicate-archive-object",base,lambda x:x+[x[-1]],None,None),
  ("corrupt-object-bytes",base,lambda x:x[:-1]+[(x[-1][0],x[-1][1]+b"x",tarfile.REGTYPE,0o444,"")],None,None),
  ("archive-symbolic-link",base,lambda x:x[:-1]+[(x[-1][0],b"",tarfile.SYMTYPE,0o444,"/tmp/not-used")],None,None),
  ("archive-parent-path",base,lambda x:x+[("../outside",b"no",tarfile.REGTYPE,0o444,"")],None,None),
  ("wrong-archive-mode",base,lambda x:[(x[0][0],x[0][1],x[0][2],0o600,x[0][4])]+x[1:],None,None),
  ("different-embedded-restorer",base,lambda x:[x[0],(x[1][0],x[1][1]+b"\n",x[1][2],x[1][3],x[1][4])]+x[2:],None,None),
  ("wrong-external-archive-pin",base,None,"0"*64,None),
  ("wrong-external-catalog-pin",base,None,None,"0"*64)])
 outcomes=[]
 for label,catalog,change,badarchive,badmanifest in mutants:
  path,ap,mp=make(label,catalog,change)
  try:m.restore(path,badarchive or ap,out/(label+"-restored"),badmanifest or mp)
  except ValueError as exc:outcomes.append(dict(label=label,refused=True,reason=str(exc),archive_sha256=ap,manifest_sha256=mp))
  else:raise AssertionError("restorer accepted actual negative "+label)
 report=dict(status="PASS_REAL_RESTORER_POSITIVE_AND18_REFUSALS",positive=positive,negative_controls=outcomes,
  refused=len(outcomes),restorer_sha256=RESTORER_SHA,source_originals_modified=False,native_or_Torch_executed=False)
 need(len(outcomes)==18,"all fixed restorer controls")
 save(out/"report.json",report);emit("restorer-controls",status="PASS",negative_controls=len(outcomes));return report

def original_hash(path):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode),"regular original file")
 if a.st_nlink==1:
  h=hashlib.sha256();n=0
 else:
  need(str(path) in SHARED_ORIGINAL,"only the fully verified existing wheel may have multiple links")
  row=SHARED_ORIGINAL[str(path)]
  need(a.st_nlink==row["nlink"] and a.st_dev==row["device"] and a.st_ino==row["inode"]
   and a.st_size==row["bytes"] and stat.S_IMODE(a.st_mode)==row["mode"],"fixed complete original wheel physical identity")
  h=hashlib.sha256();n=0
 with path.open("rb") as stream:
  need(key(os.fstat(stream.fileno()))==key(a),"same opened entire original")
  while True:
   raw=stream.read(CHUNK)
   if not raw:break
   h.update(raw);n+=len(raw)
  need(key(os.fstat(stream.fileno()))==key(a),"stable opened original whole bytes")
 need(key(path.lstat())==key(a) and n==a.st_size,"stable complete original path")
 if a.st_nlink!=1:need(h.hexdigest()==SHARED_ORIGINAL[str(path)]["sha256"],"entire exact original wheel SHA")
 return n,h.hexdigest()

class HashReader:
 def __init__(self,stream):self.stream=stream;self.h=hashlib.sha256();self.n=0
 def read(self,n=-1):
  raw=self.stream.read(n);self.h.update(raw);self.n+=len(raw);return raw

def create_archive(path,manifest_raw,restorer_raw,representatives,identities):
 def metadata(name,data,tf):
  item=tarfile.TarInfo(name);item.size=len(data);item.mode=0o444;item.uid=item.gid=0;item.mtime=0
  tf.addfile(item,io.BytesIO(data))
 count=0
 with lzma.LZMAFile(path,"xb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,
  filters=[{"id":lzma.FILTER_LZMA2,"preset":6,"dict_size":256*1024**2}]) as stream:
  with tarfile.open(fileobj=stream,mode="w|",format=tarfile.USTAR_FORMAT) as tf:
   metadata("MANIFEST.json",manifest_raw,tf);metadata("RESTORE.py",restorer_raw,tf)
   for h,(source,size) in sorted(representatives.items()):
    a=source.lstat();need(key(a)==identities[str(source).lstrip("/")],"unchanged original before archive stream")
    item=tarfile.TarInfo("objects/sha256/"+h);item.size=size;item.mode=0o444;item.uid=item.gid=0;item.mtime=0
    with source.open("rb") as src:
     need(key(os.fstat(src.fileno()))==key(a),"same opened archive source");reader=HashReader(src);tf.addfile(item,reader)
     need(reader.n==size and reader.h.hexdigest()==h and key(os.fstat(src.fileno()))==key(a),"all entire archived CAS bytes")
    need(key(source.lstat())==key(a),"original unchanged after archival stream")
    count+=1
    if count%10000==0:emit("archive-stream",objects=count,total=len(representatives),compressed_bytes=path.stat().st_size)
 return count+2

def compare_all_originals(m,manifest,identities,root_walks,restored):
 checked=0
 for row in manifest["files"]:
  source=Path(row["original_path"]);target=restored/"restored"/row["path"]
  need(key(source.lstat())==identities[row["path"]],"original physical identity unchanged "+str(source))
  need(original_hash(source)==(row["bytes"],row["sha256"]) and stat.S_IMODE(source.stat().st_mode)==row["mode"],"entire original bytes and mode unchanged")
  need(m.file_hash(target)==(row["bytes"],row["sha256"]) and stat.S_IMODE(target.stat().st_mode)==row["mode"],"independent full restored bytes and mode")
  checked+=1
  if checked%25000==0:emit("independent-original-versus-restored",checked=checked,total=len(manifest["files"]))
 for row in manifest["directories"]:
  source=Path(row["original_path"]);target=restored/"restored"/row["path"]
  need(stat.S_ISDIR(source.lstat().st_mode) and source.resolve(strict=True)==source
   and stat.S_IMODE(source.lstat().st_mode)==stat.S_IMODE(target.lstat().st_mode)==row["mode"],"all original/restored directory modes")
 for spelling,expected in root_walks.items():
  root=Path(spelling);actual=[]
  for base,ds,fs in os.walk(root,followlinks=False):
   ds.sort();fs.sort();p=Path(base);s=p.lstat();need(stat.S_ISDIR(s.st_mode),"unchanged real original directory")
   actual.append((p.relative_to(root).as_posix(),"directory",stat.S_IMODE(s.st_mode),0))
   for name in fs:
    p=Path(base)/name;s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"unchanged regular original file")
    actual.append((p.relative_to(root).as_posix(),"file",stat.S_IMODE(s.st_mode),s.st_size))
  need(sorted(actual)==expected,"complete closed original root census unchanged "+spelling)
 return dict(status="PASS_EVERY_RESTORED_ORIGINAL_BYTE_MODE_AND_CLOSED_ROOT_CENSUS",
  original_files=checked,original_directories=len(manifest["directories"]),closed_roots=len(root_walks),
  original_bytes=manifest["counts"]["original_bytes"],every_original_rehashed=True,every_restored_original_rehashed=True,
  originals_modified=False,native_or_Torch_or_cold_executed=False)

def split_archive(m,archive,archive_bytes,archive_sha):
 out=PUB/"parts";out.mkdir();rows=[];offset=0;joined=hashlib.sha256()
 with archive.open("rb") as src:
  while True:
   data=src.read(9000000)
   if not data:break
   name="complete-raw-evidence.tar.xz.part%04d"%len(rows);path=out/name
   with path.open("xb") as target:target.write(data)
   actual=read(path);need(actual==data,"every actual split byte")
   joined.update(actual)
   rows.append(dict(index=len(rows),path=str(path),name=name,offset=offset,bytes=len(data),
    sha256=sha(data),git_blob_sha1=hashlib.sha1(("blob %d\0"%len(data)).encode()+data).hexdigest(),mode=stat.S_IMODE(path.stat().st_mode)))
   offset+=len(data)
 need(offset==archive_bytes and joined.hexdigest()==archive_sha,"every part exactly reassembles full archive SHA")
 with archive.open("rb") as src:
  for row in rows:
   actual=read(row["path"],row["sha256"]);need(src.read(len(actual))==actual,"part-by-part full original archive bytes")
  need(src.read(1)==b"","exact original archive EOF")
 report=dict(schema="heptatorch.incoming1179.complete-raw-evidence.parts.v1",archive_path=str(archive),
  archive_bytes=archive_bytes,archive_sha256=archive_sha,part_size_limit=9000000,parts=rows,
  reassembled_bytes=offset,reassembled_sha256=joined.hexdigest(),every_part_compared_to_original_archive=True,
  original_archive_preserved=True,github_transport_performed=False)
 save(PUB/"parts.json",report);return report


def function_bytes(raw,name):
 tree=ast.parse(raw);items=[x for x in tree.body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name==name]
 need(len(items)==1,"unique complete archival helper "+name)
 return (ast.get_source_segment(raw.decode(),items[0])+"\n").encode()
def verify_helper_origins():
 v=json.loads(read(ORIGINS,ORIGINS_SHA));old=read(Path(v["origin_path"]),v["origin_sha256"]);current=read(Path(__file__).resolve())
 need(v["schema"]=="heptatorch.incoming1179-complete-source-archive.helper-origins.v1","whole helper provenance")
 for name,row in v["helpers"].items():
  before=function_bytes(old,name);after=function_bytes(current,name)
  need(sha(before)==row["original_sha256"] and sha(after)==row["derived_sha256"],"complete helper source identity")
  forward=before
  for edit in row["edits"]:
   a,b=edit["before"].encode(),edit["after"].encode()
   need(edit["count"]==1 and forward.count(a)==1,"one explicit archive schema change");forward=forward.replace(a,b,1)
  need(forward==after,"whole original archival helper plus declared schema change")
  inverse=after
  for edit in reversed(row["edits"]):inverse=inverse.replace(edit["after"].encode(),edit["before"].encode(),1)
  need(inverse==before,"complete original archival helper inverse")
 row=v["restorer"];original=read(Path(row["original_path"]),row["original_sha256"]);actual=read(RESTORER,RESTORER_SHA)
 need(sha(actual)==row["derived_sha256"],"complete actual restorer identity")
 forward=original
 for edit in row["edits"]:
  a,b=edit["before"].encode(),edit["after"].encode();need(edit["count"]==1 and forward.count(a)==1,"exact restorer schema change");forward=forward.replace(a,b,1)
 need(forward==actual and len(row["edits"])==1,"entire original restorer changes only the schema identity")
 return v
def load_restorer():
 raw=read(RESTORER,RESTORER_SHA);spec=importlib.util.spec_from_file_location("incoming1179_complete_source_restorer",RESTORER)
 module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
 exec(compile(raw,str(RESTORER),"exec",dont_inherit=True,optimize=0),module.__dict__)
 return module,raw
def wrapper_authority(path,job,exit_code,pin=None):
 v=json.loads(read(path,pin))
 return authority(v["actual_terminal_tool_response"],v["actual_full_output_tool_response"],job,exit_code)
def verify_qualification(args):
 report_raw=read(SOURCE_DIR/"report.json",args.source_report_sha256);s=json.loads(report_raw)
 need(s["status"]=="PASS_INCOMING_CACHE1179_COMPLETE_SOURCE_LOCAL_REFUSALS_ALL_COMPILER_UNITS_AND_ORIGINAL800" and s["source_sha256"]==SOURCE,
  "actual completed incoming source qualification")
 need((s["project_sha256"],s["source_contract_sha256"],s["functions"],s["source_inputs"],s["units"])==(PROJECT,CONTRACT,1179,1137,24),
  "complete exact source production identity and denominators")
 need((s["local_corrupted_candidates"],s["local_production_refusals"],s["contract_refusals"])==(31,62,5)
  and s["whole_actual_to_original800_source_chain_verified"],"all original source controls and canonical800 inverse")
 need(all(s[k] is False for k in ("native_runtime_or_Torch_or_linker_executed","cold_build_started","qualification_from_other_images_transferred","full_pytorch_rewrite_complete")),
  "source-only actual qualification")
 source_authority=authority(json.loads(read(SOURCE_DIR/"authoritative-terminal.json",args.source_authority_sha256)),
  json.loads(read(SOURCE_DIR/"authoritative-output.json","502f3ba852576366f2da37fc0659b39bf70f479c2aaf4a498c4af76654b2f605")),
  "1a2646b2315-10ced-83f5",0)
 need(source_authority["stdout_bytes"]==7510 and source_authority["stderr_bytes"]==0,"complete original actual source streams")
 need(len(s["processes"])==3 and [p["timeout_seconds"] for p in s["processes"]]==[1800,3600,5400],"all unchanged original stage budgets")
 for p in s["processes"]:
  need(p["exit_code"]==0 and not p["timed_out"] and p["stdout_EOF"] and p["stderr_EOF"],"complete successful child stage")
  for stream in ("stdout","stderr"):
   data=read(Path(p[stream+"_path"]),p[stream+"_sha256"])
   need(len(data)==p[stream+"_bytes"],"complete original child stream bytes")
 for name,row in s["reports"].items():need(len(read(SOURCE_DIR/name,row["sha256"]))==row["bytes"],"entire exact compiler/control/inverse report")
 read(PRODUCTION/"project.py",PROJECT);c=json.loads(read(PRODUCTION/"source-contract.json",CONTRACT))
 need(c["source_sha256"]==SOURCE and len(c["local_inputs"])==12 and c["parent_source_sha256"]==PARENT,"all complete production inputs")
 for name,pin in c["local_inputs"].items():read(PRODUCTION/name,pin)
 source=read(SOURCE_DIR/"sealed/aggregate.hepta",SOURCE)
 need(read(B/"input4-incoming-cache1179-source-v2/aggregate.hepta",SOURCE)==source,"whole candidate bytes identical")
 seal=json.loads(read(SOURCE_DIR/"sealed/report.json"))
 need(seal["functions"]==1179 and seal["changed_parent_functions"]==1 and seal["added_functions"]==2 and seal["complete_final1177_byte_inverse"]
  and seal["whole_actual_to_original800_source_chain_verified"] and seal["canonical800_sha256"]=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
  and seal["native_execution_performed"] is False and seal["numerical_qualification_transferred"] is False,"complete original source and canonical boundaries")
 inputs=json.loads(read(SOURCE_DIR/"sealed/source-inputs.json"));need(type(inputs)is dict and len(inputs)==1137,"complete source input map")
 compiler=json.loads(read(SOURCE_DIR/"compiler-preflight/report.json"))
 need(compiler["source_sha256"]==SOURCE and compiler["units"]==24 and len(compiler["processes"])==24
  and all(p["exit_code"]==0 and p["stderr_bytes"]==0 for p in compiler["processes"]),"all actual unchanged compiler units")
 controls=json.loads(read(SOURCE_DIR/"local-source-controls/report.json"))
 need((controls["corrupted_candidates"],controls["production_refusals"],len(controls["contract_refusals"]))==(31,62,5),"every fixed source refusal")
 failed=json.loads(read(OLD/"failure.json","44738f5aa909de889c8cd81ce2906e736fdc5e398b1590029a283b3b3ad3a092"))
 need(failed["status"]=="FAIL_SOURCE_ONLY" and failed["stage"]=="local31-complete-source-controls"
  and len(failed["processes"])==1 and failed["processes"][0]["exit_code"]==1 and failed["native_runtime_executed"] is False,"original failed construction retained")
 previous=json.loads(read(OLD/"authoritative-terminal-and-complete-output.json","9c968631660843980bd9682bc0efd8f127c66f07793da15ed0658b9e3642bd60"))
 old_authority=authority(previous["authority"],previous["output"],"1a2645a1b8e-10ced-8342",1)
 before=read(ORIGINAL_PRODUCTION/"source_controls.py","8f385a99fe75c5035f5c34d47cc6ade34745c7b2ba5a7892c2ec28c2ae096201")
 after=read(PRODUCTION/"source_controls.py","9c7a18e47286712215d452dbf26b6d8c24b0ee565583bbf3f286714f495123bb")
 old_line=b'yield "wrong-version-preflight-kind",edit(replace,b\'{"value":3}\',b\'{"value":2}\',count=2,ordinal=0),False'
 new_line=old_line.replace(b"count=2",b"count=3")
 need(before.count(old_line)==1 and after.count(new_line)==1 and before.replace(old_line,new_line,1)==after and after.replace(new_line,old_line,1)==before,
  "entire original source control recovered; only expected literal multiplicity changed")
 return dict(status="PASS_INCOMING1179_ALL_ACTUAL_SOURCE_EVIDENCE_BINDINGS_ONLY",source_sha256=SOURCE,parent_source_sha256=PARENT,
  project_sha256=PROJECT,source_contract_sha256=CONTRACT,source_report_sha256=sha(report_raw),complete_source_inputs=len(inputs),
  source_authority=source_authority,original_source_failure_authority=old_authority,all_original_control_bytes_recovered=True,
  local_corrupted_candidates=31,production_refusals=62,contract_refusals=5,compiler_units=24,
  old_source_failure_retained=True,native_qualification_transferred=False,new_native_or_Torch_execution=False)
def create_catalog(m,qualification,origins):
 files={};directories={};identities={};representatives={};root_walks={};closure=[]
 def directory(path):
  path=Path(path)
  if path==Path("/"):return
  name=path.as_posix().lstrip("/")
  if name in directories:return
  s=path.lstat();need(path.is_absolute() and path.resolve(strict=True)==path and stat.S_ISDIR(s.st_mode),"canonical original directory")
  directory(path.parent);directories[name]=dict(path=name,original_path=str(path),mode=stat.S_IMODE(s.st_mode))
 def add_file(path,expected=None):
  path=Path(path);need(path.is_absolute() and path.resolve(strict=True)==path,"canonical original file "+str(path))
  name=path.as_posix().lstrip("/")
  if name not in files:
   directory(path.parent);a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,"regular single-link original")
   size,digest=original_hash(path);need(key(path.lstat())==key(a),"stable original after complete hash")
   files[name]=dict(path=name,original_path=str(path),bytes=size,sha256=digest,mode=stat.S_IMODE(a.st_mode));identities[name]=key(a)
   if digest in representatives:need(representatives[digest][1]==size,"same complete content identity")
   else:representatives[digest]=(path,size)
  row=files[name]
  if expected is not None:
   need(set(expected)<={"sha256","bytes","mode"} and {"sha256","bytes"}<=set(expected),"whole input binding shape")
   need(all(row[k]==v for k,v in expected.items()),"whole historical input unchanged "+str(path))
  return row
 def walk(root):
  directory(root);rows=[]
  for base,ds,fs in os.walk(root,followlinks=False):
   ds.sort();fs.sort();p=Path(base);s=p.lstat()
   need(stat.S_ISDIR(s.st_mode) and p.resolve(strict=True)==p,"complete real original directory")
   directory(p);rows.append((p.relative_to(root).as_posix(),"directory",stat.S_IMODE(s.st_mode),0))
   for name in fs:
    path=p/name;row=add_file(path);rows.append((path.relative_to(root).as_posix(),"file",row["mode"],row["bytes"]))
  return sorted(rows)
 roots=ROOTS+[("archival-restorer-controls",PUB/"restorer-controls")]
 for label,root in roots:
  need(root.is_dir(),"required closed original evidence root "+str(root));root_walks[str(root)]=walk(root)
  emit("closed-original-root",name=label,files=sum(x[1]=="file" for x in root_walks[str(root)]),registered_files=len(files))
 source_map=SOURCE_DIR/"sealed/source-inputs.json";sources=json.loads(read(source_map))
 need(type(sources)is dict and len(sources)==1137,"all actual source qualification inputs")
 for path,row in sources.items():add_file(Path(path),row)
 closure.append(dict(kind="every-source-qualification-input",path=str(source_map),sha256=sha(read(source_map)),entries=len(sources)))
 for path in EXTRA+[ORIGINS,RESTORER,Path(__file__).resolve(),Path(origins["origin_path"]),Path(origins["restorer"]["original_path"]),
  PUB/"qualification-verification.json",PUB/"resource-admission.json",PUB/"restorer-controls/report.json"]:add_file(path)
 rows=sorted(files.values(),key=lambda r:r["path"]);dirs=sorted(directories.values(),key=lambda r:(len(PurePosixPath(r["path"]).parts),r["path"]))
 root_rows=[dict(name=name,original_path=str(root),archive_path=str(root).lstrip("/"),mode=stat.S_IMODE(root.stat().st_mode),
  **m.root_catalog(str(root).lstrip("/"),rows,dirs)) for name,root in roots]
 counts=dict(original_files=len(rows),original_directories=len(dirs),original_bytes=sum(r["bytes"] for r in rows),
  unique_objects=len(representatives),unique_object_bytes=sum(n for path,n in representatives.values()))
 scripts={str(path):{k:files[str(path).lstrip("/")][k] for k in ("bytes","sha256","mode")} for path in
  (Path(__file__).resolve(),RESTORER,ORIGINS,PRODUCTION/"preflight.py",PRODUCTION/"seal.py",PRODUCTION/"source_controls.py")}
 manifest=dict(schema=m.SCHEMA,roots=root_rows,files=rows,directories=dirs,qualification_basis=qualification,source_scripts=scripts,
  scope=dict(complete_declared_original_closed_roots=True,all_source_qualification_inputs=True,
   all_original_failed_source_control_records=True,all_compiler_inputs_outputs_objects_and_full_source_inverse=True,
   all_external_reference_installation_members_archived=False,reference_reexecution_not_claimed=True,
   original_failed_control_construction_and_complete_producers_preserved=True,only_archival_storage_deduplicated=True,
   source_originals_modified=False,new_native_or_Torch_execution=False,cold_build_launched=False,
   native_qualification_transferred=False,archive_does_not_relocate_absolute_execution_contracts=True,closure_manifests=closure),counts=counts)
 return manifest,representatives,identities,root_walks
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument("--source-report-sha256",required=True);a.add_argument("--source-authority-sha256",required=True);args=a.parse_args()
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12),"isolated unoptimized source-only packaging")
 started=time.monotonic();need(not PUB.exists(),"new independent archive directory")
 free=shutil.disk_usage(B).free
 available=int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024
 need(free>=12*1024**3 and available>=4*1024**3,"complete archive resource admission")
 origins=verify_helper_origins();qualification=verify_qualification(args);m,restorer_raw=load_restorer()
 PUB.mkdir(mode=0o700);save(PUB/"resource-admission.json",dict(free_disk_bytes=free,available_memory_bytes=available,minimum_disk_bytes=12*1024**3,
  minimum_memory_bytes=4*1024**3,lzma_dictionary_bytes=256*1024**2,native_or_Torch_executed=False))
 save(PUB/"qualification-verification.json",qualification);controls=test_restorer(m,restorer_raw)
 manifest,representatives,identities,root_walks=create_catalog(m,qualification,origins);manifest_raw=canonical(manifest)
 need(len(manifest_raw)<=268435456,"whole source manifest within unchanged restorer limit")
 with (PUB/"MANIFEST.json").open("xb") as f:f.write(manifest_raw)
 with (PUB/"RESTORE.py").open("xb") as f:f.write(restorer_raw)
 emit("complete-source-evidence-catalog",**manifest["counts"],closed_roots=len(manifest["roots"]),manifest_sha256=sha(manifest_raw))
 archive=PUB/"complete-raw-evidence.tar.xz";members=create_archive(archive,manifest_raw,restorer_raw,representatives,identities)
 archive_bytes,archive_sha=m.file_hash(archive);need(members==manifest["counts"]["unique_objects"]+2,"whole physical archive member census")
 save(PUB/"archive-index.json",dict(schema="heptatorch.incoming1179.complete-source.archive.v1",archive_path=str(archive),
  archive_bytes=archive_bytes,archive_sha256=archive_sha,manifest_bytes=len(manifest_raw),manifest_sha256=sha(manifest_raw),
  restorer_sha256=RESTORER_SHA,physical_tar_members=members,counts=manifest["counts"],roots=manifest["roots"],
  numerical_qualification_claimed=False,old_source_failure_retained=True))
 emit("complete-archive-written",bytes=archive_bytes,sha256=archive_sha)
 restored=PUB/"roundtrip-v1";restoration=m.restore(archive,archive_sha,restored,sha(manifest_raw))
 independent=compare_all_originals(m,manifest,identities,root_walks,restored)
 save(PUB/"roundtrip-verification.json",dict(**independent,archive_sha256=archive_sha,manifest_sha256=sha(manifest_raw),restorer_report=restoration))
 parts=split_archive(m,archive,archive_bytes,archive_sha)
 compressed=PUB/"MANIFEST.json.xz"
 with lzma.LZMAFile(compressed,"xb",format=lzma.FORMAT_XZ,check=lzma.CHECK_CRC64,preset=6) as f:f.write(manifest_raw)
 with lzma.open(compressed,"rb") as f:need(f.read()==manifest_raw,"complete separately compressed manifest bytes")
 report=dict(status="PASS_INCOMING1179_COMPLETE_SOURCE_EVIDENCE_AND_FULL_RESTORE_ONLY",source_sha256=SOURCE,parent_source_sha256=PARENT,
  source_report_sha256=args.source_report_sha256,source_authority_sha256=args.source_authority_sha256,
  project_sha256=PROJECT,source_contract_sha256=CONTRACT,functions=1179,changed_functions=["incoming_construct"],added_functions=2,unchanged_parent_functions=1176,
  **manifest["counts"],closed_roots=len(manifest["roots"]),archive_bytes=archive_bytes,archive_sha256=archive_sha,
  physical_tar_members=members,manifest_bytes=len(manifest_raw),manifest_sha256=sha(manifest_raw),
  manifest_compressed_bytes=m.file_hash(compressed)[0],manifest_compressed_sha256=m.file_hash(compressed)[1],
  restorer_sha256=RESTORER_SHA,helper_origins_sha256=ORIGINS_SHA,restorer_refusals=18,
  parts=len(parts["parts"]),parts_manifest_sha256=sha(read(PUB/"parts.json")),
  roundtrip_verification_sha256=sha(read(PUB/"roundtrip-verification.json")),
  old_source_failure_retained=True,all_external_reference_installation_members_archived=False,
  native_qualification_transferred=False,new_native_or_Torch_or_cold_execution=False,
  full_pytorch_rewrite_complete=False,github_uploaded=False,seconds=time.monotonic()-started)
 save(PUB/"report.json",report)
 emit("complete-publication-preparation",status=report["status"],source_sha256=SOURCE,archive_bytes=archive_bytes,
  archive_sha256=archive_sha,parts=len(parts["parts"]),original_files=manifest["counts"]["original_files"],report_sha256=sha(read(PUB/"report.json")))
if __name__=="__main__":
 try:main()
 except BaseException as error:
  if PUB.exists() and not (PUB/"failure.json").exists():save(PUB/"failure.json",dict(status="FAIL_SOURCE_EVIDENCE_ARCHIVING_ONLY",
   error=repr(error),traceback=traceback.format_exc(),source_originals_modified=False,native_or_Torch_or_cold_executed=False))
  raise
