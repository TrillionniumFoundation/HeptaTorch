"""Original current3838 E and whole actual R refusal controls on private copies."""
from pathlib import Path
import ast,copy,hashlib,importlib.util,json,os,stat,sys
PINS={
 'admission.py':dict(bytes=38911,sha256='d759c182d7fe47d7e920d2bbf407c34f1edce8848443477761d6fd2a8fdd4821'),
 'source_evidence.py':dict(bytes=30304,sha256='646316f949a9c2f1e079327fee394dd63f8f9e834eb873c6f317d33378da18b6'),
 'source-lock.json':dict(bytes=7292,sha256='4eb34cf5bc45cdabb5382e3ac1f31525c5e9fd7a83c8e69d72b8ffb8e9dfa75f')}
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.posix_spawn'):
  AUDIT['process_attempts']+=1;raise RuntimeError('source-only process forbidden')
 if event=='import'and args and(str(args[0])=='torch'or str(args[0]).startswith('torch.')):
  AUDIT['Torch_import_attempts']+=1;raise RuntimeError('Torch forbidden')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def stable(s):return tuple(getattr(s,n)for n in FIELDS)
def read(p,want):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
 b=p.read_bytes();assert stable(s)==stable(p.lstat())and pin(b)==want
 return b,stable(s)
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and len(sys.argv)==6
 package,binding_path,preflight_path,outer_path,out=map(Path,sys.argv[1:]);os.umask(0o022);sys.addaudithook(audit)
 original={}
 for name,want in PINS.items():original[package/name]=read(package/name,want)
 binding_raw,identity=read(binding_path,dict(bytes=3710,sha256='8f8bf0fb74a632e0dd5ba5aeb611418bde7b32231d06c0e86e2363c06a591d07'));original[binding_path]=(binding_raw,identity);binding=json.loads(binding_raw)
 preflight_raw,identity=read(preflight_path,binding['reports']['preflight']);original[preflight_path]=(preflight_raw,identity);preflight=json.loads(preflight_raw)
 outer_raw,identity=read(outer_path,binding['reports']['supervised_preflight']);original[outer_path]=(outer_raw,identity);outer=json.loads(outer_raw)
 J=load(package/'admission.py','exact_actual_J_v5');E=load(package/'source_evidence.py','exact_actual_E_v5')
 roots={k:Path(v)for k,v in binding['roots'].items()}
 out.mkdir(parents=True,exist_ok=False);private=out/'private-fixtures';private.mkdir();controls=[];positives=[]
 def reject(name,fn,expected):
  try:fn()
  except ValueError as error:
   assert expected in str(error),(name,str(error),expected)
   controls.append(dict(name=name,rejected=True,error=str(error)));return
  raise AssertionError('accepted negative '+name)
 def e_context(value):return E.context(value,roots['source_root'],roots['build_root'],roots['basis'],roots['source_package'])
 assert e_context(binding)==roots;positives.append('all19 actual roots and11 full-report identities')
 E.validate_preflight(preflight,outer,expected_preflight=pin(preflight_raw));positives.append('entire actual31-unit preflight and original1200 outer')
 def context_change(name,change,message):
  value=copy.deepcopy(binding);change(value);reject(name,lambda:e_context(value),message)
 context_change('context-schema',lambda v:v.update(schema='wrong'),'closed explicit')
 context_change('context-extra-key',lambda v:v.update(extra=True),'closed explicit')
 context_change('context-missing-root',lambda v:v['roots'].pop('canonical'),'all named')
 context_change('context-missing-report',lambda v:v['reports'].pop('native_terminal'),'all named')
 context_change('context-relative-root',lambda v:v['roots'].update(canonical='relative.hepta'),'absolute bounded')
 context_change('context-parent-traversal',lambda v:v['roots'].update(canonical='/tmp/../canonical.hepta'),'absolute bounded')
 context_change('context-caller-root-mismatch',lambda v:v['roots'].update(source_root=str(roots['source_package'])),'actual caller/context join source_root')
 context_change('context-negative-bytes',lambda v:v['reports']['paired'].update(bytes=-1),'complete declared')
 context_change('context-bool-bytes',lambda v:v['reports']['paired'].update(bytes=True),'complete declared')
 context_change('context-uppercase-sha',lambda v:v['reports']['paired'].update(sha256='A'*64),'complete declared')
 context_change('context-extra-pin-field',lambda v:v['reports']['paired'].update(extra=1),'complete declared')
 def preflight_change(name,path,value,message):
  p=copy.deepcopy(preflight);node=p
  for k in path[:-1]:node=node[k]
  node[path[-1]]=value
  reject(name,lambda:E.validate_preflight(p,outer,expected_preflight=pin(preflight_raw)),message)
 preflight_change('preflight-functions',('functions',),3633,'whole projected')
 preflight_change('preflight-original-refusal-removed',('original_negative_controls',),preflight['original_negative_controls'][:-1],'all five')
 preflight_change('preflight-adapter-refusal-removed',('adapter_negative_controls',),preflight['adapter_negative_controls'][:-1],'all five')
 preflight_change('preflight-inverse-removed',('complete_two_layer_inverse',),False,'complete original800')
 preflight_change('preflight-original800-removed',('all_original800_in_actual_partition',),False,'complete original800')
 preflight_change('preflight-units',('partition_capacity','units'),30,'original31')
 preflight_change('preflight-call-count',('partition_capacity','external_call_sites'),31569,'original31')
 preflight_change('preflight-global-capacity',('partition_capacity','global_patch_capacity'),32769,'original31')
 preflight_change('preflight-unit-ceiling',('partition_capacity','conservative_instruction_ceiling'),7001,'original global')
 preflight_change('preflight-unit-over-ceiling',('partition_capacity','source_units',0,'instructions'),7001,'original global')
 for name,value in E.PARTITION_LIMITS.items():preflight_change('original-limit-'+name,('partition_capacity','original_unit_limits',name),value+1,'complete original partition')
 preflight_change('original-limit-image_bytes',('unchanged_required_image_capacity_bytes',),16777217,'original image boundary')
 for name in ('compiler_executed','linker_executed','native_executed','Torch_executed','original35_qualified','original_F64_1124_1175_qualified','whole_pytorch_rewrite_complete'):preflight_change('preflight-false-scope-'+name,(name,),True,'source-only scope')
 for name,value in [('started',False),('exit_code',1),('stdout_EOF',False),('stderr_EOF',False),('stderr_bytes',1),('timeout_seconds',1199),('timeout_seconds',1201),*((name,True)for name in E.BAD)]:
  value0=copy.deepcopy(outer['terminal']);value0[name]=value
  reject('receipt-'+name+'-'+str(value),lambda v=value0:E.receipt(v,1200),'entire original supervised')
 tree=ast.parse(original[package/'admission.py'][0]);admit=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='admit')
 readers=[n for n in admit.body if isinstance(n,ast.FunctionDef)and n.name=='R'];assert len(readers)==1
 reader=readers[0];reader_raw=ast.get_source_segment(original[package/'admission.py'][0].decode(),reader).encode()
 def original_reader(callback):
  env=dict(J.__dict__,read=callback,ledger={},cache={},complete_content={})
  exec(compile(ast.fix_missing_locations(ast.Module(body=[copy.deepcopy(reader)],type_ignores=[])),'<whole-original-J-R>','exec'),env)
  return env['R'],env
 counter=[0]
 def fixture(mode=0o644):
  counter[0]+=1;p=private/('file-%03d'%counter[0]);b=b'complete original reader private fixture\n'
  with p.open('xb')as f:f.write(b)
  p.chmod(mode);return p,b
 p,b=fixture();R,env=original_reader(lambda path:path.read_bytes())
 assert R(p,pin(b))==R(p,pin(b))==R(p,pin(b)['sha256'])==b;positives.append('exact whole R bytes/pin/stringSHA/repeated ledger')
 p,b=fixture(0o500);R,env=original_reader(lambda path:path.read_bytes());assert R(p,pin(b),0o500)==b;positives.append('exact executable mode0500')
 def read_negative(name,setup,expected):
  p,b=fixture();callback,want,mode=setup(p,b);R,env=original_reader(callback)
  reject(name,lambda:R(p,want,mode),expected)
 read_negative('reader-wrong-sha',lambda p,b:(lambda path:path.read_bytes(),dict(bytes=len(b),sha256='0'*64),0o644),'whole expected input')
 read_negative('reader-wrong-size',lambda p,b:(lambda path:path.read_bytes(),dict(bytes=len(b)+1,sha256=pin(b)['sha256']),0o644),'whole expected input')
 read_negative('reader-short-read',lambda p,b:(lambda path:b[:-1],None,0o644),'whole stable callback')
 read_negative('reader-nonbytes',lambda p,b:(lambda path:bytearray(b),None,0o644),'whole stable callback')
 def wrongmode(p,b):p.chmod(0o600);return(lambda path:path.read_bytes(),None,0o644)
 read_negative('reader-wrong-mode',wrongmode,'regular single-link exact-mode')
 def hardlink(p,b):os.link(p,p.with_name(p.name+'-hardlink'));return(lambda path:path.read_bytes(),None,0o644)
 read_negative('reader-hardlink',hardlink,'regular single-link exact-mode')
 def symlink(p,b):
  target=p.with_name(p.name+'-target');p.rename(target);p.symlink_to(target);return(lambda path:path.read_bytes(),None,0o644)
 read_negative('reader-symlink',symlink,'regular single-link exact-mode')
 def directory(p,b):p.unlink();p.mkdir();return(lambda path:b,None,0o644)
 read_negative('reader-directory',directory,'regular single-link exact-mode')
 def changedtime(p,b):
  def callback(path):
   s=path.lstat();os.utime(path,ns=(s.st_atime_ns,s.st_mtime_ns+1000000000));return b
  return callback,None,0o644
 read_negative('reader-time-during-callback',changedtime,'whole stable callback')
 def swapped(p,b):
  def callback(path):
   path.rename(path.with_name(path.name+'-original'))
   with path.open('xb')as f:f.write(b)
   path.chmod(0o644);return b
  return callback,None,0o644
 read_negative('reader-inode-during-callback',swapped,'whole stable callback')
 p,b=fixture();R,env=original_reader(lambda path:path.read_bytes());assert R(p)==b
 p.rename(p.with_name(p.name+'-original'))
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);reject('reader-inode-between-full-reads',lambda:R(p),'same whole input throughout')
 p,b=fixture();R,env=original_reader(lambda path:path.read_bytes());q=pin(b);env['complete_content'][(q['bytes'],q['sha256'])]=b'x'*len(b)
 reject('reader-unequal-bytes-at-dedup-key',lambda:R(p),'complete bytes equal before immutable-object sharing')
 for path,(body,before)in original.items():
  actual,after=read(path,pin(body));assert actual==body and before==after
 assert AUDIT==dict(process_attempts=0,Torch_import_attempts=0)
 report=dict(status='PASS_ORIGINAL_CURRENT_E_AND_WHOLE_R_REFUSALS_ONLY',source_files={str(p):pin(b)for p,(b,_)in original.items()},whole_original_R=pin(reader_raw),whole_original_R_AST_executed_without_edits=True,positive_controls=positives,negative_controls=controls,negative_control_count=len(controls),all14_original_limits_have_refusals=True,all_bound_originals_bytes_and9_physical_fields_unchanged=True,original_phase_limit=1200,audit=AUDIT,new_admission_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_granted=False,original35_qualified=False)
 raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
 with(out/'report.json').open('xb')as f:f.write(raw)
 (out/'report.json').chmod(0o644);print(json.dumps(dict(status=report['status'],report=pin(raw),negative_controls=len(controls),positive_controls=len(positives),audit=AUDIT),sort_keys=True))
if __name__=='__main__':main()
