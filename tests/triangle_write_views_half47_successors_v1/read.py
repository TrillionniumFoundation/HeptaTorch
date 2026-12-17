#!/usr/bin/env python3
"""Invoke the whole original Half47 pure gate and preserve an unchanged failure."""
import argparse,hashlib,importlib.util,json,stat,sys,traceback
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
    context=entry.install(a.admission_config)
    binding_path=context.repository/'tests/current_runtime_original35/binding.py'
    fixed=base.module(base.read(binding_path,BINDING_SHA),binding_path,'half47_original_input_reader')
    inputs=fixed.Inputs();build=context.profile.build_directory;build_sha=base.sha(base.read(build/'build.json'))
    context.profile.admit_build(build,inputs.bind,build_sha)
    reader=context.reader()
    raw=base.read(context.repository/'tests/current_runtime_half_readback.py',entry.PINS['tests/current_runtime_half_readback.py'])
    base.need(base.function_span(raw,'qualify_half47')==
              base.function_span(context.outputs['exact2350-half-reader.py'],'qualify_half47'),
              'whole original numerical Owner status and census comparator unchanged')
    result=dict(schema='heptatorch.exact2350.explicit-ten-successor-half47.pure.v1',
        status='RUNNING',original_report=pin(native/'report.json'),original_status=original['status'],
        original_failures=original['failures'],base_original_comparator_whole_source_unchanged=True,
        explicit_successor_derivation=context.ten_source_proof,explicit_ten_successor_contract_used=True,
        original_inventory=before,complete_original_files=len(before),complete_original_bytes=sum(x['bytes'] for x in before.values()),
        all_existing_original_raw_files_read_in_full=True,native_executed=False,Torch_executed=False,
        separate_original_GATE_result_modified=False,old151_expected_partition_reused=False,original_evidence_modified=False,
        complete_scope_Owner_and_numerical_replay_passed=False)
    try:
        proof=reader.qualify_half47(original,context.repository,build,build_sha,native,
            a.reader_directory.resolve(strict=True),a.reference_directory.resolve(strict=True),inputs,
            a.execution.resolve(strict=True))
        family_proof=context.fe_family.replay_entry_family(native,inputs)
        inputs.recheck()
        result["complete_actual_family_zero_replay"]=family_proof
        result.update(status='PASS_COMPLETE_EXPLICIT_TEN_SUCCESSOR_HALF47_PURE_GATE',qualification=proof,
            complete_scope_Owner_and_numerical_replay_passed=True)
    except BaseException as error:
        result.update(status='OPEN_EXPLICIT_TEN_SUCCESSOR_HALF47_PURE_GATE',error_type=type(error).__name__,
            error=str(error),traceback=traceback.format_exc())
    inputs.recheck()
    base.need(inventory(native)==before,'all complete original evidence unchanged after original gate attempt')
    result['complete_bound_inputs']=inputs.records
    result['all_complete_original_inputs_unchanged']=True
    with (out/'report.json').open('xb') as stream:stream.write(image.json_bytes(result))
    print(json.dumps({k:result.get(k) for k in ('status','original_status','complete_original_files','complete_original_bytes','error')}),flush=True)
    return 0 if result['status'].startswith('PASS_') else 1
if __name__=='__main__':raise SystemExit(main())
