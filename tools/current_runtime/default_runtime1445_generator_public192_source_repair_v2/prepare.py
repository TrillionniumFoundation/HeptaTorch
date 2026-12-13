#!/usr/bin/env python3
"""Copy completed206; repair two source admissions without executing original numerical gates."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import traceback
import types
import zlib

HERE=Path(__file__).resolve().parent


def need(value,message):
    if not value:raise ValueError('Generator/public192 exact source preparation: '+message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()


def module(path,raw,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__)
    return m


def preserved_capsule(encoded_raw,row):
    compressed=base64.b64decode(encoded_raw,validate=True)
    need(len(compressed)==row['compressed_bytes']and sha(compressed)==row['compressed_sha256'],
         'complete immutable failure capsule transport')
    decoder=zlib.decompressobj()
    raw=decoder.decompress(compressed,row['original_bytes']+1)
    need(decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data
         and len(raw)==row['original_bytes']and sha(raw)==row['original_sha256'],
         'bounded full failure capsule decompression, no missing or trailing bytes')
    return raw


def run(contract_path,expected_contract):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize and sys.version_info[:2]==(3,12),'unchanged isolated Python3.12')
    contract_raw=Path(contract_path).read_bytes()
    need(sha(contract_raw)==expected_contract,'whole explicit source contract')
    c=json.loads(contract_raw)
    need(c['schema']=='heptatorch.default1445.generator-public192-source-contract.v2'
         and HERE==Path(c['directory']),'isolated exact source namespace')
    # Reuse the original bounded physical reader/copy implementation verbatim.
    origin=HERE/'origin/prepare-build-identity.py';raw=origin.read_bytes()
    need(sha(raw)==c['local_inputs']['origin/prepare-build-identity.py']['sha256'],
         'the unchanged complete bounded physical-copy module')
    original_copy=module(origin,raw,'generator_repair_original_bounded_copy')
    files=original_copy.Files();save=original_copy.save
    files.bind(contract_path,expected_contract)
    for name,row in c['local_inputs'].items():files.expect(HERE/name,row)
    need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}
         ==set(c['local_inputs'])|{'source-contract.json'},'complete sealed local source/evidence census')
    output,original,destination=map(Path,(c['output'],c['predecessor_root'],c['successor_root']))
    need(not output.exists()and not destination.exists()and original!=destination,
         'fresh independent output and complete-copy directories')
    output.mkdir(mode=0o700);start=time.monotonic()
    try:
        p=module(HERE/'project.py',files.bind(HERE/'project.py'),'generator_repair_project')
        rewrite=module(HERE/'origin/rewrite.py',files.bind(HERE/'origin/rewrite.py'),'generator_repair_original_rewrite')
        original206=module(HERE/'origin/prepare206.py',files.bind(HERE/'origin/prepare206.py'),'generator_repair_original206')
        evidence=module(HERE/'evidence.py',files.bind(HERE/'evidence.py'),'generator_repair_actual_evidence')
        controls=module(HERE/'source_controls.py',files.bind(HERE/'source_controls.py'),'generator_repair_source_controls')
        derivation=json.loads(files.bind(HERE/'derivation.json'))
        prior=c['failed_source_preparation']
        files.expect(prior['source_contract']['path'],
            {key:prior['source_contract'][key]for key in ('bytes','sha256','mode')})
        prior_contract_raw=files.bind(prior['source_contract']['path'],prior['source_contract']['sha256'])
        need(len(prior_contract_raw)==prior['source_contract']['bytes'],'whole frozen failed SOURCE contract')
        prior_contract=json.loads(prior_contract_raw);prior_root=Path(prior_contract['directory'])
        need(prior_contract['directory']==prior['directory']and len(prior_contract['local_inputs'])==23,
            'complete unchanged failed SOURCE namespace')
        for name,row in prior_contract['local_inputs'].items():files.expect(prior_root/name,row)
        need({p.relative_to(prior_root).as_posix()for p in prior_root.rglob('*')if p.is_file()}
            ==set(prior_contract['local_inputs'])|{'source-contract.json'},'all original24 frozen files retained')
        prior_failure=prior['failure_file'];files.expect(prior_failure['path'],
            {key:prior_failure[key]for key in ('bytes','sha256','mode')})
        failure_record=json.loads(files.bind(prior_failure['path'],prior_failure['sha256']))
        need(failure_record['status']=='FAIL'and failure_record['input_files']==14593
            and failure_record['partial_source_preparation_qualified']is False
            and failure_record['native_executed']is failure_record['Torch_executed']is False,
            'retain11627 actual failed physical source record without promotion')
        successor=json.loads(files.bind(HERE/'successor-derivation.json'))
        for name in ('prepare.py','source_controller.py'):
            row=successor['modules'][name]
            before=files.bind(prior_root/name,row['before_sha256']);after=files.bind(HERE/name,row['after_sha256'])
            changed,stage=rewrite.derive(before,row['edits'],row['changed_definitions'])
            need(before.decode()==row['before_complete_text']and after.decode()==row['after_complete_text']
                and changed==after and stage==row['complete_stage'],'complete failed/current module forward and inverse')
        master_row=c['actual_post206_report'];master_raw=files.bind(master_row['path'],master_row['sha256'])
        need(len(master_raw)==master_row['bytes'],'complete actual six-stage physical report')
        master,master_proof=evidence.completed_post206(files.bind(HERE/'evidence/actual10c63-authority.json'),
            master_raw,c['actual_post206_request'],original)
        failed_row=c['failed_original33_report'];failed_raw=files.bind(failed_row['path'],failed_row['sha256'])
        need(len(failed_raw)==failed_row['bytes'],'complete actual failed33 physical report')
        failure_capsule=preserved_capsule(files.bind(HERE/c['failed_capsule_transport']['relative']),c['failed_capsule_transport'])
        failed,failed_proof=evidence.failed_original33(failure_capsule,
            failed_raw,c['failed_original33_request'])
        history=module(HERE/'historical_inputs.py',files.bind(HERE/'historical_inputs.py'),
            'generator_repair_historical_input_projection')
        history_proof=history.recheck(files,evidence,module,save,HERE,output,c,master,failed,rewrite)
        manifest_row=c['original749_manifest']
        manifest_raw=files.bind(manifest_row['path'],manifest_row['sha256'])
        need(len(manifest_raw)==manifest_row['bytes'],'complete prior fixed source-union manifest')
        fixed=json.loads(manifest_raw)
        need(len(fixed['fixed_inputs'])==749 and len(fixed['fixed_input_groups']['original646'])==646,
             'the entire original749 source union and original646 group')
        for path,row in fixed['fixed_inputs'].items():files.expect(path,row)
        before={name:files.bind(original/name,row['before_sha256'])for name,row in c['changed_files'].items()}
        need(set(before)==p.PATCHED,'only the eleven explicit old files enter the transformation')
        owner_row=c['actual_owners'];owner=files.bind(owner_row['path'],owner_row['sha256'])
        need(len(owner)==owner_row['bytes'],'whole actual owners support')
        witness=files.bind(original/'candidate/tests/current_runtime_generator_binding.json',p.WITNESS)
        owner_inverse=files.bind(HERE/'owners-source-inverse.json',p.OWNER_INVERSE)
        arguments=[before['candidate/'+p.GENERATOR],before['candidate/'+p.PREFLIGHT],owner_inverse,witness,owner,
            files.bind(original/'candidate/tools/current_runtime/build.py',p.OLD_BUILDER),
            files.bind(c['actual_builder']['path'],p.ACTUAL_BUILDER),
            files.bind(original/'candidate/tests/current_runtime_public_f64_logical192.py',p.PUBLIC192)]
        generator,stage,preflight=p.derive(*arguments,derivation,rewrite)
        need(generator==files.bind(HERE/'generator.template.py')and preflight==files.bind(HERE/'preflight.template.py'),
             'whole exact declared source successors')
        replacements=p.metadata(before,generator,stage,preflight,owner_inverse,original,destination)
        for name,raw in replacements.items():
            row=c['changed_files'][name]
            need(len(before[name])==row['before_bytes']and len(raw)==row['after_bytes']
                 and sha(raw)==row['after_sha256'],'all eleven entire predicted metadata/source outputs')
        source_controls=controls.static(p,arguments,derivation,rewrite,before,original,destination)
        save(output/'source-controls.json',encoded(source_controls))
        base=json.loads(before['preparation.json']);records=json.loads(before['derivations.json'])
        originals={name:files.bind(original/'original'/name,pin)for name,pin in base['original_files_sha256'].items()}
        current={name:files.bind(original/'candidate'/name,
                    records['files'][name]['derived_sha256']if name in records['files']else base['derived_files_sha256'][name])
                 for name in base['original_files_sha256']}
        original206.verify_derivations(originals,current,records)
        need(len(originals)==len(current)==206,'all original205 plus declared constructor source')
        # No semantic or numerical source is rewritten merely because it contains a similar hash.
        generator_dependents={name:raw.count(p.OLD_GENERATOR.encode())for name,raw in current.items()
                              if p.OLD_GENERATOR.encode()in raw}
        need(generator_dependents=={},'no undeclared current206 Generator implementation hash dependency')
        census=original_copy.tree(original,files)
        need(p.ADDED not in census['files'],'the explicit owners helper does not replace any existing file')
        original_copy.clone(original,destination,census,replacements,files)
        save(destination/p.ADDED,owner_inverse);os.chmod(destination/p.ADDED,0o600)
        copied=original_copy.tree(destination,files)
        need(copied['directories']==census['directories']and copied['files'].keys()==census['files'].keys()|{p.ADDED},
             'all original physical files and directories plus exactly one new helper')
        for name,row in census['files'].items():
            expected=dict(row)
            if name in replacements:
                raw=replacements[name];expected.update(bytes=len(raw),sha256=sha(raw),
                    git_blob_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())
            need(copied['files'][name]==expected,'entire copied bytes/mode/census differ only as declared '+name)
        need(copied['files'][p.ADDED]==dict(bytes=len(owner_inverse),sha256=sha(owner_inverse),mode=0o600,
             git_blob_sha1=hashlib.sha1(b'blob '+str(len(owner_inverse)).encode()+b'\0'+owner_inverse).hexdigest()),
             'the one independent owners-source helper has its exact bytes and mode')
        new_base=json.loads(replacements['preparation.json'])
        new_derived={name:files.bind(destination/'candidate'/name,pin)for name,pin in new_base['derived_files_sha256'].items()}
        original206.verify_derivations(originals,new_derived,json.loads(replacements['derivations.json']))
        validation=json.loads(replacements['fixture-inputs.json'])
        need(validation['candidate']==str(destination/'candidate')and len(validation['files'])==2829,
             'the complete new physical2829 validation root')
        for name,row in validation['files'].items():
            actual=copied['files']['candidate/validation/'+name]
            need(all(actual[k]==row[k]for k in ('bytes','sha256','mode','git_blob_sha1')),
                 'all2829 full validation bytes, mode, SHA256 and Git SHA')
        physical=json.loads(replacements['unique-reference-preparation.json'])
        need(len(physical['physical_copies'])==12570 and physical['bytes']==961022970,
             'entire unchanged12570 fixed reference denominator')
        for row in physical['physical_copies']:
            name=Path(row['destination_path']).relative_to(destination).as_posix();actual=copied['files'][name]
            need(all(actual[k]==row[k]for k in ('bytes','sha256','mode')),
                 'every exact independently copied physical reference file')
        # Full original build-reader predicates remain intact on both genuine cold builds.
        reader_path=destination/'candidate/tools/current_runtime/qualification.py'
        reader=module(reader_path,files.bind(reader_path,c['qualification_sha256']),'generator_repair_actual_build_reader')
        builds=[]
        for row in c['cold_builds']:
            built=reader.admit_build(row['directory'],files.bind,row['build_sha256'])
            need(built['source_sha256']==p.SOURCE and built['native_sha256']==p.IMAGE and built['functions']==1445
                 and len(built['units'])==28 and len(built['processes'])==29,'each complete actual28-object reader')
            builds.append(dict(directory=row['directory'],build_sha256=row['build_sha256'],native_sha256=built['native_sha256'],
                object_count=len(built['units']),compiler_or_linker_executed=False))
        old_generator=module(destination/'candidate'/p.GENERATOR,arguments[0],'generator_repair_previous_exact_source')
        try:old_generator.current_source(destination/'candidate',files)
        except ValueError as error:
            need(str(error)=='changed pinned support unit: owners','the exact old actual-source refusal is reproduced')
            old_refusal=dict(status='REJECTED',exception_type='ValueError',message=str(error),old_builder_unchanged=True)
        else:raise AssertionError('old historical builder unexpectedly accepted the actual owners support')
        candidate_generator=module(destination/'candidate'/p.GENERATOR,generator,'generator_repair_current_exact_source')
        historical,historical_proof=candidate_generator.parent_source_files(destination/'candidate',files)
        need(len(historical)==17 and historical_proof['parent_functions']==712 and historical_proof['parent_units']==15
             and historical_proof['unchanged_parent_bodies']==683 and historical_proof['all11_generator_bodies_byte_exact']is True
             and historical_proof['actual_owners_source_or_object_substituted']is False
             and historical_proof['historical_runtime_PASS_transferred']is False,
             'all original historical712 source obligations and actual eleven Generator bodies')
        source_only=output/'historical-source-only';source_only.mkdir(mode=0o700)
        for name,raw in historical.items():
            target=source_only/name;target.parent.mkdir(parents=True,exist_ok=True);save(target,raw)
        save(output/'historical-source-proof.json',encoded(historical_proof))
        context=controls.context_entry(destination/'candidate',files,arguments[1],preflight,arguments[7])
        save(output/'public192-entry-controls.json',encoded(context))
        need(original_copy.tree(original,files)==census,'every frozen predecessor file and mode remains unchanged')
        need(original_copy.tree(destination,files)==copied,'every copied source and fixed-reference file remains unchanged')
        files.recheck()
        inventory=encoded(files.records);save(output/'input-inventory.json',inventory)
        save(output/'predecessor-tree.json',encoded(census));save(output/'successor-tree.json',encoded(copied))
        result=dict(status='PASS_EXPLICIT_GENERATOR_AND_PUBLIC192_COMPLETE206_SOURCE_REPAIR_ONLY',
            source_sha256=p.SOURCE,native_sha256=p.IMAGE,functions=1445,units=28,
            predecessor_root=str(original),prepared=str(destination),source_contract_sha256=expected_contract,
            base_preparation_sha256=sha(replacements['preparation.json']),
            prior_completed_post206=master_proof,original33_failure=failed_proof,
            historical_input_projection=history_proof,failed_SOURCE11627_preserved=True,
            failed_SOURCE11627_authority_external_git=c['failed_source_preparation']['actual_authority']['git_blob'],
            changed_files=c['changed_files'],added_source_helper=dict(path=p.ADDED,bytes=len(owner_inverse),sha256=sha(owner_inverse)),
            actual_cold_readers=builds,original_generator_refusal=old_refusal,
            static_source_refusals=source_controls['refusal_count'],public192_guard_refusals=context['guard_refusal_count'],
            original33_unentered_context_marker_retained=True,public192_actual_body_and_finally_verified=True,
            actual_generator_source_and_historical712_inverse_verified=True,
            original_source_files=206,whole_original_source_inverses=206,derived_source_records=54,unchanged_original_sources=152,
            original_groups=35,original_cases=16365,F64_cases=1124,F64_sessions=1175,
            fixed_validation_files=2829,fixed_validation_bytes=708963896,unique_reference_files=12570,
            unique_reference_bytes=961022970,original749_fixed_inputs=749,original646_fixed_inputs=646,
            copied_files=copied['file_count'],copied_bytes=copied['total_bytes'],input_files=len(files.records),
            input_inventory_sha256=sha(inventory),source_controls_report_sha256=sha(encoded(source_controls)),
            public192_controls_report_sha256=sha(encoded(context)),historical_source_proof_sha256=sha(encoded(historical_proof)),
            elapsed_seconds=time.monotonic()-start,original33_full_preflight_executed=False,
            native_executed=False,Torch_executed=False,compiler_executed=False,linker_executed=False,
            complete206_generator_reexecuted=False,old_source_or_failure_rewritten=False,
            original_stage_order_or_numerical_assertions_modified=False,default_entry_modified=False,
            numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
        raw=encoded(result);save(output/'report.json',raw);print(raw.decode(),end='',flush=True)
    except BaseException:
        save(output/'failure.json',encoded(dict(status='FAIL',traceback=traceback.format_exc(),elapsed_seconds=time.monotonic()-start,
            input_files=len(files.records),partial_source_preparation_qualified=False,automatic_retry=False,
            native_executed=False,Torch_executed=False)))
        raise


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--expected-contract-sha256',required=True)
    args=parser.parse_args();run(HERE/'source-contract.json',args.expected_contract_sha256)
