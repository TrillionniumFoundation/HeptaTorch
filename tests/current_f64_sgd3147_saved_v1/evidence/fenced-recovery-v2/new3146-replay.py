#!/usr/bin/env python3
"""Pure all56 raw diagnostic; original assertions still raise and no native/Torch executes."""
import argparse,hashlib,json,os,resource,stat,struct,sys,threading,time,traceback
from pathlib import Path
REQUEST=json.loads("{\n  \"host\": \"desktop\",\n  \"executable\": \"/usr/bin/python3\",\n  \"args\": [\n    \"-I\",\n    \"-S\",\n    \"-B\",\n    \"/tmp/HeptaTorch-unified3131-sgd-saved-warning-source-v1/repository/tests/current_f64_zero3146_sgd_saved_v1/gate_stage.py\",\n    \"--binary\",\n    \"/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold/build/native-first/heptatorch\",\n    \"--build-report\",\n    \"/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold/build/native-first/build.json\",\n    \"--parent-source\",\n    \"/tmp/HeptaTorch-current-f64-clone3143-paired-H-v1/paired-cold/build/composed/aggregate.hepta\",\n    \"--parent3131\",\n    \"/tmp/HeptaTorch-unified3131-saved-sgd-paired-H-v2/paired-cold/build/composed/aggregate.hepta\",\n    \"--parent3125\",\n    \"/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/3125.hepta\",\n    \"--chain-parent\",\n    \"/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/3118.hepta\",\n    \"--saved-donor\",\n    \"/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/3061.hepta\",\n    \"--seed-parent\",\n    \"/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/2812.hepta\",\n    \"--base3112\",\n    \"/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources/3112.hepta\",\n    \"--aggregate\",\n    \"/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold/build/composed/aggregate.hepta\",\n    \"--paired-report\",\n    \"/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold/build/report.json\",\n    \"--build-repository\",\n    \"/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/repository\",\n    \"--output\",\n    \"/tmp/HeptaTorch-current3146-sgd-saved-native-v1\",\n    \"--execution-lock\",\n    \"/tmp/HeptaTorch-current3146-sgd-saved-cold-admission-v1/readback/execution-lock.json\",\n    \"--execution-lock-sha256\",\n    \"3acf75162d5945e7b732616c6fff929e0d78233277f36d104f0edd425897a643\",\n    \"--mode\",\n    \"native\",\n    \"--reference\",\n    \"/tmp/HeptaTorch-unified3131-sgd-saved-reference-v2/reference\"\n  ],\n  \"cwd\": \"/tmp/HeptaTorch-unified3131-sgd-saved-warning-source-v1/repository\",\n  \"idempotency_key\": \"heptatorch-current3146-sgd-saved-full56-native-v1\",\n  \"cpu_quota_percent\": 100,\n  \"memory_max_bytes\": 4294967296,\n  \"nice\": 10,\n  \"timeout_seconds\": 3900\n}\n")
R=Path("/tmp/HeptaTorch-unified3131-sgd-saved-warning-source-v1/repository")
HERE=R/"tests/current_f64_zero3146_sgd_saved_v1"
NATIVE=Path("/tmp/HeptaTorch-current3146-sgd-saved-native-v1/execution")
REFERENCE=Path("/tmp/HeptaTorch-unified3131-sgd-saved-reference-v2/reference")
OUT=Path("/tmp/HeptaTorch-current3146-sgd-saved-whole-raw-replay-v2")
NATIVE_REPORT={"bytes":22907288,"sha256":"d713762da1a86112c18f1db4f68acc5b0fe7a27ba6e8dfae6bc626f50a147863"}
def need(c,m):
 if not c:raise ValueError(m)
def pin(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"regular input")
 h=hashlib.sha256();size=0
 with p.open("rb") as f:
  for block in iter(lambda:f.read(1<<20),b""):h.update(block);size+=len(block)
 b=p.lstat();need(tuple(getattr(a,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))==tuple(getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable full input")
 return dict(bytes=size,sha256=h.hexdigest())
def save(p,v):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def encoded(v):
 if isinstance(v,bytes):return {"type":"bytes","hex":v.hex(),"bytes":len(v)}
 if isinstance(v,dict):return {k:encoded(x) for k,x in v.items()}
 if isinstance(v,(list,tuple)):return [encoded(x) for x in v]
 if isinstance(v,(str,int,bool)) or v is None:return v
 raise TypeError("unhandled diagnostic value "+str(type(v)))
def resources():
 mem=int(next(l.split()[1] for l in Path("/proc/meminfo").read_text().splitlines() if l.startswith("MemAvailable:")))*1024
 fs=os.statvfs("/tmp")
 size=sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file()) if OUT.exists() else 0
 return dict(disk_free_bytes=fs.f_bavail*fs.f_frsize,memory_available_bytes=mem,output_bytes=size,RSS_high_water=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
def audit(event,args):
 if event in ("subprocess.Popen","os.system","os.fork","os.forkpty","os.posix_spawn","ctypes.dlopen","socket.connect"):raise RuntimeError("read-only diagnostic refuses process/network "+event)
started=time.monotonic()
first=resources();need(first["disk_free_bytes"]>=3*1024**3 and first["memory_available_bytes"]>=3*1024**3,"independent diagnostic startup3GiB")
OUT.mkdir(exist_ok=False)
save(OUT/"resource-profile.json",dict(schema="heptatorch.sgd56.pure-diagnostic.resource.v1",startup_disk=3*1024**3,startup_memory=3*1024**3,continuous_disk=2*1024**3,continuous_memory=2*1024**3,output_cap=128*1024**2,sample_seconds=2,native_or_Torch=False))
stop=threading.Event();violations=[];samples=[]
def guard():
 row=resources();samples.append(row)
 if row["disk_free_bytes"]<2*1024**3 or row["memory_available_bytes"]<2*1024**3 or row["output_bytes"]>128*1024**2:violations.append(row)
 return row
def watcher():
 while not stop.wait(2):guard()
thread=threading.Thread(target=watcher,daemon=True);thread.start()
sys.addaudithook(audit)
try:
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and __debug__,"real isolated complete pure diagnostic")
 need(pin(NATIVE/"report.json")==NATIVE_REPORT,"whole exact failed baseline report")
 original=json.loads((NATIVE/"report.json").read_bytes())
 need(original["cases"]==original["sessions"]==56 and original["failed_cases"]==16,"whole actual3146 original56/16 failures")
 need(original["source_reference_and_cold_inputs_unchanged"] and original["all_frames_and_Owner_bytes_preserved"],"complete original input and raw flags")
 sys.path.insert(0,str(HERE))
 import run
 g=run.main.__globals__;binding=g["binding"];reader=g["reader"];engine=g["engine"];model=g["model"]
 parser=argparse.ArgumentParser(allow_abbrev=False);binding.arguments(parser)
 for name in ("mode","reference","output"):parser.add_argument("--"+name)
 args=parser.parse_args(REQUEST["args"][4:])
 binding.configure(args);profile=binding.profile(args)
 need(profile["native_first"]["ELF"]==binding.identity(args.binary),"actual existing image; never execute")
 before={str(p):binding.identity(p) for p in binding.source_paths()}
 g["check_sources"](NATIVE,original["source_files"])
 save(OUT/"captured-source-before.json",before)
 # Full original reader, including actual P8 physical identity and warning predicates.
 rows,observed,reference=reader.read_reference(REFERENCE)
 need(len(rows)==len(observed)==56 and reference==original["reference"],"all original reference records and complete current custody")
 native,wire=binding.native_modules();Live,Replay=g["transport"](native)
 class TraceReplay(Replay):
  def owner(self):
   value=super().owner();self.diagnostic_last_owner=value
   return value
 class TraceObserver(native.Observer):
  def __init__(self,*a):
   super().__init__(*a);self.diagnostic_mismatches=[];self.diagnostic_sgd=[];self.diagnostic_sgd_index=0;self.diagnostic_actual=None
  def check(self,label,actual,expected):
   if actual!=expected:self.diagnostic_mismatches.append(dict(label=label,actual=encoded(actual),expected=encoded(expected)))
   return super().check(label,actual,expected)
  def snapshot(self,node,raw):
   memory=native.Memory(raw);storage=list(memory.row(2,node[27]));version=list(memory.row(3,node[28]))
   start=memory.start+storage[2];physical=raw[start:start+storage[3]]
   need(len(physical)==storage[3],"complete diagnostic physical Storage")
   shape=list(node[12:12+node[0]]);strides=list(node[16:16+node[0]]);logical=bytearray()
   for index in range(node[1]):
    remaining=index;offset=node[29]
    for axis in range(node[0]-1,-1,-1):
     offset+=(remaining%shape[axis])*strides[axis]*8;remaining//=shape[axis]
    need(0<=offset<=len(physical)-8,"complete diagnostic logical bounds")
    logical.extend(physical[offset:offset+8])
   return dict(descriptor84=list(node),storage8=storage,version8=version,shape=shape,strides=strides,offset_bytes=node[29],
    physical_hex=physical.hex(),logical_hex=bytes(logical).hex(),
    logical_words_u64_hex=["%016x"%x[0] for x in struct.iter_unpack("<Q",logical)],
    physical_words_u64_hex=["%016x"%x[0] for x in struct.iter_unpack("<Q",physical)])
  def parameter_and_gradient(self,token):
   raw=self.s.diagnostic_last_owner["bytes"];memory=native.Memory(raw);node=list(memory.node(token))
   gradient=None if node[48]==0 else self.snapshot(list(model.indexed(memory,node[48])),raw)
   return dict(owner_sha256=hashlib.sha256(raw).hexdigest(),parameter=self.snapshot(node,raw),gradient=gradient)
  def one(self,*command):
   if command[0]!=9:return super().one(*command)
   entry=dict(command=list(command),before=self.parameter_and_gradient(command[1]),sgd_index=self.diagnostic_sgd_index)
   events=[e for e in self.diagnostic_actual["results"] if e["action"]=="sgd"]
   need(self.diagnostic_sgd_index<len(events),"actual SGD event bound")
   entry["complete_actual_Torch_event"]=events[self.diagnostic_sgd_index]
   self.diagnostic_sgd.append(entry)
   try:
    result=super().one(*command);entry["original_response"]=encoded(result);return result
   finally:
    entry["after"]=self.parameter_and_gradient(command[1]);self.diagnostic_sgd_index+=1
 records=[];failures=[];finished=[]
 for index,(sample,actual) in enumerate(zip(rows,observed)):
  need(not violations,"continuous diagnostic limits")
  directory=NATIVE/("case-%03d"%index)
  session=TraceReplay(args.binary,wire,directory,binding.read)
  n=TraceObserver(session,wire,{});n.diagnostic_actual=actual
  failure=None;result=None
  try:result=engine.execute(n,native,sample,actual)
  except BaseException as exc:failure=dict(type=type(exc).__name__,error=str(exc),traceback=traceback.format_exc())
  finally:stream=session.finish();finished.append(stream)
  previous=original["results"][index]
  need(stream==previous["transport"],"all original raw frames/Owners/maps/endpoints consumed")
  if failure is None:
   need(result==previous["result"],"whole original successful result unchanged")
  else:
   need(previous["result"]["error_type"]==failure["type"] and previous["result"]["error"]==failure["error"],"same original first failing assertion")
   failures.append(dict(index=index,id=sample["id"],failure=failure,mismatches=n.diagnostic_mismatches,SGD=n.diagnostic_sgd))
  record=dict(index=index,id=sample["id"],original_record=previous,result=result,failure=failure,transport=stream,
   mismatches=n.diagnostic_mismatches,SGD=n.diagnostic_sgd,native_executed=False,Torch_executed=False)
  save(OUT/("case-%03d.json"%index),record);records.append(dict(index=index,id=sample["id"],path=str(OUT/("case-%03d.json"%index)),identity=pin(OUT/("case-%03d.json"%index)),failed=failure is not None))
  print(json.dumps(dict(case=index,id=sample["id"],original_failure_reproduced=failure is not None,mismatches=len(n.diagnostic_mismatches))),flush=True)
  for mismatch in n.diagnostic_mismatches:
   if mismatch["label"]=="whole actual Torch public value: actual SGD parameter and Version":
    step=n.diagnostic_sgd[-1]
    print(json.dumps(dict(actual_SGD_bits=dict(case=index,id=sample["id"],lr_word=step["command"][2],parameter_before_hex=step["before"]["parameter"]["logical_hex"],gradient_before_hex=step["before"]["gradient"]["logical_hex"],actual_after_hex=step["after"]["parameter"]["logical_hex"],wanted_after_hex=mismatch["expected"]["logical"]["hex"],all_mismatch_fields=mismatch))),flush=True)
 need(len(finished)==56 and len(failures)==16,"entire original56 including all16 actual3146 failures")
 sgd=[row for row in failures if any(x["label"]=="whole actual Torch public value: actual SGD parameter and Version" for x in row["mismatches"])]
 zero=[row for row in failures if any(x["label"]=="original public in-place gradient-zero prefix status" for x in row["mismatches"])]
 need(len(sgd)==16 and len(zero)==0,"complete actual16 SGD failures and no remaining zero failure")
 g["check_sources"](NATIVE,original["source_files"])
 need({str(p):binding.identity(p) for p in binding.source_paths()}==before,"whole actual source closure before/after")
 need(reader.read_reference(REFERENCE)==(rows,observed,reference),"entire reference physical readback before/after")
 need(pin(NATIVE/"report.json")==NATIVE_REPORT and binding.profile(args)==profile,"original report/profile unchanged")
 need(not violations,"all diagnostic resources")
 save(OUT/"complete-failures.json",dict(schema="heptatorch.sgd56.all-original-assertion-failures.v1",failures=failures,SGD_failures=sgd,zero_failures=zero))
 save(OUT/"report.json",dict(schema="heptatorch.sgd56.whole-raw-failure-diagnostic.v1",status="COMPLETE_ORIGINAL_FAILURES_REPRODUCED_DIAGNOSTIC_ONLY",
  cases=56,original_passed=40,original_failed=16,SGD_failures=16,zero_failures=0,all_raw_transports_equal=True,all_original_success_results_equal=True,
  failures_original_first_assertion_equal=True,all_original_reference_predicates_unchanged=True,original_Model_Owner_and_checks_unchanged=True,
  native_report=NATIVE_REPORT,records=records,complete_failures=pin(OUT/"complete-failures.json"),sources_before=before,
  frames=sum(x["frames"] for x in finished),owner_reads=sum(x["owner_reads"] for x in finished),
  elapsed=time.monotonic()-started,no_cold_or_native_or_Torch_executed=True,numerical_qualification_claimed=False))
 print(json.dumps(dict(status="COMPLETE56_RAW_DIAGNOSTIC_ACTUAL3146_16_FAILURES_REPRODUCED",cases=56,SGD_failures=16,zero_failures=0,report=pin(OUT/"report.json"),complete_failures=pin(OUT/"complete-failures.json"))),flush=True)
except BaseException:
 save(OUT/"failure.json",dict(status="DIAGNOSTIC_ATTEMPT_FAILED_NOT_QUALIFICATION",traceback=traceback.format_exc()))
 raise
finally:
 stop.set();thread.join(5);last=guard()
 save(OUT/"resource.json",dict(initial=first,final=last,samples=samples,violations=violations,elapsed=time.monotonic()-started))
