"""Complete preparation I/O scheduling controls, with no SOURCE/HIA/factory execution."""
import ast,collections,copy,hashlib,json,os,resource,signal,textwrap,threading,time,traceback,types
from pathlib import Path
D=Path("/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1")
OLD_PATH=Path("/home/qian-qi/HeptaTorch-work/r47-e09-source19-wait-overlap-v5a.PREPARE.py")
NEW_PATH=Path("/home/qian-qi/HeptaTorch-work/r47-e09-source19-wait-overlap-v5a-prep2.PREPARE.py")
INVERSE=Path("/home/qian-qi/HeptaTorch-work/r47-e09-source19-wait-overlap-v5a-prep2.PREPARE_IO_WHOLE_INVERSE.json")
OLD_PIN={"bytes":20317,"sha256":"54fd688e9fb3b0dedf50c173c951b167220190aae8f31257301733875be32b0a"}
NEW_PIN={"bytes":23586,"sha256":"12b1d5913563943d718d2cc5db2ac17db8f6c0dc95c5af5437c7df2c45e65706"}
SNIPPETS=[{"name":"original","before":"  old_bytes={n:read(old/rel(n),r)for n,r in OL[\"files\"].items()}\n","after":"  old_items=list(OL[\"files\"].items());old_values=bounded_preparation_reads(\"original408\",[(old/rel(n),r)for n,r in old_items]);old_bytes={n:b for(n,r),b in zip(old_items,old_values)}\n","scopes":["original408"],"output":["old_bytes"]},{"name":"transport","before":"  chunks=[read(e[\"path\"],e)for e in Q[\"parts\"]];payload=b\"\".join(chunks);","after":"  chunks=bounded_preparation_reads(\"transport6\",[(e[\"path\"],e)for e in Q[\"parts\"]]);payload=b\"\".join(chunks);","scopes":["transport6"],"output":["chunks","payload"]},{"name":"base","before":"   need(len(PI[g])==count,\"complete original source population\");groups[g]={n:read(Path(Q[\"base_assembly\"])/d/rel(n),r)for n,r in PI[g].items()}\n","after":"   need(len(PI[g])==count,\"complete original source population\");base_items=list(PI[g].items());base_values=bounded_preparation_reads(\"base_\"+g,[(Path(Q[\"base_assembly\"])/d/rel(n),r)for n,r in base_items]);groups[g]={n:b for(n,r),b in zip(base_items,base_values)}\n","scopes":["base_source82","base_client14","base_canonical_client14"],"output":["groups"]},{"name":"physical","before":"   physical[g]={n:read(Path(Q[\"physical_parent_assembly\"])/d/rel(n),r)for n,r in physical_index[g].items()}\n","after":"   physical_items=list(physical_index[g].items());physical_values=bounded_preparation_reads(\"physical_\"+g,[(Path(Q[\"physical_parent_assembly\"])/d/rel(n),r)for n,r in physical_items]);physical[g]={n:b for(n,r),b in zip(physical_items,physical_values)}\n","scopes":["physical_source82","physical_client14","physical_canonical_client14"],"output":["physical"]}]
OUT=D/"preparation-io-controls-v1"/"result"
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 b=Path(p).read_bytes()
 if e is not None:need(pin(b)==e,"whole exact controller input")
 return b
def put(n,v):
 b=enc(v);p=OUT/n
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"whole new control evidence");return dict(path=str(p),**pin(b))
def module(n,b,p):
 m=types.ModuleType(n);m.__file__=str(p);exec(compile(b,str(p),"exec"),m.__dict__);return m
def dump(n):return ast.dump(n,include_attributes=False)
def functions(b):return {n.name:n for n in ast.parse(b).body if isinstance(n,ast.FunctionDef)}
def calls(b,name):return collections.Counter(dump(n)for n in ast.walk(ast.parse(b))if isinstance(n,ast.Call)and ((isinstance(n.func,ast.Name)and n.func.id==name)or(isinstance(n.func,ast.Attribute)and n.func.attr==name)))
def shape(a,z):
 x=functions(a);y=functions(z);need(set(y)==set(x)|{"preparation_read_key","bounded_preparation_reads"},"only two bounded read helpers")
 for n in x:
  if n!="main":need(dump(x[n])==dump(y[n]),"original helper/read/put/fsync AST unchanged "+n)
 need(not(calls(a,"need")-calls(z,"need")),"every original preparation predicate retained")
 for name in("setrlimit","alarm"):need(calls(a,name)==calls(z,name),"unchanged original60CPU/90wall/2GiB")
 text=z.decode()
 need(text.count("ThreadPoolExecutor(max_workers=16)")==1 and 'with concurrent.futures.ThreadPoolExecutor(max_workers=16)as pool:\n   written=list(pool.map(materialize,jobs))'in text,"only independent writer concurrency16 with unchanged ordered map")
 for s in SNIPPETS:need(a.count(s["before"].encode())==z.count(s["after"].encode())==1,"complete exact old/new read site "+s["name"])
 return dict(original_read_AST_identical=True,original_put_fsync_readback_AST_identical=True,all_original_need_calls_retained=True,original_resource_AST_identical=True,original_ordered_write_map_retained=True)
resource.setrlimit(resource.RLIMIT_CPU,(20,20));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
need(not OUT.exists(),"fresh IO control output");OUT.mkdir(parents=True)
start=time.monotonic_ns();cpu=time.process_time_ns();R=dict(schema="r47.e09.preparation-io-control.v1",status="STARTING",SOURCE_executed=False,HIA_executed=False,native_executed=False)
try:
 old=read(OLD_PATH,OLD_PIN);new=read(NEW_PATH,NEW_PIN);a=module("_old_prepare_io",old,OLD_PATH);z=module("_new_prepare_io",new,NEW_PATH)
 R["shape"]=shape(old,new);inv=json.loads(read(INVERSE));need(inv["before"]["whole_utf8"].encode()==old and inv["after"]["whole_utf8"].encode()==new,"whole inverse endpoints")
 current=old
 for e in inv["edits"]:
  before=e["before_utf8"].encode();after=e["after_utf8"].encode();at=e["offset"]
  need(pin(current)==e["whole_before"]and current[at:at+len(before)]==before,"exact complete forward edit")
  current=current[:at]+after+current[at+len(before):];need(pin(current)==e["whole_after"],"whole intermediate identity")
 need(current==new,"whole complete forward")
 for e in reversed(inv["edits"]):
  before=e["before_utf8"].encode();after=e["after_utf8"].encode();at=e["offset"];need(current[at:at+len(after)]==after,"exact reverse offset");current=current[:at]+before+current[at+len(after):]
 need(current==old,"whole complete reverse")
 plans=[];total=0
 for s in SNIPPETS:
  for scope in s["scopes"]:
   count=z.PREPARATION_READ_POPULATIONS[scope];root=Path("/synthetic-preparation-read")/scope;g=scope.split("_",1)[1]if "_"in scope else"source82"
   data={str(root/("input"+str(i))):(scope+":"+str(i)).encode()for i in range(count)}
   rows={"input"+str(i):pin(data[str(root/("input"+str(i)))])for i in range(count)}
   Q=dict(parts=[dict(path=str(root/n),**r)for n,r in rows.items()],base_assembly=str(root),physical_parent_assembly=str(root))
   env=dict(Path=Path,need=a.need,rel=a.rel,old=root,OL=dict(files=rows),Q=Q,PI={g:rows},physical_index={g:rows},g=g,d="",count=count,groups={},physical={})
   before_env=copy.deepcopy(env);after_env=copy.deepcopy(env);oldcalls=[]
   def observed(*args):
    oldcalls.append(z.preparation_read_key(args));b=data[str(args[0])];need(pin(b)=={k:args[1][k]for k in("bytes","sha256")},"whole original synthetic input");return b
   def fresh(*args):
    b=data[str(args[0])];need(pin(b)=={k:args[1][k]for k in("bytes","sha256")},"whole current synthetic input");return b
   before_env["read"]=observed;after_env["bounded_preparation_reads"]=z.bounded_preparation_reads;z.read=fresh;z.PREPARATION_READ_RECORDS.clear()
   exec(textwrap.dedent(s["before"]),before_env);exec(textwrap.dedent(s["after"]),after_env)
   need(all(before_env[k]==after_env[k]for k in s["output"]),"all complete original constructed outputs "+scope)
   need(len(z.PREPARATION_READ_RECORDS)==1,"one complete read batch")
   batch=z.PREPARATION_READ_RECORDS[0];need(len(oldcalls)==count and oldcalls==[r["call"]for r in batch["rows"]]and batch["all_workers_joined"]is True,"all original calls/arguments/order")
   plans.append(dict(scope=scope,count=count,all_output_bytes_equal=True,all_call_order_equal=True,batch=batch));total+=count
 need(total==634 and [r["scope"]for r in plans]==list(z.PREPARATION_READ_POPULATIONS),"all634 original ordered read roles")
 fixtures=[]
 for i in range(4):
  path=OUT/("fixture"+str(i)+".bin");raw=bytes([i,0,255-i])*13
  with path.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
  need(a.read(path)==raw,"unchanged actual stable reader");fixtures.append((path,raw))
 z.read=a.read;jobs=[(fixtures[i%4][0],pin(fixtures[i%4][1]))for i in range(6)]
 need(z.bounded_preparation_reads("transport6",jobs)==[fixtures[i%4][1]for i in range(6)],"all six actual stable fixture reads")
 negative=[]
 def reject(name,fn):
  try:fn()
  except(AssertionError,KeyError)as e:negative.append(dict(name=name,rejected=True,error=str(e)));return
  raise AssertionError("unrejected IO boundary "+name)
 reject("short_population",lambda:z.bounded_preparation_reads("transport6",jobs[:-1]))
 reject("unknown_scope",lambda:z.bounded_preparation_reads("transport5",jobs))
 for name,first in(("arity",(jobs[0][0],)),("relative_path",(Path("relative"),jobs[0][1])),("missing_pin",(jobs[0][0],{})),("wrong_whole_hash",(jobs[0][0],dict(jobs[0][1],sha256="f"*64)))):
  changed=list(jobs);changed[0]=first;reject(name,lambda changed=changed:z.bounded_preparation_reads("transport6",changed))
 changed=copy.deepcopy(jobs);flag=[False]
 def mutate(*args):
  if not flag[0]:flag[0]=True;changed[-1][1]["sha256"]="f"*64
  return a.read(*args)
 z.read=mutate;reject("scheduled_argument_changed",lambda:z.bounded_preparation_reads("transport6",changed))
 active=[0];lock=threading.Lock()
 def failed(*args):
  with lock:active[0]+=1
  try:time.sleep(0.01);raise AssertionError("explicit original reader failure")
  finally:
   with lock:active[0]-=1
 z.read=failed;reject("original_callback_error",lambda:z.bounded_preparation_reads("transport6",jobs));need(active[0]==0,"all worker callbacks joined after exception")
 mutations=[]
 for name,bad in(("remove_original_fsync",new.replace(b"os.fsync(f.fileno())",b"pass",1)),("change_original_read",new.replace(b'a=os.fstat(f.fileno())',b'a=p.stat()',1)),("exceed_profiled_writer_concurrency",new.replace(b"max_workers=16",b"max_workers=64",1))):
  need(bad!=new,"effective IO mutation")
  try:shape(old,bad)
  except(AssertionError,SyntaxError)as e:mutations.append(dict(name=name,rejected=True,error=str(e)));continue
  raise AssertionError("unrejected IO source mutation "+name)
 need(len(negative)==8 and len(mutations)==3,"all specific original I/O boundaries")
 R.update(status="PASS_COMPLETE_PREPARATION_IO_SCHEDULE_ONLY",old_controller=OLD_PIN,new_controller=NEW_PIN,whole_inverse=True,original_read_roles=634,plans=plans,actual_fixture_reads=6,negative=negative,mutations=mutations,all_exception_workers_joined=True,full_preparation_admission=None)
except BaseException as e:R.update(status="FAIL_COMPLETE_PREPARATION_IO_SCHEDULE_ONLY",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
R.update(elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
row=put("REPORT.json",R);print(json.dumps(dict(status=R["status"],report=row)),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
