#!/usr/bin/env python3
"""Read every unchanged supplemental reference and its complete executed source manifest."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def read(bind, directory, controls, contract):
    record=json.loads(bind(HERE/'reference-record.json',contract['frozen_reference_record_sha256']))
    assert record['schema']=='heptatorch.celu-lifecycle-resources.frozen-reference-record.v1'
    directory=Path(directory).resolve(strict=True)
    report=json.loads(bind(directory/'report.json',record['report_sha256']))
    terminal=json.loads(bind(directory.parent/'authoritative-terminal.json',record['authoritative_terminal_sha256']))
    assert terminal['job_id']==record['job_id'] and terminal['state']=='succeeded' and terminal['exit_code']==0
    assert terminal['output_complete'] is terminal['output_durable'] is terminal['terminal_publication_confirmed'] is True
    assert terminal['timed_out'] is terminal['cancelled'] is False
    assert all(v is True for v in terminal['log_synced'].values())
    assert all(v is False for v in terminal['log_truncated'].values())
    assert all(v is None for v in terminal['log_errors'].values())
    chain=json.loads(bind(directory.parent/'chain.json',record['chain_sha256']))
    assert chain['status']=='PASS_SOURCE_AND_REFERENCE_ONLY' and chain['native_execution_performed'] is False
    assert chain['reference_report_sha256']==record['report_sha256']
    assert [row['name'] for row in chain['processes']]==['binding-correction','source-controls','reference-only']
    assert all(row['exit_code']==0 and row['native_execution_performed'] is False for row in chain['processes'])
    assert report['status']=='PASS_REFERENCE_ONLY_86_LIFETIMES_AND_FOUR_RESOURCE_RECOVERIES'
    assert report['schema']=='heptatorch.celu-lifecycle-resources.reference.v1'
    assert report['reference_contract_sha256']==record['reference_contract_sha256']==chain['source_contract_sha256']
    assert report['checker_sha256']==chain['checker_sha256']==record['checker_sha256']
    assert report['lifecycle_cases']==86 and report['successful_lifecycle_backwards']==92 and report['resource_reference_cases']==4
    assert report['observed_saved_version_refusals']==20 and report['observed_saved_free_refusals']==10
    assert report['alpha_words']==[0x3ff0000000000000,0x3fe0000000000000]
    assert report['fixture_input_raw_F32_word']==0xbf000000
    assert report['original_celu_1612_unchanged'] is report['all_inputs_unchanged'] is report['exact_raw_F32_words'] is True
    assert report['old_1612_reexecuted'] is report['native_executed'] is report['compiler_executed'] is report['real_OOM_executed'] is False
    assert report['mkldnn_enabled'] is report['native_numerical_qualification'] is False
    assert report['original_celu_input_contract_sha256']=='209f0f21ebf8b17cde0406ca23703ef9047403dad087e3f438fc9bc6a32d89a2'
    custody=report['reference_custody']
    assert custody['installed_before_members']==custody['installed_after_members']==12567
    assert len(custody['original_eleven_checks'])==11 and all(v is True for v in custody['original_eleven_checks'].values())
    reference_contract=json.loads(bind(HERE/'reference-input-contract.json',record['reference_contract_sha256']))
    assert reference_contract['local_inputs']['reference_only.py']==record['checker_sha256']
    manifest=json.loads(bind(directory/'source-input-manifest.json',report['source_input_manifest_sha256']))
    for spelling,row in manifest.items():
        relative=Path(row['snapshot'])
        assert not relative.is_absolute() and '..' not in relative.parts
        frozen=bind(directory/relative,row['sha256'])
        current=bind(Path(spelling),row['sha256'])
        assert current==frozen and len(current)==row['bytes']
    names={'lifecycle-reference.json','resource-references.json','lifecycle-input.json','source-inverse.json'}
    assert set(report['output_sha256'])==names
    result={name:json.loads(bind(directory/name,digest)) for name,digest in report['output_sha256'].items()}
    specifications=controls.specifications()
    assert result['lifecycle-input.json']==specifications
    assert len(result['lifecycle-reference.json'])==86
    assert [row['spec'] for row in result['lifecycle-reference.json']]==specifications
    assert sum(len(row['rounds']) for row in result['lifecycle-reference.json'])==92
    pressure=result['resource-references.json']
    assert set(pressure)=={'alpha-one','alpha-half'}
    for name,word in (('alpha-one',0x3ff0000000000000),('alpha-half',0x3fe0000000000000)):
        assert set(pressure[name])=={'forward','backward'}
        for expected in pressure[name].values():assert expected['alpha_word']==word
    result['directory']=str(directory)
    return result
