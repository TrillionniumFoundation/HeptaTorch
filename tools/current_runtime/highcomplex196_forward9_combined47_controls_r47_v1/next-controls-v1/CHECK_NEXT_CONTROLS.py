"""Short AST/compile and complete controller inverse check; generated controllers never execute."""
import ast,collections,hashlib,json,os,resource,signal,stat,sys,time
from pathlib import Path
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
resource.setrlimit(resource.RLIMIT_CPU,(15,15))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
def audit(event,args):
 if event in("exec","subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("population preparation cannot launch a process or network")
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
q=parse(sys.stdin.buffer.read());started=time.monotonic();read(q["controller"])
files={name:read(row)for name,row in q["inputs"].items()};checked=[];inverses=[];protected=[]
for name,raw in files.items():
 if name.endswith(".py"):
  compile(ast.parse(raw,filename=name),name,"exec",dont_inherit=True,optimize=0)
  checked.append(dict(file=name,**pin(raw),AST_parsed=True,compiled_without_execution=True))
for name in("WHOLE_BUILD_CONTROLLER_INVERSE.json","WHOLE_PREFIX_CONTROLLER_INVERSE.json","WHOLE_NATIVE196_CONTROLLER_INVERSE.json"):
 inv=parse(files[name]);before=inv["before_utf8"];after=inv["after_utf8"]
 assert all(ord(x)<128 for x in before+after)
 assert before.encode()==read(inv["source"])and after.encode()==read(inv["target"])
 state=before
 for e in inv["edits"]:
  assert state.count(e["before_utf8"])==e["count"]
  if "before_offsets"in e:
   actual=[];start=0
   while True:
    p=state.find(e["before_utf8"],start)
    if p<0:break
    actual.append(p);start=p+len(e["before_utf8"])
   assert actual==e["before_offsets"]
  state=state.replace(e["before_utf8"],e["after_utf8"])
 assert state==after
 for e in reversed(inv["edits"]):
  if "after_offsets"in e:
   for at in reversed(e["after_offsets"]):
    assert state[at:at+len(e["after_utf8"])]==e["after_utf8"]
    state=state[:at]+e["before_utf8"]+state[at+len(e["after_utf8"]):]
  else:
   assert state.count(e["after_utf8"])==e["count"];state=state.replace(e["after_utf8"],e["before_utf8"])
 assert state==before
 for suffix,text in(("before",before),("after",after)):
  compile(ast.parse(text),name+"/"+suffix,"exec",dont_inherit=True,optimize=0)
 inverses.append(dict(file=name,edits=len(inv["edits"]),whole_forward_inverse_checked=True,source=inv["source"],target=inv["target"]))
def protect(inv,label,start,end):
 a=inv["before_utf8"];b=inv["after_utf8"]
 assert a.count(start)==b.count(start)==a.count(end)==b.count(end)==1
 aa=a[a.index(start):a.index(end)];bb=b[b.index(start):b.index(end)];assert aa==bb
 protected.append(dict(label=label,**pin(aa.encode()),whole_bytes_unchanged=True))
native=parse(files["WHOLE_NATIVE196_CONTROLLER_INVERSE.json"])
for label,start,end in(
 ("original_definition","def original_definition(","\n\ndef main():"),
 ("native1200s4GiB","    resource.setrlimit(resource.RLIMIT_CPU","    started = time.monotonic()"),
 ("original_protocol_owner_import_audit","    original = read(q[\"original_controller\"])","    report = {"),
 ("all_owner_observation_release_replay","        for position, (case, want)","        report[\"status\"] = "),
 ("complete_evidence_and_final_input_readback","    report.update(elapsed_seconds","    return 0 if report[\"status\"]")):
 protect(native,label,start,end)
cold=parse(files["WHOLE_BUILD_CONTROLLER_INVERSE.json"])
for label,start,end in(
 ("original65_child_audit_and_builder_main"," def audit(event,args):"," assert J[\"limits\"]"),
 ("all65_products_wire_ELF_complete_readback"," assert all(p[\"started\"]"," result.update(source_index=si,composition=composition,native=native")):
 protect(cold,label,start,end)
build=parse(files["BUILD_REQUEST.json"]);pref=parse(files["PREFLIGHT_REQUEST.json"]);launch=parse(files["LAUNCH.json"]);pl=parse(files["PREFLIGHT_LAUNCH.json"])
assert build["ready"]is True and pref["ready"]is True
assert launch["stdin"].encode()==files["BUILD_REQUEST.json"]and pl["stdin"].encode()==files["PREFLIGHT_REQUEST.json"]
assert launch["args"]==["-I","-S","-B",build["controller"]["path"]]and pl["args"]==["-I","-S","-B",pref["controller"]["path"]]
assert(launch["timeout_seconds"],launch["memory_max_bytes"])==(600,4294967296)
assert(pl["timeout_seconds"],pl["memory_max_bytes"])==(120,2147483648)
assert build["source_index"]==pref["source_index"]==cold["source_index"]
for row in build["structure_execution"].values():read(row)
beg=parse(read(build["structure_execution"]["start"]));fin=parse(read(build["structure_execution"]["status"]));streams=parse(read(build["structure_execution"]["streams"]))
assert beg["reused"]is False and fin["job_id"]==streams["job_id"]==beg["job"]["id"]
assert fin["exit_code"]==0 and fin["timed_out"]is False and fin["output_complete"]and fin["output_durable"]
assert streams["stdout"]["eof"]and streams["stderr"]["eof"]and streams["stderr"]["size"]==0
population=parse(files["POPULATION.json"])
for name in("NATIVE196_CANONICAL_REQUEST.template.json","NATIVE196_MATCHING_REQUEST.template.json"):
 request=parse(files[name]);assert request["ready"]is False and request["native"]is None and request["cold_report"]is None
 assert request["case_ids"]==population["case_ids"]and len(request["case_ids"])==196
 assert request["resource"]==dict(timeout_seconds=1200,memory_max_bytes=4294967296)
 assert request["source_index"]==build["source_index"]and request["original_records"]==population["original_records"]
 assert request["protocol_derivation"]=="NEW_DERIVATION_FROM_ORIGINAL52_AND_ORIGINAL3043"
for e in list(WATCH.values()):read(e)
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.json",q)
report=dict(schema="r47.highcomplex196-forward9-combined47.next-controls-review.v1",
 status="PASS_NEXT_CONTROLS_AST_AND_WHOLE_INVERSE_ONLY",checked_controllers=checked,whole_inverses=inverses,
 protected_blocks=protected,actual_structure_job=fin["job_id"],ready_original65_request=build["controller"],
 original196_templates_ready=False,unbound_original196_fields=["native","cold_report"],
 generated_controllers_executed=False,compiler_executed=False,native_executed=False,
 new_native196_protocol=True,original196_qualification=None,full_SOURCE_admission=None,
 input_pins=WATCH,elapsed_seconds=time.monotonic()-started,budget=dict(cpu_seconds=15,wall_seconds=30,address_space_bytes=536870912))
rp=put(O/"REPORT.json",report);print(json.dumps(dict(report=rp,status=report["status"],controllers=len(checked),whole_inverses=len(inverses),protected_blocks=len(protected)),sort_keys=True),flush=True)
