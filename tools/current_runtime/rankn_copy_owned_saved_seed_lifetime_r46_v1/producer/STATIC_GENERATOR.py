from pathlib import Path
import ast,json,hashlib,gzip,base64,types,stat,subprocess,sys,os,time
R=Path("/home/qq/heptatorch-c491-r41-recovery/HeptaTorch")
S=R/"build/source-copy-owned-saved-localized-r46-v1";T=R/"build/source-copy-owned-saved-seed-lifetime-r46-v1"
P=R/"build/copy-owned-saved-localized-r46-v1/static7"
D=R/"build/group103-implicit-seed-cumulative4073-r46-v1/candidate-r1"
Q=D/"static7";F=R/"build/restored-copy-owned-saved-seed-lifetime-r46-v1";V=R/"build/reversed-copy-owned-saved-seed-lifetime-r46-v1"
assert not Q.exists() and not F.exists() and not V.exists()
ar=(P/"apply.py").read_bytes();assert hashlib.sha256(ar).hexdigest()=="f9b7151a608241be6c192ef67c03a263ba7ac33a1110c38b99850cac6460cf5e"
A=types.ModuleType("frozen_applier");A.__file__=str(P/"apply.py");exec(compile(ar,A.__file__,"exec"),A.__dict__)
pin=lambda b:{"bytes":len(b),"sha256":A.sha(b)}
watch={}
def read(p):
 b,s=A.read(p)
 if str(p) in watch:assert watch[str(p)]==s
 watch[str(p)]=s;return b
read(P/"apply.py")
B=types.ModuleType("frozen_builder");B.__file__=str(S/"tools/current_runtime/build.py")
exec(compile(read(Path(B.__file__)),B.__file__,"exec"),B.__dict__)
states={};layouts={};manifests={};source_files={};parsed_sides={}
for side,root in [("before",S),("after",T)]:
 base=root/"tools/current_runtime/source";mr=read(base/"manifest.json");manifests[side]=mr;m=json.loads(mr)
 def bind(p,expected):
  raw=read(p);assert A.sha(raw)==expected;return raw
 rt,units,summary=B.check_sources(m,base,bind);parsed=B.parse_source(rt);parsed_sides[side]=parsed
 defs=parsed["definitions"];first=next(iter(defs));header=rt[:rt.index(defs[first])]
 assert header+b"".join(defs.values())==rt
 ext=sum(sum(x.decode() in p["imports"] for x in B.CALL.findall(raw)) for e,raw,p in units)
 states[side]={"runtime":pin(rt),"manifest":pin(mr),"runtime_header":header.decode(),"function_order":list(defs),"source_check":summary,"external_calls":ext}
 layouts[side]={};source_files[side]={"tools/current_runtime/source/runtime.hepta":rt,"tools/current_runtime/source/manifest.json":mr}
 for e,raw,p in units:
  source_files[side]["tools/current_runtime/source/"+e["path"]]=raw
  if e["name"] in B.SUPPORT:layouts[side][e["name"]]={"support":True}
  else:
   first=next(iter(p["definitions"]));prefix=raw[:raw.index(p["definitions"][first])]
   assert prefix+b"".join(p["definitions"].values())==raw
   layouts[side][e["name"]]={"prefix":prefix.decode(),"definitions":list(p["definitions"])}
tools={}
for rel in ["tools/current_runtime/build.py","tools/stack_budget/inspect_stack.py"]:
 a=read(S/rel);b=read(T/rel);assert a==b;tools[rel]=pin(a)
 source_files["before"][rel]=a;source_files["after"][rel]=b
name="f64axis_seed_expand_v1"
bf=parsed_sides["before"]["definitions"];af=parsed_sides["after"]["definitions"]
assert set(bf)==set(af) and [n for n in bf if bf[n]!=af[n]]==[name]
delta={name:{k:{**pin(v),"text":v.decode()} for k,v in [("before",bf[name]),("after",af[name])]}}
tag=b"copy-owned-saved-seed-lifetime-r46-v1";schema="heptatorch."+tag.decode()
oldtag=b"rankn-copy-owned-saved-localized-r46-v1";doc0=b"Exact reversible F64 Copy owned-history, Saved query and Clone source transform.";doc1=b"Exact reversible internal F64 axis-seed temporary ownership source transform."
assert ar.count(doc0)==1
ap=ar.replace(oldtag,tag).replace(doc0,doc1,1)
assert ap.replace(doc1,doc0,1).replace(tag,oldtag)==ar
contract={"schema":schema+".exact-transform.r41.v1","before":states["before"],"after":states["after"],"changed_functions":[name],"added_functions":[],"limits":B.LIMITS,"tools":tools,"scope":{"one_internal_temporary_marker":True,"all4072_other_complete_bodies_unchanged":True,"all_old_validators_unchanged":True,"no_VJP_arithmetic_change":True,"all3772_prior_localized_calls_preserved":True,"all4_prior_whole_moves_preserved":True,"native_qualified":False}}
files={"apply.py":ap,"CONTRACT.json":A.js(contract),"functions.json":A.js(delta),"manifest-before.json":manifests["before"],"manifest-after.json":manifests["after"],"unit-layout.json.gz.b64":base64.encodebytes(gzip.compress(A.js(layouts),mtime=0))}
assert set(files)==A.FILES
Q.mkdir()
for n,b in files.items():A.write(Q/n,b)
A.write(Q/"INPUTS.json",A.js({"schema":schema+".package-inputs.r41.v1","files":{n:pin(b)for n,b in files.items()}}))
A.write(D/"APPLIER_DERIVATION.json",A.js({"source":str(P/"apply.py"),"before":pin(ar),"after":pin(ap),"namespace_before":oldtag.decode(),"namespace_after":tag.decode(),"documentation_before":doc0.decode(),"documentation_after":doc1.decode(),"whole_inverse":True,"execution_logic_changed":False}))
processes=[]
for label,basis,dest,extra in [("forward",S,F,[]),("reverse",F,V,["--reverse"])]:
 argv=[sys.executable,"-I","-S","-B",str(Q/"apply.py"),"--basis",str(basis),"--output",str(dest)]+extra
 A.write(D/(label+"-invocation.json"),A.js({"argv":argv,"timeout_seconds":180}))
 start=time.monotonic()
 with(D/(label+".stdout")).open("xb")as so,(D/(label+".stderr")).open("xb")as se:
  proc=subprocess.run(argv,stdout=so,stderr=se,timeout=180);so.flush();se.flush();os.fsync(so.fileno());os.fsync(se.fileno())
 row={"name":label,"exit":proc.returncode,"seconds":time.monotonic()-start,"stdout":pin((D/(label+".stdout")).read_bytes()),"stderr":pin((D/(label+".stderr")).read_bytes())}
 processes.append(row);A.write(D/(label+"-process.json"),A.js(row));assert proc.returncode==0 and row["stderr"]["bytes"]==0
forward={};reverse={}
for side,root,copy,target in [("after",T,F,forward),("before",S,V,reverse)]:
 for rel,want in source_files[side].items():
  got=read(root/rel);other=read(copy/rel)
  assert got==other==want and stat.S_IMODE((root/rel).stat().st_mode)==stat.S_IMODE((copy/rel).stat().st_mode)
  target[rel]=pin(got)
assert len(forward)==len(reverse)==47
for p in Q.iterdir():read(p)
read(D/"BINDING.json");read(D/"GENERATOR.py")
for p,state in watch.items():assert A.read(p)[1]==state
proof={"schema":"heptatorch.group103.implicit-seed.source-roundtrip.r46.v1","status":"PASS_COMPLETE_47_FORWARD_47_REVERSE","source":str(T),"basis":str(S),"forward_output":str(F),"reverse_output":str(V),"forward":forward,"reverse":reverse,"processes":processes,"source_47_files_and_modes_equal":True,"inputs_unchanged":True,"native_executions":0,"inputs":watch}
A.write(D/"roundtrip.json",A.js(proof))
A.write(D/"STATIC_GENERATOR.py",GENERATOR_SOURCE.encode())
A.write(T/"SOURCE_INPUTS.json",A.js({"schema":schema+".source-inputs.r41.v1","files":forward}))
print(json.dumps({"status":proof["status"],"source":str(T),"package":str(Q),"proof":pin((D/"roundtrip.json").read_bytes()),"contract":pin(files["CONTRACT.json"]),"runtime":states["after"]["runtime"],"manifest":states["after"]["manifest"],"external_calls_before_after":[states[k]["external_calls"]for k in("before","after")],"forward":47,"reverse":47}))
