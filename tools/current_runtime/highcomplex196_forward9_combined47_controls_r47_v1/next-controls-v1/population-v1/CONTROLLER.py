"""Freeze the exact previously selected196 population; no HIA, Torch, native or model execution."""
import collections,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
def audit(event,args):
 if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("population preparation cannot launch a process or network")
sys.addaudithook(audit)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:assert k not in d;d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
WATCH={}
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();assert all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 assert pin(b)=={k:e[k]for k in("bytes","sha256")};WATCH[str(p)]=dict(e);return b
def put(p,x):
 b=x if isinstance(x,bytes)else enc(x)
 assert not any(x.is_symlink()for x in(p,*p.parents));p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b;return dict(path=str(p),**pin(b))
q=parse(sys.stdin.buffer.read());started=time.monotonic()
controller_raw=read(q["controller"]);records_raw=read(q["original_records"]);record=parse(records_raw)
assert pin(records_raw)==dict(bytes=25802326,sha256="40ebfc4c216e9f0432ed6872fb02413fbfdddd730d1a8ffd8e2fe2e9d67a343c")
assert record["schema"]=="r47.highcomplex196.original3043.selected-whole-records.v1"and len(record["rows"])==196
plan=parse(read(q["plan"]));assert len(plan["cases"])==3043
assert q["plan"]["sha256"]=="2df008a1a3b446bd001f854f7ac799825a1c7d6b516559b0b0beed9b97800069"
reference=parse(read(q["reference"]));assert reference["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"
assert reference["plan"]==q["plan"]and reference["calls"]==3043
rows=[];ids=[];sources=collections.Counter();ranks=collections.Counter();backwards=success=expected_error=0
for rr in record["rows"]:
 whole={}
 for role in("plan","reference","observed","differences"):
  b=rr[role]["whole_utf8"].encode();assert pin(b)=={k:rr[role][k]for k in("bytes","sha256")};whole[role]=parse(b)
 case=whole["plan"];e=whole["reference"];d=whole["differences"];cid=rr["case_id"]
 assert type(cid)is int and 0<=cid<3043 and case["id"]==cid and plan["cases"][cid]==case
 assert d["case"]==case and d["expected"]==e and d["actual"]==whole["observed"]
 assert len(case["base_shape"])in(5,6)
 ids.append(cid);sources[case["source"]]+=1;ranks[len(case["base_shape"])]+=1
 rows.append(dict(case_id=cid,source=case["source"],target=case["target"],rank=len(case["base_shape"]),
  original_whole_records={role:{k:rr[role][k]for k in("bytes","sha256")}for role in("plan","reference","observed","differences")}))
assert len(ids)==len(set(ids))==196 and ids==sorted(ids)
assert [c["id"]for c in plan["cases"]if c["id"]in set(ids)]==ids
assert len(sources)==2 and sorted(sources.values())==[98,98]
for e in list(WATCH.values()):read(e)
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"REQUEST.json",q);put(O/"CONTROLLER.py",controller_raw)
population=dict(schema="r47.highcomplex196.fixed-original-population.v1",case_ids=ids,cases=196,
 source_counts=dict(sources),rank_counts={str(k):v for k,v in sorted(ranks.items())},
 original_records=q["original_records"],original_plan=q["plan"],original_reference=q["reference"],
 original_reference_observations=reference["observations"],original_reference_batch_size=128,
 reference_batch_ids=sorted({x//128 for x in ids}),expected_sessions=len({x//128 for x in ids}),
 records_source_schema=record["schema"],rows=rows,original_record_metadata={k:v for k,v in record.items()if k!="rows"},
 complete_original_records_read=True,complete_original_plan_read=True,all784_embedded_record_pins_verified=True,
 all196_cases_equal_exact_plan=True,all196_four_way_records_equal=True,full_reference_observations_read=False,
 native196_request_previously_observed=False,new_native196_protocol_required=True,
 native_executed=False,compiler_executed=False,Torch_executed=False,model_executed=False,
 original196_qualification=None,full_SOURCE_admission=None)
p=put(O/"POPULATION.json",population)
report=dict(schema="r47.highcomplex196.population-custody-readback.v1",
 status="PASS_FIXED_ORIGINAL196_POPULATION_CUSTODY_ONLY",population=p,input_pins=WATCH,
 cases=196,source_counts=dict(sources),expected_sessions=population["expected_sessions"],
 full_reference_observations_read=False,original196_qualification=None,
 compiler_executed=False,native_executed=False,Torch_executed=False,model_executed=False,
 elapsed_seconds=time.monotonic()-started,budget=dict(cpu_seconds=15,wall_seconds=30,address_space_bytes=536870912))
rp=put(O/"REPORT.json",report)
print(json.dumps(dict(report=rp,population=p,case_ids=ids,source_counts=dict(sources),expected_sessions=population["expected_sessions"]),sort_keys=True),flush=True)
