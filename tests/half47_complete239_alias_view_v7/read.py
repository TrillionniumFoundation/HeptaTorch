#!/usr/bin/env python3
"""Invoke the whole original Half47 pure gate and preserve an unchanged failure."""
import sys
process_attempts=[]
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty') or event.startswith(('os.exec','os.spawn')):
        process_attempts.append(event);raise RuntimeError('no process in complete Half47 sqrt2 pure replay')
    if event=='import' and args and (args[0]=='torch' or args[0].startswith('torch.')):raise RuntimeError('no Torch in Half47 sqrt2 pure replay')
sys.addaudithook(audit)
import argparse,hashlib,importlib.util,json,stat,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import entry
base,image=entry.base,entry.image
BINDING_SHA='29d25567c08e309c25d96d56f4476e3842ceda164c9647eb5c9397a04fad181a'
def pin(path):
    p=Path(path);a=p.lstat();base.need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'whole ordinary single-link file')
    sha=hashlib.sha256();size=0
    with p.open('rb') as stream:
        while block:=stream.read(1<<20):sha.update(block);size+=len(block)
    b=p.lstat()
    base.need(size==a.st_size and all(getattr(a,k)==getattr(b,k) for k in
        ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'complete stable physical file')
    return dict(bytes=size,sha256=sha.hexdigest(),mode=stat.S_IMODE(a.st_mode))
def inventory(root):
    rows={}
    for p in sorted(root.rglob('*')):
        base.need(not p.is_symlink() and (p.is_file() or p.is_dir()),'ordinary complete evidence tree')
        if p.is_file():rows[p.relative_to(root).as_posix()]=pin(p)
    return rows
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for name in ('admission-config','native','reader-directory','reference-directory','execution','output'):
        p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    base.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'all original pure assertions enabled')
    native=a.native.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    before=inventory(native);original=json.loads((native/'report.json').read_bytes())
    context=entry.install(a.admission_config,replay_reference=True)
    binding_path=context.repository/'tests/current_runtime_original35/binding.py'
    fixed=base.module(base.read(binding_path,BINDING_SHA),binding_path,'half47_original_input_reader')
    inputs=fixed.Inputs();build=context.profile.build_directory;build_sha=base.sha(base.read(build/'build.json'))
    context.profile.admit_build(build,inputs.bind,build_sha)
    reader=context.reader()
    raw=base.read(context.repository/'tests/current_runtime_half_readback.py',entry.PINS['tests/current_runtime_half_readback.py'])
    actual_reader,comparator_inverse=entry.derive_reader(raw)
    base.need(actual_reader==context.outputs['exact2662-half-reader.py'],
              'whole original comparator inverse and explicit two sqrt dispatch/census additions')
    result=dict(schema='heptatorch.exact2662.original-half47.pure-attempt.v1',
        status='RUNNING',original_report=pin(native/'report.json'),original_status=original['status'],
        original_failures=original['failures'],original_comparator_whole_source_unchanged=False,explicit_two_sqrt_dispatch_and_census=True,explicit_eight_alias_view_dispatch_and_census=True,
        complete_original_comparator_inverse=comparator_inverse,
        original_inventory=before,complete_original_files=len(before),complete_original_bytes=sum(x['bytes'] for x in before.values()),
        all_existing_original_raw_files_read_in_full=True,native_executed=False,Torch_executed=False,
        original_qualification_predicates_relaxed=False,original_evidence_modified=False,
        original_complete_owner_and_numerical_replay_passed=False)
    try:
        proof=reader.qualify_half47(original,context.repository,build,build_sha,native,
            a.reader_directory.resolve(strict=True),a.reference_directory.resolve(strict=True),inputs,
            a.execution.resolve(strict=True))
        inputs.recheck()
        result.update(status='PASS_COMPLETE_ORIGINAL_HALF47_WITH_SQRT2_AND_ALIAS_VIEW8_PURE_GATE',qualification=proof,
            original_complete_owner_and_numerical_replay_passed=True)
    except BaseException as error:
        result.update(status='OPEN_UNCHANGED_ORIGINAL_HALF47_PURE_GATE',error_type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc())
    inputs.recheck()
    base.need(inventory(native)==before,'all complete original evidence unchanged after original gate attempt')
    result['complete_bound_inputs']=inputs.records
    result['all_complete_original_inputs_unchanged']=True
    base.need(not process_attempts and 'torch' not in sys.modules,'zero process and Torch throughout actual complete pure replay')
    result['process_launch_attempts']=process_attempts
    with (out/'report.json').open('xb') as stream:stream.write(image.json_bytes(result))
    print(json.dumps({k:result.get(k) for k in ('status','original_status','complete_original_files','complete_original_bytes','error')}),flush=True)
    return 0 if result['status'].startswith('PASS_') else 1
if __name__=='__main__':raise SystemExit(main())
