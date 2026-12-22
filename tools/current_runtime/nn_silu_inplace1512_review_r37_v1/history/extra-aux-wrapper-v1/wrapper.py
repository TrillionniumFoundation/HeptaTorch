"""Shared exact-byte transport and process helpers for frozen activation evidence."""
import hashlib,json,os,signal,stat,subprocess,sys,time
from pathlib import Path,PurePosixPath
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns","st_uid","st_gid")
PARENT_TREE="feead35fbd362990a6d4cedbc719b2b27e0a64c6"
PARENT_INDEX={"bytes":191169,"sha256":"51a17a404e6af23153ca124550f6baa2a3cbe20cadad635a9a5ee056e029d63e"}
PARENT_MANIFEST={"bytes":73638406,"sha256":"ba701ca892dffbff2204e03bc88efcb7ebc2597d907ce86badc917d3f355526e"}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def safe(n):
 p=PurePosixPath(n);assert n and str(p)==n and not p.is_absolute()and "\\"not in n and all(x not in(".","..")for x in p.parts)
 return n
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return {k:str(getattr(s,k))for k in FIELDS}
def read(p,w=None):
 ph=physical(p);b=p.read_bytes();assert physical(p)==ph and len(b)==int(ph["st_size"])
 if w is not None:assert pin(b)=={k:w[k]for k in("bytes","sha256")},str(p)
 return b,ph
def save(p,v):
 b=v if isinstance(v,bytes)else enc(v);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 return pin(b)
def git_blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def git_tree(files):
 root={}
 for name,oid in files.items():
  bits=safe(name).split("/");node=root
  for part in bits[:-1]:
   if part not in node:node[part]={}
   assert isinstance(node[part],dict);node=node[part]
  assert bits[-1]not in node;node[bits[-1]]=oid
 def build(node):
  rows=[]
  for name,value in node.items():
   tree=isinstance(value,dict);oid=build(value)if tree else value
   rows.append((name.encode()+(b"/"if tree else b""),(b"40000"if tree else b"100644")+b" "+name.encode()+b"\0"+bytes.fromhex(oid)))
  raw=b"".join(v for k,v in sorted(rows))
  return hashlib.sha1(b"tree "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
 return build(root)
def inspect_packet(packet,index_pin=None,tree_pin=None):
 iraw,iph=read(packet/"EXECUTION_INPUTS.json",index_pin);index=json.loads(iraw);rows={};oids={}
 for r in index["files"]:
  name=safe(r["path"]);assert name not in rows;p=packet/name;assert p.resolve(strict=True)==p
  b,ph=read(p,r);assert git_blob(b)==r["git_oid"];oids[name]=r["git_oid"];rows[name]={**pin(b),"physical":ph}
 actual=set()
 for p in packet.rglob("*"):
  assert not p.is_symlink()
  if p.is_file():actual.add(p.relative_to(packet).as_posix())
 assert actual==set(rows)|{"EXECUTION_INPUTS.json"}
 oids["EXECUTION_INPUTS.json"]=git_blob(iraw);tree=git_tree(oids)
 if tree_pin is not None:assert tree==tree_pin
 return {"files":rows,"index_bytes":iraw,"index_physical":iph,"tree":tree,"schema":index["schema"]}
def recheck_packet(packet,state):
 for name,r in state["files"].items():assert read(packet/name,r)[1]==r["physical"]
 assert read(packet/"EXECUTION_INPUTS.json")==(state["index_bytes"],state["index_physical"])
def execute(output,name,arguments,timeout,expected=0):
 control=output/"controls"/safe(name);control.mkdir(parents=True,exist_ok=False);argv=[sys.executable,"-I","-S","-B",*map(str,arguments)]
 save(control/"request.json",{"argv":argv,"cwd":str(output),"timeout_seconds":timeout,"stdin_bytes":0,"expected_exit_code":expected,"new_native_Torch_compiler_allowed":False,"stdout_stderr_files_opened_before_launch":True})
 start=time.monotonic();timed_out=False
 with(control/"stdout.bin").open("xb")as cout,(control/"stderr.bin").open("xb")as cerr:
  proc=subprocess.Popen(argv,cwd=output,stdin=subprocess.DEVNULL,stdout=cout,stderr=cerr,start_new_session=True);save(control/"started.json",{"pid":proc.pid,"started_ns":time.time_ns()})
  try:proc.wait(timeout=timeout)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(proc.pid,signal.SIGTERM)
   try:proc.wait(timeout=5)
   except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait()
  cout.flush();os.fsync(cout.fileno());cerr.flush();os.fsync(cerr.fileno())
 stdout=read(control/"stdout.bin")[0];stderr=read(control/"stderr.bin")[0]
 terminal={"name":name,"exit_code":proc.returncode,"expected_exit_code":expected,"timed_out":timed_out,"process_stopped":True,"stdout_EOF":True,"stderr_EOF":True,"stdout":pin(stdout),"stderr":pin(stderr),"seconds":time.monotonic()-start}
 save(control/"terminal.json",terminal);print(json.dumps(terminal,sort_keys=True),flush=True)
 assert proc.returncode==expected and not timed_out and not stderr,(name,terminal)
 return terminal


import ast
D=json.load(sys.stdin);out=Path(D['output']);out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
save(out/'verify_original_archives.py',D['wrapper'].encode());save(out/'input.json',{k:v for k,v in D.items()if k not in('wrapper','original_saved_report_bytes')})
packet=Path(D['packet']).resolve(strict=True);assert not out.is_relative_to(packet)
own=inspect_packet(packet,D['index'],D['namespace_tree']);assert len(own['files'])+1==D['files']and own['schema']=='heptatorch.silu-inplace1512.public-inputs.v1'
source=read(packet/'run.py')[0].decode();ns={'__name__':'_heptatorch_exact_public_checks','__file__':str(packet/'run.py')};exec(compile(source,str(packet/'run.py'),'exec'),ns);SPEC=ns['SPEC']
assert SPEC==json.loads(read(packet/'qualification.json')[0])
reference=D['original_saved_report_bytes'].encode();assert pin(reference)=={k:SPEC['original_saved_report'][k]for k in('bytes','sha256')}
save(out/'original-saved-verification-report.json',reference);previous=json.loads(reference)
archives=[];held=[]
for arc in SPEC['original_archives']:
 p=Path(arc['path']);ph=physical(p);assert ns['filepin'](p)==arc['pin']and physical(p)==ph
 archives.append({'name':arc['name'],'path':str(p),**arc['pin'],'physical':ph})
old_aux=Path(D['existing_auxiliary']);catalog_path=Path(D['existing_catalog']);catalog_raw,catph=read(catalog_path,SPEC['catalog']);held.append({'path':str(catalog_path),**pin(catalog_raw),'physical':catph})
catalog=json.loads(catalog_raw);assert len(catalog['auxiliary'])==SPEC['auxiliary_files'];copies=[]
for row in catalog['auxiliary']:
 p=old_aux/safe(row['path']);raw,ph=read(p,row);held.append({'path':str(p),**pin(raw),'physical':ph})
 target=out/'restore/auxiliary'/row['path'];save(target,raw);target.chmod(row['mode']);again,newph=read(target,row);assert again==raw and newph!=ph
 copies.append({'path':str(target),**pin(again),'physical':newph})
begin=" auxiliary=out/'restore/auxiliary';reader=";end=" terminals.append(execute(out,'unchanged-scientific-reader'"
assert source.count(begin)==source.count(end)==1
prelude=source[source.index(begin):source.index(end)]
code="def _exact_pre_reader_checks(out,packet):\n"+prelude+" return reader,config,auxiliary\n";ast.parse(code);save(out/'exact_public_pre_reader_checks.py',code.encode());exec(compile(code,str(out/'exact_public_pre_reader_checks.py'),'exec'),ns)
reader,config,auxiliary=ns['_exact_pre_reader_checks'](out,packet)
assert read(reader,SPEC['reader'])[0]==read(auxiliary/'handoff/verify_saved.py',SPEC['reader'])[0]
assert read(config,SPEC['config'])[0]==read(auxiliary/'handoff/config.json',SPEC['config'])[0]
by={r['name']:r for r in archives}
print(json.dumps({'phase':'current-original-gzip-inputs-and-public-handoff-checks-passed','original_archives':[{'name':r['name'],'bytes':r['bytes'],'sha256':r['sha256']}for r in archives],'auxiliary_copies':len(copies),'historical_missing_copies_not_repopulated':True},sort_keys=True),flush=True)
terminal=execute(out,'unchanged-frozen-reader-current-original-gzip',[reader,'--main-archive',by['main']['path'],'--origin-archive',by['origins']['path'],'--output',out/'qualification'],1200)
actual_raw=read(out/'qualification/report.json')[0];actual=json.loads(actual_raw)
start=" def without_location_and_time(v):";stop=" read(reader,SPEC['reader']);"
assert source.count(start)==source.count(stop)==1
assertions=source[source.index(start):source.index(stop)];verify="def _exact_public_qualification_assertions(actual,previous,SPEC):\n"+assertions
ast.parse(verify);save(out/'exact_public_qualification_assertions.py',verify.encode());exec(compile(verify,str(out/'exact_public_qualification_assertions.py'),'exec'),ns);ns['_exact_public_qualification_assertions'](actual,previous,SPEC)
for row in held+copies:assert read(Path(row['path']),row)[1]==row['physical']
for row in archives:
 p=Path(row['path']);assert physical(p)==row['physical']and ns['filepin'](p)=={k:row[k]for k in('bytes','sha256')}and physical(p)==row['physical']
recheck_packet(packet,own)
identity_pin=save(out/'current-input-and-copy-observations.json',{'original_archives':archives,'catalog_and_existing_auxiliary':held,'new_auxiliary_copies':copies,'new_copy_identities_distinct_from_sources':True,'historical_stage_missing_files_not_asserted_current':True})
report={'status':'PASS_UNCHANGED_FROZEN_READER_CURRENT_ORIGINAL_GZIP_INPUTS_AND_EXACT_PUBLIC_QUALIFICATION_ASSERTIONS','namespace_tree':D['namespace_tree'],'packet_files':D['files'],'original_saved_report':pin(reference),'new_saved_reader_report':pin(actual_raw),'observer_cases':actual['observer_cases'],'observer_frames':actual['observer_frames'],'prior_wire_sessions':actual['prior_wire_sessions'],'prior_wire_frames':actual['prior_wire_frames'],'all14_limits_unchanged':actual['all14_limits_unchanged'],'source_functions':actual['source_functions'],'current_source_units':actual['current_source_units'],'parent_source_units_exact_inverse':actual['parent_source_units_exact_inverse'],'exact_public_pre_reader_checks':pin(prelude.encode()),'exact_public_qualification_assertions':pin(assertions.encode()),'all_public_assertion_source_bytes_used_unmodified':True,'current_original_archive_and_auxiliary_bytes_nine_fields_unchanged':True,'current_observations':identity_pin,'terminal':terminal,'historical_cancelled_jobs_remain_cancelled':['1a29c543757-d253-81ba','1a29c5a97c6-d253-827b'],'failed_scope_resume_remains_failed':'1a29c738733-d253-853f','clean_complete_public_entry_pass_claimed':False,'old_missing_stage_manifests_and_archives_not_repopulated':True,'new_Torch_native_compiler_executed':False,'all17_full_contract_gates_remain_open':True,'source33_original35_default_promoted':False,'seconds':time.monotonic()-started}
save(out/'report.json',report);print(json.dumps(report,sort_keys=True),flush=True)
