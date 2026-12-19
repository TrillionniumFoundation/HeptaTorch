"""Bind the actual nineteen paths and run one original1200 read-only complete3838 J."""
from pathlib import Path
import base64,gzip,hashlib,json,os,stat,subprocess,sys,zlib
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def ident(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def read(p,want=None):
 p=Path(p);s=p.lstat();assert stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644
 b=p.read_bytes();assert ident(s)==ident(p.lstat())and len(b)==s.st_size
 if want is not None:assert pin(b)==want,(str(p),pin(b),want)
 return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);assert p.read_bytes()==b
def archive(root,destination,mandatory):
 names=['admission.json','control/request-intent.json','control/resource-before.json','control/resource-after.json','control/terminal.json','control/runner.json','control/runner.stdout','control/runner.stderr']
 rows=[];missing=[];before={}
 for name in names:
  p=root/name
  if not p.exists():missing.append(name);continue
  s=p.lstat();b=read(p);before[name]=(ident(s),b);rows.append(dict(path=name,**pin(b),mode=0o644,physical=ident(s),data_base64=base64.b64encode(b).decode()))
 if mandatory:assert not missing
 raw=enc(dict(schema='heptatorch.complete-readonly-J-original-records.v1',original_root=str(root),files=rows,missing=missing,original_records_not_modified=True,new_native_or_Torch_execution=False))
 compressed=gzip.compress(raw,compresslevel=9,mtime=0);decoder=zlib.decompressobj(16+zlib.MAX_WBITS);again=decoder.decompress(compressed)+decoder.flush();assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and again==raw
 destination.mkdir(parents=True,exist_ok=False);save(destination/'complete-originals.json.gz',compressed)
 index=dict(schema='heptatorch.complete-readonly-J-original-archive.v1',original_root=str(root),archive=pin(compressed),decoded=pin(raw),files=[{k:v for k,v in x.items()if k!='data_base64'}for x in rows],missing=missing,gzip_crc_eof_and_entire_decoded_bytes_verified=True,original_bytes=sum(x['bytes']for x in rows),original_records_not_modified=True)
 save(destination/'index.json',enc(index))
 for name,(s,b)in before.items():assert ident((root/name).lstat())==s and read(root/name)==b
 return dict(path=str(destination/'complete-originals.json.gz'),index=pin(enc(index)),archive=pin(compressed),decoded=pin(raw),files=len(rows),missing=missing,original_bytes=index['original_bytes'])
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and len(sys.argv)==2
 raw=sys.stdin.buffer.read(1048577);assert len(raw)<=1048576 and hashlib.sha256(raw).hexdigest()==sys.argv[1]
 c=json.loads(raw);assert c['schema']=='heptatorch.complete3838.actual-current-J-prepared.v1';root=Path(c['root']);out=Path(c['output']);os.umask(0o022)
 assert root.is_absolute()and out.parent==root and len(c['roots'])==19
 package=root/'package';support=root/'support'
 stage=json.loads(read(root/'report.json'));assert stage['status']=='PASS_COMPLETE43_STAGING_AND_ACTUAL38_SOURCE_GATE_ONLY'and stage['source_report']==c['source_gate']and not stage['complete_J_executed']and not stage['native_executed']and not stage['Torch_executed']
 read(root/'actual-source-gate/source-check.json',c['source_gate']);read(package/'source-lock.json',c['source_package_lock'])
 for name,want in c['controller_inputs'].items():read(root/name,want)
 parent=Path(c['roots']['previous_admission_report']);pr=json.loads(read(parent,c['expected_reports']['previous_admission']))
 assert pr['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and pr['audit']==dict(process_attempts=0,Torch_import_attempts=0)and pr['units']==31 and pr['products_per_side']==66 and pr['processes']==64 and pr['external_call_sites']==31560
 out.mkdir(exist_ok=False);save(out/'configuration.json',raw)
 parent_archive=archive(parent.parent,out/'parent-originals',True)
 context_argv=[sys.executable,'-I','-S','-B',str(root/'context-successor-v2/package/prepare_context.py'),'--admission-package',str(package)]
 for name,value in c['roots'].items():context_argv+=['--'+name.replace('_','-'),value]
 save(out/'context-request.json',enc(dict(argv=context_argv,cwd=str(root),source_only=True)))
 cr=subprocess.run(context_argv,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
 save(out/'context.stdout',cr.stdout);save(out/'context.stderr',cr.stderr);save(out/'context-terminal.json',enc(dict(argv=context_argv,exit_code=cr.returncode,stdout=pin(cr.stdout),stderr=pin(cr.stderr))))
 assert cr.returncode==0 and cr.stderr==b''
 binding_path=Path(c['roots']['build_root']).parent/'portable-admission-inputs.json';binding_raw=read(binding_path);binding=json.loads(binding_raw)
 assert binding['roots']==c['roots']
 for name,want in c['expected_reports'].items():assert binding['reports'][name]==want,(name,binding['reports'][name],want)
 child=[sys.executable,'-I','-S','-B',str(package/'run_admission.py'),'--source-root',c['roots']['source_root'],'--build-root',c['roots']['build_root'],'--basis',c['roots']['basis'],'--source-package',c['roots']['source_package'],'--output',str(out/'admission.json')]
 argv=[sys.executable,'-I','-S','-B',str(support/'run_admission_monitored.py'),'--supervisor',str(support/'basis-process.py'),'--control',str(out/'control'),'--cwd',str(root),'--',*child]
 save(out/'monitor-request.json',enc(dict(argv=argv,cwd=str(root),original_worker_timeout_seconds=1200,outer_timeout_seconds=3600)))
 observed=subprocess.run(argv,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
 save(out/'monitor.stdout',observed.stdout);save(out/'monitor.stderr',observed.stderr);save(out/'monitor-terminal.json',enc(dict(argv=argv,exit_code=observed.returncode,stdout=pin(observed.stdout),stderr=pin(observed.stderr))))
 current_archive=archive(out,out/'current-originals',observed.returncode==0)
 terminal=dict(status='CURRENT_READONLY_J_MONITOR_COMPLETED',exit_code=observed.returncode,parent_originals=parent_archive,current_originals=current_archive,portable_binding=pin(binding_raw),original_worker_timeout_seconds=1200,outer_timeout_seconds=3600,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
 if observed.returncode==0:
  jr_raw=read(out/'admission.json');jr=json.loads(jr_raw)
  assert observed.stderr==b''and jr['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and jr['native']==c['native']and jr['audit']==dict(process_attempts=0,Torch_import_attempts=0)
  assert jr['units']==31 and jr['products_per_side']==66 and jr['processes']==64 and jr['external_call_sites']==31568 and jr['original_global_patch_capacity']==32768
  assert jr['all_actual_modes_and_executable_bits_verified']and jr['all_inputs_whole_bytes_and_identity_rechecked']and not jr['original14_qualified']and not jr['original35_qualified']and not jr['full_PyTorch_rewrite_complete']
  terminal.update(status='PASS_COMPLETE_ACTUAL3838_J_AND_FULL_ORIGINAL_RECORDS',admission=pin(jr_raw),inputs=len(jr['inputs']),native=jr['native'],source=jr['source'],units=31,products_per_side=66,processes=64,external_call_sites=31568)
 save(out/'report.json',enc(terminal));print(json.dumps(terminal,sort_keys=True),flush=True)
 assert observed.returncode==0
if __name__=='__main__':main()
