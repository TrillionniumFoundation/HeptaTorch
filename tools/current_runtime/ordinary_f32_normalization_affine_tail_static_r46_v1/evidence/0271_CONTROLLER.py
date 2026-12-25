import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)


import base64,collections,difflib,re,zlib
q=json.load(sys.stdin)
assert q["root_acceptance"]is not None and q["root_acceptance_expected"]is not None,"root acceptance binding is pending"
O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);os.umask(0o022)
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
repo=O/"repository";scope=q["scope"];NS=repo/scope;NS.mkdir(parents=True)
assert scope=="tools/current_runtime/ordinary_f32_normalization_affine_tail_static_r46_v1"
assert q["root_acceptance"]is not None
phases=[];records={};roles={};public={};projection={};role_index={};origin_index={};raw_by_role={};jobs={}
def phase(name,**kw):
 phases.append(dict(stage=name,**kw));print(json.dumps(dict(progress=phases[-1]),sort_keys=True),flush=True)
def j(e):return json.loads(read(e["path"],e))
def add(role,e):
 b=read(e["path"],e);path=e["path"]
 if path not in records:records[path]=dict(original=dict(path=path,**pin(b)),roles=[],raw=b)
 else:assert records[path]["raw"]==b
 assert role not in roles or roles[role]==path;roles[role]=path
 if role not in records[path]["roles"]:records[path]["roles"].append(role)
 return b
def bind_value_files(v,prefix):
 if isinstance(v,dict):
  if {"path","bytes","sha256"}<=set(v):add(prefix,v)
  else:
   for k,x in v.items():bind_value_files(x,prefix+"/"+str(k))
 elif isinstance(v,list):
  for i,x in enumerate(v):bind_value_files(x,prefix+"/"+str(i))
def publish(rel,b):
 pb=project_blob(b);assert project_blob(pb)==pb;privacy(pb)
 if rel.startswith(("functions/","code/","context/"))or rel=="replay_local_static.py":assert pb==b,("protected source changed",rel)
 p=NS/rel;z=put(p,pb);assert stat.S_IMODE(p.stat().st_mode)==0o644
 projection["generated/"+rel]=dict(whole_before_base64=base64.b64encode(b).decode(),whole_after_base64=base64.b64encode(pb).decode(),public=z)
 public[rel]=z;return z
def whole_inverse(before,after):
 changes=[]
 for tag,i,j,k,l in difflib.SequenceMatcher(a=before,b=after,autojunk=False).get_opcodes():
  if tag!="equal":changes.append(dict(before_start=i,before_end=j,after_start=k,after_end=l,whole_before=before[i:j],whole_after=after[k:l]))
 p=0;out=[]
 for e in changes:assert before[e["before_start"]:e["before_end"]]==e["whole_before"];out.extend((before[p:e["before_start"]],e["whole_after"]));p=e["before_end"]
 assert "".join(out)+before[p:]==after
 p=0;out=[]
 for e in changes:assert after[e["after_start"]:e["after_end"]]==e["whole_after"];out.extend((after[p:e["after_start"]],e["whole_before"]));p=e["after_end"]
 assert "".join(out)+after[p:]==before
 return dict(whole_before=before,whole_after=after,edits=changes,complete_forward_and_inverse_exact=True)
def unwrap(x):
 if isinstance(x,dict)and x.get("structuredContent")is not None:return unwrap(x["structuredContent"])
 if isinstance(x,dict)and isinstance(x.get("content"),list):return unwrap(json.loads("".join(v["text"]for v in x["content"]if v["type"]=="text")))
 return x
def pages_value(x):
 x=unwrap(x)
 if isinstance(x,list):return[unwrap(y)for y in x]
 if isinstance(x,dict)and"pages"in x:return pages_value(x["pages"])
 assert isinstance(x,dict)and"stdout"in x and"stderr"in x;return[x]
def verify_job(label,row,status,pages,files):
 s=unwrap(status);pages=pages_value(pages);job=s["job_id"];nonce=s["launch_nonce"]
 assert s["exit_code"]==row["exit_code"]and job==row["job_id"]and nonce==row.get("launch_nonce",row.get("nonce"))
 assert s["output_complete"]and s["output_durable"]and s["terminal_publication_confirmed"]and not s["timed_out"]and not s["cancelled"]
 assert set(files)=={"request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"}
 raw={n:read(e["path"],e)for n,e in files.items()}
 rq=json.loads(raw["request.json"]);inp=json.loads(raw["stdin.bin"]);ex=json.loads(raw["exit.json"]);wi=json.loads(raw["exit.witness.json"])
 assert rq["job_id"]==ex["job_id"]==wi["job_id"]==job and rq["launch_nonce"]==ex["launch_nonce"]==wi["launch_nonce"]==nonce
 assert ex["exit_code"]==s["exit_code"]and wi["exit_sha256"]==pin(raw["exit.json"])["sha256"]
 assert rq["args"][3]=="-c"and rq["args"][4]==inp["program"]
 for name in("stdout","stderr"):
  pos=0;parts=[]
  for p in pages:
   assert p["job_id"]==job;x=p[name];b=bytes.fromhex(x["bytes_hex"])
   assert b.decode()==x["text"]and x["offset"]==pos and x["next_offset"]==pos+len(b)
   pos=x["next_offset"];parts.append(b)
  assert pages[-1][name]["eof"]and b"".join(parts)==raw[name+".log"]
  assert pos==s["log_bytes"][name]["seen"]==s["log_bytes"][name]["stored"]and not s["log_truncated"][name]and s["log_synced"][name]and s["log_errors"][name]is None
 assert label not in jobs and job not in{v["job_id"]for v in jobs.values()}
 jobs[label]=dict(job_id=job,launch_nonce=nonce,exit_code=s["exit_code"],full_terminal=True,
  original_status_pin=pin(enc(s)),original_logs={n:pin(b)for n,b in raw.items()},source_files=files,
  stdout_unchanged=True,all_six_durable_files_and_full_pages_verified=True)
 return raw

allowed_child=None;child_calls=0
def publication_audit(event,args):
 global child_calls
 if event=="subprocess.Popen":
  assert allowed_child is not None and args[0]==sys.executable and list(args[1])==allowed_child and child_calls==0,("only exact local static runner permitted",event)
  child_calls+=1
 elif event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("publication has no source or native execution",event))
 if event=="open":
  path,mode,flags=args
  writing=(isinstance(mode,str)and any(c in mode for c in"wax+"))or isinstance(flags,int)and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
  if writing:assert isinstance(path,(str,bytes,os.PathLike))and Path(os.fsdecode(path)).absolute().is_relative_to(O)
 if event in("os.mkdir","os.remove","os.rmdir","os.chmod","os.chown","os.utime","os.truncate"):assert Path(os.fsdecode(args[0])).absolute().is_relative_to(O)
sys.addaudithook(publication_audit)

REPLACEMENTS=[
 ("WORKSPACE/","WORKSPACE/"),
 ("DURABLE_JOBS/","DURABLE_JOBS/"),
 ("OPERATOR_HOME/","OPERATOR_HOME/"),
 ("OPERATOR_HOME","OPERATOR_HOME"),
 ("PRIVATE_HOME_ROOT/","PRIVATE_HOME_ROOT/"),
 ("operator@","operator@"),
 ("operator-host","operator-host"),
 ("operator-host","operator-host")]
def project_string(s,depth):
 assert depth<20
 out=s
 for a,b in sorted(IDENTITY_MAP.items(),key=lambda x:(-len(x[0]),x[0])):out=out.replace(a,b)
 for a,b in REPLACEMENTS:out=out.replace(a,b)
 # Project nested JSON and transport encodings using exact Python integers.
 st=out.lstrip()
 if st.startswith(("{","[")):
  try:v=json.loads(out)
  except (ValueError,RecursionError):v=None
  if isinstance(v,(dict,list)):
   pv=project_value(v,depth+1)
   if pv!=v:out=enc(pv).decode()
 # Original full log pages contain hex bytes; original request transports may use base64.
 if len(out)>=100 and len(out)%2==0 and re.fullmatch(r"[0-9a-f]+",out):
  try:decoded=bytes.fromhex(out).decode()
  except (ValueError,UnicodeError):decoded=None
  if decoded is not None and all(c.isprintable()or c in"\r\n\t"for c in decoded):
   made=project_blob(decoded.encode(),depth+1)
   if made!=decoded.encode():return made.hex()
 if len(out)>=100 and len(out)%4==0 and re.fullmatch(r"[A-Za-z0-9+/]+={0,2}",out):
  try:decoded=base64.b64decode(out,validate=True).decode()
  except (ValueError,UnicodeError):decoded=None
  if decoded is not None and all(c.isprintable()or c in"\r\n\t"for c in decoded):
   made=project_blob(decoded.encode(),depth+1)
   if made!=decoded.encode():return base64.b64encode(made).decode()
 return out
def project_value(v,depth=0):
 assert depth<20
 if isinstance(v,str):return project_string(v,depth)
 if isinstance(v,list):return[project_value(x,depth+1)for x in v]
 if isinstance(v,dict):
  out={project_string(k,depth+1):project_value(x,depth+1)for k,x in v.items()};assert len(out)==len(v);return out
 return v
def project_blob(b,depth=0):
 assert depth<20
 text=b.decode()
 try:v=json.loads(text)
 except (ValueError,RecursionError):return project_string(text,depth+1).encode()
 pv=project_value(v,depth+1)
 return b if pv==v else enc(pv)
def number_leaves(v,loc=()):
 out={}
 if type(v)in(int,float,bool)or v is None:out[loc]=(type(v).__name__,repr(v))
 elif isinstance(v,list):
  for i,x in enumerate(v):out.update(number_leaves(x,loc+(i,)))
 elif isinstance(v,dict):
  for k,x in v.items():out.update(number_leaves(x,loc+(project_string(k,0),)))
 return out

IDENTITY_MAP={};IDENTITY_CATEGORIES={};IDENTITY_ORIGINS={};identity_source_blobs={}
JOB_PATTERN=re.compile(r"(?<![A-Za-z0-9])[0-9a-f]{8,16}-[0-9a-f]{4,8}-[0-9a-f]{4,8}(?![A-Za-z0-9])",re.I)
KEY_ID_PATTERN=re.compile(r"(?i)(?:launch[_-]?nonce|nonce|InvocationID|invocation[_-]?id|machine[_-]?id|boot[_-]?id)\s*[\"']?\s*[:=]\s*[\"']?([0-9a-f]{32}|[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})(?![0-9a-f])")
def identity_kind(key):
 k=re.sub(r"[^a-z0-9]","",str(key).lower())
 if "nonce"in k:return"nonce"
 if "invocationid"in k:return"invocation"
 if k in("machineid","bootid","hostid","nodeid"):return"machine"
 if k in("jobid","jobids"):return"job"
 if k in("idempotencykey","operationid"):return"operation"
 if k in("runtimeid","sessionid","requestid"):return"runtime"
 if k in("hostname","host","sshtarget","configuredhost","operatorhost","targethost"):return"host"
 return None
def decoded_texts(s):
 out=[]
 if len(s)>=16 and len(s)%2==0 and re.fullmatch(r"[0-9a-fA-F]+",s):
  try:t=bytes.fromhex(s).decode()
  except(ValueError,UnicodeError):t=None
  if t is not None and all(c.isprintable()or c in"\r\n\t"for c in t):out.append(("hex",t))
 if len(s)>=16 and len(s)%4==0 and re.fullmatch(r"[A-Za-z0-9+/]+={0,2}",s):
  try:t=base64.b64decode(s,validate=True).decode()
  except(ValueError,UnicodeError):t=None
  if t is not None and all(c.isprintable()or c in"\r\n\t"for c in t):out.append(("base64",t))
 return out
def add_identity(s,kind,origin):
 if not isinstance(s,str)or s.startswith(("public-job-","public-nonce-","public-invocation-","public-machine-","public-runtime-","public-host-","public-operation-")):return
 valid=bool(JOB_PATTERN.fullmatch(s))if kind=="job"else bool(re.fullmatch(r"[0-9a-fA-F]{32}|[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}",s))
 if kind=="host":valid=s in("operator-host","operator-host")
 if kind=="operation":valid=len(s)>=8 and bool(re.fullmatch(r"[A-Za-z0-9_.:/-]+",s)) and not s.isdigit()
 if not valid:return
 IDENTITY_CATEGORIES.setdefault(s,set()).add(kind);IDENTITY_ORIGINS.setdefault(s,set()).add(origin)
def discover_value(v,origin,depth=0,parent_key=None):
 assert depth<80,("identity nesting",origin)
 if isinstance(v,dict):
  for k,x in v.items():
   discover_text(k,origin+"/key",depth+1)
   discover_value(x,origin+"/"+str(k),depth+1,k)
 elif isinstance(v,list):
  for i,x in enumerate(v):discover_value(x,origin+"/"+str(i),depth+1,parent_key)
 elif isinstance(v,str):
  kind=identity_kind(parent_key)
  if kind:add_identity(v,kind,origin)
  discover_text(v,origin,depth+1)
def discover_text(s,origin,depth=0):
 assert depth<80,("identity text nesting",origin)
 for m in JOB_PATTERN.finditer(s):add_identity(m.group(0),"job",origin)
 for m in KEY_ID_PATTERN.finditer(s):
  prefix=s[max(0,m.start()):m.start(1)].lower()
  kind="nonce"if"nonce"in prefix else"invocation"if"invocation"in prefix else"machine"
  add_identity(m.group(1),kind,origin)
 if s.lstrip().startswith(("{","[")):
  try:v=json.loads(s)
  except(ValueError,RecursionError):v=None
  if isinstance(v,(dict,list)):discover_value(v,origin+"/json",depth+1)
 for codec,t in decoded_texts(s):discover_text(t,origin+"/"+codec,depth+1)

def prepare_identities():
 for key,row in records.items():
  identity_source_blobs[key]=row["raw"];discover_text(row["raw"].decode(),key)
 identity_source_blobs["current-control-request"]=enc(q);discover_text(enc(q).decode(),"current-control-request")
 bycanonical={}
 for old in sorted(IDENTITY_CATEGORIES):
  kinds=IDENTITY_CATEGORIES[old];kind=next(x for x in("job","nonce","invocation","machine","runtime","host","operation")if x in kinds)
  canonical=(kind,old.lower().replace("-","")if kind in("nonce","invocation","machine","runtime")else old.lower())
  bycanonical.setdefault(canonical,[]).append(old)
 counts=collections.Counter()
 for(kind,canonical),values in sorted(bycanonical.items()):
  counts[kind]+=1;token="public-"+kind+"-"+str(counts[kind]).zfill(4)
  for old in values:IDENTITY_MAP[old]=token
 required_identities={x for row in jobs.values()for x in(row["job_id"],row["launch_nonce"])}
 assert len(jobs)==7 and len(required_identities)==14
 assert required_identities<=set(IDENTITY_MAP),("incomplete verified H identity set",sorted(required_identities-set(IDENTITY_MAP)))
 for row in jobs.values():
  assert "job"in IDENTITY_CATEGORIES[row["job_id"]]and "nonce"in IDENTITY_CATEGORIES[row["launch_nonce"]]
  assert IDENTITY_MAP[row["job_id"]].startswith("public-job-")and IDENTITY_MAP[row["launch_nonce"]].startswith("public-nonce-")
 assert all(IDENTITY_CATEGORIES[x]and IDENTITY_ORIGINS[x]for x in IDENTITY_MAP)
 private=dict(status="COMPLETE_EXPLICIT_PRIVATE_IDENTITY_MAP",mapping=IDENTITY_MAP,
  categories={k:sorted(v)for k,v in IDENTITY_CATEGORIES.items()},origins={k:sorted(v)for k,v in IDENTITY_ORIGINS.items()},
  source_blobs={k:pin(v)for k,v in identity_source_blobs.items()},case_and_uuid_forms_share_semantic_identity=True,no_numeric_or_HIA_replacement=True)
 return put(O/"IDENTITY_MAP_PRIVATE.json",enc(private))

def check_sensitive_public(v,parent_key=None,depth=0):
 assert depth<80
 if isinstance(v,dict):
  for k,x in v.items():check_sensitive_public(x,k,depth+1)
 elif isinstance(v,list):
  for x in v:check_sensitive_public(x,parent_key,depth+1)
 elif isinstance(v,str):
  kind=identity_kind(parent_key)
  if kind and (JOB_PATTERN.fullmatch(v)or re.fullmatch(r"[0-9a-fA-F]{32}|[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}",v)):
   raise AssertionError(("unprojected identity field",parent_key))
def privacy(b):
 seen=set()
 def scan(s,depth=0):
  assert depth<80
  h=hashlib.sha256(s.encode()).digest()
  if h in seen:return
  seen.add(h)
  for token in("PRIVATE_HOME_ROOT/","operator-host","operator@"):
   assert token not in s,("private location",token)
  assert not JOB_PATTERN.search(s),"unprojected durable job identity"
  assert not KEY_ID_PATTERN.search(s),"unprojected nonce or invocation identity"
  for old in IDENTITY_MAP:assert old not in s,("unprojected known identity",IDENTITY_MAP[old])
  if s.lstrip().startswith(("{","[")):
   try:v=json.loads(s)
   except(ValueError,RecursionError):v=None
   if isinstance(v,(dict,list)):
    check_sensitive_public(v)
    def walk(x,d):
     if isinstance(x,dict):
      for k,y in x.items():scan(k,d+1);walk(y,d+1)
     elif isinstance(x,list):
      for y in x:walk(y,d+1)
     elif isinstance(x,str):scan(x,d+1)
    walk(v,depth+1)
  for codec,t in decoded_texts(s):scan(t,depth+1)
 scan(b.decode())


def project_complete_metadata(b,FM,roles):
 try:
  pb=project_blob(b)
 except AssertionError:
  tb=sys.exc_info()[2];frames=[]
  while tb:
   frame=tb.tb_frame
   if frame.f_code in(project_string.__code__,project_value.__code__,project_blob.__code__):
    frames.append(dict(function=frame.f_code.co_name,depth=frame.f_locals.get("depth")))
   tb=tb.tb_next
  assert any(x["depth"]==20 for x in frames),("not the exact original projection depth limit",frames)
  protected={"creator_transform","creator_independent_verifier","creator_guard_verifier","independent_checker",
   "creator_symbolic_segment_engine","dependency_symbolic_segment_engine","dependency_original_transform",
   "dependency_original_typed_parser","creator_typed_parser_readbuf","creator_typed_parser_inverse",
   "creator_effect_proof","creator_self_guard_proof","creator_vector_shape_guard_proof","creator_transform_whole_inverse","independent_effect_guard_proof"}
  assert not(set(roles)&protected)and not any(r.startswith("function_")for r in roles),("original code/HIA/effect cannot use flat transport",roles)
  assert isinstance(json.loads(b),(dict,list)),"flat transport is only for complete JSON metadata"
  original_graph=FM.encode_flat(b);assert FM.decode_flat(original_graph)==b
  graph_before=enc(original_graph);pb=project_blob(graph_before);privacy(pb);assert project_blob(pb)==pb
  public_graph=json.loads(pb)
  proof=FM.verify_projection(original_graph,public_graph,project_string,
   sorted(IDENTITY_MAP.items(),key=lambda x:(-len(x[0]),x[0]))+REPLACEMENTS,privacy)
  logical=FM.decode_flat(public_graph);privacy(logical)
  return pb,logical,dict(schema=FM.SCHEMA,original_depth_frames=frames,whole_original_graph_base64=base64.b64encode(graph_before).decode(),
   whole_public_graph_base64=base64.b64encode(pb).decode(),whole_reconstructed_public_base64=base64.b64encode(logical).decode(),
   complete_node_projection_and_numeric_inverse=proof)
 privacy(pb);assert project_blob(pb)==pb
 return pb,pb,None

def main():
 H=json.loads(add("creator_handoff",q["creator"]));IH=json.loads(add("independent_handoff",q["independent"]))
 CR=json.loads(add("creator_report",H["report"]));IR=json.loads(add("independent_report",IH["report"]))
 R=json.loads(add("root_acceptance",q["root_acceptance"]))
 assert H["status"]=="SEALED_STATIC_SELF_GUARDED_F32_NORMALIZATION_AFFINE_TAIL_SHARING"
 assert IH["status"]=="PASS_SEALED_INDEPENDENT_NORMALIZATION_AFFINE_STATIC_REVIEW"
 assert CR["status"]=="PASS_STATIC_ONLY_SELF_GUARDED_F32_NORMALIZATION_AFFINE_TAIL_SHARING"
 assert IR["status"]=="PASS_INDEPENDENT_STATIC_NORMALIZATION_AFFINE_ALL_U64_EFFECT_GUARD_AND_DOUBLE_PARENT_REVIEW"
 assert IH["creator_handoff"]==IR["creator_handoff"]==q["creator"]
 for k,v in q["root_acceptance_expected"].items():assert R[k]==v,("root acceptance",k)
 assert(CR["functions"],CR["units"],CR["external_calls"],CR["original_body_cutpoints"],CR["helper_blocks"])==(4397,64,24164,10,11)
 assert(IR["functions"],IR["external_calls"],IR["cutpoints"],IR["helper_blocks"],IR["guard_partitions"],IR["vector_guard_cases"])==(4397,24164,10,11,14,8)
 assert IR["no_source_admission_or_ancestor_gate_or_cold_or_native_or_Torch_execution"]and IR["no_machine_or_behavior_qualification"]
 assert CR["all_original14_limits"]==q["limits"]and len(q["limits"])==14
 creator_roles={
  "creator_full_delta":"full_delta","creator_complete_double_parent_inverse":"complete_double_parent_inverse",
  "creator_complete_scope":"complete_scope","creator_effect_proof":"effect_proof","creator_self_guard_proof":"self_guard",
  "creator_transform_whole_inverse":"whole_transform_inverse",
  "creator_typed_parser_readbuf":"typed_parser","creator_typed_parser_inverse":"typed_parser_inverse",
  "creator_transform":"transform","creator_independent_verifier":"independent_verifier","creator_guard_verifier":"independent_guard_verifier",
  "creator_controller":"controller","creator_request":"request","creator_controller_template_inverse":"controller_template_inverse",
  "creator_guard_wording_inverse":"guard_owner_wording_inverse","creator_preserved_NLL_and_clients":"preserved_NLL_and_client14",
  "creator_seal_controller":"seal_controller","creator_seal_request":"seal_request",
  "creator_authorities":"authorities","creator_all_inputs":"all_inputs","creator_proof_inputs":"proof_inputs",
  "creator_original_scope":"original_scope","creator_original_intake":"original_intake","creator_original_intake_history":"original_intake_history",
  "creator_request_template_inverse":"request_template_inverse","creator_seal_template_inverse":"seal_template_inverse",
  "creator_vector_shape_guard_proof":"vector_shape_guard","creator_qualification_scope":"qualification_scope",
  "creator_symbolic_segment_engine":"symbolic_segment_engine"}
 for role,key in creator_roles.items():add(role,H[key])
 scopej=j(H["complete_scope"]);add("creator_existing_context_replay",scopej["existing_common_to_frozen_context"])
 for area,rs in H["all_whole_functions"].items():
  for n,e in rs.items():add("function_"+area+"_"+n,e)
 independent_roles={
  "independent_seal_controller":"seal_controller","independent_seal_request":"seal_request",
  "independent_controller":"controller","independent_request":"request",
  "independent_complete_two_parent_inverse":"complete_tree",
  "independent_effect_guard_proof":"all_u64_effect_and_guard","independent_checker":"independent_checker",
  "independent_complete_scope":"complete_scope","independent_original_authorities":"authorities",
  "independent_original_failure_history":"original_history_and_pre_dispatch_correction",
  "independent_reviewer_failure_whole_repair":"reviewer_failed_attempt_and_full_repair",
  "independent_original_controller_replay":"original_replay",
  "independent_complete_review_files":"complete_review_files","independent_all_seal_inputs":"all_inputs"}
 for role,key in independent_roles.items():add(role,IH[key])
 add("independent_all_inputs",IR["all_inputs"]);bind_value_files(CR,"creator_report_details");bind_value_files(IR,"independent_report_details")
 replay=j(IH["original_replay"]);assert len(replay["all_outputs_compared"])==45
 for path,e in replay["all_outputs_compared"].items():add("creator_original_output/"+Path(path).relative_to(Path(H["report"]["path"]).parent).as_posix(),dict(path=path,**e))
 for path,e in j(IH["complete_review_files"]).items():
  assert path==e["path"];add("independent_complete_original_output/"+path,e)
 failures=j(IH["original_history_and_pre_dispatch_correction"]);bind_value_files(failures,"independent_failure_details")
 repairs=j(IH["reviewer_failed_attempt_and_full_repair"]);bind_value_files(repairs,"independent_reviewer_failure_details")
 CQ=j(H["request"]);IQ=j(IH["request"])
 add("dependency_original_transform",CQ["original_transform"]);add("dependency_original_typed_parser",CQ["original_typed_parser"])
 add("dependency_symbolic_segment_engine",CQ["symbolic_segment_engine"])
 for role,e in R.items():
  if isinstance(e,dict)and{"path","bytes","sha256"}<=set(e):add("root_detail/"+role,e)
 add("root_controller",R["controller"]);add("root_request",R["request"]);add("root_inputs",R["all_inputs"])
 for role,e in q.get("preparation_records",{}).items():add("publication_preparation/"+role,e)
 add("publication_flat_metadata_module",q["flat_metadata_module"])
 original=j(IH["authorities"]);assert set(original)=={"original_intake","new_static_proof","original_seal","independent_review_v1_failure","independent_review_v2"}
 raw_jobs={}
 for label,row in original.items():
  bind_value_files(row,"original_job/"+label)
  raw_jobs[label]=verify_job(label,row,j(row["status"]),j(row["pages"]),row["runtime_files"])
  assert raw_jobs[label]["stdin.bin"]and json.loads(raw_jobs[label]["stdin.bin"])["program"].encode()==read(row["controller"]["path"],row["controller"])
 ca=j(H["authorities"]);assert set(ca)=={"original_intake","new_static_proof"}
 for label,row in ca.items():
  bind_value_files(row,"creator_original_job/"+label)
  assert row["job_id"]==original[label]["job_id"]and row["launch_nonce"]==original[label]["nonce"]and row["expected_exit"]==original[label]["exit_code"]
  assert read(row["status"]["path"],row["status"])==read(original[label]["status"]["path"],original[label]["status"])
  assert read(row["pages"]["path"],row["pages"])==read(original[label]["pages"]["path"],original[label]["pages"])
  for n,e in row["complete_six_files"].items():assert read(e["path"],e)==raw_jobs[label][n]
 for label,live in q["live_jobs"].items():
  assert live is not None,("missing final authority",label)
  s=live["status"];p=live["pages"];job=s["job_id"];rawfiles={}
  sp=put(O/"extra-authorities"/label/"STATUS.json",enc(s));pp=put(O/"extra-authorities"/label/"PAGES.json",enc(p))
  add("extra_job/"+label+"/status",sp);add("extra_job/"+label+"/pages",pp)
  for name in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"):
   path=Path(q["job_root"])/job/name;b=read(path)
   e=dict(path=str(path),**pin(b));rawfiles[name]=e;add("extra_job/"+label+"/"+name,e)
  raw=verify_job(label,dict(job_id=job,launch_nonce=s["launch_nonce"],exit_code=s["exit_code"]),s,p,rawfiles)
  if label=="root_acceptance":
   assert json.loads(raw["stdin.bin"])["program"].encode()==read(R["controller"]["path"],R["controller"])
   final=json.loads(raw["stdout.log"].splitlines()[-1])
   assert final["report"]==q["root_acceptance"]and final["controller"]==R["controller"]and final["request"]==R["request"]
  elif label=="independent_seal":
   assert json.loads(raw["stdin.bin"])["program"].encode()==read(IH["seal_controller"]["path"],IH["seal_controller"])
   assert json.loads(raw["stdout.log"])["handoff"]==q["independent"]
  else:raise AssertionError(("unexpected extra job",label))
 assert len(jobs)==7 and sorted(v["exit_code"]for v in jobs.values())==[0,0,0,0,0,0,1]
 assert {k for k,v in jobs.items()if v["exit_code"]==1}=={"independent_review_v1_failure"}
 assert raw_jobs["new_static_proof"]["stdout.log"]==read(replay["stdout"]["path"],replay["stdout"])
 assert not read(replay["stderr"]["path"],replay["stderr"])
 publication_failures={}
 archive=json.loads(add("publication_previous_failure_authorities",q["previous_publication_failure_authorities"]))
 assert set(archive)=={"publication_v1_failure"}
 previous=archive["publication_v1_failure"]
 bind_value_files(previous,"publication_previous_failure")
 failure_raw=verify_job("publication_v1_failure",previous,j(previous["status"]),j(previous["pages"]),previous["complete_six_files"])
 failure_row=jobs.pop("publication_v1_failure");assert len(jobs)==7
 for name,e in previous["original_files"].items():assert read(e["path"],e)==failure_raw[name]
 old_input=json.loads(failure_raw["stdin.bin"])
 assert old_input["program"].encode()==read(q["previous_publication_controller"]["path"],q["previous_publication_controller"])
 assert {k:v for k,v in old_input.items()if k!="program"}==j(q["previous_publication_request"])
 failure=json.loads(add("publication_previous_failure_report",q["previous_publication_failure_report"]))
 assert failure["status"]=="FAIL_LOCAL_STATIC_NORMALIZATION_AFFINE_PUBLICATION"and failure["error_type"]=="KeyError"and failure["error"]=="'pin'"
 assert failure_row["exit_code"]==1 and failure_row["all_six_durable_files_and_full_pages_verified"]
 publication_failures["publication_v1_failure"]=failure_row
 phase("all_original_static_evidence_and_seven_jobs_bound",records=len(records),jobs=len(jobs),failed_jobs=1)
 def text_inverse(record):
  work=record["whole_before"]
  for e in record["edits"]:
   assert work.count(e["before"])==e["count"];work=work.replace(e["before"],e["after"])
  assert work==record["whole_after"]
  for e in reversed(record["edits"]):
   if "after_positions"in e:
    for pos in reversed(e["after_positions"]):
     assert work[pos:pos+len(e["after"])]==e["after"];work=work[:pos]+e["before"]+work[pos+len(e["after"]):]
   else:
    assert work.count(e["after"])==e["count"];work=work.replace(e["after"],e["before"])
  assert work==record["whole_before"]
  return True
 cr=j(H["controller_template_inverse"]);assert text_inverse(cr)
 assert cr["whole_after"]==read(H["controller"]["path"],H["controller"]).decode()
 gi=j(H["guard_owner_wording_inverse"]);assert text_inverse(gi)
 assert gi["whole_after"]==read(H["independent_guard_verifier"]["path"],H["independent_guard_verifier"]).decode()
 pi=j(H["typed_parser_inverse"]);a,b=pi["before"],pi["after"]
 assert pi["whole_before"].count(a)==1 and pi["whole_before"].replace(a,b)==pi["whole_after"]
 assert pi["whole_after"].count(b)==1 and pi["whole_after"].replace(b,a)==pi["whole_before"]
 assert pi["whole_before"]==read(CQ["original_typed_parser"]["path"],CQ["original_typed_parser"]).decode()
 assert pi["whole_after"]==read(H["typed_parser"]["path"],H["typed_parser"]).decode()
 intake_history=j(H["original_intake_history"]);bind_value_files(intake_history,"creator_intake_history_details")
 iq0=json.loads(raw_jobs["original_intake"]["stdin.bin"])
 assert iq0["program"].encode()==read(intake_history["original_controller"]["path"],intake_history["original_controller"])
 assert {k:v for k,v in iq0.items()if k!="program"}==j(intake_history["original_request"])
 assert failures["original_failed_jobs"]==failures["new_proof_failures"]==0
 assert failures["no_undispatched_attempt_relabelled_as_runtime_failure"]
 pre=failures["only_pre_dispatch_verifier_correction"];pe=pre["edit"]
 assert pre["original_before"].count(pe["before"])==1 and pre["actual_after"].count(pe["after"])==1
 assert pre["original_before"].replace(pe["before"],pe["after"])==pre["actual_after"]
 assert pre["actual_after"].replace(pe["after"],pe["before"])==pre["original_before"]
 assert pre["actual_after"].encode()==read(H["independent_verifier"]["path"],H["independent_verifier"])
 ri=j(H["request_template_inverse"]);beforeq=json.loads(ri["whole_before_utf8"]);afterq=json.loads(ri["whole_after_utf8"])
 assert ri["whole_after_utf8"].encode()==read(H["request"]["path"],H["request"])
 assert ri["whole_before_utf8"].encode()==read(ri["parent"]["path"],ri["parent"])and ri["whole_inverse_exact"]
 work=copy.deepcopy(beforeq)
 for k,v in ri["removed"].items():assert work.pop(k)==v
 for k,v in ri["changed"].items():assert work[k]==v["before"];work[k]=v["after"]
 for k,v in ri["added"].items():assert k not in work;work[k]=v
 assert work==afterq
 for k,v in ri["added"].items():assert work.pop(k)==v
 for k,v in ri["changed"].items():assert work[k]==v["after"];work[k]=v["before"]
 for k,v in ri["removed"].items():assert k not in work;work[k]=v
 assert work==beforeq
 assert text_inverse(repairs)
 assert repairs["whole_before"]==json.loads(raw_jobs["independent_review_v1_failure"]["stdin.bin"])["program"]
 assert repairs["whole_after"]==read(IH["controller"]["path"],IH["controller"]).decode()
 assert json.loads(repairs["original_request_utf8"])==json.loads(raw_jobs["independent_review_v1_failure"]["stdin.bin"])
 assert repairs["current_request"]==dict(IQ,program=repairs["whole_after"])
 assert IQ["independent_engine"].encode()==read(IH["independent_checker"]["path"],IH["independent_checker"])
 assert text_inverse(replay)and replay["whole_before"]==cr["whole_after"]and replay["only_two_IO_changes"]
 srproof=put(O/"ORIGINAL_HISTORY_AND_REVIEW_COMPLETE_REPAIR_INVERSES.json",enc(dict(
  original_intake=H["original_intake_history"],pre_dispatch_only_verifier=whole_inverse(pre["original_before"],pre["actual_after"]),
  original_request=H["request_template_inverse"],complete_original_request_forward_and_reverse=True,
  reviewer=IH["reviewer_failed_attempt_and_full_repair"],failed_review_full_logs_bound=True,original_proof_failures=0,
  independent_failure_type="Original intake expected count 12 versus actual 7; original bytes retained",
  original_product_code_and_proofs_unchanged=True)))
 add("publication_original_repair_full_inverses",srproof)
 template=read(q["template_controller"]["path"],q["template_controller"]).decode()
 trunner=read(q["template_runner"]["path"],q["template_runner"]).decode()
 tq=read(q["template_request"]["path"],q["template_request"])
 for e in(q["template_handoff"],q["template_lock"]):read(e["path"],e)
 funcs=lambda s:{n.name:ast.get_source_segment(s,n)+"\n"for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)}
 tf=funcs(template);nf=funcs(q["program"]);same=("project_string","project_value","project_blob","number_leaves","identity_kind","decoded_texts","add_identity","discover_value","discover_text","check_sensitive_public","privacy")
 assert all(tf[n]==nf[n]for n in same)
 control_inverse=put(O/"TEMPLATE_CONTROL_WHOLE_INVERSE_PRIVATE.json",enc(dict(
  template_controller=q["template_controller"],template_request=q["template_request"],template_request_whole=tq.decode(),
  producer=whole_inverse(template,q["program"]),runner=whole_inverse(trunner,q["runner"]),
  unchanged_identity_projection_functions={n:dict(whole=tf[n],**pin(tf[n].encode()))for n in same},
  identity_census_recomputed_from_current_complete_records=True,original_normalization_affine_transform_verifiers_HIA_and_second_checker_unchanged=True)))
 add("publication_control_whole_inverse",control_inverse);add("publication_controller",cp);add("publication_request",qp)
 identitymap_pin=prepare_identities()
 flatraw=read(q["flat_metadata_module"]["path"],q["flat_metadata_module"])
 assert pin(flatraw)==dict(bytes=5988,sha256="1dd6d876c69ac035a1353680e5e233ce4826602a76ec73552a76b06d0271c574")
 FM=types.ModuleType("complete_flat_metadata")
 exec(compile(flatraw,"<complete flat metadata transport>","exec"),FM.__dict__)
 publish("code/FLAT_METADATA.py",flatraw)
 flat_records={}
 for i,(path,row)in enumerate(sorted(records.items())):
  key=str(i).zfill(4);b=row["raw"];assert read(path,row["original"])==b
  snap=put(O/"snapshots"/(key+"_"+Path(path).name),b)
  rel="evidence/"+key+"_"+Path(path).name;pb,logical,flatproof=project_complete_metadata(b,FM,row["roles"])
  try:assert number_leaves(json.loads(b))==number_leaves(json.loads(logical))
  except ValueError:pass
  made=publish(rel,pb);entry=dict(public_path=rel,public=pin(pb),original=pin(b),byte_identical=pb==b,roles=sorted(row["roles"]))
  if flatproof is not None:
   assert not entry["byte_identical"]
   entry["representation"]=FM.SCHEMA;entry["reconstructed_public"]=pin(logical)
   flat_records[rel]=dict(public_graph=pin(pb),reconstructed_public=pin(logical),
    nodes=flatproof["complete_node_projection_and_numeric_inverse"]["nodes"],
    kinds=flatproof["complete_node_projection_and_numeric_inverse"]["kinds"],
    every_typed_layer_and_join_privacy_checked=True,all_numeric_spellings_and_nonprivacy_bytes_preserved=True)
  origin_index[path]=entry
  for role in row["roles"]:assert role not in role_index;role_index[role]=entry;raw_by_role[role]=b
  projection[key]=dict(source=row["original"],snapshot=snap,public=made,whole_before_base64=base64.b64encode(b).decode(),whole_after_base64=base64.b64encode(pb).decode(),original_numeric_leaves_preserved=True)
  assert base64.b64decode(projection[key]["whole_before_base64"])==b and base64.b64decode(projection[key]["whole_after_base64"])==pb
  if flatproof is not None:
   projection[key]["flat_metadata"]=flatproof
   assert FM.decode_flat(json.loads(base64.b64decode(flatproof["whole_original_graph_base64"])))==b
   assert FM.decode_flat(json.loads(base64.b64decode(flatproof["whole_public_graph_base64"])))==logical
 phase("complete_metadata_projected_with_exact_original_inverse",records=len(records),identity_count=len(IDENTITY_MAP))
 flat_manifest=publish("FLAT_METADATA_MANIFEST.json",enc(dict(schema=FM.SCHEMA,records=flat_records,
  original_metadata_complete=True,no_pin_only_replacement=True,eleven_projection_functions_and_depth20_unchanged=True,
  graph_and_reconstructed_layers_and_root_privacy_checked=True)))

 code_roles={
  "code/TRANSFORM.py":"creator_transform","code/INDEPENDENT_VERIFIER.py":"creator_independent_verifier",
  "code/INDEPENDENT_GUARD_VERIFIER.py":"creator_guard_verifier","code/ORIGINAL_CFG_PARSER.py":"dependency_original_transform",
  "code/ORIGINAL_TYPED_PARSER.py":"dependency_original_typed_parser","code/SECOND_INDEPENDENT_CHECKER.py":"independent_checker",
  "code/READBUF_TYPED_PARSER.py":"creator_typed_parser_readbuf","code/SYMBOLIC_TYPED_SEGMENT_ENGINE.py":"creator_symbolic_segment_engine"}
 for rel,role in code_roles.items():publish(rel,raw_by_role[role])
 for area,rs in H["all_whole_functions"].items():
  for n,e in rs.items():
   b=raw_by_role["function_"+area+"_"+n];assert pin(b)=={k:e[k]for k in("bytes","sha256")}
   publish("functions/"+area+"/"+n+".hepta",b)
 scopej=json.loads(raw_by_role["creator_complete_scope"]);bodies={}
 independent_scope=json.loads(raw_by_role["independent_complete_scope"])
 guard_keys=set(["dptr","f64selection_state_word_v1","r43_local_getw_alpha_f64_partition_r39_v1","r43_local_getw_scan3920v1_19","rankn_previous_valid","tensor_dtype","terror","valid","valid_f32","vector_shape"])
 qualified="scan3920v1_22::softmin_protocol_previous_command";rows=scopej["whole_existing_guards_and_callers"]
 assert set(rows)==guard_keys|{qualified}
 caller=rows[qualified]
 assert set(caller)=={"all_bytes_unchanged","call_count","file","typed_ABI","whole","whole_body"}
 assert caller["all_bytes_unchanged"]and caller["call_count"]==1
 cb=caller["whole_body"].encode()
 assert pin(cb)==caller["whole"]=={k:caller["file"][k]for k in("bytes","sha256")}
 assert pin(cb)==dict(bytes=43175,sha256="444539700c4db83c76c1a5395878394b1c8aa2e7a1552877c7d4c9777ac76501")
 assert read(caller["file"]["path"],caller["file"])==cb
 for target in("layernorm","batchnorm_eval"):
  edges=scopej["complete_actual_callers"][target]["complete_actual_callers"]
  assert set(edges)=={qualified}and edges[qualified]==caller
  assert independent_scope["actual_callers"][target][qualified]["whole_body"]==caller["whole_body"]
 for n,row in rows.items():
  if n==qualified:continue
  assert n in guard_keys and set(row)=={"owner","pin","typed_ABI","whole_body"}
  b=row["whole_body"].encode();assert pin(b)==row["pin"];bodies[n]=b
  publish("context/guards/"+n+".hepta",b)
 assert set(bodies)==guard_keys
 assert set(independent_scope["whole_guards"])==set(bodies)
 for n,text in independent_scope["whole_guards"].items():
  b=text.encode();assert pin(b)=={k:independent_scope["guard_pins"][n][k]for k in("bytes","sha256")}
  if n in bodies:assert bodies[n]==b
  else:publish("context/guards/"+n+".hepta",b);bodies[n]=b
 for n,row in scopej["complete_actual_callers"].items():
  for key,z in row.get("complete_actual_callers",{}).items():
   b=z["whole_body"].encode();rel="context/callers/"+key.replace("::","__")+".hepta"
   if rel in public:assert read(public[rel]["path"],public[rel])==b
   else:publish(rel,b)
 context=json.loads(raw_by_role["creator_existing_context_replay"])
 for n,row in context.items():publish("functions/context/common4392/"+n+".hepta",row["whole_actual_common"].encode())
 D=json.loads(raw_by_role["creator_full_delta"]);DI=json.loads(raw_by_role["creator_complete_double_parent_inverse"])
 CS=j(D["actual_common4392"]);RR="tools/current_runtime/source/runtime.hepta"
 runtime=read(Path(CS["candidate"])/RR,DI["actual_common4392"]["source82"][RR])
 rawheaders={}
 pattern=r"fn (\w+)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) (?:entry\(\w+\)|external\(\))"
 for line in runtime.decode().splitlines():
  m=re.fullmatch(pattern,line)
  if m:assert m[1]not in rawheaders;rawheaders[m[1]]=line
 names=tuple(H["all_whole_functions"]["before"]);assert set(names)=={"layernorm","batchnorm_eval"}
 helper_name=next(iter(H["all_whole_functions"]["new"]))
 before={n:raw_by_role["function_before_"+n].decode()for n in names}
 after={n:raw_by_role["function_after_"+n].decode()for n in names}
 helper=raw_by_role["function_new_"+helper_name].decode()
 text="\n".join(list(before.values())+list(after.values())+[helper]+[v.decode()for v in bodies.values()])
 required=set(re.findall(r'"function":"(\w+)"',text))-{helper_name};calls={}
 for n in sorted(required):
  line=rawheaders[n];m=re.fullmatch(pattern,line)
  calls[n]=dict(whole_declaration=line,signature=[[x.split(":")[1]for x in m[2].split(",")]if m[2]else[],[x for x in m[3].split(",")if x],sorted(x for x in m[4].split(",")if x)])
 publish("context/CALLED_ABI.json",enc(dict(status="EXACT_ORIGINAL_DECLARATIONS_ONLY",calls=calls,
  original_runtime=pin(runtime),original_owner="scan3920v1_19",helper_header=helper.splitlines()[0],
  complete_old_ABI_preservation_bound_by=role_index["independent_complete_two_parent_inverse"]["public_path"],
  only_headers_read_no_source_builder_or_admission_called=True)))
 for role in("creator_effect_proof","creator_self_guard_proof","creator_vector_shape_guard_proof","creator_transform_whole_inverse","independent_effect_guard_proof"):
  assert role_index[role]["byte_identical"],("pure proof changed",role)
 public_jobs={}
 for label,row in jobs.items():
  public_jobs[label]=dict(job_id=row["job_id"],launch_nonce=row["launch_nonce"],exit_code=row["exit_code"],full_terminal=True,
   original_logs=row["original_logs"],complete_original_durable_files={n:origin_index[e["path"]]for n,e in row["source_files"].items()},
   all_six_durable_files_and_full_pages_verified=True)
 history=dict(status="PRESERVED_COMPLETE_STATIC_NORMALIZATION_AFFINE_HISTORY",jobs=public_jobs,
  creator_original_jobs=3,independent_original_jobs=3,root_original_jobs=1,failed_jobs=1,
  original_failures_preserved=True,independent_reviewer_failure_and_repair_preserved=True,root_full_acceptance_preserved=True,
  original_proof_failures=0,independent_failure_type="Original intake expected count 12 versus actual 7; original bytes retained",
  original_intake_and_pre_dispatch_correction=role_index["creator_original_intake_history"],
  original_controller_template_inverse=role_index["creator_controller_template_inverse"],original_guard_wording_inverse=role_index["creator_guard_wording_inverse"],
  independent_reviewer_failure_and_whole_repair=role_index["independent_reviewer_failure_whole_repair"],
  root_acceptance=role_index["root_acceptance"],original_readbuf_parser_inverse=role_index["creator_typed_parser_inverse"],
  no_original_stdout_rewritten=True,no_failure_reclassified=True,source_cold_behavior_not_executed=True,
  projection="Only operator locations and execution identities use consistent placeholders. Original outcomes, numeric fields and complete original bytes/inverses are preserved.")
 history["publication_attempt_failures"]=[
  dict(label=label,job_id=row["job_id"],launch_nonce=row["launch_nonce"],exit_code=row["exit_code"],full_terminal=row["full_terminal"],
   original_logs=row["original_logs"],complete_original_durable_files={n:origin_index[e["path"]]for n,e in row["source_files"].items()},
   all_six_durable_files_and_full_pages_verified=True,failure=role_index["publication_previous_failure_report"],
   original_static_jobs_and_proof_outcomes_unchanged=True)
  for label,row in publication_failures.items()]
 history["publication_failure_outcomes_preserved_separately"]=True
 publish("HISTORY.json",enc(history))
 publish("EVIDENCE_INDEX.json",enc(dict(schema="r46-normalization-affine-public-evidence-index-v1",roles=role_index,records=len(records),source_originals_retained=True)))
 publish("replay_local_static.py",q["runner"].encode());publish("README.md",q["readme"].encode())
 qualification=dict(status="STATIC_INCREMENT_ONLY_ROOT_ACCEPTED",prior_static_functions=4397,prior_static_units=64,prior_static_external_calls=24164,
  local_replay_name="local_normalization_affine_whole_function_and_symbolic_effect_replay_v1",original_full_source_admission_replaced=False,
  actual_source_qualification=False,cold_qualification=False,behavior_qualification=False,no_binary_reduction_unary_gather_or_nanprelu_composition=True,
  machine_code_savings=None,image_savings=None,current_common_deficit_bytes=86016,complete_unchanged_14_limits=q["limits"],
  root_acceptance=role_index["root_acceptance"],
  independent_full_tree=role_index["independent_complete_two_parent_inverse"],independent_all_u64=role_index["independent_effect_guard_proof"],
  stop_domains_preserved=True)
 publish("QUALIFICATION.json",enc(qualification))
 identity_public=dict(status="CONSISTENT_PUBLIC_PLACEHOLDER_IDENTITIES",
  placeholders=[dict(public_identity=token,categories=sorted(set().union(*(IDENTITY_CATEGORIES[x]for x in IDENTITY_MAP if IDENTITY_MAP[x]==token))),original_alias_count=sum(1 for x in IDENTITY_MAP if IDENTITY_MAP[x]==token))for token in sorted(set(IDENTITY_MAP.values()))],
  original_identity_count=len(IDENTITY_MAP),complete_source_records=len(records),all_correspondences_use_the_same_private_mapping=True,
  originals_and_whole_inverse_private_only=True,recursive_json_hex_base64=True,known_identity_residue_zero=True,
  numerical_literals_and_success_failure_outcomes_unchanged=True)
 identity_public_pin=publish("PUBLIC_IDENTITY_PROJECTION.json",enc(identity_public))
 index_files={rel:dict(**pin(read(e["path"],e)),mode=420)for rel,e in public.items()}
 lock=dict(schema="r46-local-static-normalization-affine-v1",scope=scope,files=index_files,original_14_limits=q["limits"],
  entry="replay_local_static.py",local_only=True,actual_source_cold_behavior=False)
 lp=publish("LOCK.json",enc(lock))
 for rel,e in public.items():privacy(read(e["path"],e))
 pp=put(O/"PRIVACY_FINAL_CHECK.json",enc(dict(status="PASS_RECURSIVE_LOCATIONS_AND_IDENTITIES",
  private_identity_map=identitymap_pin,public_identity_manifest=identity_public_pin,checked_files={r:pin(read(e["path"],e))for r,e in public.items()},
  known_real_identity_residues=0,unknown_real_identity_fields=0,recursive_json_hex_base64=True,
  protected_original_code_HIA_context_effect_guard_and_inverse_unchanged=True,all_original_numeric_leaves_preserved=True)))
 proj=put(O/"PRIVATE_PROJECTION.json",enc(dict(records=projection,all_originals_exact=True,complete_forward_and_reverse=True,no_uint64_rounding=True)))
 phase("public_static_package_frozen",files=len(public),bytes=sum(e["bytes"]for e in public.values()),root_acceptance=q["root_acceptance"])
 global allowed_child
 allowed_child=[sys.executable,"-I","-B","-S",str(NS/"replay_local_static.py"),"--output",str(O/"local-check-v1")]
 start=time.monotonic();p=subprocess.run(allowed_child,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180,check=False)
 outp=put(O/"local-check.stdout",p.stdout);errp=put(O/"local-check.stderr",p.stderr)
 execution=put(O/"LOCAL_CHECK_EXECUTION.json",enc(dict(argv=allowed_child,exit_code=p.returncode,elapsed_seconds=time.monotonic()-start,
  stdout=outp,stderr=errp,only_local_static_check=True,no_admission_source_cold_native_Torch=True)))
 assert p.returncode==0,(p.returncode,p.stdout.decode(),p.stderr.decode())
 lb=read(O/"local-check-v1"/"LOCAL_CHECK_REPORT.json");local=json.loads(lb)
 assert local["status"]=="PASS_LOCAL_STATIC_NORMALIZATION_AFFINE_REPLAY"and local["current_common_deficit_bytes"]==86016
 localpin=dict(path=str(O/"local-check-v1"/"LOCAL_CHECK_REPORT.json"),**pin(lb))
 phase("portable_local_static_replay_complete",report=localpin)
 pf={};rows=[]
 for rel,e in sorted(public.items()):
  b=read(e["path"],e);gitrel=scope+"/"+rel;blob=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
  row=dict(path=e["path"],**pin(b),physical=watch[e["path"]]["physical"],mode=420,git_mode="100644",git_blob_sha1=blob)
  pf[gitrel]=row
  rows.append(dict(git_path=gitrel,**pin(b),mode=420,git_mode="100644",git_blob_sha1=blob,data_base64=base64.b64encode(b).decode()))
 total=sum(e["bytes"]for e in public.values())
 pfp=put(O/"PUBLISH_FILES.json",enc(dict(repository=str(repo),files=pf,packages=[dict(scope=scope,manifest=lp,files=len(public),bytes=total)])))
 raw=enc(dict(schema="r46-raw-public-file-transport-v1",scope=scope,files=rows))
 rp=put(O/"RAW_TRANSPORT.json",raw);packed=zlib.compress(raw,9);zipfile=put(O/"RAW_TRANSPORT.zlib",packed)
 encoded=base64.b64encode(packed);parts=[]
 for off in range(0,len(encoded),56000):parts.append(put(O/"transport"/("part-"+str(len(parts)).zfill(4)+".b64"),encoded[off:off+56000]+b"\n"))
 joined=b"".join(read(z["path"],z).strip()for z in parts)
 restored=zlib.decompress(base64.b64decode(joined,validate=True));assert restored==raw
 rr=json.loads(restored);assert len(rr["files"])==len(pf)
 for row in rr["files"]:
  b=base64.b64decode(row["data_base64"],validate=True);assert b==read(pf[row["git_path"]]["path"],pf[row["git_path"]])
 transport=put(O/"RAW_TRANSPORT_INDEX.json",enc(dict(encoding="base64(zlib(UTF8 JSON containing complete raw file base64))",
  uncompressed=rp,compressed=zipfile,parts=parts,files=len(rows),all_reassembled_raw_bytes_exact=True)))
 finish_watch();ap=put(O/"ALL_INPUTS.json",enc(watch));ph=put(O/"PHASES.json",enc(phases))
 report=dict(status="PASS_PORTABLE_LOCAL_STATIC_NORMALIZATION_AFFINE_CAPSULE",scope=scope,repository=str(repo),namespace=str(NS),
  files=len(public),bytes=total,lock=lp,publish_files=pfp,raw_transport=transport,
  local_replay=dict(controller=dict(path=str(NS/"replay_local_static.py"),**pin(q["runner"].encode())),execution=execution,report=localpin),
  creator=q["creator"],independent=q["independent"],root_acceptance=q["root_acceptance"],
  original_records=len(records),original_jobs=7,original_failures=1,all_original_full_logs_preserved=True,
  original_code_HIA_effect_guard_inverse_bytes_exact=True,all_original_numeric_values_preserved=True,
  private_projection=proj,identity_map_private=identitymap_pin,control_whole_inverse=control_inverse,
  public_identity_projection=identity_public_pin,privacy_final_check=pp,qualification=qualification,complete_flat_metadata_manifest=flat_manifest,flat_metadata_records=len(flat_records),
  no_source_cold_native_or_Torch=True,no_new_machine_or_behavior_qualification=True,complete_file_raw_transport_roundtrip=True,
  controller=cp,request=qp,all_inputs=ap,phases=ph)
 reportp=put(O/"REPORT.json",enc(report))
 print(json.dumps(dict(report=reportp,publish_files=pfp,transport=transport,lock=lp,files=len(public),bytes=total,local_replay=localpin),sort_keys=True),flush=True)
try:main()
except Exception as e:
 fp=put(O/"FAILURE.json",enc(dict(status="FAIL_LOCAL_STATIC_NORMALIZATION_AFFINE_PUBLICATION",error_type=type(e).__name__,error=str(e),
  traceback=traceback.format_exc(),completed_phases=phases,no_source_cold_native_Torch=True)))
 put(O/"FAILURE_INPUTS.json",enc(watch));print(json.dumps(dict(failure=fp),sort_keys=True),file=sys.stderr,flush=True);raise
