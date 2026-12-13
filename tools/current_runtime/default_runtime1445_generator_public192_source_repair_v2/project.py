#!/usr/bin/env python3
"""Exact source-only Generator and public192 entry repair over completed206.

The actual1445 HIA, owners support, objects and ELF are immutable. The old
owners body is reconstructed only for the original labelled712 source fixture.
Existing post206 process receipts remain historical evidence at their old paths.
"""
import ast
import copy
import hashlib
import json
import re
from pathlib import Path

SOURCE='a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08'
IMAGE='d346f0159c5be0b326bbc4a8ef9143f21caf40df87a2e2a22adc022f6271a78c'
GENERATOR='tests/current_runtime_generator_binding.py'
PREFLIGHT='tools/current_runtime/successor_admission/preflight_original.py'
OWNER_HELPER='tests/current_runtime_generator_owners_source_inverse_v1.json'
CURRENT='candidate/tools/current_runtime/successor_admission/'
OLD_GENERATOR='14a7be54b98dd636ad9b8286ad4976ce769edaed5a87d07de7786c2f6c0b7320'
NEW_GENERATOR='ee2cec11f5f0b00ff373c53d7ed180ca7fde7f3124d110280d32f13f38cd34ee'
OLD_PREFLIGHT='c92f9f4ad85afb7d9d40915bc37a9eff5d23b372a1898f12126b7e6a30eec7ae'
NEW_PREFLIGHT='fc6befde60c415076a26a2a58a3ae94924a659ae0540a9467e3d46a607593317'
OLD_OWNER='867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86'
ACTUAL_OWNER='eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e'
OWNER_INVERSE='eeab45e6626abb017d2e6cb5b069e0b57e9ff02a7235c441a22f5bd5d476e2ab'
OLD_BUILDER='9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d'
ACTUAL_BUILDER='6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead'
PUBLIC192='44f6c1ccfc159110c7b298e0654b70a2959191ee0717c541ecca7bd33aaca161'
WITNESS='b4422af9ec3512eb3eb1676345e35515d4ff94dbb79e202d370b0a0a12a7c83d'
PATCHED=frozenset(('candidate/'+GENERATOR,'candidate/'+PREFLIGHT,
    CURRENT+'run-config.json',CURRENT+'derivations.json','derivations.json',
    'preparation.json','fixture-inputs.json','unique-reference-preparation.json',
    'resource-preparation.json','f64-successor-preparation.json','unified-preparation.json'))
ADDED='candidate/'+OWNER_HELPER
TAIL_SOURCE_FILES=frozenset(('tests/current_runtime_resources/adapter.py',
    'tests/current_runtime_resources/qualify.py','tests/current_runtime_f64_fixtures.py',
    'tests/current_runtime_f64_readback.py','tests/qualify_current_runtime.py'))
FUNCTION=re.compile(rb'^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n',re.M|re.S)

def need(value,message):
    if not value:raise ValueError('Generator/public192 source extension: '+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def encoded(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def inverse(before,after,row):
    need(row['before']['text'].encode()==before and row['after']['text'].encode()==after
         and row['before']['bytes']==len(before) and row['after']['bytes']==len(after)
         and row['before']['sha256']==sha(before) and row['after']['sha256']==sha(after),
         'both complete source endpoints')
    value=before
    for edit in row['edits']:
        a,b=edit['before'].encode(),edit['after'].encode()
        need(edit['count']==1 and a and b and value.count(a)==1 and b not in value,
             'one complete forward source site')
        value=value.replace(a,b,1)
    need(value==after,'whole forward source equality')
    for edit in reversed(row['edits']):
        a,b=edit['before'].encode(),edit['after'].encode()
        need(value.count(b)==1,'one complete inverse source site')
        value=value.replace(b,a,1)
    need(value==before,'whole original source restored')

def owner_inverse(raw,witness_raw,actual_owner):
    need(sha(raw)==OWNER_INVERSE and sha(witness_raw)==WITNESS,
         'fixed owner source transition and original712 witness')
    d=json.loads(raw);w=json.loads(witness_raw)
    before,after=d['before']['text'].encode(),d['after']['text'].encode()
    need(sha(before)==OLD_OWNER and len(before)==18082 and sha(after)==ACTUAL_OWNER
         and len(after)==19708 and after==actual_owner,'exact two owner source subjects')
    inverse(before,after,d)
    need(d['historical_source_used_as_actual_product'] is False
         and d['numerical_qualification_transferred'] is False,
         'historical source is never an actual support product')
    old_matches,new_matches=list(FUNCTION.finditer(before)),list(FUNCTION.finditer(after))
    old={m[1].decode():m[0]for m in old_matches};new={m[1].decode():m[0]for m in new_matches}
    need(len(old_matches)==len(new_matches)==len(old)==len(new)==10
         and list(old)==list(new)==d['complete_definition_order']
         and [name for name in old if old[name]!=new[name]]==['step_impl'],
         'all ten complete owner functions and only the one actual changed function')
    need({name:sha(old[name])for name in old if name!='step_impl'}==d['unchanged_complete_definition_sha256'],
         'all nine other complete owner bodies remain identical')
    detail=w['parent_units']['owners'];rows=[r for r in json.loads(w['parent_manifest'])['units']if r['name']=='owners']
    need(len(rows)==1 and detail['sha256']==rows[0]['sha256']==OLD_OWNER
         and detail['bytes']==len(before) and detail['functions']==list(old)
         and len(w['source_members'])==17,'independent original witness requires this entire historical owners source')
    return before

def derive(generator,preflight,owner_raw,witness_raw,actual_owner,old_builder,actual_builder,observer,derivation,rewrite):
    need(sha(generator)==OLD_GENERATOR and sha(preflight)==OLD_PREFLIGHT,
         'two exact failed predecessor Python modules')
    need(sha(old_builder)==OLD_BUILDER and sha(actual_builder)==ACTUAL_BUILDER
         and sha(observer)==PUBLIC192,'unchanged old builder, genuine cold producer and complete public192 observer')
    row=derivation['generator'];changed,stage=rewrite.derive(generator,row['edits'],row['changed_complete_definitions'])
    inverse(generator,changed,row)
    need(sha(changed)==NEW_GENERATOR and stage==derivation['generator_stage']
         and len(row['edits'])==6 and row['changed_complete_definitions']==['current_source','parent_source_files'],
         'the exact six Generator source edits')
    builder_row=dict(before=row['builder_before'],after=row['builder_after'],edits=row['builder_edits'])
    inverse(old_builder,actual_builder,builder_row)
    need(len(builder_row['edits'])==2 and rewrite.definitions(old_builder)==rewrite.definitions(actual_builder)
         and len(rewrite.definitions(old_builder))==14,'all fourteen complete actual producer definitions unchanged')
    owner_inverse(owner_raw,witness_raw,actual_owner)
    p=derivation['public192_preflight'];new_preflight,pstage=rewrite.derive(preflight,p['edits'],['main','main.public192'])
    inverse(preflight,new_preflight,p)
    need(sha(new_preflight)==NEW_PREFLIGHT and pstage==p['stage'] and len(p['edits'])==1,
         'one complete source-only context-entry function transition')
    a,b=rewrite.definitions(preflight),rewrite.definitions(new_preflight)
    need(a.keys()==b.keys() and [k for k in a if a[k]!=b[k]]==['main','main.public192'],
         'all other original33 functions remain byte-identical')
    old_calls=[ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(preflight))
               if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='stage']
    new_calls=[ast.dump(n,include_attributes=False)for n in ast.walk(ast.parse(new_preflight))
               if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id=='stage']
    need(old_calls==new_calls,'every original stage call, argument and order remains exact')
    return changed,stage,new_preflight

def metadata(before,generator,gstage,preflight,owner_raw,original_root,destination):
    need(set(before)==PATCHED and sha(before['candidate/'+GENERATOR])==OLD_GENERATOR
         and sha(before['candidate/'+PREFLIGHT])==OLD_PREFLIGHT and sha(generator)==NEW_GENERATOR
         and sha(preflight)==NEW_PREFLIGHT and sha(owner_raw)==OWNER_INVERSE,
         'eleven exact predecessor files and the complete two source successors')
    need(before['derivations.json']==before[CURRENT+'derivations.json'],
         'complete current post206 derivation copies are identical')
    original_root,destination=Path(original_root),Path(destination)
    need(original_root.is_absolute()and destination.is_absolute()and original_root!=destination,
         'separate absolute predecessor and successor roots')
    old={name:json.loads(raw)for name,raw in before.items()if name.endswith('.json')}
    base,records,config=old['preparation.json'],old['derivations.json'],old[CURRENT+'run-config.json']
    physical,resource,f64,unified=(old[name]for name in ('unique-reference-preparation.json','resource-preparation.json',
        'f64-successor-preparation.json','unified-preparation.json'))
    need(len(base['original_files_sha256'])==len(base['derived_files_sha256'])==206
         and base['original_files_sha256'].keys()==base['derived_files_sha256'].keys()
         and len(records['files'])==base['derived_files']==54
         and records['total_original_files_verified']==206
         and records['files'].keys()<=base['original_files_sha256'].keys()
         and all(base['original_files_sha256'][name]==base['derived_files_sha256'][name]
                 for name in base['original_files_sha256'] if name not in records['files']),
         'the entire original206 declared source domain')
    need(all(row['original_sha256']==base['original_files_sha256'][name]for name,row in records['files'].items())
         and {name for name,row in records['files'].items()if row['derived_sha256']!=base['derived_files_sha256'][name]}==TAIL_SOURCE_FILES,
         'all five actual post206 source changes and no undeclared difference')
    need((base['original_files'],base['whole_file_inverse_files'],base['original_groups'],base['original_cases'],
          base['additional_f64_cases'],base['additional_f64_sessions'],base['fixed_validation_files'],base['fixed_validation_bytes'])
         ==(206,206,35,16365,1124,1175,2829,708963896),'every unchanged original denominator')
    need((base['source_sha256'],base['native_sha256'],base['functions'],base['units'])==(SOURCE,IMAGE,1445,28)
         and all(row['source_sha256']==SOURCE and row['native_sha256']==IMAGE for row in (resource,f64,unified)),
         'all predecessor metadata name the same immutable actual source and ELF')
    need(config['derivations_sha256']==sha(before['derivations.json'])
         and config['helper_inputs'][PREFLIGHT]==OLD_PREFLIGHT and OWNER_HELPER not in config['helper_inputs']
         and records['files'][GENERATOR]['derived_sha256']==gstage['original_sha256']==OLD_GENERATOR
         and gstage['derived_sha256']==NEW_GENERATOR and gstage['whole_file_inverse_exact'] is True,
         'current post206 configuration and one appended exact Generator stage')
    need(physical['candidate']==str(original_root/'candidate') and physical['files']==len(physical['physical_copies'])==12570
         and physical['bytes']==sum(r['bytes']for r in physical['physical_copies'])
         and physical['all_destination_link_counts_one'] is True,
         'all12570 original unique physical reference inputs')
    need(physical['predecessor_preparation_sha256']==resource['predecessor_preparation_sha256']==f64['base_preparation_sha256']
         ==sha(before['preparation.json']) and base['fixture_preparation_sha256']==sha(before['fixture-inputs.json']),
         'every original exact base and fixture cross-reference')
    labels={'base':'preparation.json','physical':'unique-reference-preparation.json',
            'resource':'resource-preparation.json','f64':'f64-successor-preparation.json'}
    need(set(unified['predecessor_preparations'])==set(labels),'the complete four original predecessor receipts')
    for label,name in labels.items():
        row=unified['predecessor_preparations'][label]
        need(row==dict(path=str(original_root/name),bytes=len(before[name]),sha256=sha(before[name]),status=old[name]['status']),
             'every original predecessor receipt is its whole physical file')
    need(old['fixture-inputs.json']['candidate']==str(original_root/'candidate')
         and old['fixture-inputs.json']['matched_files']==old['fixture-inputs.json']['expected_files']==2829
         and len(old['fixture-inputs.json']['files'])==2829,'entire2829 original fixed validation tree')
    need(all(x['native_executed'] is False and x['Torch_executed'] is False for x in (physical,resource,f64,unified))
         and unified['numerical_qualification_granted'] is False,'no predecessor numerical qualification to transfer')
    values=copy.deepcopy(old)
    new_records=values['derivations.json'];entry=new_records['files'][GENERATOR]
    entry['stages'].append(gstage);entry['derived_sha256']=NEW_GENERATOR
    records_raw=encoded(new_records)
    new_config=values[CURRENT+'run-config.json']
    new_config['derivations_sha256']=sha(records_raw)
    new_config['helper_inputs'][PREFLIGHT]=NEW_PREFLIGHT
    new_config['helper_inputs'][OWNER_HELPER]=OWNER_INVERSE
    fixture=values['fixture-inputs.json'];fixture['candidate']=str(destination/'candidate')
    fixture_raw=encoded(fixture)
    extension=dict(schema='heptatorch.default1445.Generator-public192.source-only-relocation.v1',
        predecessor_root=str(original_root),successor_root=str(destination),
        failed_original33_job='1a26d76b556-10ced-1104a',actual_post206_job='1a26d50c3df-10ced-10c63',
        actual_generator_sha256=NEW_GENERATOR,preflight_sha256=NEW_PREFLIGHT,owners_inverse_sha256=OWNER_INVERSE,
        actual_owners_sha256=ACTUAL_OWNER,historical_source_only_owners_sha256=OLD_OWNER,
        original_post206_processes_reexecuted=False,retained_input_and_proof_tables_are_predecessor_evidence=True,
        native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    def annotate(name):
        need('explicit_generator_source_extension'not in values[name],'one explicit extension per metadata file')
        values[name]['explicit_generator_source_extension']=dict(extension,
            predecessor_file=str(original_root/name),predecessor_file_bytes=len(before[name]),predecessor_file_sha256=sha(before[name]))
    new_base=values['preparation.json']
    new_base['derived_files_sha256'].update({name:row['derived_sha256']for name,row in new_records['files'].items()})
    new_base['derivations_sha256']=sha(records_raw);new_base['fixture_preparation_sha256']=sha(fixture_raw)
    annotate('preparation.json');base_raw=encoded(new_base)
    new_physical=values['unique-reference-preparation.json'];new_physical['candidate']=str(destination/'candidate')
    new_physical['predecessor_preparation_sha256']=sha(base_raw)
    for row in new_physical['physical_copies']:
        path=Path(row['destination_path']);need(path.is_relative_to(original_root/'candidate'),'original reference destination stays inside candidate')
        row['destination_path']=str(destination/path.relative_to(original_root))
    annotate('unique-reference-preparation.json')
    values['resource-preparation.json']['predecessor_preparation_sha256']=sha(base_raw)
    annotate('resource-preparation.json')
    values['f64-successor-preparation.json']['base_preparation_sha256']=sha(base_raw)
    annotate('f64-successor-preparation.json')
    new_unified=values['unified-preparation.json']
    for label,name in labels.items():
        raw=encoded(values[name]);new_unified['predecessor_preparations'][label]=dict(path=str(destination/name),bytes=len(raw),sha256=sha(raw),status=values[name]['status'])
    annotate('unified-preparation.json')
    result={name:encoded(value)for name,value in values.items()}
    result[CURRENT+'derivations.json']=records_raw
    result['candidate/'+GENERATOR]=generator;result['candidate/'+PREFLIGHT]=preflight
    need(set(result)==PATCHED,'only the eleven declared existing files are transformed')

    restored=copy.deepcopy(values)
    row=restored['derivations.json']['files'][GENERATOR]
    need(row['stages'].pop()==gstage,'one appended complete Generator stage')
    row['derived_sha256']=OLD_GENERATOR
    restored[CURRENT+'derivations.json']=copy.deepcopy(restored['derivations.json'])
    c=restored[CURRENT+'run-config.json'];need(c['helper_inputs'].pop(OWNER_HELPER)==OWNER_INVERSE,'one new declared source helper')
    c['helper_inputs'][PREFLIGHT]=OLD_PREFLIGHT;c['derivations_sha256']=config['derivations_sha256']
    rb=restored['preparation.json']
    for key in ('derived_files_sha256','derivations_sha256','fixture_preparation_sha256'):rb[key]=copy.deepcopy(base[key])
    restored['fixture-inputs.json']['candidate']=old['fixture-inputs.json']['candidate']
    rp=restored['unique-reference-preparation.json'];rp['candidate']=physical['candidate'];rp['predecessor_preparation_sha256']=physical['predecessor_preparation_sha256']
    for row,previous in zip(rp['physical_copies'],physical['physical_copies']):
        need(row['destination_path']==str(destination/Path(previous['destination_path']).relative_to(original_root)),
             'only the exact candidate-root destination prefix changed')
        row['destination_path']=previous['destination_path']
    restored['resource-preparation.json']['predecessor_preparation_sha256']=resource['predecessor_preparation_sha256']
    restored['f64-successor-preparation.json']['base_preparation_sha256']=f64['base_preparation_sha256']
    restored['unified-preparation.json']['predecessor_preparations']=copy.deepcopy(unified['predecessor_preparations'])
    for name in ('preparation.json','unique-reference-preparation.json','resource-preparation.json','f64-successor-preparation.json','unified-preparation.json'):
        del restored[name]['explicit_generator_source_extension']
    for name,value in restored.items():
        need(value==old[name] and encoded(value)==before[name],'every original JSON field, integer literal and complete byte sequence restored: '+name)
    need(new_base['inputs']==base['inputs'] and new_base['original_files_sha256']==base['original_files_sha256']
         and new_config['component_admission_inputs']==config['component_admission_inputs']
         and new_config['original_repository']==config['original_repository'],
         'all original source-input records and external actual build pins retained')
    return result
