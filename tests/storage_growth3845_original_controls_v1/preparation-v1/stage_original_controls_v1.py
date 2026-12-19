#!/usr/bin/env python3
"""Materialize the complete immutable63-source control successor, then source-check."""
import hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path,PurePosixPath
ROOT=Path('/tmp/HeptaTorch-storage-growth3845-original-controls-H-v1')
INDEX=dict(bytes=9993,sha256='6bfb1e949d4e595b236f651af0cdb1768fd3c17b2bc4413c0bb660ab2770f918')
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
REFERENCE=Path('/tmp/HeptaTorch-cumprod3844-legacy156-reference-restoration-H-v1/restored/reference')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(value,message):
 if not value:raise ValueError(message)
def save(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 path.chmod(0o644);need(path.read_bytes()==raw,'complete bytes written')
def main():
 os.umask(0o022);supplied=json.load(sys.stdin)
 need(set(supplied)=={'files','control_pins','expected_source_gate'},'exact bounded materialization')
 files=supplied['files'];index_raw=files['source-package/source-index.json'].encode()
 need(pin(index_raw)==INDEX,'complete frozen63 source index')
 index=json.loads(index_raw)['files'];need(len(index)==62,'all62 source index members')
 expected={'source-package/'+n:w for n,w in index.items()};expected['source-package/source-index.json']=INDEX
 controls=supplied['control_pins']
 need(set(controls)=={'basis-guard.py','guard.py','guard-whole-inverse.json','basis-process.py'},'all4 original control members')
 need(controls['basis-process.py']==SUPERVISOR,'unchanged original9586 supervisor')
 expected.update({'control-package/'+n:w for n,w in controls.items()})
 need(set(files)==set(expected)and len(files)==67,'all67 complete source and control members')
 ROOT.mkdir(parents=True,exist_ok=False)
 for name in sorted(files):
  rel=PurePosixPath(name);need(not rel.is_absolute()and '..'not in rel.parts and str(rel)==name,'exact member path')
  raw=files[name].encode();need(pin(raw)==expected[name],'whole frozen source '+name);save(ROOT/name,raw)
 inverse=json.loads(files['control-package/guard-whole-inverse.json']);old=files['control-package/basis-guard.py'];new=files['control-package/guard.py']
 need(pin(old.encode())==inverse['original']and pin(new.encode())==inverse['current'],'two complete original guard pins')
 fwd=old;rev=new
 for e in inverse['edits']:
  need(fwd.count(e['before'])==e['occurrences'],'guard forward occurrence');fwd=fwd.replace(e['before'],e['after'])
 for e in reversed(inverse['edits']):
  need(rev.count(e['after'])==e['occurrences'],'guard inverse occurrence');rev=rev.replace(e['after'],e['before'])
 need(fwd==new and rev==old,'complete original guard unchanged except explicit binding labels')
 for name,want in expected.items():
  p=ROOT/name;s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()and stat.S_IMODE(s.st_mode)==0o644 and pin(p.read_bytes())==want,'complete actual source population/mode')
 save(ROOT/'materialization.json',encode(dict(status='PASS_COMPLETE67_BYTES_AND_MODES',source_index=INDEX,files=expected,whole_guard_inverse=True)))
 supervisor=ROOT/'control-package/basis-process.py'
 spec=importlib.util.spec_from_file_location('original_control_source_supervisor',supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 control=ROOT/'source-control';control.mkdir();output=ROOT/'source-gate.json'
 argv=[sys.executable,'-I','-S','-B',str(ROOT/'source-package/source_check.py'),'--reference',str(REFERENCE),'--output',str(output)]
 save(control/'request-intent.json',encode(dict(argv=argv,cwd=str(ROOT),timeout_seconds=1200,original_supervisor=SUPERVISOR)))
 report=dict(status='FAIL',source_index=INDEX,source_files=63,control_files=4,original_timeout_seconds=1200,native_executed=False,Torch_executed=False)
 try:
  terminal=P.execute(argv,control,1200,cwd=ROOT,mirror_stderr=False);report['terminal']=terminal
  need(terminal['exit_code']==0 and terminal['stdout_EOF']and terminal['stderr_EOF']and terminal['stderr_bytes']==0
   and not any(terminal.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','running_descendants_after_cleanup')),'whole actual source gate terminal')
  raw=output.read_bytes();need(pin(raw)==supplied['expected_source_gate'],'whole independently repeated source gate equals fixed local original')
  gate=json.loads(raw);need(gate['audit']==dict(process_attempts=0,Torch_import_attempts=0)and gate['original_resource_address_limit_bytes']==25165824,'original resources and no execution audit')
  report.update(status='PASS_COMPLETE63_SOURCE_WITH_ORIGINAL31_GATE_AND_WHOLE_GUARD_INVERSE',source_gate=pin(raw),native_qualification_granted=False)
 except BaseException as error:report['failure']=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
 save(ROOT/'report.json',encode(report));print(json.dumps({k:v for k,v in report.items()if k not in('terminal','failure')},sort_keys=True),flush=True)
 return 0 if report['status'].startswith('PASS_')else 1
if __name__=='__main__':raise SystemExit(main())
