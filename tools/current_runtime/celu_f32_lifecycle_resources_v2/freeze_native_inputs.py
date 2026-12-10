#!/usr/bin/env python3
"""Freeze the complete native observer and pure reader; leave all observed inputs unchanged."""
import difflib,hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def write(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def module(name):
    path=HERE/(name+'.py');spec=importlib.util.spec_from_file_location('celu_native_freeze_'+name,path)
    value=importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),value.__dict__)
    return value
def offsets(lines):
    result=[0]
    for row in lines:result.append(result[-1]+len(row))
    return result
def main():
    raw=(HERE/'reference-input-contract.json').read_bytes()
    assert sha(raw)=='6e9f9ea71f501901ce221fe84e63f17e98f5fa0746df63607326b2d307cbf15d'
    reference=json.loads(raw)
    for name,digest in reference['local_inputs'].items():assert sha((HERE/name).read_bytes())==digest
    rows={}
    for name in ('qualify.py','read_record.py','project.py','frozen_reference.py'):
        old=(HERE/'templates'/name).read_bytes();new=(HERE/name).read_bytes()
        before,after=old.splitlines(keepends=True),new.splitlines(keepends=True)
        bp,ap=offsets(before),offsets(after);changes=[]
        for tag,a,b,c,d in difflib.SequenceMatcher(None,before,after,autojunk=False).get_opcodes():
            if tag!='equal':changes.append(dict(old_start=bp[a],old_end=bp[b],new_start=ap[c],new_end=ap[d],old_hex=old[bp[a]:bp[b]].hex(),new_hex=new[ap[c]:ap[d]].hex()))
        rows[name]=dict(template='templates/'+name,original_repository_path='tools/current_runtime/gelu_f32_qualification_v1/'+name,original_sha256=sha(old),original_bytes=len(old),derived_sha256=sha(new),derived_bytes=len(new),changes=changes)
    write(HERE/'native-framework-derivation.json',dict(schema='heptatorch.celu-lifecycle-resources.native-framework-inverse.v1',files=rows,native_execution_performed=False,original_1612_modified=False,
        explicit_changes=['Separate86+4 denominator; original1612 remains unchanged','Preserved original lifecycle/numeric/metadata/fullOwner/OS predicates','Raw64 alpha instead of approximation enum','Whole frozen reference, result and counters equality','All five child streams, every Owner and complete custody; externally fixed actual ELF']))
    common,framework=module('common'),module('native_framework_controls')
    _,inverse=framework.verify(HERE)
    write(HERE/'oracle-contract.json',dict(schema='heptatorch.celu-lifecycle-resources.strict-comparison.v1',comparison=reference['comparison'],lifecycle_cases=86,resource_cases=4,successful_lifecycle_backwards=92,
        actual_native_ELF_required=True,both_actual_cold_builds_required=True,complete_source_inverse_to_original800_required=True,original_1612_unchanged=True,original_1612_reexecuted=False,standalone_direct_gradient_metadata_native_claimed=False,
        all_physical_owners_requests_and_responses_purely_replayed=True,source_or_math_model_pass_transferred_to_native=False))
    files={str(p.relative_to(HERE)):sha(p.read_bytes()) for p in sorted(HERE.rglob('*')) if p.is_file()}
    assert 'input-contract.json' not in files and 'source-contract.json' not in files
    contract=dict(schema='heptatorch.celu-lifecycle-resources.premeasurement-inputs.v1',local_inputs=files,shared_sources=common.FIXED,lifecycle_cases=86,resource_reference_cases=4,
        lifecycle_specifications_sha256=reference['lifecycle_specifications_sha256'],alpha_words=reference['alpha_words'],fixture_input_raw_F32_word=reference['fixture_input_raw_F32_word'],oracle_python=reference['oracle_python'],oracle_lock=reference['oracle_lock'],
        frozen_reference_record_sha256=sha((HERE/'reference-record.json').read_bytes()),reference_input_contract_sha256=sha(raw),comparison=reference['comparison'],successful_lifecycle_backwards=92,old_1612_reexecuted=False,original_1612_unchanged=True,
        source_only=True,native_executed=False,candidate_source_binding_required=True,actual_complete_cold_pair_required=True,external_exact_native_SHA_required=True)
    common.validate_specifications(module('controls'),contract)
    write(HERE/'input-contract.json',contract)
    print(json.dumps(dict(status='FROZEN_NATIVE_OBSERVER_SOURCE_ONLY',local_inputs=len(files),input_contract_sha256=sha((HERE/'input-contract.json').read_bytes()),producer_sha256=sha((HERE/'qualify.py').read_bytes()),reader_sha256=sha((HERE/'read_record.py').read_bytes()),native_inverse_files=len(inverse['files']),lifecycle_cases=86,resource_cases=4,native_executed=False),sort_keys=True),flush=True)
if __name__=='__main__':main()
