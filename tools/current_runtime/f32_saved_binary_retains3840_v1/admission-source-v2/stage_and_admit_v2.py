"""Materialize exact frozen source, bind completed9420, run one original1200 readonly J."""
import base64,gzip,hashlib,importlib.util,json,os,stat,sys,zlib
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-saved3840-complete-admission-H-v2')
GZIP={'bytes': 434363, 'sha256': 'e9946ba8b2670d09a5e66bfba24ec4b708f926f901001e6da43f3e33c9bc7a63'}
RAW={'bytes': 1353932, 'sha256': 'e836124b370201291b43f504dbf8184ffe514b3b9ca703396fb1dd8f62f81686'}
SOURCE_GATE={'bytes': 36567, 'sha256': 'aeda8ae80f2c1f9c4d82fa0ee83bbe57b684aea5aba6c5b2983d2c799fdfee70'}
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
BAD=('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return [s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_nlink,s.st_mtime_ns,s.st_ctime_ns]
def encode(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(b)
 path.chmod(0o644);need(path.read_bytes()==b,'entire materialized bytes '+str(path))
def read(path,want=None):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644,'ordinary original file '+str(path));b=path.read_bytes();need(ident(s)==ident(path.lstat())and len(b)==s.st_size,'stable entire original file')
 if want is not None:need(pin(b)=={k:want[k]for k in('bytes','sha256')},'whole expected identity '+str(path))
 return b
def module(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original checked execution');os.umask(0o022)
 payload=base64.b64decode(sys.stdin.buffer.read(1048577),validate=True);need(pin(payload)==GZIP,'entire immutable compressed source transfer')
 d=zlib.decompressobj(31);raw=d.decompress(payload,RAW['bytes']+1);need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==RAW,'whole source gzip CRC EOF length SHA');value=json.loads(raw)
 need(value['schema']=='heptatorch.saved3840.admission-source-transfer.v1'and len(value['files'])==78,'complete frozen78 source transfer')
 need(not ROOT.exists(),'new immutable readonly admission root');ROOT.mkdir()
 package=ROOT/'package';package.mkdir();names=set()
 for row in value['files']:
  name=row['path'];relative=Path(name);need(not relative.is_absolute()and '..'not in relative.parts and name not in names and row['mode']==0o644,'unique ordinary package member');names.add(name)
  b=base64.b64decode(row['content'],validate=True);need(pin(b)=={k:row[k]for k in('bytes','sha256')},'entire transferred source member');put(package/relative,b)
 checker=module(package/'source_check.py','actual_saved3840_package_gate');checked=checker.validate();checked_raw=encode(checked);need(pin(checked_raw)==SOURCE_GATE,'entire same Primary/H source gate result');put(ROOT/'source-check.json',checked_raw)
 context=value['binding'];roots={k:Path(v)for k,v in context['roots'].items()};source=roots['source_root'];build=roots['build_root'];basis=roots['basis'];pins=context['reports']
 sources=dict(source_proof=source/'report.json',source_request=roots['source_request'],source_terminal=roots['source_control']/'terminal.json',projection_adaptation=source/'projection-package-derivation.json',projection_supervisor_request=source/'original-supervisor-request.json',preflight=roots['preflight'],supervised_preflight=roots['preflight'].parent.parent/'report.json',previous_admission=roots['previous_admission_report'],paired=build/'paired.json',native_request=build.parent/'control/request-intent.json',native_terminal=build.parent/'control/terminal.json',preflight_wrapper_request=source.parent/'projection-control/request-intent.json',preflight_wrapper_terminal=source.parent/'projection-control/terminal.json',guard_report=source.parent/'report.json')
 need(set(sources)==set(pins),'all14 complete actual original report identities')
 for name,path in sources.items():read(path,pins[name])
 E=module(package/'source_evidence.py','actual_saved3840_source_binding');E.context(context,source,build,basis,roots['source_package'])
 binding_raw=encode(context);binding_path=build.parent/'portable-admission-inputs.json';need(read(binding_path,dict(bytes=3706,sha256='93dfe2481ea64fb16765b71db27ce9231dafb09792410de7d20f11f1d09197f9'))==binding_raw,'entire unchanged binding from actual9528');put(ROOT/'bound-inputs.json',binding_raw)
 supervisor=package/'runtime/basis-process.py';read(supervisor,SUPERVISOR);P=module(supervisor,'actual_saved3840_original_process')
 out=ROOT/'actual';out.mkdir();control=out/'control';control.mkdir()
 argv=[sys.executable,'-I','-S','-B',str(package/'run_admission.py'),'--source-root',str(source),'--build-root',str(build),'--basis',str(basis),'--source-package',str(roots['source_package']),'--output',str(out/'admission.json')]
 request=dict(argv=argv,cwd=str(ROOT),timeout_seconds=1200,original_supervisor=SUPERVISOR);put(control/'request-intent.json',encode(request))
 print(json.dumps(dict(status='READY_COMPLETE_FROZEN_SOURCE_AND_ACTUAL_REPORTS',source_gate=SOURCE_GATE,binding=pin(binding_raw),files=78),sort_keys=True),flush=True)
 terminal=P.execute(argv,control,1200,cwd=ROOT);put(control/'terminal.json',encode(terminal))
 okay=terminal.get('started')and terminal.get('exit_code')==0 and terminal.get('stdout_EOF')and terminal.get('stderr_EOF')and terminal.get('stderr_bytes')==0 and not any(terminal.get(k)for k in BAD)
 output=None
 if okay:
  b=read(out/'admission.json');report=json.loads(b);need(report['status']=='PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION'and report['source']==E.SOURCE and report['units']==31 and report['products_per_side']==66 and report['processes']==64 and report['external_call_sites']==31609 and report['audit']==dict(process_attempts=0,Torch_import_attempts=0),'complete actual J outcome');output=pin(b)
 result=dict(schema='heptatorch.saved3840.actual-complete-readonly-admission.v1',status='PASS_COMPLETE_ACTUAL_READONLY_ADMISSION'if okay else'FAIL_ACTUAL_READONLY_ADMISSION',source_gate=SOURCE_GATE,physical_binding=pin(binding_raw),source_reports=pins,terminal=terminal,admission=output,native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
 put(out/'report.json',encode(result));print(json.dumps({k:v for k,v in result.items()if k not in('terminal','source_reports')},sort_keys=True),flush=True)
 need(okay,'original1200 readonly admission failed; original terminal and streams preserved')
if __name__=='__main__':main()
