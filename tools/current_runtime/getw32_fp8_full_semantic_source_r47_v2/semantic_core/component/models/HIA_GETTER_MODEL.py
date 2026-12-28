import base64,hashlib,itertools,json,os,pathlib,resource,signal,sys,time,types,zlib
resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));resource.setrlimit(resource.RLIMIT_CPU,(60,60));signal.alarm(60)
c=json.loads(sys.argv[1]);out=pathlib.Path(c["output"]);assert not out.exists();out.mkdir();start=time.monotonic()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(n,v):
 b=v if isinstance(v,bytes) else (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
 with (out/n).open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
 return dict(path=str(out/n),**pin(b))
def guard(e,a):
 if e in ("subprocess.Popen","os.system","os.fork","os.forkpty") or e.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("model only")
sys.addaudithook(guard)
put("MODEL.py",c["source_code"].encode());put("SPEC.json",c["spec_raw"].encode());put("FROZEN_VM.py",c["vm_raw"].encode())
p=json.loads(c["spec_raw"]);v=types.ModuleType("vm");exec(compile(c["vm_raw"],"FROZEN_VM.py","exec"),v.__dict__)
old=p["before"]["whole_utf8"];new=p["after"]["whole_utf8"];e=p["exact_edits"][0]
assert old.replace(e["before"],e["after"],1)==new and new.replace(e["after"],e["before"],1)==old
oe,ob=v.parse(old);ne,nb=v.parse(new);assert oe==ne and ob.keys()==nb.keys() and [k for k in ob if ob[k]!=nb[k]]==["select"]
def run(body,state):
 d,r,g,q,b,e,n,m=state;mem={10576:d,10000:r,10024:g,10032:q,10360:b,0:e};saved=dict(mem)
 def ext(name,a):
  if name=="rankn_previous_public_node":assert a==["s",101];return n
  if name=="dptr":assert a==["s",11];return 10000
  if name=="getw":assert a[0]=="s" and a[1] in mem;return mem[a[1]]
  if name=="complex_ad_query_r46_v1":assert a[:2]==["s",11] and a[2] in (0,1);return int(m==4) if a[2]==0 else 405
  if name=="scanad3845_previous_gradient_get_public":assert a==["s",101];return 401
  assert a==["s",11]
  return {"complex_same_dtype_view_state_v1":0,"scanad3845_chain":int(m==1),"scanad3845_grad_get":402,"r41_selfmul_valid":int(m==2),"r41_selfmul_grad_get":403,"stridedretain60025_view_valid":int(m==3),"stridedretain60025_grad_get":404}[name]
 z=v.VM(body,ext).run(["s",101]);assert mem==saved;return z
MAX=(1<<64)-1
states={(d,r,0,0,0,0,n,m) for d,r,n,m in itertools.product((*range(21),MAX),(0,1,4,5,6,64,65,MAX),(0,11),range(5))}
states.update((d,r,g,q,b,e,11,0) for d,r,(g,q,b,e) in itertools.product((1,2,4,5,7,9,10,11,12,13,14,MAX),(4,5,64),itertools.product((0,1,MAX),repeat=4)))
records=[];added=stable=invalid=0
for st in sorted(states):
 a=run(old,st);b=run(new,st);d,r,g,q,bd,e,n,m=st;positive=n==11 and d in (9,10,11,12) and 4<r<=64 and not(g|q|bd|e)
 if d not in (9,10,11,12) or n==0:assert a==b;stable+=1
 elif positive:assert b["value"]==0 and a["value"] in (401,402,403,404) and all(x[0] in ("rankn_previous_public_node","dptr","getw") for x in b["calls"]);added+=1
 else:assert a["value"]==b["value"] and [x for x in a["calls"] if x[0] not in ("dptr","getw")]==[x for x in b["calls"] if x[0] not in ("dptr","getw")];invalid+=1
 records.append([list(st),a,b,positive])
assert added==60
mut=[]
for name,find,repl,st in (
 ("lower","narrow_lower:bool = compare.ge(integral_type,narrow_first)",'narrow_lower:bool = const() {"value":true}',(3,5,0,0,0,0,11,0)),
 ("upper","narrow_upper:bool = compare.le(integral_type,narrow_last)",'narrow_upper:bool = const() {"value":true}',(13,5,0,0,0,0,11,0)),
 ("old_bool","integral:bool = bool.or(original_integral,narrow_integral)","integral:bool = bool.or(narrow_integral,narrow_integral)",(1,5,0,0,0,0,11,0))):
 assert new.count(find)==1;bad=run(new.replace(find,repl,1),st);good=run(new,st);assert bad!=good;mut.append(dict(name=name,state=st,rejected=True,mutant=bad,required=good))
raw=(json.dumps(dict(states=records,mutations=mut,external_callees_are_bounded_contracts=True,Owner_execution_claimed=False),sort_keys=True,indent=2)+"\n").encode()
whole=put("COMPLETE_MODEL.json",raw);packed=zlib.compress(raw,9);assert zlib.decompress(packed)==raw
report=dict(status="PASS_BOUNDED_GRADIENT_QUERY_DOMAIN_AND_OLD_ROUTES",state_count=len(states),new_admitted_states=added,complete_old_trace_preserved_states=stable,new_dtype_rejected_state_legacy_terminal_preserved=invalid,mutations_rejected=len(mut),full_function_inverse=True,one_select_block_changed=True,other_blocks_identical=True,model=whole,compressed=pin(packed),transport=put("COMPLETE_MODEL.json.zlib.b64",base64.b64encode(packed)+b"\n"),elapsed_seconds=time.monotonic()-start,timeout_seconds=60,memory_limit_bytes=1073741824,memory_limit_kind="POSIX_RLIMIT_AS",native_executed=False,compiler_executed=False,HIA_SOURCE_gate_pending=True,Owner_validation_pending=True)
rp=put("REPORT.json",report);print(json.dumps(dict(report=rp,status=report["status"],states=len(states),added=added,elapsed_seconds=report["elapsed_seconds"]),sort_keys=True),flush=True)
