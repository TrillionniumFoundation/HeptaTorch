import ast,base64,hashlib,json,resource,signal,sys,time
resource.setrlimit(resource.RLIMIT_CPU,(5,5));resource.setrlimit(resource.RLIMIT_AS,(134217728,134217728));signal.alarm(10)
s=time.monotonic_ns();b=base64.b64decode(sys.argv[1],validate=True);t=ast.parse(b);compile(t,"READ_CURRENT4483_CORE_RESULTS.py","exec")
f=[x for x in t.body if isinstance(x,ast.FunctionDef)and x.name=="verify_core_collection_current4483"];assert len(f)==1
bad=[]
for n in ast.walk(f[0]):
 if isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr in ("fork","Popen","system","kill","killpg","setpgid","mkdir","write_bytes","write_text","authorize","run_in_source_parent","verify_current4483"):bad.append(n.func.attr)
assert not bad
print(json.dumps(dict(status="PASS_AST_COMPILE_AND_PURE_COLLECTION_CALL_BOUNDARY",bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),elapsed_ns=time.monotonic_ns()-s,original_models_executed=False,Core_started=False,SOURCE_executed=False,full_SOURCE_admission=None,all_python_definitions=[n.name for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]),sort_keys=True))
