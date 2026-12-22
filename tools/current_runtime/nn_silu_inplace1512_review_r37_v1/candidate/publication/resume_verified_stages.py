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


import ast,copy
D=json.load(sys.stdin)
assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
out=Path(D['output']);out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
save(out/'resume_verified_stages.py',D['wrapper'].encode());save(out/'input.json',{k:v for k,v in D.items()if k!='wrapper'})
packet=Path(D['packet']).resolve(strict=True);assert out.is_absolute()and not out.is_relative_to(packet)
own=inspect_packet(packet,D['index'],D['namespace_tree']);assert len(own['files'])+1==D['files']and own['schema']=='heptatorch.silu-inplace1512.public-inputs.v1'
completed=Path(D['completed_root']).resolve(strict=True);old_packet=Path(D['old_packet']).resolve(strict=True)
old_state=inspect_packet(old_packet,D['old_index'],D['old_tree'])
pins=D['completed_stage_pins'];held={}
def held_read(p,w=None):
 b,ph=read(p,w);key=str(p)
 if key in held:assert held[key]=={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'physical':ph}
 held[key]={**pin(b),'physical':ph};return b
for row in pins['files']:held_read(Path(row['path']),row)
source=read(packet/'run.py')[0].decode();ns={'__name__':'_heptatorch_frozen_public_entry_for_resume','__file__':str(packet/'run.py')}
exec(compile(source,str(packet/'run.py'),'exec'),ns);SPEC=ns['SPEC']
assert SPEC==json.loads(read(packet/'qualification.json')[0])
parents=[];states={};terminals=[];stage_evidence=[]
for p,location in zip(SPEC['parents'],D['parents'],strict=True):
 assert p['name']==location['name']
 source_root=Path(location['packet']).resolve(strict=True);assert not out.is_relative_to(source_root)
 state=inspect_packet(source_root,p['packet_index'],p['namespace_tree']);assert len(state['files'])+1==p['packet_files']
 parents.append((p,source_root));states[p['name']]=(source_root,state)
stages=[('parent-'+p['name'],p,source_root)for p,source_root in parents]+[('restore',None,old_packet)]
for name,p,source_root in stages:
 control=completed/'controls'/name
 request=json.loads(held_read(control/'request.json'));terminal=json.loads(held_read(control/'terminal.json'));launch=json.loads(held_read(control/'started.json'))
 argv=[sys.executable,'-I','-S','-B',str(source_root/'restore.py'),'--packet',str(source_root)]
 if p is None:argv+=['--parents-root',str(completed/'parents'),'--output',str(completed/'restore')]
 else:
  if p['name']!='joint':argv+=['--joint-restore',str(completed/'parents/joint')]
  argv+=['--output',str(completed/'parents'/p['name'])]
 assert request['argv']==argv and request['cwd']==str(completed) and request['timeout_seconds']==1200 and request['stdin_bytes']==0 and request['expected_exit_code']==0
 assert request['new_native_Torch_compiler_allowed']is False and request['stdout_stderr_files_opened_before_launch']is True
 assert terminal['name']==name and terminal['exit_code']==terminal['expected_exit_code']==0 and not terminal['timed_out']
 assert terminal['process_stopped']and terminal['stdout_EOF']and terminal['stderr_EOF']and type(launch['pid'])is int
 stdout=held_read(control/'stdout.bin',terminal['stdout']);stderr=held_read(control/'stderr.bin',terminal['stderr']);assert stderr==b''
 report_path=completed/'restore/report.json'if p is None else completed/'parents'/p['name']/'report.json'
 original_report_raw=held_read(report_path,next(r for r in pins['reports']if r['path']==str(report_path)))
 original_report=json.loads(original_report_raw);assert json.loads(stdout.splitlines()[-1])==original_report
 terminals.append(terminal);stage_evidence.append({'name':name,'original_terminal':pin(held_read(control/'terminal.json')),'original_report':pin(original_report_raw),'completed_before_cancelled_outer_job':True})
old_restore=completed/'restore';old_raw=held_read(old_restore/'report.json');old_report=json.loads(old_raw)
assert old_report['status']=='PASS_BOTH_EXACT_ORIGINAL_GZIP_ARCHIVES_ALL_129853_FILES_AND_ALL_AUXILIARIES'
assert old_report['all_current_input_and_copy_bytes_nine_fields_unchanged']is True
assert (old_report['files'],old_report['scientific_bytes'],old_report['auxiliary_files'])==(129853,3082773469,51)
old_id_raw=held_read(old_restore/'current-observations.json',old_report['current_observations']);old_ids=json.loads(old_id_raw)
assert set(old_ids)=={'inputs_and_used_atoms','auxiliary','exact_archives','historical_identities_are_not_copy_identities'}and old_ids['historical_identities_are_not_copy_identities']is True
catalog_raw=held_read(old_restore/'catalog.json',SPEC['catalog']);catalog=json.loads(catalog_raw)
tr=json.loads(read(old_packet/'transport.json')[0]);expected_inputs={str(old_packet/r['path']):{k:r[k]for k in('bytes','sha256')}for r in tr['parts']}
for p in SPEC['parents']:
 for name in('manifest.json','report.json'):
  path=completed/'parents'/p['name']/name
  raw=held_read(path,p['manifest']if name=='manifest.json'else next(r for r in pins['reports']if r['path']==str(path)))
  expected_inputs[str(path)]=pin(raw)
for row in catalog['atoms']:
 path=old_restore/'atoms'/row['sha256']if row['origin']=='this_packet'else completed/'parents'/row['origin']/'atoms'/row['sha256']
 assert str(path)not in expected_inputs;expected_inputs[str(path)]={k:row[k]for k in('bytes','sha256')}
assert len(old_ids['inputs_and_used_atoms'])==len(expected_inputs)
assert {r['path']:{k:r[k]for k in('bytes','sha256')}for r in old_ids['inputs_and_used_atoms']}==expected_inputs
expected_aux={str(old_restore/'auxiliary'/r['path']):{k:r[k]for k in('bytes','sha256')}for r in catalog['auxiliary']}
assert len(old_ids['auxiliary'])==len(expected_aux)==51
assert {r['path']:{k:r[k]for k in('bytes','sha256')}for r in old_ids['auxiliary']}==expected_aux
expected_archives={str(old_restore/'reconstructed'/(r['name']+'.tar.gz')):r['pin']for r in SPEC['original_archives']}
assert len(old_ids['exact_archives'])==len(expected_archives)==2
assert {r['path']:{k:r[k]for k in('bytes','sha256')}for r in old_ids['exact_archives']}==expected_archives
old_rows=old_ids['inputs_and_used_atoms']+old_ids['auxiliary']+old_ids['exact_archives']
def recheck_old_rows():
 for row in old_rows:
  assert set(row['physical'])==set(FIELDS)and all(type(v)is str for v in row['physical'].values())
  path=Path(row['path']);assert path.is_absolute()and physical(path)==row['physical']
  assert ns['filepin'](path)=={k:row[k]for k in('bytes','sha256')}and physical(path)==row['physical']
recheck_old_rows()
print(json.dumps({'phase':'completed-stage-current-bytes-and-nine-fields-revalidated','completed_stages':5,'observed_files':len(old_rows),'outer_cancelled_job':D['cancelled_job'],'no_completed_stage_reexecuted':True},sort_keys=True),flush=True)
restored=out/'restore';restored.mkdir();new_aux=[];new_archives=[]
for row in old_ids['auxiliary']:
 path=Path(row['path']);rel=path.relative_to(old_restore/'auxiliary');raw,ph=read(path,row);assert ph==row['physical']
 target=restored/'auxiliary'/rel;save(target,raw);target.chmod(stat.S_IMODE(int(ph['st_mode'])));again,newph=read(target,row);assert again==raw and newph!=ph
 new_aux.append({'path':str(target),**pin(again),'physical':newph})
for row in old_ids['exact_archives']:
 path=Path(row['path']);target=restored/'reconstructed'/path.name;target.parent.mkdir(exist_ok=True);assert physical(path)==row['physical']
 with path.open('rb')as src,target.open('xb')as dst:
  h=hashlib.sha256();total=0
  while chunk:=src.read(1048576):assert dst.write(chunk)==len(chunk);h.update(chunk);total+=len(chunk)
  dst.flush();os.fsync(dst.fileno())
 target.chmod(stat.S_IMODE(int(row['physical']['st_mode'])))
 assert {'bytes':total,'sha256':h.hexdigest()}=={k:row[k]for k in('bytes','sha256')}and physical(path)==row['physical']
 with path.open('rb')as src,target.open('rb')as dst:
  while chunk:=src.read(1048576):assert dst.read(len(chunk))==chunk
  assert dst.read(1)==b''
 newph=physical(target);assert newph!=row['physical']and ns['filepin'](target)=={k:row[k]for k in('bytes','sha256')}
 new_archives.append({'path':str(target),**{k:row[k]for k in('bytes','sha256')},'physical':newph})
new_ids={'inputs_and_used_atoms':old_ids['inputs_and_used_atoms'],'auxiliary':new_aux,'exact_archives':new_archives,'historical_identities_are_not_copy_identities':True}
new_report=copy.deepcopy(old_report);new_report['current_observations']=save(restored/'current-observations.json',new_ids)
old_field='all_current_input_and_copy_bytes_nine_fields_unchanged';new_field='all_checked_input_atom_auxiliary_archive_bytes_nine_fields_unchanged'
assert new_report.pop(old_field)is True;new_report[new_field]=True
scope=['packet_and_parent_inputs_and_used_atoms','restored_auxiliaries','reconstructed_original_archives'];new_report['verified_current_observation_scope']=scope
restore_source=read(packet/'restore.py')[0];tree=ast.parse(restore_source);reports=[n.value for n in ast.walk(tree)if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id=='report'and isinstance(n.value,ast.Dict)]
assert len(reports)==1;report_ast=reports[0];keys=[k.value for k in report_ast.keys];assert set(keys)==set(new_report)
values=dict(zip(keys,report_ast.values,strict=True));assert ast.literal_eval(values[new_field])is True and ast.literal_eval(values['verified_current_observation_scope'])==scope
inverse=copy.deepcopy(new_report);assert inverse.pop('verified_current_observation_scope')==scope;inverse[old_field]=inverse.pop(new_field);inverse['current_observations']=old_report['current_observations'];assert enc(inverse)==old_raw
derived_report_pin=save(restored/'report.json',new_report)
marker=" restore=json.loads(read(out/'restore/report.json')[0]);assert "
ending="\nif __name__=='__main__':main()"
assert source.count(marker)==source.count(ending)==1;begin=source.index(marker);end=source.index(ending);tail=source[begin:end]
assert source[:begin]+tail+source[end:]==source
function_source="def _continue_public_entry(out,packet,own,states,parents,started,terminals):\n"+tail+"\n"
ast.parse(function_source);tail_pin=save(out/'exact_public_entry_postlude.py',function_source.encode())
save(out/'resume-derivation.json',{'schema':'heptatorch.inplace1512.completed-stages-resumption.v1','original_cancelled_job':D['cancelled_job'],'original_stage_root':str(completed),'completed_stages':stage_evidence,'original_restore_report':pin(old_raw),'original_current_observations':pin(old_id_raw),'new_derived_restore_report':derived_report_pin,'report_inverse_ignoring_scope_labels_and_new_copy_observations_exact_original_bytes':True,'all_original_report_seconds_retain_their_original_historical_meaning':True,'all_old_current_input_and_used_atom_auxiliary_archive_rows_revalidated':len(old_rows),'new_auxiliary_files':len(new_aux),'new_exact_gzip_copies':len(new_archives),'copy_bytes_compared_directly_and_new_physical_identities_distinct':True,'public_run_postlude_source':pin(tail.encode()),'executable_postlude':tail_pin,'postlude_bytes_unmodified':True,'first_five_complete_stages_reused_not_reexecuted':True,'final_reader_not_yet_claimed_pass':True})
exec(compile(function_source,str(out/'exact_public_entry_postlude.py'),'exec'),ns)
ns['_continue_public_entry'](out,packet,own,states,parents,started,terminals)
recheck_old_rows()
for path,row in held.items():assert read(Path(path),row)[1]==row['physical']
recheck_packet(old_packet,old_state);recheck_packet(packet,own)
entry_raw=read(out/'report.json')[0];entry=json.loads(entry_raw)
assert entry['status']=='PASS_EXACT_ORIGINAL_ARCHIVES_UNCHANGED_READER_3272_OBSERVERS_4272_PRIOR_WIRES_SOURCE_INVERSE_TWO_COLD'
assert entry['packet_namespace_tree']==D['namespace_tree']and entry['packet_files_verified']==D['files']and len(entry['terminals'])==6
final=entry['terminals'][-1];assert final['name']=='unchanged-scientific-reader'and final['exit_code']==0 and final['stdout_EOF']and final['stderr_EOF']
resume={'status':'PASS_REVALIDATED_FIVE_COMPLETED_STAGES_EXACT_NEW_PUBLIC_POSTLUDE_AND_UNCHANGED_FINAL_READER','cancelled_outer_job_remains_cancelled':D['cancelled_job'],'namespace_tree':D['namespace_tree'],'packet_files':D['files'],'completed_stages_reused':5,'new_final_reader_executions':1,'whole_public_run_invoked_from_zero_in_this_job':False,'exact_public_postlude_invoked':True,'all_prior_stage_observed_bytes_nine_fields_unchanged':True,'old_stage_report_control_log_bytes_nine_fields_unchanged':True,'public_entry_report':pin(entry_raw),'resume_derivation':pin((out/'resume-derivation.json').read_bytes()),'all17_full_contract_gates_remain_open':True,'source33_original35_default_promoted':False,'seconds':time.monotonic()-started}
save(out/'resumption-report.json',resume);print(json.dumps(resume,sort_keys=True),flush=True)
