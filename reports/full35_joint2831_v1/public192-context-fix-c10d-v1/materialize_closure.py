#!/usr/bin/env python3
"""Restore the exact fixed71 driver inputs and execute only the original source preflight."""
import base64, hashlib, json, os, stat, subprocess, sys, time
from pathlib import Path
ROOT=Path('/tmp/heptatorch-public192-context-fix-c10d-v1')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def physical(path):
 s=path.lstat()
 assert path.resolve()==path and stat.S_ISREG(s.st_mode) and s.st_nlink==1
 raw=path.read_bytes();t=path.lstat()
 fields=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')
 assert all(getattr(s,k)==getattr(t,k) for k in fields)
 return raw,dict(bytes=len(raw),sha256=sha(raw),git_sha1=git(raw),mode=stat.S_IMODE(t.st_mode),
                 physical={k:getattr(t,k) for k in fields})
def main():
 census=json.loads((ROOT/'local-input-census.json').read_bytes())
 bundle=json.loads((ROOT/'recovered-fixed-inputs.json').read_bytes())
 recovered={row['path']:row for row in bundle['files']}
 lock_raw=(ROOT/'candidate/tools/ci/full35_joint2831_v1/inputs.json').read_bytes()
 lock=json.loads(lock_raw)
 directory=ROOT/'driver-source-closure-v1';directory.mkdir(exist_ok=False)
 repository=directory/'driver';repository.mkdir()
 bound={}
 for relative,expected in sorted(lock['files'].items()):
  selected=ROOT/'candidate'/relative
  if selected.exists():
   raw,source=physical(selected)
  elif relative in census['found']:
   selected=Path(census['found'][relative])
   raw,source=physical(selected)
  else:
   row=recovered[relative];raw=base64.b64decode(row['content'],validate=True)
   source=dict(recovery_ref=bundle['ref'],original_git_sha1=row['git_sha1'])
  assert len(raw)==expected['bytes'] and sha(raw)==expected['sha256']
  assert 'git_sha1' not in expected or git(raw)==expected['git_sha1']
  target=repository/relative;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open('xb') as stream:stream.write(raw)
  target.chmod(expected['mode'])
  copy,actual=physical(target)
  assert copy==raw and actual['mode']==expected['mode']
  if 'physical' in source:
   assert physical(selected)[1]==source
   assert (source['physical']['st_dev'],source['physical']['st_ino'])!=(actual['physical']['st_dev'],actual['physical']['st_ino'])
  bound[relative]=dict(source=source,actual=actual)
 target=repository/'tools/ci/full35_joint2831_v1/inputs.json'
 target.write_bytes(lock_raw);target.chmod(0o644)
 request=dict(argv=[sys.executable,'-I','-S','-B',str(repository/'tools/ci/full35_joint2831_v1/run.py'),
                    '--repository',str(repository),'--output',str(directory/'actual-preflight'),'--check-inputs'],
              cwd=str(repository),timeout_seconds=120,source_only=True,native_requested=False,Torch_requested=False)
 save(directory/'restoration.json',dict(status='PASS_COMPLETE71_FIXED_INPUTS_AND_INDEPENDENT_FILES',
      files=bound,file_count=len(bound),original_fixed_ref=bundle['ref'],
      inputs_json_sha256=sha(lock_raw),original_gate_or_numerical_qualification_transferred=False))
 save(directory/'request.json',request)
 t=time.monotonic()
 with (directory/'stdout.bin').open('xb') as out,(directory/'stderr.bin').open('xb') as err:
  result=subprocess.run(request['argv'],cwd=repository,stdin=subprocess.DEVNULL,stdout=out,stderr=err,
                        timeout=request['timeout_seconds'],check=False)
 terminal=dict(returncode=result.returncode,seconds=time.monotonic()-t,stdout_eof=True,stderr_eof=True,
               stdout=physical(directory/'stdout.bin')[1],stderr=physical(directory/'stderr.bin')[1])
 save(directory/'terminal.json',terminal)
 report=json.loads((directory/'actual-preflight/report.json').read_bytes())
 assert result.returncode==0 and report['status']=='PASS_COMPLETE_JOINT_CONTROLLER_INPUTS_SOURCE_ONLY'
 assert all(report[k] is False for k in ('native_application_executed','actual_Torch_import_executed','F64_qualified',
                                        'full_original35_qualified','full_pytorch_rewrite_complete'))
 for relative,row in bound.items():assert physical(repository/relative)[1]==row['actual']
 save(directory/'complete-readback.json',dict(status='PASS_ACTUAL71_INPUT_CONTROLLER_PREFLIGHT_ONLY',
      locked_inputs=len(bound),physical_inputs=len(report['inputs']),python=sys.version,
      controller_bytes=physical(repository/'tools/ci/full35_joint2831_v1/run.py')[1],
      inputs_json_sha256=sha(lock_raw),terminal=terminal,source33_executed=False,
      native_executed=False,Torch_executed=False,numerical_cases=0))
 print(json.dumps(dict(status=report['status'],locked_inputs=len(bound),physical_inputs=len(report['inputs']),
                       exit_code=result.returncode,stderr_bytes=terminal['stderr']['bytes'],numerical_cases=0)))
if __name__=='__main__':main()
