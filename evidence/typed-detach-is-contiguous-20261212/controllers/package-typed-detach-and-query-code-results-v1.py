#!/usr/bin/env python3
"""Immutable compact source/results publication; no source gate or product execution."""
from pathlib import Path
import ast,base64,hashlib,io,json,lzma,os,stat,sys,tarfile,time,traceback,types
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime";C=B/"continuation-inputs"
O=B/"publication-typed-detach-and-is-contiguous-code-results-v1"
E=Path("evidence/typed-detach-is-contiguous-20261212");P=O/"payload";EP=P/E
DT=B/"typed-detach1300-draft-v1";D=B/"is-contiguous-native-draft-v1";U=B/"is-contiguous-memory-formats1313"
ROOTS=[DT,D,U]
MODULES=["tensor_typed_detach_v1","tensor_typed_detach_reference_v1","tensor_typed_detach_qualification_v1","tensor_typed_detach_qualification_v2","tensor_is_contiguous_memory_format","tensor_is_contiguous_memory_format_qualification_v1","tensor_is_contiguous_memory_format_qualification1313_v1"]
RESTORER=C/"restore-typed-detach-query-selected-v1.py";RESTORE_SHA="4b88da4a9354a624de5913a15ffbbb88a005d4e79bda41a970db0b2c9d463fa5"
TRANSPORT=C/"prepare-publication-text-zlib-transport-v1.py";TRANSPORT_SHA="d218c6e20221366de8aee3b4ad734abe749dc0f36df771fcaacb2837bdb01bcf"
WATCH={};DATA={};SELECTED={};EXTERNAL={};DIRECT={}
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def need(v,m):
 if not v:raise ValueError(m)
def sig(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def read(p,pin=None):
 p=Path(p);a=p.lstat();raw=p.read_bytes();z=p.lstat()
 need(p.is_absolute()and p.resolve(strict=True)==p and stat.S_ISREG(a.st_mode)and a.st_nlink==1 and sig(a)==sig(z)and len(raw)==a.st_size,"stable complete single-link original "+str(p))
 h=sha(raw);need(pin is None or h==pin,"whole original pin "+str(p));need(str(p)not in WATCH or WATCH[str(p)]==sig(a),"original not modified")
 WATCH[str(p)]=sig(a);return raw
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def write(p,raw,mode=0o600):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(raw)
 os.chmod(p,mode);need(p.read_bytes()==raw,"whole created bytes");return dict(path=str(p),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode=mode)
def dump(p,v):return write(p,enc(v))
def files(root):
 return sorted((p for p in root.rglob("*")if p.is_file()and not any(x.startswith(".hepta-lock-")or x=="__pycache__"for x in p.relative_to(root).parts)),key=lambda p:str(p.relative_to(root)))
def record(p,raw,role):
 s=p.lstat();return dict(path=str(p),restore_path=str(p)[1:],bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode=stat.S_IMODE(s.st_mode),role=role)
def selected(p,role,pin=None):
 p=Path(p);raw=read(p,pin);row=record(p,raw,role)
 if str(p)in SELECTED:need(SELECTED[str(p)]["sha256"]==row["sha256"],"same complete original");return
 need(str(p)not in EXTERNAL,"unambiguous selected/external scope")
 SELECTED[str(p)]=row
 if row["sha256"]in DATA:need(DATA[row["sha256"]]==raw,"no digest collision")
 else:DATA[row["sha256"]]=raw
def external(p,reason):
 p=Path(p);raw=read(p);row=record(p,raw,reason);need(str(p)not in SELECTED,"external not selected");EXTERNAL[str(p)]=row
def omit(root,p):
 rel=p.relative_to(root);parts=rel.parts
 if any(v in parts for v in ("ancestry-bytes","complete-ancestry-bytes")):return"previous parent source copies; complete pins retained, not included in compact archive"
 if "partition"in parts and p.name!="manifest.json":return"parent/independent physical source partitions; separately retained"
 if p.name in("aggregate.hepta","complete-parent.hepta","heptatorch")or p.suffix==".o":return"complete candidate/parent/native build object retained externally; this packet publishes implementation bodies and complete inverse"
 if "cold"in parts and p.suffix==".hepta":return"physical cold source unit retained externally"
 if root==U and("children"in parts or"worker-results"in parts):return"complete2730 native/pure physical raw retained externally with exact full-file manifest"
 if root==D and rel==Path("predicate-model-v2/results.jsonl"):return"complete2730 predicate model raw retained externally; unchanged program and full result hash retained"
 return None
def direct(source,relative):
 source=Path(source);relative=Path(relative);need(not relative.is_absolute()and ".."not in relative.parts,"safe publication path")
 need(str(relative)not in DIRECT or DIRECT[str(relative)]==str(source),"no publication collision");DIRECT[str(relative)]=str(source)
def verify_actual(directory,job,report_sha=None):
 a=json.loads(read(directory/"actual-authority-raw-v1.json"))
 def parse(key):
  q=a[key];need(q.get("isError")is False,"real tool authority")
  texts=[v["text"]for v in q["content"]if v["type"]=="text"];need(len(texts)==1,"one raw H text");return json.loads(texts[0])
 st,out=parse("status_raw"),parse("output_raw")
 need(st["job_id"]==out["job_id"]==job and st["state"]=="succeeded"and st["exit_code"]==0 and st["output_complete"]is True and st["output_durable"]is True and not st["timed_out"]and not st["cancelled"],"real terminal success")
 for key in ("stdout","stderr"):
  row=out[key];raw=bytes.fromhex(row["bytes_hex"]);need(row["offset"]==0 and row["eof"]is True and row["size"]==row["next_offset"]==len(raw)and row["text"].encode()==raw,"full original output")
  need(st["log_bytes"][key]["seen"]==st["log_bytes"][key]["stored"]==len(raw)and st["log_synced"][key]is True and st["log_truncated"][key]is False and st["log_errors"][key]is None,"full durable stream")
 need(out["stderr"]["size"]==0,"complete actual stderr empty")
 report=json.loads(read(directory/"report.json",report_sha))if report_sha else None
 return dict(job_id=job,exit_code=0,stdout=out["stdout"]["size"],stderr=0,report=report)
def add_python_inputs(obj):
 if isinstance(obj,dict):
  for key,value in obj.items():
   if isinstance(key,str)and(key.startswith(str(R)+"/")or key.startswith(str(C)+"/"))and key.endswith(".py")and isinstance(value,dict)and"sha256"in value:
    selected(Path(key),"complete frozen Python execution/source dependency",value["sha256"])
   else:add_python_inputs(value)
 elif isinstance(obj,list):
  for value in obj:add_python_inputs(value)
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated artifact-only packager")
 O.mkdir(parents=True,exist_ok=False);EP.mkdir(parents=True);start=time.monotonic()
 statuses={}
 for role,directory,job,h in [
 ("typed-native",DT/"native-qualification-v2","1a267aac401-10ced-b349","23d4c5db542c6d5f79ab28ffe7032054792b72d1038e18493a98979b3baeb2f5"),
 ("typed-pure",DT/"pure-readback-v2","1a267abc4a3-10ced-b355","fad25a5e3fa468056d2234c1ac091d06d373fd725862b194c20ab12d6960a996"),
 ("query-native",U/"native-qualification-v1","1a267b8785a-10ced-b407","270da2ccb0b9a7e39c4adf791a0927db64d72b78d5fcb57b701b30b64947445e"),
 ("query-pure",U/"pure-readback-v1","1a267bb82de-10ced-b433","813955198d05bb26f9c06bb54dedaa47ba60ccd402d82baa30c3dc95309e5372"),
 ("query-source",U/"qualification-source-v1","1a267b7c110-10ced-b3fc","d82c0389678e94f2558f4b19874049c3a1ac0389cf195243bc5860a46bc69c1f")]:
  statuses[role]=verify_actual(directory,job,h)
 q=statuses["query-native"]["report"];qp=statuses["query-pure"]["report"];tn=statuses["typed-native"]["report"];tp=statuses["typed-pure"]["report"]
 need(q["execution"]==qp["execution"]and q["execution"]["cases"]==2730 and q["execution"]["original_queries"]==5460 and q["execution"]["extra_queries"]==20 and q["execution"]["packet_refusals"]==32 and q["execution"]["frames"]==44183 and q["execution"]["owner_reads"]==96577,"complete original2730 query results and pure counters")
 need(q["source_sha256"]==qp["source_sha256"]=="95b74ae1bf719b74bbfd4255ce4801382589382a7d447cf5bac48647d40d9cce"and q["native_sha256"]==qp["native_sha256"]=="2e71410806e012f63962b87922811460915d9f10aa18580ee967ff245ed1d877","exact final query source/native")
 need(tn["source_sha256"]==tp["source_sha256"]=="506b40fa93366bbceeb1f6eaa060e923fa18443ea1bf10d2d91b7233d7ac6672","separate typed source identity")
 before={}
 for root in ROOTS:
  before[str(root)]=[str(p.relative_to(root))for p in files(root)]
  for p in files(root):
   why=omit(root,p)
   if why:external(p,why)
   else:selected(p,"complete original "+root.name+" artifact")
 for name in MODULES:
  for p in files(T/name):
   selected(p,"complete frozen production/reference/producer/pure module")
   direct(p,p.relative_to(R))
 need(sum(1 for k in DIRECT if k.startswith("tools/current_runtime/"))==30,"all30 original module files")
 for p in sorted(C.iterdir()):
  if p.is_file()and("typed-detach"in p.name or"is-contiguous"in p.name)and not p.name.startswith(("compose-","scope-audit-")):
   selected(p,"complete actual controller/generator/launch original")
   if p.suffix==".py":direct(p,E/"controllers"/p.name)
 selected(RESTORER,"complete archive restorer",RESTORE_SHA);selected(TRANSPORT,"complete unmodified metadata transport",TRANSPORT_SHA);selected(Path(__file__).resolve(),"complete artifact packager")
 for inv in [DT/"native-qualification-v2/input-inventory.json",DT/"pure-readback-v2/input-inventory.json",U/"native-qualification-v1/input-inventory.json",U/"pure-readback-v1/input-inventory.json"]:
  add_python_inputs(json.loads(read(inv)))
 # All top-level original reports/authority/failures are immediately reviewable.
 for root in ROOTS:
  for p in files(root):
   rel=p.relative_to(root)
   if str(p)in SELECTED and len(rel.parts)<=2 and p.name in("report.json","actual-authority-raw-v1.json","authoritative-terminal.json","authoritative-output.json","failure.json","source-controls.json","semantic-controls.json"):
    direct(p,E/"results"/root.name/rel)
  if root==DT:
   for p in root.glob("reference-v1-failed-*.json"):direct(p,E/"results"/root.name/p.name)
 catalog=dict(schema="heptatorch.complete-selected-original-files.v1",members=sorted(SELECTED.values(),key=lambda x:x["path"]),files=len(SELECTED),bytes=sum(x["bytes"]for x in SELECTED.values()),unique_objects=len(DATA),external_raw_included=False,complete1313_aggregate_duplicated=False)
 catraw=enc(catalog);catinfo=write(EP/"complete-selected-members.json",catraw)
 ext=dict(schema="heptatorch.explicit-external-raw-and-parent-files.v1",files=len(EXTERNAL),bytes=sum(r["bytes"]for r in EXTERNAL.values()),members=sorted(EXTERNAL.values(),key=lambda x:x["path"]),pending_publication=True,restored_by_this_packet=False)
 extraw=enc(ext);extxz=lzma.compress(extraw,preset=6);extinfo=write(EP/"external-files.json.xz",extxz)
 write(O/"external-files.json",extraw)
 archive=O/"complete-selected.cas.tar.xz"
 with tarfile.open(archive,"w:xz",preset=6,format=tarfile.PAX_FORMAT)as tf:
  for name,raw in [("catalog.json",catraw),("external-index.json",extraw)]+[("objects/"+h,DATA[h])for h in sorted(DATA)]:
   info=tarfile.TarInfo(name);info.size=len(raw);info.mode=0o600;info.uid=info.gid=0;info.uname=info.gname="";info.mtime=0;tf.addfile(info,io.BytesIO(raw))
 archive_raw=read(archive);parts=[]
 for i,start in enumerate(range(0,len(archive_raw),9000000)):
  name="complete-selected.cas.tar.xz.part-%04d"%i;raw=archive_raw[start:start+9000000];row=write(EP/name,raw);parts.append(dict(name=name,bytes=len(raw),sha256=row["sha256"],git_blob_sha1=row["git_blob_sha1"]))
 idx=dict(schema="heptatorch.complete-selected-cas-index.v1",catalog_sha256=sha(catraw),external_index_sha256=sha(extraw),external_xz_sha256=sha(extxz),archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),originals=len(SELECTED),original_bytes=catalog["bytes"],unique_objects=len(DATA),parts=parts,large_raw_external=True)
 dump(EP/"archive-index.json",idx);write(EP/"restore.py",read(RESTORER,RESTORE_SHA),0o644)
 m=types.ModuleType("strict_selected_restore");m.__file__=str(RESTORER);exec(compile(read(RESTORER,RESTORE_SHA),str(RESTORER),"exec"),m.__dict__)
 rr=m.restore(EP,O/"roundtrip");need(rr["files"]==len(SELECTED)and rr["bytes"]==catalog["bytes"],"all selected originals restored")
 for row in catalog["members"]:
  p=O/"roundtrip"/row["restore_path"];raw=read(p);original=read(Path(row["path"]),row["sha256"]);need(raw==original and stat.S_IMODE(p.stat().st_mode)==row["mode"],"every restored byte and mode equals complete original")
 for root in ROOTS:need([str(p.relative_to(root))for p in files(root)]==before[str(root)],"all frozen original directory censuses unchanged")
 dump(EP/"roundtrip-verification.json",dict(rr,complete_original_bytes_compared=True,complete_original_modes_compared=True,all_frozen_directory_censuses_unchanged=True,executed_product_code=False))
 for relative,source in sorted(DIRECT.items()):
  p=Path(source);raw=read(p);write(P/relative,raw,stat.S_IMODE(p.stat().st_mode))
 summary=dict(status="PASS_COMPACT_TYPED_DETACH_AND_QUERY_SOURCE_RESULTS_PACKAGE_ONLY",production_files=30,selected_original_files=len(SELECTED),selected_original_bytes=catalog["bytes"],unique_objects=len(DATA),external_files=len(EXTERNAL),external_bytes=ext["bytes"],archive_bytes=len(archive_raw),archive_sha256=sha(archive_raw),archive_parts=len(parts),actual_original_job_checks=statuses,all_originals_unchanged=True,all_selected_originals_restored=True,all_modes_preserved=True,native_or_reference_rerun=False,large_query_raw_publication_pending=True,whole1313_source_included=False)
 dump(EP/"package-report.json",summary)
 readme="""# Typed detach and Tensor.is_contiguous: complete code and actual results

This increment publishes all 30 frozen files of the seven implementation, reference, producer and pure-reader modules, the complete controllers, fixed reference records, source controls, original failures and real process terminal/output records. It performs no new product execution.

## Separate qualified candidates

The typed-detach change is one complete command_argument body on the frozen3b parent. It admits public F64/F16/BF16 for existing wire19, retaining public-handle/error priority and the original detach/descriptor/bind_alias chain. Private dtype3 and unrelated typed operation refusals remain. Its own506b image passed the original21 input fixtures, a separately fixed21 lifecycle reference,42 shared-Version mutations and74 total refusal checks:1201 frames and2835 complete Owner observations. Its strict pure reader reproduced all three children.

The query qualification is independently bound to unified95b/1313 and actual ELF2e71410806e012f63962b87922811460915d9f10aa18580ee967ff245ed1d877. All2730 original cases,5460 original queries,20 extra queries and32 bad packets passed, with44183 frames and96577 complete Owner observations. The strict pure reader reproduced all eight children, complete results, counts and physical files. Successful query comparisons preserve all Owner bytes/length/live; the transport virtual pointer is recorded and strictly positive. Errors require the entire Owner dictionary, including pointer, to remain equal.

The original15 input/output fields and all case/query/Owner/worker predicates are unchanged. The only fixture semantic correction adds real public detach19 after view111, releases the temporary view, then performs the original requires setting. The exact original complete qualifier inverse is retained. No success is transferred between the typed image, standalone query image, final query image, clone143 or contiguous145.

## Preserved failures and limits

The standalone query b1fb first-input view/base mismatch, the original nine typed19 refusals, the predicate-checker v1 failure, the reference launch failure, and the typed qualifier's census-order failure are preserved. The census-order v2 changes only its declaration order; the full native/pure code is identical.

The query domain is the fixed six public dtypes with the additional F32 requires-grad variant, rank0-4,65 original geometries and six memory-format argument forms. This is a bounded observed contract, not a claim that every PyTorch API or dtype combination is complete. Ordinary contiguous, preserve_format, rank4 channels_last, channels_last_3d in the current rank domain and explicit None have the original fixed reference semantics.

## Exact small archive and external raw

complete-selected-members.json identifies every included original path, complete byte length, SHA256, Git blob SHA1 and mode. archive-index.json binds every archive volume. restore.py checks all archive members and restores exactly those originals with their modes; roundtrip-verification.json records full original byte comparison.

The complete fixed reference and custody records are included. Small typed execution raw and all old failure records are included. Large query children/worker results, the large predicate-model row stream, native objects and duplicate parent/candidate source copies remain explicitly outside this compact packet. external-files.json.xz contains the full per-file list and hashes. They are retained on the host; their publication is pending. This packet must not be described as publication of all query raw. The root separately published the complete unified1313 aggregate and build code; it is not duplicated here.
"""
 write(EP/"README.md",readme.encode(),0o644)
 # Binary transport is only for immutable binary leaves. UTF8 source/evidence is inline.
 manifest=[];entries=[];binary=[]
 for p in files(P):
  raw=read(p);relative=str(p.relative_to(P));mode=stat.S_IMODE(p.stat().st_mode);gitmode="100755"if mode&0o111 else"100644"
  row=dict(path=relative,physical_path=str(p),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),mode=mode,git_mode=gitmode)
  try:text=raw.decode("utf-8");row["encoding"]="utf-8";entries.append(dict(path=relative,mode=gitmode,type="blob",content=text))
  except UnicodeDecodeError:row["encoding"]="binary";entries.append(dict(path=relative,mode=gitmode,type="blob",sha=row["git_blob_sha1"]));binary.append(row)
  manifest.append(row)
 dump(O/"publication-manifest.json",dict(schema="heptatorch.complete-publication-files.v1",files=manifest,entries=len(manifest),production_files=30,existing_source_frozen=True,large_raw_pending=True))
 dump(O/"tree-entries.json",entries);dump(O/"binary-entries.json",binary)
 for i,row in enumerate(binary):
  raw=read(Path(row["physical_path"]),row["sha256"]);directory=O/"binary-transport"/("object-%04d"%i);directory.mkdir(parents=True);chunks=[]
  for number,start in enumerate(range(0,len(raw),45000)):
   part=raw[start:start+45000];code=base64.b64encode(part);name="chunk-%04d.txt"%number;write(directory/name,code)
   chunks.append(dict(name=name,offset=start,bytes=len(part),sha256=sha(part),base64_bytes=len(code),base64_sha256=sha(code)))
  dump(directory/"index.json",dict(path=row["physical_path"],bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw),chunk_directory=str(directory),chunks=chunks))
 # Run the exact existing text transport functions with explicitly substituted data globals only.
 raw=read(TRANSPORT,TRANSPORT_SHA);transport=types.ModuleType("immutable_text_transport");transport.__file__=str(TRANSPORT);exec(compile(raw,str(TRANSPORT),"exec"),transport.__dict__)
 transport.O=O/"metadata-transport";transport.SPECS=[]
 for name in ("tree-entries","publication-manifest","binary-entries"):
  p=O/(name+".json");data=read(p);transport.SPECS.append((name,p,len(data),sha(data)))
 transport.main()
 report=dict(status="PASS_COMPLETE_COMPACT_PUBLICATION_RESTORE_AND_TRANSPORT",publication_root=str(O),entries=len(manifest),production_files=30,binary_objects=len(binary),selected_original_files=len(SELECTED),selected_original_bytes=catalog["bytes"],archive_bytes=len(archive_raw),archive_parts=len(parts),external_files=len(EXTERNAL),external_bytes=ext["bytes"],tree_entries_sha256=sha(read(O/"tree-entries.json")),manifest_sha256=sha(read(O/"publication-manifest.json")),binary_entries_sha256=sha(read(O/"binary-entries.json")),metadata_transport_report_sha256=sha(read(O/"metadata-transport/report.json")),all_originals_unchanged=True,roundtrip=True,native_or_reference_rerun=False,large_raw_publication_pending=True,seconds=time.monotonic()-start)
 dump(O/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
if __name__=="__main__":
 try:main()
 except BaseException:
  if O.exists()and not(O/"failure.json").exists():dump(O/"failure.json",dict(status="FAIL_ARTIFACT_PACKAGE_ONLY",traceback=traceback.format_exc()))
  raise
