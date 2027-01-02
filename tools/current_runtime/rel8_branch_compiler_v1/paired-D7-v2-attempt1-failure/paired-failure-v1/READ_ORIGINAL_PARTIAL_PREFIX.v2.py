import collections,hashlib,json,os,pathlib,resource,signal,time,zlib
P=pathlib.Path("/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/paired-machine-v1/result/COMPLETE_INSTRUCTION_RELATION.jsonl.gz")
OUT=pathlib.Path("/workspace/library-files/heptatorch-execution-cp175/source/rel8-short-jump-v2/paired-failure-v1")
def need(ok,s):
 if not ok: raise ValueError(s)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def physical(p):
 s=p.stat();return {k:str(getattr(s,k)) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")}
def timeout(*a):raise TimeoutError("15 second prefix diagnostic wall limit")
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19-os.getpriority(os.PRIO_PROCESS,0));signal.signal(signal.SIGALRM,timeout);signal.alarm(15)
 start=time.monotonic();cpu=time.process_time();before=physical(P);need(P.is_file() and not any(x.is_symlink() for x in (P,*P.parents)),"regular fixed file")
 need(int(before["st_size"])==36864361,"exact original partial proof bytes")
 h=hashlib.sha256();decoded=hashlib.sha256();d=zlib.decompressobj(31);n=lines=arrays=0;counts=collections.Counter();carry=b"";last=[];object_lines=0
 def feed(b):
  nonlocal n,lines,arrays,carry,object_lines
  n+=len(b);need(n<=1073741824,"diagnostic decoded cap");decoded.update(b);carry+=b
  rows=carry.split(b"\n");carry=rows.pop()
  for row in rows:
   lines+=1
   if row.startswith(b"["): arrays+=1
   else:
    need(row.startswith(b"{"),"known original JSONL record prefix")
    j=json.loads(row);k=j.get("kind");need(type(k)is str,"object kind")
    counts[k]+=1;object_lines+=1
    last.append(dict(kind=k,id=j.get("id"),side=j.get("side"),unit=j.get("unit")));last[:]=last[-12:]
  need(len(carry)<=16777216,"bounded incomplete JSONL line")
 with P.open("rb") as f:
  while True:
   raw=f.read(65536)
   if not raw:break
   h.update(raw);pending=raw
   while pending:
    out=d.decompress(pending,1048576);feed(out);pending=d.unconsumed_tail
    need(not d.unused_data,"single unfinished gzip member")
 need(h.hexdigest()=="86c0fced1f0de3d5870f39f9e65da2b41391fe93b3dc2e774015d5a8dea47a23","exact original partial hash")
 need(not d.eof and not d.unused_data and not d.unconsumed_tail,"actual incomplete gzip: no complete CRC/ISIZE/EOF claim")
 need(physical(P)==before,"original partial physical identity unchanged")
 rawlog=(P.parent.parent/"stdout.original.log").read_bytes();logs=[json.loads(x) for x in rawlog.splitlines()]
 need(len(logs)==64 and [r["completed"] for r in logs]==list(range(1,65)) and all(r["stage"]=="paired-unit" for r in logs),"actual stdout 64 complete pair progress records")
 report=dict(schema="heptatorch.rel8v2.failed-pair-prefix-readonly-diagnostic.v2",status="PASS_PREFIX_DIAGNOSTIC_ONLY",original_process_status="FAIL_SIGKILL_CAUSE_UNKNOWN",original_report_present=(P.parent/"REPORT.json").exists(),input=dict(path=str(P),physical=before,bytes=int(before["st_size"]),sha256=h.hexdigest()),decompressed_available_prefix=dict(bytes=n,sha256=decoded.hexdigest(),complete_lines=lines,complete_object_lines=object_lines,instruction_array_rows_counted_only=arrays,incomplete_last_line=pin(carry),object_kind_counts=dict(sorted(counts.items())),last_complete_object_records=last),stdout=pin(rawlog),complete_paired_unit_progress=64,progress_counts={k:sum(r[k] for r in logs) for k in ("instructions","rel8")},gzip_EOF=False,gzip_CRC_ISIZE_verified=False,instruction_rows_reverified=False,complete_paired_qualification=False,native_executed=False,original_input_changed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,maxrss_native_units=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,limits=dict(CPU=10,wall=15,AS=268435456,nice=19))
 signal.alarm(0);need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"observed diagnostic budget")
 OUT.mkdir(exist_ok=True);raw=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode()
 with (OUT/"PREFIX_DIAGNOSTIC_REPORT.v2.json").open("xb")as f:f.write(raw)
 print(json.dumps(dict(report=pin(raw),status=report["status"],decoded_bytes=n,lines=lines,kinds=report["decompressed_available_prefix"]["object_kind_counts"],last=last,CPU=report["CPU_seconds"],wall=report["wall_seconds"])),flush=True)
if __name__=="__main__":main()
