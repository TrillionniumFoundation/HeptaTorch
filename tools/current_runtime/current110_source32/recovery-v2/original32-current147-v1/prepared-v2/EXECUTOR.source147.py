"""Original 32 SOURCE/original65 controls, using real complete positive evidence.
Mutations are injected bytes. No actual input, record, source or result is edited.
A refusal at the wrong prerequisite fails the control.
"""
import ast,base64,contextlib,copy,hashlib,io,json,os,sys,threading,traceback,types,zlib
from pathlib import Path
BINDING={'bytes': 59030, 'sha256': '65481a9622a9c9f588db33962cbb6511c2e2eaa205c1ddd2017658306f87f6dd'}
PLAN={"bytes":9232,"sha256":"996651898285fd39e67dadff9c217264e8bcc3871ec969c7a5f453b3add9561b"}
CURRENT_RUNNER={'bytes': 98511, 'sha256': '1058b672e9edf6ec05b04c1e6bfbd4259a5d29e0d8b199290bd88a3ec909c0f6'}
CURRENT_EXACT_MESSAGES={
 16:("all complete current static populations",),
 27:("complete actual current4470 construction and147plus14 original-baseline relation",)
}
CURRENT_LOCATION_ALIASES_ROW={'bytes': 28151, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-inputs-v1/CURRENT_LOCATION_ALIASES.json', 'sha256': '8a11a8b603e25d18f50d44301933e7d4ffbd6f5ae30d98d4f390a604dfcf8404'}
CURRENT_CANONICAL_ROW={'bytes': 42712, 'path': '/heptatorch/current110-source147-inputs-v1/SOURCE_INDEX.json', 'sha256': 'b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c'}
CURRENT_MEMBER_MAP_PIN={'bytes': 90851, 'sha256': '8f3892961edd158a090fa4d099afca30c4b142c990148cf3a65e28f89f4cb812'}
CURRENT_ORIGIN_INDEX_PIN={'bytes': 42712, 'sha256': 'b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c'}
CURRENT_PROFILE_PIN={'bytes': 21724, 'sha256': 'f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'}
CURRENT_CANONICAL_ALIAS={'bytes': 42712, 'path': '/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r56-current110-source147-inputs-v1/current/SOURCE_INDEX.json', 'sha256': 'b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c'}
MAX_DECODED=134217728
class PreparationError(RuntimeError):pass
class SideEffectError(RuntimeError):pass
def need(v,m):
 if not v:raise PreparationError(m)
def pin(b):
 need(type(b)is bytes,"entire bytes")
 return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def key(r):return (r["bytes"],r["sha256"])
def pairs(items):
 out={}
 for k,v in items:need(k not in out,"unique JSON key");out[k]=v
 return out
def parse(b):return json.loads(b,object_pairs_hook=pairs)
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def row(p,b):return {"path":str(p),**pin(b)}
def frame_chain():
 f=sys._getframe(1);out=[];machine=False
 while f is not None:
  out.append({"function":f.f_code.co_name,"file":f.f_code.co_filename,"line":f.f_lineno})
  if f.f_code.co_name=="verify_machine_only":
   ns=f.f_locals.get("namespace",{})
   machine=type(f.f_locals.get("proof"))is dict and ns.get("R",{}).get("units_decoded")==64
  f=f.f_back
 return out,machine
def error_record(e):
 return {"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exception(type(e),e,e.__traceback__),
  "frames":[{"file":f.filename,"function":f.name,"line":f.lineno}for f in traceback.extract_tb(e.__traceback__)]}
def fixed_module(read,entry):
 raw=read(entry);need(pin(raw)==ident(entry)==BINDING,"whole fixed original binder")
 ast.parse(raw);m=types.ModuleType("_original32_genuine_binding");m.__file__=entry["path"]
 sys.modules[m.__name__]=m;exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
class NoEffects:
 """A denied attempt fails the test; it is never a successful negative."""
 def __init__(self):
  self.active=False;self.events=[];self.pid=os.getpid();sys.addaudithook(self.audit)
 def audit(self,event,args):
  if not self.active:return
  bad=False
  if event=="open":
   mode=args[1]if len(args)>1 else None;flags=args[2]if len(args)>2 else 0
   bad=(type(mode)is str and any(x in mode for x in"wax+"))or(type(flags)is int and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)))
  elif event.startswith(("subprocess.","os.exec","os.spawn","os.posix_spawn","os.fork","socket.")):bad=True
  elif event in{"os.system","os.mkdir","os.rmdir","os.remove","os.rename","os.link","os.symlink","os.chmod","os.chown","os.utime","os.truncate","os.setxattr","os.removexattr","shutil.copyfile","shutil.copymode","shutil.copystat"}:bad=True
  if bad:
   self.events.append({"event":event,"argument_types":[type(v).__name__ for v in args]})
   raise SideEffectError("write/process attempt: "+event)
 def denied_fd_write(self,*args,**kwargs):
  self.events.append({"event":"direct_fd_write","argument_types":[type(v).__name__ for v in args]})
  raise SideEffectError("direct file-descriptor write during binder")
 def __enter__(self):
  need(not self.active,"no nested guard");self.events=[];self.modules=dict(sys.modules)
  self.saved_os={n:getattr(os,n)for n in("write","writev","pwrite","pwritev","ftruncate","truncate","fsync","fdatasync")if hasattr(os,n)}
  for n in self.saved_os:setattr(os,n,self.denied_fd_write)
  self.stdout=io.StringIO();self.stderr=io.StringIO()
  self.redirect_out=contextlib.redirect_stdout(self.stdout);self.redirect_err=contextlib.redirect_stderr(self.stderr)
  self.redirect_out.__enter__();self.redirect_err.__enter__();self.active=True;return self
 def __exit__(self,*unused):
  self.active=False
  self.redirect_err.__exit__(*unused);self.redirect_out.__exit__(*unused)
  for n,f in self.saved_os.items():setattr(os,n,f)
  for name in list(sys.modules):
   if name not in self.modules:del sys.modules[name]
  for name,value in self.modules.items():sys.modules[name]=value
  need(os.getpid()==self.pid,"same verifier process")
def directory_state(paths):
 out={}
 for name in sorted({str(Path(p).parent)for p in paths}):
  p=Path(name);need(p.is_dir()and not p.is_symlink(),"ordinary evidence directory");entries=[]
  for e in os.scandir(p):
   s=e.stat(follow_symlinks=False);entries.append((e.name,s.st_mode,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns))
  out[name]=sorted(entries)
 return out
class OriginalReads:
 def __init__(self,read):
  need(callable(read),"original whole reader");self.read=read;self.rows={};self.calls=0;self.lock=threading.RLock()
 def __call__(self,r):
  b=self.read(r);need(type(b)is bytes and pin(b)==ident(r),"original whole read")
  with self.lock:
   old=self.rows.get(r["path"]);need(old is None or ident(old)==ident(r),"one baseline identity")
   self.rows[r["path"]]={"path":r["path"],**ident(r)};self.calls+=1
  return b
def decode_document(path,raw,required=False):
 try:
  if path.endswith(".zlib"):
   d=zlib.decompressobj();plain=d.decompress(raw,MAX_DECODED+1)
   need(d.eof and not d.unused_data and not d.unconsumed_tail and len(plain)<=MAX_DECODED,"complete bounded compressed document")
   return "zlib",parse(plain),pin(plain)
  if path.endswith(".json"):return "json",parse(raw),None
  lines=raw.splitlines()
  if lines and all(v.lstrip().startswith(b"{")for v in lines):return "lines",[parse(v)for v in lines],None
 except (ValueError,UnicodeError,zlib.error,PreparationError):
  if required:raise
 if required:raise PreparationError("required structured artifact "+path)
 return None,None,None
def encode_document(kind,value):
 if kind=="lines":return b"".join(json.dumps(v,sort_keys=True,allow_nan=False).encode()+b"\n"for v in value),None
 plain=encode(value)
 return(zlib.compress(plain,1),pin(plain))if kind=="zlib"else(plain,None)
def references(value):
 if type(value)is dict:
  if type(value.get("bytes"))is int and type(value.get("sha256"))is str:yield value.get("path"),key(value)
  for child in value.values():yield from references(child)
 elif type(value)is list:
  for child in value:yield from references(child)
def update_references(value,paths,pins):
 if type(value)is dict:
  out={k:update_references(v,paths,pins)for k,v in value.items()}
  if {"path","bytes","sha256"}<=set(value)and type(value.get("path"))is str and value["path"]in paths:
   old,new=paths[value["path"]]
   if ident(value)==ident(old):out.update(new)
  elif set(value)=={"bytes","sha256"}and key(value)in pins:out.update(pins[key(value)])
  if "total_read_bytes"in out and type(out.get("rows"))is list and all(type(x)is dict and type(x.get("result"))is dict and type(x["result"].get("bytes"))is int for x in out["rows"]):
   out["total_read_bytes"]=sum(x["result"]["bytes"]for x in out["rows"])
  if type(out.get("files"))is dict and type(out.get("bytes"))is int and all(type(v)is dict and type(v.get("bytes"))is int for v in out["files"].values()):
   out["bytes"]=sum(v["bytes"]for v in out["files"].values())
  return out
 if type(value)is list:return [update_references(v,paths,pins)for v in value]
 if type(value)is str and value in paths:return paths[value][1]["path"]
 return value
class Graph:
 """Real whole-file dependencies only. No saved model/verifier result is replayed."""
 def __init__(self,read,rows,contract_row,roots,aliases):
  self.read=read;self.rows=dict(rows);self.rows[contract_row["path"]]=dict(contract_row)
  self.contract_row=contract_row;self.roots=[Path(p)for p in roots];self.aliases=aliases
  self.mutable={p for p in self.rows if any(Path(p)==r or r in Path(p).parents for r in self.roots)}
  self.mutable.add(contract_row["path"]);self.kinds={};self.parents_path={};self.parents_pin={}
  for p in sorted(self.mutable):
   raw=self.original(self.rows[p]);kind,value,decoded=decode_document(p,raw)
   if kind is None:continue
   self.kinds[p]=kind
   for target,identity in references(value):
    if target is not None:self.parents_path.setdefault(target,set()).add(p)
    self.parents_pin.setdefault(identity,set()).add(p)
 def physical(self,r):
  if r["path"]in self.aliases:
   a=self.aliases[r["path"]];need(ident(a)==ident(r),"exact planning alias");return a
  return r
 def original(self,r):return self.read(self.physical(r))
 def document(self,r):return decode_document(r["path"],self.original(r),True)[1]
 def variant(self):return Variant(self)
class Variant:
 def __init__(self,g):
  self.g=g;self.values={};self.rows={};self.path_updates={};self.pin_updates={};self.pin_owners={}
  self.full_changes={};self.leaves=set();self.fault=None;self.fault_events=[];self.read_counts={};self.lock=threading.RLock();self.calls=0
 def put(self,r,raw,newpath=None,decoded_before=None,decoded_after=None,leaf=False):
  old=self.g.original(r);p=r["path"];target=newpath or p;new=row(target,raw)
  if raw==old and target==p:return False
  self.values[target]=raw;self.rows[target]=new;self.path_updates[p]=(dict(r),new)
  for kind,before,after in(("raw",ident(r),ident(new)),("decoded",decoded_before,decoded_after)):
   if before is not None and after is not None:
    k=key(before);prior=self.pin_updates.get(k);owner=self.pin_owners.get(k)
    need(prior is None or prior==after or owner==(p,kind),"ambiguous dependent identity")
    self.pin_updates[k]=after;self.pin_owners[k]=(p,kind)
  self.full_changes[p]={"before":dict(r),"after":new,"before_raw":old,"after_raw":raw}
  if leaf:self.leaves.add(p)
  return True
 def edit(self,r,mutate):
  kind,value,before=decode_document(r["path"],self.g.original(r),True);changed=copy.deepcopy(value);mutate(changed)
  need(changed!=value,"mutation must change actual data")
  raw,after=encode_document(kind,changed);self.put(r,raw,decoded_before=before,decoded_after=after,leaf=True)
 def replace(self,r,raw,newpath=None):
  _,_,before=decode_document(r["path"],self.g.original(r));_,_,after=decode_document(newpath or r["path"],raw)
  self.put(r,raw,newpath,decoded_before=before,decoded_after=after,leaf=True)
 def copy(self,r,newpath):
  """Add only an injected copy; the complete original locator remains readable."""
  p=r["path"]
  need(newpath!=p and newpath not in self.g.rows and newpath not in self.values
       and newpath not in self.rows and p not in self.full_changes,"one isolated additional copy of an unchanged input")
  raw=self.g.original(r);need(pin(raw)==ident(r),"entire original input retained by injected copy")
  new=row(newpath,raw);self.values[newpath]=raw;self.rows[newpath]=new
  self.full_changes[p]={"before":dict(r),"after":new,"before_raw":raw,"after_raw":raw}
  return new
 def rebind(self):
  affected=set()
  for p in self.path_updates:affected.update(self.g.parents_path.get(p,()))
  for k in self.pin_updates:affected.update(self.g.parents_pin.get(k,()))
  for unused in range(len(self.g.mutable)+2):
   changed=False
   for p in sorted(affected-self.leaves):
    if p not in self.g.kinds:continue
    r=self.g.rows[p];kind,original,old_decoded=decode_document(p,self.g.original(r),True)
    value=update_references(original,self.path_updates,self.pin_updates)
    if value==original:continue
    raw,new_decoded=encode_document(kind,value)
    if self.values.get(p)==raw:continue
    self.put(r,raw,decoded_before=old_decoded,decoded_after=new_decoded);changed=True
   more=set(affected)
   for p in self.path_updates:more.update(self.g.parents_path.get(p,()))
   for k in self.pin_updates:more.update(self.g.parents_pin.get(k,()))
   if not changed and more==affected:break
   affected=more
  else:raise PreparationError("dependency cycle or unstable complete identity")
  return self.rows.get(self.g.contract_row["path"],self.g.contract_row)
 def reader(self,r):
  with self.lock:self.calls+=1;self.read_counts[r["path"]]=self.read_counts.get(r["path"],0)+1
  frames,machine=frame_chain();names={x["function"]for x in frames};f=self.fault
  if f is not None and r["path"]==f["path"]and(f.get("phase")is None or f["phase"]in names):
   if f.get("require_prior"):need(self.read_counts[r["path"]]>1,"late mutation requires a prior whole read")
   if f.get("require_machine"):need(machine,"all64 actual recomputation precedes graph mutation")
   self.fault_events.append({"path":r["path"],"expected":ident(r),"returned":None if f.get("missing")else pin(f["raw"]),"frames":frames,"all64_machine_recomputed":machine,"prior_reads":self.read_counts[r["path"]]-1})
   if f.get("missing"):raise FileNotFoundError("controlled absence of actual frozen input: "+r["path"])
   return f["raw"]
  if r["path"]in self.values:
   need(ident(r)==ident(self.rows[r["path"]]),"dependency not fully rebound before original verifier")
   return self.values[r["path"]]
  need(r["path"]not in self.path_updates,"old locator survived dependency rebind")
  return self.g.read(r)
 def proof(self):
  changes=[]
  for p,v in sorted(self.full_changes.items()):
   need(pin(v["before_raw"])==ident(v["before"])and pin(v["after_raw"])==ident(v["after"]),"complete mutation endpoints")
   changes.append({"before":v["before"],"after":v["after"],"before_base64":base64.b64encode(v["before_raw"]).decode(),"after_base64":base64.b64encode(v["after_raw"]).decode()})
  fault=None;f=self.fault
  if f is not None:
   r=self.g.rows[f["path"]];before=self.g.original(r)
   fault={"actual_input":r,"before_base64":base64.b64encode(before).decode(),"after_base64":None if f.get("missing")else base64.b64encode(f["raw"]).decode(),"after":None if f.get("missing")else pin(f["raw"]),"phase":f.get("phase"),"events":self.fault_events,"fixed_authority_not_rewritten":True}
  raw=encode({"schema":"r47.original32.complete-mutation-inverse.v1","whole_file_changes":changes,"byte_fault":fault,"only_injected_bytes_changed":True,"physical_files_modified":False})
  packed=zlib.compress(raw,1);need(zlib.decompress(packed)==raw,"complete mutation archive inverse")
  return {"compressed":pin(packed),"decoded":pin(raw),"encoding":"base64+zlib","data_base64":base64.b64encode(packed).decode()}
class Context:
 def __init__(self,g,request,historical):
  self.g=g;self.request=request;self.scrow=request["source_contract"];self.SC=g.document(self.scrow)
  need(ident(self.SC["source_outer_runner"])==CURRENT_RUNNER,"complete current runner for exact rejection-message relations")
  self.R=g.document(self.SC["source_report"]);self.I=g.document(self.SC["actual_local_source_index"])
  self.CI=g.document(self.SC["current_input_manifest"]);self.receipt=g.document(self.SC["source_authority"]["receipt"])
  self.outer=g.document(self.SC["actual_source_report"]);self.historical=historical
 def document(self,r):return self.g.document(r)
 def fault(self,v,r,raw=None,phase=None,missing=False,require_prior=False,require_machine=False):
  actual=self.g.physical(r);need(actual["path"]in self.g.rows,"fault input occurred in actual positive")
  v.fault={"path":actual["path"],"phase":phase,"raw":raw,"missing":missing,"require_prior":require_prior,"require_machine":require_machine}
def flip(raw):
 need(len(raw)>0,"nonempty complete mutation input");return raw[:-1]+bytes([raw[-1]^1])
def set_value(obj,key,value):
 need(key in obj and obj[key]!=value,"existing distinct semantic field");obj[key]=value
def drop_first(obj,key):
 need(type(obj[key])is list and obj[key],"complete nonempty population");obj[key].pop(0)
def drop_mapping(obj,key):
 need(type(obj[key])is dict and obj[key],"complete nonempty member mapping");obj[key].pop(sorted(obj[key])[0])
# Expected original predicates remain verbatim in the original 9232-byte plan.
# This table adds strict executable stage checks; it does not replace that plan.
STAGES={
 1:(("source",),("only an actually bound current SOURCE request",)),
 2:(("require_actual_source",),("actual complete current SOURCE contract required",)),
 3:(("verify",),("actual receipt resources",)),
 4:(("require_actual_source",),("complete original SOURCE resource and process contract",)),
 5:(("verify",),("observation binds full request",)),
 6:(("verify",),("complete actual supervisor launch",)),
 7:(("verify",),("exact declared/actual","exact local task kind","exact source script execution","actual receipt resources")),
 8:(("source",),("actual observed SOURCE stdout binds",)),
 9:(("source",),("all actual SOURCE phase records",)),
 10:(("require_actual_source",),("whole original authority and exact current executed scripts",)),
 11:(("closure",),("entire required actually executed control",)),
 12:(("complete",),("entire pinned read",)),
 13:(("source",),("entire current parent report/handoff/local-index chain","whole actual current qualified local index")),
 14:(("source",),("exact current canonical/origin/native domain",)),
 15:(("complete",),("entire pinned read",)),
 16:(("verify_current_construction",),("complete current static counts",)),
 17:(("source",),("every original initial role",)),
 18:(("verify_core_collection",),("every actual current collection call and argument",)),
 19:(("source",),("all original587 complete final roles",)),
 20:(("verify_extra_reads",),("all complete added current inputs",)),
 21:(("verify_core_collection",),("exact original shared SOURCE cgroup",)),
 22:(("verify_query_collection",),("all actual models share one original SOURCE budget",)),
 23:(("_complete_original",),("complete current full-Core predicate all_original_population_results_compared",)),
 24:(("source",),("entire actual outer read/relationship verification",)),
 25:(("readonly_put",),("entire pinned read","entire reconstructed static artifact bytes")),
 26:(("readonly_put",),("one existing declared static artifact; no new write",)),
 27:(("verify_current_construction",),("entire current source-construction domain",)),
 28:(("verify",),("whole fixed original65 machine domain",)),
 29:(("replay_complete_machine",),("controlled absence of actual frozen input",)),
 30:(("verify_machine_only",),("entire pinned read","whole current read")),
 31:(("final",),("entire pinned read",)),
 32:(("source",),("SOURCE-only actual gate",))
}
def prepare_case(number,C):
 g=C.g;v=g.variant();request=copy.deepcopy(C.request);sc=C.scrow;S=C.SC;R=C.R
 if number==1:request["ready"]=False
 elif number==2:v.edit(sc,lambda x:set_value(x,"ready",False))
 elif number==3:v.edit(S["source_authority"]["receipt"],lambda x:set_value(x,"timeout_seconds",179))
 elif number==4:v.edit(sc,lambda x:set_value(x["source_expected"],"unit","heptatorch-original32-wrong-unit.service"))
 elif number==5:
  def wrong_command(x):
   need(type(x["actual_command"])is list and x["actual_command"],"actual observed argv")
   x["actual_command"][-1]=x["actual_command"][-1]+".original32-wrong"
  v.edit(C.receipt["observed_cgroup"],wrong_command)
 elif number==6:
  def inherited(x):
   need("ORIGINAL32_UNEXPECTED"not in x["environment"],"new launcher environment key")
   x["environment"]["ORIGINAL32_UNEXPECTED"]="1"
  v.edit(C.receipt["launch"],inherited)
 elif number==7:
  need(C.historical is not None and C.historical!=S["source_authority"]["receipt"],"separate genuine historical receipt")
  v.edit(sc,lambda x:set_value(x["source_authority"],"receipt",C.historical))
 elif number==8:
  def terminal(lines):
   need(type(lines)is list and lines and lines[-1]["status"]==C.R["status"],"actual whole SOURCE stdout terminal")
   lines[-1]["status"]="FAIL_ORIGINAL32_UNRELATED_TERMINAL"
  v.edit(C.receipt["stdout"],terminal)
 elif number==9:v.edit(S["source_report"],lambda x:drop_first(x,"phases"))
 elif number==10:v.replace(S["source_controller"],g.original(S["source_controller"])+b"\n")
 elif number==11:
  def omit_observer(x):
   need("LOCAL_STAGE_ENTRY.py"in x["files"],"required original observer present");del x["files"]["LOCAL_STAGE_ENTRY.py"]
  v.edit(S["source_control_manifest"],omit_observer)
 elif number==12:
  target=C.CI["legacy_control_manifest"];doc=C.document(target)
  need(len(doc["files"])==445,"all445 real original manifest entries");drop_mapping(doc,"files")
  C.fault(v,target,encode(doc))
 elif number==13:v.replace(S["actual_local_source_index"],g.original(S["current_endpoint"]["source_index"]))
 elif number==14:
  mapping=C.document(S["current_endpoint"]["member_path_map"])
  canonical=S["current_endpoint"]["source_index"]
  need(canonical==CURRENT_CANONICAL_ROW
       and ident(S["current_endpoint"]["member_path_map"])==CURRENT_MEMBER_MAP_PIN
       and mapping["schema"]=="heptatorch.current110.ci-source110-logical-path-map.v1"
       and mapping["original_source_index"]==CURRENT_ORIGIN_INDEX_PIN==ident(canonical)
       and mapping["canonical_profile"]==CURRENT_PROFILE_PIN
       and mapping["full_SOURCE_admission"]is None
       and g.aliases[canonical["path"]]==CURRENT_CANONICAL_ALIAS,
       "exact current same-host canonical identity through full fixed alias")
  copy_path=canonical["path"]+".original32-canonical-copy"
  need(copy_path not in g.rows,"isolated injected canonical copy locator")
  v.copy(canonical,copy_path)
  replacement=v.rows[copy_path]
  need(ident(replacement)==ident(canonical),"whole canonical bytes retained at the injected copy")
  v.edit(sc,lambda x:set_value(x["current_endpoint"],"source_index",replacement))
 elif number==15:
  target=C.I["client14"]["heptatorch/_tensor.py"];C.fault(v,target,flip(g.original(target)))
 elif number==16:
  def old_counts(x):
   set_value(x["counts"],"functions",4460);set_value(x,"unit_function_instances",4488)
   set_value(x,"owner_function_rows",19);set_value(x,"owner_helper_rows",4)
  v.edit(R["current_static_verification"],old_counts)
 elif number==17:
  def initial(x):
   need(len(x["batches"])==11 and x["batches"][0]["rows"],"all eleven original batches")
   x["batches"][0]["rows"].pop(0)
  v.edit(R["initial_readback"],initial)
 elif number==18:
  core=C.document(R["core_group_actual"]);v.edit(core["ordered_collection_readback"],lambda x:drop_first(x,"rows"))
 elif number==19:
  def final_rows(x):
   need(len(x["rows"])==587,"whole actual587");x["rows"][0],x["rows"][1]=x["rows"][1],x["rows"][0]
  v.edit(R["final_readback"],final_rows)
 elif number==20:
  target=C.CI["modules"]["query"]
  def omit_query(x):
   positions=[i for i,r in enumerate(x["complete_current_inputs"])if r==target]
   need(len(positions)==1,"one real original Query asset in complete final closure")
   x["complete_current_inputs"].pop(positions[0])
  v.edit(R["final_extra_readback"],omit_query)
 elif number==21:
  core=C.document(R["core_group_actual"])
  v.edit(core["actual"],lambda x:set_value(x,"ppid",x["ppid"]+1))
 elif number==22:
  query=C.document(R["query_group_actual"])
  v.edit(query["actual"],lambda x:set_value(x,"ppid",x["ppid"]+1))
 elif number==23:
  core=C.document(R["core_group_actual"]);actual=C.document(core["actual"])
  v.edit(actual["result"],lambda x:set_value(x["core_result"],"all_original_population_results_compared",False))
 elif number==24:
  v.edit(C.outer["complete_current_boundary_review"],lambda x:set_value(x,"all_original_supervisor_limits_preserved",False))
 elif number==25:
  target=R["full_source_inverse"]["compressed"]
  C.fault(v,target,flip(g.original(target)),phase="readonly_put",require_prior=True)
 elif number==26:
  target=R["full_source_inverse"]["compressed"]
  v.replace(target,g.original(target),newpath=target["path"]+".undeclared-original32")
 elif number==27:
  legacy=C.document(R["legacy_e09_reference"]);old=legacy["full_source_inverse"]["compressed"]
  v.replace(R["full_source_inverse"]["compressed"],g.original(old))
 elif number==28:
  def machine_endpoint(x):
   x["machine_request"]["native"]["sha256"]="0"*64
  v.edit(sc,machine_endpoint)
 elif number==29:
  mq=C.document(S["machine_request"]["machine_request"]);build=C.document(mq["build"])
  need(len(build["processes"])==65 and len(build["units"])==64,"whole actual original65 population")
  u=build["units"][0];target={"path":str(Path(mq["build"]["path"]).parent/(u["name"]+".o")),"bytes":u["object_bytes"],"sha256":u["object_sha256"]}
  C.fault(v,target,phase="replay_complete_machine",missing=True)
 elif number==30:
  target=S["machine_request"]["actual_proof"]["compressed"]
  kind,proof,dp=decode_document(target["path"],g.original(target),True)
  paths=proof["complete_stack"]["per_function_path_bytes"]
  need(kind=="zlib"and type(paths)is dict and paths,"complete actual machine stack paths")
  name=sorted(paths)[0];need(type(paths[name])is int,"actual integral path size");paths[name]+=8
  raw,_=encode_document(kind,proof)
  C.fault(v,target,raw,phase="verify_machine_only",require_machine=True)
 elif number==31:
  C.fault(v,sc,flip(g.original(sc)),phase="final",require_prior=True)
 elif number==32:
  v.edit(S["source_report"],lambda x:set_value(x,"native_qualification","PASS_FULL_PYTORCH_FROM_DIAGNOSTIC"))
 else:raise PreparationError("only the original32 controls")
 request["source_contract"]=v.rebind()
 return v,request
def refusal_matches(number,rec,variant):
 if rec["type"]not in("ValueError","AssertionError","FileNotFoundError"):return False
 frames=rec["frames"]+[f for e in variant.fault_events for f in e["frames"]]
 names={f["function"]for f in frames};required,messages=STAGES[number]
 if not all(name in names for name in required):return False
 if messages and not any(s in rec["message"]for s in messages):
  if rec["message"]not in CURRENT_EXACT_MESSAGES.get(number,()):return False
 if variant.fault is not None and not variant.fault_events:return False
 if number==1 and variant.calls!=0:return False
 if number==30 and not all(e["all64_machine_recomputed"]for e in variant.fault_events):return False
 if number in(25,31)and not all(e["prior_reads"]>0 for e in variant.fault_events):return False
 return True
def execute(read,q):
 """Caller-owned budget; this module starts no process and changes no limits."""
 need(type(q)is dict and set(q)=={"schema","ready","binding","plan","actual_request","historical_source_receipt"},
  "complete original32 executor request")
 need(q["schema"]=="r47.source-original65.original32-executor.v1"and q["ready"]is True,
  "genuine SOURCE binding request is required before any control runs")
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated original32 executor")
 need(type(q["actual_request"])is dict and type(q["historical_source_receipt"])is dict,"actual bound request and genuine historical receipt rows")
 O=OriginalReads(read);plan_raw=O(q["plan"]);need(pin(plan_raw)==ident(q["plan"])==PLAN,"whole unchanged original32 plan")
 plan=parse(plan_raw)
 need(plan["control_count"]==32 and len(plan["controls"])==32 and [r["id"]for r in plan["controls"]]==list(range(1,33))
  and plan["positive_control_requires_genuine_full_SOURCE_and_existing_actual65"]is True
  and plan["complete_population_checks_not_sampling"]is True and plan["no_resource_limit_changes"]is True,
  "every original control and original scope obligation")
 request=parse(O(q["actual_request"]));need(request["ready"]is True,"actual binder request is bound")
 need(ident(q["binding"])==BINDING,"fixed whole original binder")
 guard=NoEffects()
 # This executes every original SOURCE collector, shared64 reconstruction,
 # original65 record/machine check and final stable reread, without a substitute.
 with guard:
  B=fixed_module(O,q["binding"]);builder,index,positive=B.verify(O,request)
 need(not guard.events and not guard.stdout.getvalue()and not guard.stderr.getvalue(),"positive has no write, process or output side effect")
 need(positive["status"]=="PASS_RECORDED_CUMULATIVE_SOURCE_AND_ACTUAL65_ONLY"
  and positive["whole_current_SOURCE_and_machine_evidence_bound"]is True
  and positive["all65_record_bytes_checked"]is True and positive["all_stack_paths_recomputed"]is True
  and positive["all110_source_and_cold_member_bytes_equal"]is True
  and positive["additional_process_started_by_binding"]is False
  and positive["semantic_models_reexecuted_by_binding"]is False
  and all(positive[k]is None for k in("numerical_qualification","full3043_qualification","full_PyTorch_qualification")),
  "complete genuine positive; no fake or inherited qualification")
 del builder,index
 SC=parse(O(request["source_contract"]));settings=parse(O(SC["ai_io_settings"]))
 alias_doc=parse(O(settings["read_aliases"]))
 aliases={r["logical"]["path"]:r["actual"]for r in alias_doc["aliases"]}
 need(len(aliases)==1046,"actual whole1046 read aliases")
 current_row=settings["current_location_aliases"]
 need(current_row==CURRENT_LOCATION_ALIASES_ROW,"fixed complete current44 alias declaration")
 current_raw=O(current_row);current_doc=parse(current_raw)
 need(pin(current_raw)==ident(CURRENT_LOCATION_ALIASES_ROW) and len(current_doc["aliases"])==44,
      "entire actual current44 alias population")
 for item in current_doc["aliases"]:
  logical,actual=item["logical"],item["actual"]
  need(logical["path"]not in aliases and ident(logical)==ident(actual),"distinct same-byte current alias")
  aliases[logical["path"]]=actual
 need(len(aliases)==1090,"all original1046 plus current44 exact aliases")
 historical=parse(O(q["historical_source_receipt"]))
 need(historical["schema"]=="r47.c188.actual-local-source-stage.v1",
  "historical input is an actual frozen receipt")
 for name in("request","launch","unit_before","unit_after","stdout","stderr","observed_cgroup"):
  O(historical[name])
 roots=(settings["source_output"],settings["actual_output"])
 G=Graph(O,dict(O.rows),request["source_contract"],roots,aliases)
 C=Context(G,request,q["historical_source_receipt"])
 physical_rows=dict(O.rows)
 scope_paths=[p for p in physical_rows if any(Path(r)==Path(p).parent or Path(r)in Path(p).parents for r in(*roots,SC["source_controls"]))]
 dirs_before=directory_state(scope_paths)
 controls=[];proofs=[]
 for original in plan["controls"]:
  n=original["id"];v=None;error=None;returned=False;matched=False;prepared=False
  try:
   v,mutant=prepare_case(n,C);prepared=True
   with guard:
    B=fixed_module(O,q["binding"])
    try:B.verify(v.reader,mutant);returned=True
    except (ValueError,AssertionError,FileNotFoundError)as e:error=error_record(e)
   need(not guard.events and not guard.stdout.getvalue()and not guard.stderr.getvalue(),"no control side-effect attempt or output")
   need(not returned and error is not None,"mutated evidence must not return a binding")
   matched=refusal_matches(n,error,v)
   need(matched,"mutation rejected at an unintended prerequisite")
   for p,r in physical_rows.items():O(r)
   need(directory_state(scope_paths)==dirs_before,"all original closed output/stage directories unchanged")
   proof=v.proof();proofs.append({"id":n,"proof":proof})
   controls.append({"original_control":original,"status":"PASS_EXPECTED_ORIGINAL_REFUSAL",
    "actual_rejection":error,"expected_stage":list(STAGES[n][0]),"expected_message_fragments":list(STAGES[n][1]),
    "complete_dependency_rebinding":v.fault is None,"whole_changed_files":len(v.full_changes),
    "original_read_calls_during_mutated_verifier":v.calls,"controlled_byte_fault_events":v.fault_events,
    "all_actual_inputs_unchanged":True,"all_closed_output_and_stage_directories_unchanged":True,
    "write_or_process_attempts":[],"additional_process_started":False,"complete_mutation_proof":{k:proof[k]for k in("compressed","decoded","encoding")}})
  except Exception as e:
   # A setup failure, incidental hash mismatch, accepted mutation or side-effect
   # attempt is a failed control, never one of the original32 successful refusals.
   controls.append({"original_control":original,"status":"FAIL_CONTROL_EXECUTION","prepared":prepared,
    "returned_binding":returned,"expected_refusal_matched":matched,"error":error_record(e),
    "actual_binder_rejection":error,
    "write_or_process_attempts":list(guard.events),"controlled_byte_fault_events":[]if v is None else v.fault_events})
   break
  finally:
   v=None
 for r in physical_rows.values():O(r)
 need(directory_state(scope_paths)==dirs_before,"complete final failure-atomicity directory check")
 passed=len(controls)==32 and all(r["status"]=="PASS_EXPECTED_ORIGINAL_REFUSAL"for r in controls)
 positive_raw=encode(positive);packed=zlib.compress(positive_raw,1)
 need(zlib.decompress(packed)==positive_raw,"entire genuine positive archive")
 return {"schema":"r47.source-original65.original32-executor-actual.v1",
  "status":"PASS_ALL32_ORIGINAL_CONTROLS_WITH_GENUINE_COMPLETE_POSITIVE"if passed else"FAIL_ORIGINAL32_CONTROL_EXECUTION",
  "original_plan":q["plan"],"original_plan_whole_utf8":plan_raw.decode(),"original_plan_unchanged":True,
  "fixed_original_binder":q["binding"],"actual_request":q["actual_request"],
  "genuine_positive":{"status":positive["status"],"compressed":pin(packed),"decoded":pin(positive_raw),
   "encoding":"base64+zlib","data_base64":base64.b64encode(packed).decode()},
  "original_stage_predicates_verbatim":True,"current_rejection_message_source":{"runner":CURRENT_RUNNER,"exact_messages":CURRENT_EXACT_MESSAGES},
  "original_control_count":32,"executed_controls":len(controls),"passed_controls":sum(r["status"]=="PASS_EXPECTED_ORIGINAL_REFUSAL"for r in controls),
  "controls":controls,"complete_mutation_inverses":proofs,
  "positive_complete_input_rows":physical_rows,"whole_final_original_inputs_unchanged":True,
  "all_closed_output_and_stage_directories_unchanged":True,
  "source_record_resource":{"timeout_seconds":180,"memory_max_bytes":2147483648},
  "verification_budget_owned_by_caller":True,"resource_limits_changed":False,
  "compiler_or_native_or_semantic_model_started":False,"artifact_writes_performed_by_module":False,
  "actual_source_records_rewritten":False,"full_SOURCE_admission":None,"numerical_qualification":None,
  "full3043_qualification":None,"full_PyTorch_qualification":None}
