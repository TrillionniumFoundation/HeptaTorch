#!/usr/bin/env python3
"""Finite source-only controls for every declared report dependency and unchanged payload."""
import base64,copy,importlib.util,json,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
SPEC=importlib.util.spec_from_file_location('adam_order_complete_rebinding_controls',HERE/'complete_source_rebinding.py')
R=importlib.util.module_from_spec(SPEC);SPEC.loader.exec_module(R)
FIXTURE={'bytes':362992,'sha256':'55aed8d17f20b3137214775442ed778de34f1fac33bf637bb261f551ab54fd45'}
RAW={'bytes':2762567,'sha256':'3d94a76717df350020744df96b3537cf74a11a7d739f1c51982fc1457e4b9b1d'}
BEFORE='/tmp/HeptaTorch-combined-core3708-adam-f64-source-H-v1/source'
AFTER='/synthetic-adam-f64-3708-rebinding-controls/independent-source'

def run():
    text=(HERE/'complete-source-proof-fixture.json.gz.b64').read_bytes()
    packed=base64.b64decode(text.rstrip(b'\n'),validate=True)
    R.need(text==base64.b64encode(packed)+b'\n' and R.pin(packed)==FIXTURE,'entire frozen actual797d fixture encoding and bytes')
    decoder=zlib.decompressobj(16+zlib.MAX_WBITS);raw=decoder.decompress(packed)+decoder.flush()
    R.need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and R.pin(raw)==RAW,
        'complete actual fixture gzip CRC, EOF, length and raw SHA')
    document=json.loads(raw);R.need(R.encoded(document)==raw,'complete original canonical source fixture')
    reproduced,paths,dependencies=R.source_transform(document,BEFORE,AFTER)
    restored,reverse_paths,reverse_dependencies=R.source_transform(reproduced,AFTER,BEFORE)
    R.need(R.encoded(restored)==raw and len(paths)==len(reverse_paths)==321 and len(dependencies)==len(reverse_dependencies)==32,
        'full actual-schema source fixture round trip')
    # The source fixture is actual; this outer physical report is explicitly synthetic.
    ledger=copy.deepcopy(document[R.O[0]]['physical_inputs']);source_pins=R.identities(document)
    for name,relative,field in R.NODES:ledger[BEFORE+'/'+relative]=dict(source_pins[name],mode=0o644)
    ledger[BEFORE+'/aggregate.hepta']=dict(document['source'],mode=0o644)
    ledger[BEFORE+'/unchanged-object.o']={'bytes':101,'sha256':'1'*64,'mode':0o644}
    ledger[BEFORE+'/unchanged-image']={'bytes':103,'sha256':'2'*64,'mode':0o755}
    physical={'schema':'heptatorch.core3708-adam-f64.complete-build-source-admission.v1',
        'source':document['source'],'source_proof':source_pins['f64_source'],
        'complete_original_order3700_admission':copy.deepcopy(document[R.O[0]]),
        'complete_focused_f64_admission':copy.deepcopy(document['complete_focused_f64_proof']),
        'physical_inputs':ledger,'physical_partition':{'root':BEFORE+'/partition','proof':source_pins['f64_partition'],
            'manifest':{'bytes':107,'sha256':'3'*64},'complete_files':35},
        'unchanged_original_capacity':32768,'explicitly_synthetic_physical_outer':True}
    repeated_physical,physical_paths,physical_dependencies=R.physical_transform(physical,document,reproduced,BEFORE,AFTER)
    raw_physical,raw_repeated_physical=R.encoded(physical),R.encoded(repeated_physical)
    saved={}
    for root,source in ((BEFORE,document),(AFTER,reproduced)):
        for name,relative,field in R.NODES:saved[root+'/'+relative]=R.encoded(R.value(source,field))
    def capture(path,wanted):
        value=saved[str(path)];R.need(R.pin(value)==wanted,'complete explicitly synthetic captured child identity');return value
    roundtrip=R.compare(raw,R.encoded(reproduced),raw_physical,raw_repeated_physical,BEFORE,AFTER,capture)
    R.need(roundtrip['complete_source_forward_equal'] and roundtrip['complete_source_inverse_equal'] and
        roundtrip['complete_physical_forward_equal'] and roundtrip['complete_physical_inverse_equal'],
        'complete source and explicitly synthetic physical protocol exercised')
    controls=[]
    def reject(name,operation):
        try:operation()
        except (ValueError,KeyError) as error:controls.append({'name':name,'status':'REJECTED','error':str(error)})
        else:raise ValueError('invalid complete rebinding accepted: '+name)
    for index,(name,field,is_ledger) in enumerate(R.source_targets(BEFORE)):
        changed=copy.deepcopy(document);R.value(changed,field)['sha256']='f'*64
        reject('source_dependency_'+str(index)+'_'+name,lambda changed=changed:R.source_transform(changed,BEFORE,AFTER))
    for index,(name,field,is_ledger) in enumerate(R.physical_targets(BEFORE)):
        changed=copy.deepcopy(physical);R.value(changed,field)['sha256']='e'*64
        reject('physical_dependency_'+str(index)+'_'+name,
            lambda changed=changed:R.physical_transform(changed,document,reproduced,BEFORE,AFTER))
    def compare_candidate(candidate,candidate_physical):
        # Controls keep every declared child pin internally consistent, so rejection must retain the whole-report relation.
        candidate=copy.deepcopy(candidate);candidate_physical=copy.deepcopy(candidate_physical)
        for node,relative,node_field in R.NODES:
            identity=R.pin(R.encoded(R.value(candidate,node_field)))
            for target,field,is_ledger in R.source_targets(AFTER):
                if target==node:R.assign(candidate,field,R.expected_identity(identity,is_ledger))
        candidate_physical['complete_original_order3700_admission']=copy.deepcopy(candidate[R.O[0]])
        candidate_physical['complete_focused_f64_admission']=copy.deepcopy(candidate['complete_focused_f64_proof'])
        candidate_physical['source']=copy.deepcopy(candidate['source'])
        candidate_pins=R.identities(candidate)
        for name,field,is_ledger in R.physical_targets(AFTER):
            R.assign(candidate_physical,field,R.expected_identity(candidate_pins[name],is_ledger))
        candidate_saved=dict(saved)
        for name,relative,field in R.NODES:candidate_saved[AFTER+'/'+relative]=R.encoded(R.value(candidate,field))
        def candidate_capture(path,wanted):
            value=candidate_saved[str(path)]
            R.need(R.pin(value)==wanted,'internally consistent altered complete child for rejection control');return value
        return R.compare(raw,R.encoded(candidate),raw_physical,R.encoded(candidate_physical),BEFORE,AFTER,candidate_capture)
    for name,field,replacement in (
        ('changed_HIA_source_SHA',('source','sha256'),'4'*64),
        ('changed_original_capacity',(R.K,'partition_capacity','global_patch_capacity'),65536),
        ('changed_call_count',('whole_parent_projection','source_call_delta'),124),
        ('changed_source_mode',R.O+('physical_inputs',AFTER+'/previous3700order/aggregate.hepta','mode'),0o600)):
        changed=copy.deepcopy(reproduced);R.assign(changed,field,replacement)
        reject(name,lambda changed=changed:compare_candidate(changed,repeated_physical))
    for name,relative,key,replacement in (
        ('changed_object_SHA','unchanged-object.o','sha256','5'*64),
        ('changed_image_SHA','unchanged-image','sha256','6'*64),
        ('changed_executable_mode','unchanged-image','mode',0o644)):
        changed=copy.deepcopy(repeated_physical);changed['physical_inputs'][AFTER+'/'+relative][key]=replacement
        reject(name,lambda changed=changed:compare_candidate(reproduced,changed))
    changed=copy.deepcopy(document);changed['undeclared_path']=BEFORE+'/new-field'
    reject('unlisted_output_path_field',lambda:R.source_transform(changed,BEFORE,AFTER))
    changed_text=copy.deepcopy(document);changed_text['unexpected_text']='log containing '+BEFORE+'/embedded-path'
    reject('unlisted_embedded_path_text',lambda:R.source_transform(changed_text,BEFORE,AFTER))
    reject('overlapping_output_roots',lambda:R.source_transform(document,BEFORE,BEFORE+'/child'))
    def missing_child(path,wanted):
        if str(path)==BEFORE+'/previous3700order/previous3700/mse3697/partition/partition.json':raise KeyError('missing entire original child report')
        return capture(path,wanted)
    reject('missing_complete_original_raw_child',lambda:R.compare(raw,R.encoded(reproduced),raw_physical,
        raw_repeated_physical,BEFORE,AFTER,missing_child))
    def altered_child(path,wanted):
        result=capture(path,wanted)
        return result+b'\n' if str(path)==AFTER+'/previous3700order/source-admission.json' else result
    reject('altered_complete_reproduced_raw_child',lambda:R.compare(raw,R.encoded(reproduced),raw_physical,
        raw_repeated_physical,BEFORE,AFTER,altered_child))
    R.need(len(controls)==72 and all(row['status']=='REJECTED' for row in controls),'all72 finite rejection controls')
    return {'status':'PASS_ACTUAL_SOURCE_SCHEMA_AND_SYNTHETIC_REBINDING_CONTROLS_ONLY',
        'actual_source_fixture':RAW,'compressed_fixture':FIXTURE,'actual_source_schema_path_changes':321,
        'source_dependency_slots':32,'physical_dependency_slots':28,'complete_source_fixture_forward_and_inverse':True,
        'synthetic_physical_forward_and_inverse':True,'checks':controls,'checks_count':len(controls),
        'actual_composer_reexecuted':False,'actual_physical_admission_qualified':False,
        'native_executed':False,'Torch_executed':False,'numerical_qualification_granted':False}

if __name__=='__main__':print(json.dumps(run(),sort_keys=True,indent=2,allow_nan=False))
