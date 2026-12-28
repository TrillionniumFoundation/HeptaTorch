import hashlib,json,resource,signal,sys,time,types
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
q=json.loads(sys.argv[1]);raw=q["vm"]["whole_utf8"].encode();need(pin(raw)==q["vm"]["pin"],"full original VM")
results=[]
for row in q["adapters"]:
 src=row["whole_utf8"].encode();need(pin(src)==row["pin"],"whole exact adapter")
 m=types.ModuleType(row["name"]);exec(compile(src,row["name"]+".py","exec"),m.__dict__)
 started=time.process_time_ns();r=m.code_identity_boundary(raw);duration=time.process_time_ns()-started
 results.append(dict(adapter=row["pin"],cpu_ns=duration,result=r))
need(results[0]["result"]==results[1]["result"],"all 18 original mutation controls and every full typed identity identical")
print(json.dumps(dict(schema="r47.fp8-code-identity-control-profile.v1",status="PASS_DIAGNOSTIC_ONLY",results=results,full_repeat_model_executed=False,source_gate_executed=False,native_executed=False),sort_keys=True),flush=True)
