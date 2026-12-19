from pathlib import Path
import argparse,hashlib,importlib.util,json,stat,sys,traceback
p=argparse.ArgumentParser();p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(exist_ok=False)
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
B=module(a.package/'portable_binding.py','checked_binding');C=module(a.package/'source_check.py','checked_sources')
r=Path('/run/heptatorch-root-primary3837-portable-v1');base=Path('/run/heptatorch-root-primary3836-retain800-build-v1')
binding=B.capture(source_root=r/'source',source_package=Path('/run/heptatorch-root-joint3837-portable-v1/prepared-stage-v2/package'),projection_package=r/'projection/projection-package',preflight=r/'projection/actual-preflight/preflight/report.json',basis=base/'inputs/build-basis',canonical=base/'canonical800.hepta',source_control=r/'source-control',preparer_package=Path('/run/heptatorch-root-joint3837-portable-v1/projection-preparer-package'),preparer_control=r/'projection-control')
def save(name,value):
 q=a.output/name;q.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n');q.chmod(0o644)
save('binding.json',binding);ledger={};audit=dict(process_attempts=0,Torch_import_attempts=0)
def hook(event,args):
 if event.startswith('subprocess')or event in('os.system','os.posix_spawn','os.fork','os.forkpty'):audit['process_attempts']+=1;raise RuntimeError(event)
 if event=='import'and args and(str(args[0])=='torch'or str(args[0]).startswith('torch.')):audit['Torch_import_attempts']+=1;raise RuntimeError('torch')
sys.addaudithook(hook)
def read(path,want=None,mode=0o644):
 q=Path(path);s=q.lstat();B.need(stat.S_ISREG(s.st_mode)and not q.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==mode,'whole ordinary input '+str(q));raw=q.read_bytes();B.need(B.identity(s)==B.identity(q.lstat())and len(raw)==s.st_size,'stable input')
 if want is not None:B.need(B.pin(raw)=={k:want[k]for k in ('bytes','sha256')},'whole input pin '+str(q))
 row=dict(**B.pin(raw),mode=mode,physical=B.identity(s));key=str(q.resolve())
 if key in ledger:B.need(ledger[key]==row,'same physical input')
 ledger[key]=row;return raw
try:
 package=C.validate_package();result=B.validate(binding,read)
 for name,row in list(ledger.items()):read(Path(name),row,row['mode'])
 report=dict(status='PASS_COMPLETE_PORTABLE_BINDING_SOURCE_ONLY',binding=B.pin((a.output/'binding.json').read_bytes()),validation=result,package=package,inputs=ledger,audit=audit,native_executed=False,Torch_executed=False);save('binding-report.json',report)
 print(json.dumps(dict(status=report['status'],inputs=len(ledger),source_files=len(package['files']),audit=audit,binding=report['binding']),sort_keys=True))
except BaseException:
 save('binding-failure.json',dict(status='FAIL',error=traceback.format_exc(),audit=audit));raise
