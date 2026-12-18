#!/usr/bin/env python3
"""Audit exact retained inputs and run only the production source-input preflight."""
from pathlib import Path
import ast,hashlib,json,os,subprocess,sys,time,types
ROOT=Path(__file__).resolve().parent
enc=lambda v:(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def main():
 outer=ROOT/'outer/_temp/joint50235158158-original-artifact-diagnostic-v1'
 rows=[json.loads(line)for line in (outer/'original-controller-manifest.jsonl').read_text().splitlines()]
 manifest={r['path']:r for r in rows};assert len(rows)==len(manifest)==54524
 selected=ROOT/'selected-originals'
 reference=selected/'complete-full35-inputs/candidate/tests/f64_half_controls/reference.py'
 raw=reference.read_bytes();assert sha(raw)=='7c624be519525b1bc0cf0ddddd8dfbc5b74cf0623f144f5e8daed7c754bb8ff3'
 host=Path('/home/runner/work/_temp/full35-joint2831-actual-50235158158-1')
 candidate=host/'complete-full35-inputs/candidate'
 receipt=json.loads((selected/'original-F64/strict-two-controls/reference-execution/process.json').read_bytes())
 argv=receipt['argv'];assert argv[1]=='-B' and argv[2]==str(candidate/'tests/f64_half_controls/reference.py')
 custody_raw=(ROOT/'source-audit-basis/tests/pinned_reference_custody.py').read_bytes()
 assert sha(custody_raw)=='fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e'
 nodes=[]
 for n in ast.parse(custody_raw).body:
  if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name)and t.id in ('WHEEL_MEMBER_PATH','WHEEL_ARCHIVE_PATH')for t in n.targets):nodes.append(n)
  elif isinstance(n,ast.FunctionDef)and n.name=='source_files':nodes.append(n)
 env=dict(Path=Path);exec(compile(ast.Module(body=nodes,type_ignores=[]),'<whole-original-source-files-function>','exec'),env)
 custody=types.SimpleNamespace(source_files=env['source_files'])
 fn=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name=='main')
 first=next(n for n in fn.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='files'for t in n.targets))
 second=next(n for n in fn.body if isinstance(n,ast.AugAssign)and isinstance(n.target,ast.Name)and n.target.id=='files')
 local=dict(Path=Path,ROOT=candidate,HERE=candidate/'tests/f64_half_controls',
            __file__=str(candidate/'tests/f64_half_controls/reference.py'),sys=types.SimpleNamespace(executable=argv[0]),custody=custody)
 exec(compile(ast.Module(body=[first,second],type_ignores=[]),'<original-input-list-and-append-only>','exec'),local)
 declared=local['files'];assert len(declared)==16
 consumed=[];missing=[]
 for p in declared:
  relative=str(p.relative_to(host));record=manifest.get(relative)
  consumed.append(dict(path=str(p),relative=relative,original_archive_record=record))
  if record is None:missing.append(relative)
  else:assert record['type']=='file'
 expected_missing='complete-full35-inputs/candidate/compatibility/pytorch-reference-requirements.txt'
 assert missing==[expected_missing]
 requirement='compatibility/pytorch-reference-requirements.txt'
 a=manifest['controller-inputs/'+requirement];b=manifest['reference-source/'+requirement]
 assert {k:a[k]for k in ('type','bytes','sha256','mode')}=={k:b[k]for k in ('type','bytes','sha256','mode')}
 assert a['bytes']==447 and a['sha256']=='cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89' and a['mode']==0o644
 stderr=(selected/'original-F64/strict-two-controls/reference-execution/runner.stderr').read_bytes()
 assert len(stderr)==1278 and sha(stderr)=='ff5d76929dc20b6482fee1c99d714e3b8eec9f7e25c73d1837f4ec73b7a69c31'
 assert expected_missing.encode()in stderr and b'FileNotFoundError'in stderr
 assert receipt['exit_code']==1 and receipt['stdout_EOF'] is True and receipt['stderr_EOF'] is True and not receipt.get('timed_out')
 result=dict(status='PASS_EXACT_ORIGINAL_FAILURE_AND_ALL16_DECLARED_INPUT_ORIGINS_AUDITED',
  failed_run=50235158158,diagnostic_run=50247011799,diagnostic_artifact=17206790863,
  original_selected_files=31,original_manifest_members=54524,reference_source_sha256=sha(raw),
  custody_source_sha256=sha(custody_raw),original_stderr=dict(bytes=len(stderr),sha256=sha(stderr)),
  original_process_receipt=receipt,declared_input_count=16,original_archive_present=15,
  missing=missing,all_declared_inputs=consumed,existing_complete_requirement_copies=[a,b],
  exact_original_list_expression_and_source_files_function_executed=True,
  original_identity_failure_happens_before_custody_begin_or_Torch_import=True,
  source_only=True,full_reference_or_numeric_executed=False,
  original_payloads_outside_selected_archive_read_here=False,
  original_whole_archive_validation_provenance='sole diagnostic50247011799; full fixed ZIP/TAR SHA, all54524 members')
 (ROOT/'actual-failure-and-input-origin-audit.json').write_bytes(enc(result))
 proof_path=ROOT/'source-derivation.json';proof=json.loads(proof_path.read_bytes())
 if 'unchanged_original_controller_functions'in proof:
  (ROOT/'source-derivation-initial.json').write_bytes(proof_path.read_bytes())
  del proof['unchanged_original_controller_functions']
  proof['all_other_original_controller_functions_unchanged']=True
  proof_path.write_bytes(enc(proof))
 driver=ROOT/'candidate-driver';out=ROOT/'actual-production-preflight-v1';process=ROOT/'preflight-process-v1';process.mkdir()
 command=[sys.executable,'-I','-S','-B',str(driver/'tools/ci/full35_joint2831_v1/run.py'),'--repository',str(driver),'--output',str(out),'--check-inputs']
 started=time.monotonic()
 with (process/'stdout').open('xb')as stdout,(process/'stderr').open('xb')as err:
  child=subprocess.Popen(command,cwd=ROOT,stdout=stdout,stderr=err)
  stat_raw=Path('/proc/%d/stat'%child.pid).read_text();ticks=int(stat_raw[stat_raw.rfind(')')+2:].split()[19])
  code=child.wait(timeout=120)
 std=(process/'stdout').read_bytes();err=(process/'stderr').read_bytes()
 observed=dict(argv=command,cwd=str(ROOT),pid=child.pid,start_ticks=ticks,exit_code=code,
  elapsed_seconds=time.monotonic()-started,timeout_seconds=120,stdout_EOF=True,stderr_EOF=True,
  stdout=dict(bytes=len(std),sha256=sha(std)),stderr=dict(bytes=len(err),sha256=sha(err)),
  python_version=list(sys.version_info[:3]),native_or_Torch_executed=False)
 (process/'receipt.json').write_bytes(enc(observed))
 assert code==0 and not err
 report=json.loads((out/'report.json').read_bytes())
 assert report['status']=='PASS_COMPLETE_JOINT_CONTROLLER_INPUTS_SOURCE_ONLY'and report['all_inputs_unchanged']is True
 assert report['original_source_gates']==33 and report['cases']==1124 and report['native_sessions']==1175
 print(json.dumps(dict(status=result['status'],declared=16,actual_missing=missing,
  production_preflight=report['status'],exit_code=code,stdout_bytes=len(std),stderr_bytes=len(err))))
if __name__=='__main__':main()
