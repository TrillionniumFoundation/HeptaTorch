"""Explicit successors for old opcode refusals; no native execution or value computation.

The caller first derives current build admission, then calls apply for each file.
Only the listed control functions may change. Their original complete bytes must
still match the frozen fragment; metadata changes elsewhere are permitted.
"""
import ast
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
CONTRACT_PATH=HERE/'registered-refusal-contract.json'
sha=lambda raw:hashlib.sha256(raw).hexdigest()


def require(value,message):
    if not value:
        raise ValueError(message)


def functions(raw):
    lines=raw.splitlines(keepends=True)
    result={}
    for node in ast.parse(raw).body:
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            require(node.name not in result,'unique top-level definition: '+node.name)
            result[node.name]=b''.join(lines[node.lineno-1:node.end_lineno])
    return result


def contract():
    raw=CONTRACT_PATH.read_bytes()
    result=json.loads(raw)
    require(result['schema']=='heptatorch.canonical933.explicit-registered-opcode-refusal-successors.v1'
        and result['files_count']==len(result['files'])==15
        and result['replacement_sites']==sum(len(row['replacements']) for row in result['files'].values())==31,
        'complete frozen refusal-successor contract')
    return raw,result


def apply(relative,source_bytes):
    require(type(source_bytes) is bytes,'source bytes supplied by actual metadata derivation')
    relative=Path(relative).as_posix()
    raw,policy=contract()
    selected=policy['files'].get(relative)
    proof=dict(schema='heptatorch.canonical933.semantic-control-derivation.v1',
        status='SOURCE_DERIVATION_ONLY_NATIVE_NOT_RUN',path=relative,
        metadata_derived_input_sha256=sha(source_bytes),contract_sha256=sha(raw),
        original_wire_requests_changed=False,original_numeric_cases_changed=False,
        original_numeric_expected_values_changed=False,original_rollback_predicates_changed=False,
        original_resource_mapping_or_EOF_predicates_changed=False,native_execution_performed=False)
    if selected is None:
        return source_bytes,dict(proof,applied=False,derived_sha256=sha(source_bytes),
                                 affected_functions=[],unique_replacement_sites=[],whole_file_inverse_exact=True)
    prior=functions(source_bytes)
    for name,pin in selected['functions'].items():
        require(name in prior and len(prior[name])==pin['original_bytes']
            and sha(prior[name])==pin['original_sha256'],
            'metadata derivation must preserve complete original numerical/control fragment: '+relative+':'+name)
    candidate=source_bytes
    for replacement in selected['replacements']:
        before,after=replacement['before'].encode(),replacement['after'].encode()
        require(before!=after and candidate.count(before)==1 and before in prior[replacement['function']],
                'exact unique original control anchor: '+relative)
        require(after not in candidate,'new explicit successor anchor must not preexist')
        candidate=candidate.replace(before,after,1)
    restored=candidate
    for replacement in reversed(selected['replacements']):
        before,after=replacement['before'].encode(),replacement['after'].encode()
        require(restored.count(after)==1,'unique inverse control anchor')
        restored=restored.replace(after,before,1)
    require(restored==source_bytes,'whole-file inverse after metadata derivation')
    after=functions(candidate)
    require(list(prior)==list(after),'all original top-level definitions and order retained')
    changed=[name for name in prior if prior[name]!=after[name]]
    require(set(changed)==set(selected['functions']),'only declared original control functions change')
    for name in changed:
        expected=prior[name]
        for replacement in selected['replacements']:
            if replacement['function']==name:
                expected=expected.replace(replacement['before'].encode(),replacement['after'].encode(),1)
        require(expected==after[name],'no unlisted function-body changes')
    compile(candidate,relative,'exec')
    return candidate,dict(proof,applied=True,original_repository_file_sha256=selected['original_file_sha256'],
        original_repository_file_bytes=selected['original_file_bytes'],derived_sha256=sha(candidate),
        affected_functions=changed,unique_replacement_sites=selected['replacements'],
        original_fragment_identity=selected['functions'],whole_file_inverse_exact=True,
        source_body_comparison={name:dict(before_sha256=sha(prior[name]),after_sha256=sha(after[name]),
            changed=name in changed) for name in prior},new_status_policy='registered_convolution_argument_admission',
        old_unknown_opcode_status4_claim_preserved=False,old_request_bytes_preserved=True,
        original_control_slot_count_changed=False,new_native_frames_added=0)


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repository',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    require(not args.output.exists(),'fresh derivation only')
    args.output.mkdir(parents=True)
    _,policy=contract();proofs=[]
    for relative in policy['files']:
        value,proof=apply(relative,(args.repository/relative).read_bytes())
        path=args.output/relative;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(value)
        proofs.append(proof)
    report=dict(status='SOURCE_DERIVATION_ONLY_NATIVE_NOT_RUN',files=proofs,
        files_count=len(proofs),replacement_sites=sum(len(p['unique_replacement_sites']) for p in proofs),
        native_execution_performed=False,full_project_status='HOLD')
    (args.output/'derivation.json').write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:report[key] for key in ('status','files_count','replacement_sites')}))


if __name__=='__main__':
    main()
