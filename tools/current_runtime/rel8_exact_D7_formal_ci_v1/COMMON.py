"""Complete fixed inputs and new physical identities for one rel8-v2 exact-D7 formal execution."""
import argparse,ast,hashlib,json,os,re,resource,signal,stat,subprocess,sys,time,types
from pathlib import Path,PurePosixPath
PREFIX="tools/current_runtime/rel8_exact_D7_formal_ci_v1"
INPUTS_PIN={"bytes":101040,"sha256":"60763f304ee8550995a5e25edab2edcc43b76e2aae43f8b222659dc8df2bf75f","git_blob_sha":"f4338aa375cc0f1fa3bb3409fcfe107b347b86e0"}
CANONICAL_BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
RECOVERY=CANONICAL_BASE/"root-240d-recovery-v3"
OLD_PACKAGE=RECOVERY/"installed/package"
OLD_NATIVE=RECOVERY/"native-restored/originals"
HISTORICAL_BASE=CANONICAL_BASE/"root-integrated-runtime-v7"
ORIGINAL_ARTIFACT=Path("/workspace/scratch/d5c0a953b5f8/heptatorch-local-cp175/original-artifact-18382311829")
SOURCE={"bytes":16237479,"sha256":"240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7"}
IMAGE={"bytes":16252928,"sha256":"a5c2d4018ceb57d1e6060016ac988d9660d273db755042afb3d48cea95890418"}
COMPILER={"bytes":729088,"sha256":"77eeb4121a19091d4e61b5572f3dfdffcfef8ea83e2635c2a997816fbae584de"}
COUNTS={"blocks":45335,"functions":4671,"instructions":215204,"units_planned":64}
LIMITS={"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096}
PROFILE={"bytes":86249,"sha256":"eb327ca30ddd0aa0b1949566884c7b95de7c2ba9588ace9cc7249893f6ea6468"}
WATCH={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def short(p):return{k:p[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(b):
 def pairs(xs):
  d={}
  for k,v in xs:need(k not in d,"duplicate JSON key");d[k]=v
  return d
 def bad(x):raise ValueError("nonfinite JSON")
 return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def same(a,b,m):need(enc(a)==enc(b),m)
def clean(p):
 p=Path(os.path.abspath(p));need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary complete path");return p
def version(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p,expected=None,watch=True,cap=67108864):
 p=clean(p)
 fd=os.open(p,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK)
 with os.fdopen(fd,"rb")as f:
  s=os.fstat(f.fileno());need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and s.st_size<=cap,"bounded ordinary single-link input")
  b=f.read(s.st_size+1);need(len(b)==s.st_size and f.read(1)==b"","whole input EOF")
  need(version(s)==version(os.fstat(f.fileno()))==version(p.lstat()),"same input through complete EOF")
 h=pin(b)
 if expected:
  for k in("bytes","sha256","git_blob_sha"):
   if k in expected:need(h[k]==expected[k],"whole fixed input "+k+" "+str(p))
 row={"path":str(p),**h,"physical":version(s)}
 if watch:
  if str(p)in WATCH:same(WATCH[str(p)],row,"one complete actual input identity")
  WATCH[str(p)]=row
 return b,row
def put(p,b,mode=0o644):
 if not isinstance(b,bytes):b=enc(b)
 p=clean(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only file");f.flush();os.fsync(f.fileno())
 p.chmod(mode);q,r=read(p,pin(b),False);need(q==b,"whole written file inverse");return r
def recheck():
 for p,row in list(WATCH.items()):need(read(Path(p),row)[1]==row,"complete final original identity")
def relative(root,n):
 q=PurePosixPath(n);need(type(n)is str and q.as_posix()==n and not q.is_absolute()and ".."not in q.parts and "\\"not in n and "\0"not in n,"canonical relative role");return root.joinpath(*q.parts)
def module(raw,path,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m

def args(extra=()):
 p=argparse.ArgumentParser(allow_abbrev=False)
 for k in("repo","root"):p.add_argument("--"+k,type=Path,required=True)
 p.add_argument("--manifest-bytes",type=int,required=True);p.add_argument("--manifest-sha256",required=True);p.add_argument("--head",required=True)
 for k in extra:p.add_argument("--"+k,required=True)
 a=p.parse_args();a.repo=clean(a.repo);a.root=clean(a.root)
 need(re.fullmatch("[0-9a-f]{40}",a.head),"exact source commit");return a
def existing(repo,verify=True):
 raw,_=read(repo/PREFIX/"EXISTING_INPUTS.json",INPUTS_PIN);i=parse(raw)
 need(i["schema"]=="heptatorch.rel8-exact-D7.formal-ci.complete-existing-inputs.v1"and len(i["files"])==224,"entire existing224 inventory")
 by={r["path"]:r for r in i["files"]};need(len(by)==224 and len(i["roles"])==224 and set(i["roles"].values())==set(by),"unique complete fixed input roles")
 same(i["source"],SOURCE,"exact HIA source");same(i["new_image"],IMAGE,"exact expected new image");same(i["new_compiler"],COMPILER,"exact compiler");same(i["source_counts"],COUNTS,"exact complete population");same(i["original14_limits"],LIMITS,"all14 caps")
 for row in i["files"]:
  need(type(row["bytes"])is int and row["bytes"]>=0 and re.fullmatch("[0-9a-f]{64}",row["sha256"])and re.fullmatch("[0-9a-f]{40}",row["git_blob_sha"]),"fixed complete identity")
  if verify:read(relative(repo,row["path"]),row)
 return i,by
def role(a,name):
 i,by=existing(a.repo,False);need(name in i["roles"],"fixed named role "+name);r=by[i["roles"][name]];p=relative(a.repo,r["path"]);return p,read(p,r)[0],r
def checkout(a):
 raw,_=read(a.repo/PREFIX/"CHECKOUT_INPUTS.json",{"bytes":a.manifest_bytes,"sha256":a.manifest_sha256});m=parse(raw)
 need(m["schema"]=="heptatorch.rel8-exact-D7.formal-ci.checkout.v1"and m["file_count"]==len(m["files"]),"complete checkout manifest")
 by={r["path"]:r for r in m["files"]};need(len(by)==len(m["files"]),"unique checkout paths")
 i,originals=existing(a.repo,False)
 for p,row in originals.items():same(by.get(p),row,"all original existing inputs retained")
 same(by.get(PREFIX+"/EXISTING_INPUTS.json"),{"path":PREFIX+"/EXISTING_INPUTS.json",**INPUTS_PIN},"whole immutable existing inventory")
 for row in m["files"]:read(relative(a.repo,row["path"]),row)
 return m,pin(raw)
def bounded(cpu,wall,memory,nice=19):
 need(resource.getrlimit(resource.RLIMIT_CPU)==(cpu,cpu)and resource.getrlimit(resource.RLIMIT_AS)==(memory,memory)and os.getpriority(os.PRIO_PROCESS,0)==nice,"original independent process budget")
 signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError("fixed wall bound")));signal.alarm(wall)
def replace_exact(text,before,after,edits):
 need(type(before)is str and before and text.count(before)==1,"one entire exact binding edit")
 edits.append({"before":before,"after":after,"count":1});return text.replace(before,after)
def assignment(text,name,value,edits):
 nodes=[n for n in ast.parse(text).body if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id==name]
 need(len(nodes)==1,"one assigned fixed role "+name)
 old=ast.get_source_segment(text,nodes[0]);new=name+"="+value
 return replace_exact(text,old,new,edits)
def verify_control(name,old,new,edits,function_constants=None):
 previous=new
 for e in reversed(edits):
  need(previous.count(e["after"])==e["count"],"entire inverse edit count");previous=previous.replace(e["after"],e["before"])
 need(previous==old,"entire original controller inverse")
 oldast={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)}
 newast={n.name:ast.dump(n,include_attributes=False)for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
 function_constants={}if function_constants is None else function_constants
 allowed={"READ_COMPLETE_REL8_RELATION.py":{"bind_recovered_and_current_machine"},"CREATE_RECOVERED_BINDING.py":{"main"}}
 need(set(function_constants)<=allowed.get(name,set()),"only explicitly named input-identity binding functions")
 need(set(oldast)==set(newast),"all complete original functions retained")
 oldnodes={n.name:n for n in ast.parse(old).body if isinstance(n,ast.FunctionDef)}
 newnodes={n.name:n for n in ast.parse(new).body if isinstance(n,ast.FunctionDef)}
 changed={}
 def differences(x,y,path=()):
  if isinstance(x,ast.AST):
   need(type(x)is type(y),"unchanged binding AST node type")
   if isinstance(x,ast.Constant):
    need(x.kind==y.kind,"unchanged literal kind")
    if type(x.value)is not type(y.value)or x.value!=y.value:
     need(type(x.value)in(int,str)and type(y.value)in(int,str),"only immutable input identity literals")
     return [[x.value,y.value]]
    return []
   result=[]
   for k in x._fields:result.extend(differences(getattr(x,k),getattr(y,k),path+(k,)))
   return result
  if isinstance(x,list):
   need(type(y)is list and len(x)==len(y),"unchanged full binding AST list")
   return [v for i,(a,b)in enumerate(zip(x,y))for v in differences(a,b,path+(i,))]
  need(type(x)is type(y)and x==y,"unchanged complete binding predicate/operator")
  return []
 for name0 in oldnodes:
  delta=differences(oldnodes[name0],newnodes[name0])
  if delta:
   need(name0 in function_constants,"no unapproved function changes")
   same(delta,function_constants[name0],"every changed literal equals an actually read complete role")
   changed[name0]=delta
 need(set(changed)==set(function_constants),"each declared identity edit actually occurs")
 return {"before":{"content":pin(old.encode()),"text":old},"after":{"content":pin(new.encode()),"text":new},"edits":edits,"entire_inverse_equal":True,"all_original_function_ASTs_equal":oldast==newast,"only_named_identity_constants_in_functions_changed":True,"function_identity_constant_changes":changed,"algorithms_and_all14_caps_unchanged":True}
def write_control(base,name,old,new,edits,function_constants=None):
 relation=verify_control(name,old,new,edits,function_constants)
 compile(new,str(base/name),"exec",dont_inherit=True,optimize=0)
 rr=put(base/"COMPLETE_CONTROLLER_RELATION.json",relation);cr=put(base/name,new.encode())
 return cr,rr
def package(a,full_check=False):
 root=a.root/"source";eraw=role(a,"new_entry")[1];e=module(eraw,root/"ENTRY.py","_disp8_formal_exact_entry")
 need(read(root/"ENTRY.py")[0]==eraw and e.EXPECTED_PROFILE==PROFILE,"entire fixed new entry")
 c=e.load(root/"package");p=c["profile"];same(p["source_counts"],COUNTS,"entire source population");same(p["original14_limits"],LIMITS,"all14 caps")
 same(p["original_supervised_gate"],{"timeout_seconds":600,"memory_max_bytes":4294967296},"original full stage policy")
 same(p["original_tool_calls"],{"compiler":64,"linker":1,"per_call_timeout_seconds":120},"exact original65 population")
 need(p["source_origin_index"]is None and p["runtime_qualified"]is False and p["full_pytorch_rewrite_complete"]is False and p["expected_native_sha256"]is None,"no inherited SOURCE or image qualification")
 need(len(c["rows"])==112 and len(c["data"])==113 and set(c["data"])==set(c["rows"])|{"PROFILE.json"},"entire physical113 package")
 read(root/"package/source82/tools/current_runtime/source/runtime.hepta",SOURCE)
 for name,w in c["rows"].items():read(relative(root/"package",name),w)
 result=e.check(c)if full_check else None;e.recheck(c);return e,c,result
def preceding_process(a,name,argv,cpu,wall,memory,stdout_status=None):
 base=a.root/name;qb,_=read(base/"REQUEST.json");tb,_=read(base/"TERMINAL.json");q,t=parse(qb),parse(tb)
 same(q["argv"],argv,"complete actual preceding argv");need(q["cpu_seconds"]==cpu and q["wall_seconds"]==wall and q["RLIMIT_AS_bytes"]==memory and q["nice"]==19,"actual preceding resource request")
 same(t["request"],short(pin(qb)),"whole preceding request pin")
 need(t["status"]=="PASS"and t["exit_code"]==0 and t["wait_returned"]is True and t["stdout_EOF"]is True and t["stderr_EOF"]is True and t["actual_resources_pass"]is True and t["timed_out"]is False and t["total_child_CPU_seconds"]<=cpu and t["elapsed_seconds"]<=wall,"actual preceding complete terminal")
 out,_=read(base/"stdout",t["stdout"]);err,_=read(base/"stderr",t["stderr"]);need(not err,"complete preceding stderr empty")
 if stdout_status is not None:need(parse(out)["status"]==stdout_status,"complete preceding stdout status")
 return{"request":pin(qb),"terminal":pin(tb),"stdout":pin(out),"stderr":pin(err)}
def prior_stage(a,name,run_id,attempt):
 p=a.root/name/"CI_STAGE_REPORT.json";raw,row=read(p);q=parse(raw)
 need(q["status"]=="PASS_ORIGINAL_STAGE_WITH_ACTUAL_CGROUP"and q["stage"]==name and q["head"]==a.head and q["run_id"]==run_id and q["attempt"]==int(attempt),"same new actual predecessor stage")
 need(q["aggregate_MemoryMax_verified"]is True and q["all_final_inputs_unchanged"]is True and q["exit_code"]==0 and q["elapsed_seconds"]<=600,"complete predecessor resource/terminal binding")
 need(q["unit"]=="heptatorch-rel8v2-D7-"+name+"-"+run_id+"-"+attempt,"exact predecessor service")
 need(q["actual_cgroup_before"]["root"]==q["actual_cgroup_after"]["root"],"same predecessor cgroup")
 for key in("max","oom","oom_kill","oom_group_kill"):need(q["actual_cgroup_before"]["events"].get(key,0)==q["actual_cgroup_after"]["events"].get(key,0),"no predecessor cap event")
 return q,row
