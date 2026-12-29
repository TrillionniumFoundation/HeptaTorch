"""Materialize complete original SOURCE input bytes and real directory trees; no SOURCE/model execution."""
import hashlib,json,os,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in("bytes","sha256")}
def pairs(rows):
 value={}
 for k,v in rows:need(k not in value,"duplicate JSON key");value[k]=v
 return value
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ordinary(path):
 p=Path(path);need(p.is_absolute()and all(x not in(".","..")for x in p.parts),"absolute canonical file")
 need(not any(x.is_symlink()for x in(p,*p.parents)),"no symlink in complete path")
 return p
def read(row):
 path=ordinary(row["path"]);fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  before=os.fstat(fd);need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"ordinary single-link input")
  need(before.st_size==row["bytes"],"entire input size")
  with os.fdopen(fd,"rb",closefd=False)as f:raw=f.read(row["bytes"]+1)
  after=os.fstat(fd);last=path.lstat()
  need(all(getattr(before,k)==getattr(after,k)==getattr(last,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"whole stable file")
 finally:os.close(fd)
 need(pin(raw)==ident(row),"whole original bytes "+str(path));return raw
def put(path,raw):
 raw=raw if type(raw)is bytes else enc(raw);path=ordinary(path);path.parent.mkdir(parents=True,exist_ok=True)
 fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,"wb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
 row=dict(path=str(path),**pin(raw));need(read(row)==raw,"complete create-only readback")
 dfd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(dfd)
 finally:os.close(dfd)
 return row
import subprocess
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(120)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated pure input materialization")
q=parse(sys.stdin.buffer.read())
need(set(q)=={"schema","controller","base_aliases","files","transfer_files","transfer_index","transfer_payload","output","closed_scopes"}and q["schema"]=="r47.page-cursor.ai-source-complete-input-materialization.v1","exact materialization request")
controller=read(q["controller"]);need(q["controller"]["path"]==str(Path(__file__).absolute()),"complete actual controller")
old_raw=read(q["base_aliases"]);old=parse(old_raw);old_rows=old["aliases"]
need(len(old_rows)==568 and len(q["files"])==857 and sum(r["bytes"]for r in q["files"])==185126694,"all568 previous and857 complete input rows")
need(len(q["transfer_files"])==237 and sum(r["bytes"]for r in q["transfer_files"])==36168766,"all237 exact transport source rows")
out=ordinary(q["output"]);need(not out.exists(),"one create-only complete input root");out.mkdir(parents=True,exist_ok=False)
transport=out/"transport";transport.mkdir();wall=time.monotonic_ns();cpu=time.process_time_ns()
R=dict(schema="r47.page-cursor.ai-source-complete-input-materialization-result.v1",status="STARTING",SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
try:
 old_by_path={};old_by_pin={}
 for entry in old_rows:
  logical=entry["logical"];actual=entry["actual"]
  need(entry["complete_bytes_equal"]is True and ident(logical)==ident(actual)and logical["path"]not in old_by_path,"complete unique original alias")
  read(actual);old_by_path[logical["path"]]=entry;old_by_pin.setdefault((logical["bytes"],logical["sha256"]),entry)
 logical_rows={r["path"]:r for r in q["files"]}
 need(len(logical_rows)==857 and all(logical_rows[p]==e["logical"]for p,e in old_by_path.items()),"every old logical identity retained")
 copies=[]
 def scp(source,name):
  need(source["path"].startswith("/home/qian-qi/HeptaTorch-work/")and all(c.isalnum()or c in"/._-"for c in source["path"]),"fixed ordinary desktop SCP source")
  target=transport/name;need(not target.exists(),"new SCP destination")
  command=["/usr/bin/scp","-q","-oBatchMode=yes","-oStrictHostKeyChecking=yes","desktop-ts:"+source["path"],str(target)]
  start=time.monotonic_ns();p=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=40,check=False)
  row=dict(path=str(target),**ident(source))
  receipt=dict(command=command,exit_code=p.returncode,stdout_hex=p.stdout.hex(),stderr_hex=p.stderr.hex(),elapsed_ns=time.monotonic_ns()-start,source=source,actual=row,whole_bytes_verified=False);copies.append(receipt);R["scp"]=copies
  need(p.returncode==0 and p.stdout==b""and p.stderr==b"","authenticated complete SCP no errors")
  body=read(row);receipt["whole_bytes_verified"]=True
  return row,body
 index_row,index_raw=scp(q["transfer_index"],"PAYLOAD_INDEX.json")
 compressed_row,compressed=scp(q["transfer_payload"],"PAYLOAD.zlib")
 index=parse(index_raw)
 need(index["schema"]=="r47.page-cursor.ai-source-inputs.concatenated-original-bytes.v1"and index["compressed"]==q["transfer_payload"],"complete actual original pack index")
 need(index["complete_original_files_reread"]is True and index["original_file_bytes_unmodified"]is True,"original whole-file pack contract")
 need([e["logical"]for e in index["files"]]==q["transfer_files"]and len(index["files"])==237,"every original transport file and order")
 d=zlib.decompressobj();payload=d.decompress(compressed,36168767)
 need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(payload)==index["uncompressed"]and len(payload)==36168766,"one exact bounded original-byte payload")
 offset=0;segments={}
 for item in index["files"]:
  row=item["logical"];need(item["offset"]==offset and item["bytes"]==row["bytes"]and row["path"]not in segments,"complete contiguous segment")
  raw=payload[offset:offset+row["bytes"]];need(pin(raw)==ident(row),"whole original segment identity");segments[row["path"]]=item;offset+=row["bytes"]
 need(offset==len(payload),"no unbound transport bytes")
 aliases=[];custody=[]
 for row in q["files"]:
  path=row["path"];need(str(ordinary(path))==path and path.startswith(("/home/qian-qi/HeptaTorch-work/","/home/qq/HeptaTorch-work/")),"canonical supported logical input")
  old_entry=old_by_path.get(path)or old_by_pin.get((row["bytes"],row["sha256"]))
  if old_entry is not None:
   source=old_entry["actual"];raw=read(source);method="complete_existing_AI_source_bytes"
  else:
   need(path in segments,"one complete original source for every input");item=segments[path];source=item["logical"]
   raw=payload[item["offset"]:item["offset"]+item["bytes"]];method="complete_original_desktop_SCP_segment"
  need(pin(raw)==ident(row),"whole source matches canonical logical row")
  actual=put(out/"logical"/path.lstrip("/"),raw)
  aliases.append(dict(logical=row,actual=actual,complete_bytes_equal=True,evidence="complete_source_hierarchy_materialization_v1"))
  custody.append(dict(logical=row,source_actual=source,materialized_actual=actual,method=method,whole_raw_bytes_equal=True))
 del payload,compressed,raw

 need(set(segments)=={r["path"]for r in q["files"]if r["path"]not in old_by_path and (r["bytes"],r["sha256"])not in old_by_pin},"all237 transported originals used exactly")
 need(sum(c["method"]=="complete_existing_AI_source_bytes"for c in custody)==620,"all568 existing locators plus52 exact whole-pin copies")
 expected_actual={a["actual"]["path"]for a in aliases};logical_root=out/"logical";observed=set()
 for p in logical_root.rglob("*"):
  need(not p.is_symlink(),"complete real hierarchy contains no symlinks")
  if p.is_file():
   s=p.stat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"ordinary single-link real hierarchy")
   observed.add(str(p))
  else:need(p.is_dir(),"real hierarchy contains only directories and ordinary files")
 need(observed==expected_actual and len(observed)==857,"complete real857 file scan exactly matches all logical inputs")
 for entry in aliases:read(entry["actual"])
 need(read(q["base_aliases"])==old_raw and read(q["controller"])==controller,"complete original alias source and controller unchanged")
 directories={}
 for row in q["files"]:
  p=Path(row["path"]).parent
  while str(p).startswith(("/home/qian-qi/HeptaTorch-work","/home/qq/HeptaTorch-work")):
   actual=out/"logical"/str(p).lstrip("/");need(actual.is_dir()and not actual.is_symlink(),"real mapped directory")
   directories[str(p)]=str(actual);p=p.parent
 closed=[]
 for scope in q["closed_scopes"]:
  logical=scope["logical"];need(logical in directories,"explicit real closed directory")
  actual=Path(directories[logical]);expected=sorted(p[len(logical)+1:]for p in logical_rows if p.startswith(logical+"/"))
  actual_files=sorted(p.relative_to(actual).as_posix()for p in actual.rglob("*")if p.is_file())
  need(len(expected)==scope["expected_count"]and actual_files==expected,"entire original closed relative set "+scope["name"])
  closed.append(dict(**scope,actual=str(actual),expected_relative_files=expected,actual_relative_files=actual_files,all_real_rglob_files_checked=True))
 alias_row=put(out/"READ_ALIASES.json",dict(schema="r47.page-cursor.complete-source-input-aliases.v1",aliases=aliases,logical_paths_unmodified=True,source_indices_unmodified=True,previous_source=q["base_aliases"],previous_logical_rows_retained=568,all_previous_actual_locators_explicitly_relocated=True,full_SOURCE_admission=None))
 directory_row=put(out/"DIRECTORY_ALIASES.json",dict(schema="r47.page-cursor.complete-source-real-directory-aliases.v1",directories=[dict(logical=k,actual=v)for k,v in sorted(directories.items())],closed_scopes=closed,complete_file_aliases=alias_row,virtual_inventory_used_instead_of_rglob=False,full_SOURCE_admission=None))
 custody_row=put(out/"COMPLETE_INPUT_CUSTODY.json",dict(schema="r47.page-cursor.complete-source-input-original-byte-custody.v1",files=custody,transport_index=q["transfer_index"],transport_payload=q["transfer_payload"],scp=copies,all857_complete_source_and_final_bytes_verified=True,source_bytes_rewritten=False,previous_source=q["base_aliases"],full_SOURCE_admission=None))
 R.update(status="PASS_ALL857_COMPLETE_INPUTS_AND_REAL_DIRECTORY_HIERARCHIES_ONLY",read_aliases=alias_row,directory_aliases=directory_row,custody=custody_row,logical_files=857,total_logical_bytes=185126694,old_logical_rows_unchanged=568,existing_whole_pin_sources=620,transported_original_files=237,transported_original_bytes=36168766,all_original_file_bytes_unmodified=True,all_create_only_fsync_and_full_readback=True,all_final857_files_reread=True,closed_scopes=[dict(name=s["name"],logical=s["logical"],actual=s["actual"],count=s["expected_count"])for s in closed],scp=copies)
except BaseException as error:R.update(status="FAIL_COMPLETE_INPUT_MATERIALIZATION",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
R.update(controller=q["controller"],resource=dict(cpu_seconds=30,timeout_seconds=120,memory_max_bytes=536870912),elapsed_ns=time.monotonic_ns()-wall,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
report=put(out/"REPORT.json",R);put(out/"REQUEST.json",q);put(out/"CONTROLLER.py",controller)
print(json.dumps(dict(status=R["status"],report=report),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"]=="PASS_ALL857_COMPLETE_INPUTS_AND_REAL_DIRECTORY_HIERARCHIES_ONLY"else 1)
