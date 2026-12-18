#!/usr/bin/env python3
"""Verify complete public sources and saved-data controls without a backend."""
import sys
AUDIT=dict(process_attempts=0,Torch_import_attempts=0)
def audit(event,args):
    if event=='import' and args and str(args[0]).split('.')[0]=='torch':
        AUDIT['Torch_import_attempts']+=1;raise RuntimeError('source-only verifier cannot import Torch')
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
        AUDIT['process_attempts']+=1;raise RuntimeError('source-only verifier cannot launch a process')
sys.addaudithook(audit)
import argparse,ast,base64,collections,gzip,hashlib,importlib.util,json,math,stat,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
CASE=dict(bytes=24548,sha256='173918a537c3b44476612e75d909998361e8b897fef8751df1b78c73d56ab0bb')
REFERENCE=dict(bytes=753398,sha256='b14dd1d04c10c5aa5c031495421e31b9a2be342e9ec43234d33aaf1d6886c86b')
REF_INDEX=dict(bytes=1286,sha256='065de12e0f790521cef66ea09282db0c9ea1cf6d711bcc5c9f8f19894226c389')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),'ordinary complete source or saved report')
    raw=path.read_bytes();after=path.lstat()
    need(all(getattr(before,k)==getattr(after,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable complete bytes')
    return raw
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def segment(text,name,owner=None):
    body=ast.parse(text).body
    if owner:body=next(n for n in body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name==owner).body
    node=next(n for n in body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==name)
    return ''.join(text.splitlines(keepends=True)[node.lineno-1:node.end_lineno])
def verify(reference_path):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated checked source-only verifier')
    manifest_raw=read(HERE/'source-manifest.json');manifest=json.loads(manifest_raw)
    actual={str(p.relative_to(HERE)) for p in HERE.rglob('*') if p.is_file()}
    need(actual==set(manifest['files'])|{'source-manifest.json'},'all and only complete frozen public source files')
    inputs={}
    for name,want in manifest['files'].items():
        raw=read(HERE/name);need(pin(raw)==want,'complete source pin '+name);inputs[name]=want
        if name.endswith('.py'):ast.parse(raw,filename=name)
    native_index_raw=read(HERE/'native/native-source-manifest.json');native_index=json.loads(native_index_raw)
    need({p.name for p in (HERE/'native').iterdir()}==set(native_index['files'])|{'native-source-manifest.json'},'exact native source population')
    for name,want in native_index['files'].items():need(pin(read(HERE/'native'/name))==want,'whole native source')
    inverses=[]
    for name in ('native.py','run_native.py'):
        proof=json.loads(read(HERE/'basis'/(name+'-derivation.json')))
        before=read(HERE/'basis'/('weighted48-'+name));after=read(HERE/'native'/name)
        need(pin(before)==proof['basis'] and pin(after)==proof['derived'],'complete native derivative identities')
        restored=after.decode()
        for edit in reversed(proof['changes']):
            need(restored.count(edit['after'])==edit['occurrences'],'complete declared native inverse segment')
            restored=restored.replace(edit['after'],edit['before'])
        need(restored.encode()==before and proof['complete_original_file_inverse'],'whole original public observer/runner inverse')
        inverses.append(name)
    proof=json.loads(read(HERE/'basis/compare-derivation.json'))
    before=read(HERE/'basis/weighted48-compare.py');after=read(HERE/'compare.py')
    need(pin(before)==proof['basis'] and pin(after)==proof['derived'],'complete reader derivative identities')
    restored=after.decode()
    for edit in reversed(proof['changes']):
        need(restored.count(edit['after'])==edit['occurrences'],'complete declared reader inverse segment')
        restored=restored.replace(edit['after'],edit['before'])
    need(restored.encode()==before and proof['complete_original_file_inverse'],'whole original complete reader inverse')
    for name in proof['unchanged_primitive_functions']:
        need(segment(before.decode(),name)==segment(after.decode(),name),'whole unchanged saved-frame primitive '+name)
    for name in ('tensor','group','replay'):
        need(segment(before.decode(),name,'main')==segment(after.decode(),name,'main'),'whole unchanged numerical and transport body '+name)
    inverses.append('compare.py')
    cases_raw=read(HERE/'cases.json');need(pin(cases_raw)==CASE and cases_raw==read(HERE/'native/cases.json')==read(HERE/'reference/cases.json'),'all original literal case bytes')
    plan=json.loads(cases_raw);G=module(HERE/'basis/original-make_cases.py','frozen_original_cases')
    need(plan==G.generate(),'complete original literal matrix reproduced without Torch')
    need(pin(read(HERE/'reference/source-index.json'))==REF_INDEX,'unchanged complete fixed-reference source index')
    ref_index=json.loads(read(HERE/'reference/source-index.json'))
    need({p.name for p in (HERE/'reference').iterdir()}==set(ref_index['files'])|{'source-index.json'},'all and only original reference source files')
    for name,want in ref_index['files'].items():need(pin(read(HERE/'reference'/name))==want,'every original reference producer byte')
    R=module(HERE/'compare.py','public12_source_reader');W=module(HERE/'native/public_wire.py','public12_source_wire');N=module(HERE/'native/native.py','public12_source_observer')
    need(tuple(W.FIELDS)==tuple(R.FIELDS) and len(R.FIELDS)==12 and set(plan['original_tensor_fields'])==set(R.FULL),
         'twelve public fields and all fourteen retained reference fields')
    need(N.SOURCE==manifest['source'] and N.NATIVE==manifest['native'],'exact frozen production source/image binding')
    need(pin(read(HERE/'native/basis-resource.py'))==dict(bytes=7709,sha256='20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3'),'unchanged original resource implementation')
    runner=read(HERE/'native/run_native.py').decode()
    need("P.execute(argv,a.output/'control',1800," in runner and "terminal['timeout_seconds']==1800" in runner,
         'original 1800-second native child gate')
    contract=json.loads(read(HERE/'source-contract.json'))
    need(contract['independent_public_qualification'] and contract['legacy_fourteen_field_Owner_gate']=='OPEN' and
         not contract['legacy_CE_Owner_gate_is_public_prerequisite'] and contract['legacy_observer_execution_permitted'] is False and
         contract['paired']==dict(bytes=29560,sha256='00efcac44169c941d08043ba8c08dbc1116bf4dc75c00a9dcb6d0cdb4e1e3e66'),
         'explicit independent public contract and unchanged open legacy scope')
    reference_raw=read(reference_path);need(pin(reference_raw)==REFERENCE,'whole unchanged actual fixed reference')
    fixed=json.loads(reference_raw)
    need(fixed['status']=='OBSERVED_FIXED_TORCH_CE_OWNED_OPTIMIZER_E2E' and fixed['case_source']==CASE and
         fixed['cases']==12 and fixed['cycles']==96 and fixed['snapshots']==1044 and
         fixed['source_manifest']==REF_INDEX,'complete original fixed reference population')
    counters=collections.Counter();literal_controls=optimizer_controls=0;expected_frames=0
    for case,row in zip(plan['cases'],fixed['rows'],strict=True):
        need(case==row['spec'] and case['name']==row['name'] and row['status']=='PASS_COMPLETE_REFERENCE_OBSERVATION' and row['error'] is None,'all original fixed cases')
        words=N.options_words(case['options']);need(tuple(words)==R.scalar_option_words(case['options']),'independent F32 option encoder/reader agreement')
        actual=row['actual_options'];values=[actual['lr'],*actual['betas'],actual['eps'],actual['weight_decay']]
        need(values==[struct.unpack('<f',struct.pack('<I',x))[0] for x in words[:5]] and
             actual['amsgrad']==case['options']['amsgrad'] and actual['maximize']==case['options']['maximize'],
             'all original fixed Torch scalar options equal exact F32 wire values')
        slots=4 if case['options']['amsgrad'] else 3
        need(case['expected_snapshot_count']==38+14*slots,'independent complete original snapshot census')
        expected_frames+=185+45*slots
        for description in [case['parameter'],case['target']]+[c['seed'] for c in case['cycles'] if c['action']=='ce']:
            tape=[];stub=1000+literal_controls
            instance=object.__new__(W.Session)
            def issue(body,opcodes):
                tape.append((body,opcodes));return [dict(value=stub,payload=b'',opcode=97)]
            instance.issue=issue;need(instance.create(description)==stub and len(tape)==1,'request encoder control uses an explicitly labeled publication stub')
            body,opcodes=tape[0];commands=[struct.unpack_from('<8Q',body,32)]
            frame=dict(body=body,commands=commands,responses=[(stub,b'')])
            need(opcodes==[97] and R.literal_factory_frame(frame,description)==stub,'all literal configuration and data bytes independently decoded')
            literal_controls+=1
        kind=1 if case['algorithm']=='Adam' else 2;parameter=100;stub=200
        body=W.packet([(71,kind,W.Payload(W.Q(words)),W.Payload(W.Q([1,1,0]+[0]*8+[parameter])))])
        frame=dict(body=body,commands=[struct.unpack_from('<8Q',body,32)],responses=[(stub,W.Q([1,1,1,0]))])
        need(R.optimizer_create_frame(frame,case['options'],parameter,kind)==stub,'complete F32 optimizer payload control with labeled response stub')
        optimizer_controls+=1
        def visit(value):
            if isinstance(value,dict):
                if set(value)==set(R.FULL):
                    counters['snapshots']+=1;counters['dtype_'+str(value['dtype'])+'_words']+=value['numel']
                    need(value['dtype'] in (0,2) and len(bytes.fromhex(value['logical_hex']))==value['numel']*value['element_size'],'all original reference tensor domains')
                else:
                    for child in value.values():visit(child)
            elif isinstance(value,list):
                for child in value:visit(child)
        visit(row)
    need(dict(counters)==dict(snapshots=1044,dtype_0_words=4944,dtype_2_words=48) and expected_frames==4110 and
         literal_controls==60 and optimizer_controls==12,'complete original reference projection and independent public census')
    fixture_manifest=json.loads(read(HERE/'basis/historical-public-state-controls-manifest.json'))
    armored=read(HERE/'basis/historical-public-state-controls.gz.base64');need(pin(armored)==fixture_manifest['base64'],'complete historical public fixture base64')
    packed=base64.b64decode(armored,validate=True);need(pin(packed)==fixture_manifest['gzip'],'complete historical public fixture gzip')
    decoded=gzip.decompress(packed);need(pin(decoded)==fixture_manifest['decoded'],'whole historical public fixture bytes')
    fixture=json.loads(decoded);need(fixture['source_controls_only'] and not fixture['current_image_qualification_granted'] and
         not fixture['physical_Owner_archives_decoded'] and fixture['records']==192,'historical public bytes are source controls only')
    historical=0
    for case,row in zip(plan['cases'],fixture['rows'],strict=True):
        need(row['name']==case['name'] and row['algorithm']==case['algorithm'] and row['amsgrad']==case['options']['amsgrad'] and len(row['records'])==16,
             'all original public state response controls')
        for i,record in enumerate(row['records']):
            request=bytes.fromhex(record['request_hex']);response=bytes.fromhex(record['response_hex']);pid=record['pid']
            ledger=[dict(frame=1,pid=pid,opcodes=[76],request=pin(request),response=pin(response))]
            frames=R.decode_saved_frames(request,response,ledger,pid)
            need(len(frames)==1 and frames[0]['commands'][0][0]==76,'one complete unchanged historical public frame')
            mask=0 if i<3 else (30 if case['options']['amsgrad'] else 14)
            R.state_inventory_response(frames[0]['responses'][0],mask);historical+=1
    need(historical==192,'all historical public state inventories consumed')
    for name,want in inputs.items():need(pin(read(HERE/name))==want,'all whole frozen source inputs unchanged')
    need(AUDIT==R.AUDIT==dict(process_attempts=0,Torch_import_attempts=0),'source-only audit attempted neither backend')
    return dict(schema='heptatorch.ce-adam-adamw-public3595.source-only-proof.v1',status='PASS_COMPLETE_PUBLIC12_SOURCE_AND_SAVED_CONTROLS',
        files=len(inputs)+1,source_manifest=pin(manifest_raw),native_manifest=pin(native_index_raw),cases=CASE,fixed_reference=REFERENCE,
        whole_predecessor_inverses=inverses,unchanged_numeric_tensor_body=True,unchanged_complete_transport_wrapper=True,
        original_reference_producer_unchanged=True,reference_snapshots=1044,reference_F32_words=4944,reference_I64_words=48,
        expected_public_frames=4110,public_field_comparisons=12528,literal_request_controls=60,optimizer_request_controls=12,
        request_controls_use_explicit_publication_stubs=True,actual_historical_public_state_controls=192,
        historical_controls_do_not_qualify_current_image=True,only_public_protocol_in_new_observer=True,
        independent_public_qualification=True,legacy_fourteen_field_Owner_gate='OPEN',
        native_executed=False,Torch_executed=False,numerically_qualified=False,audit=AUDIT,inputs=inputs)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--reference-report',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    report=verify(a.reference_report)
    with a.output.open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='inputs'},sort_keys=True),flush=True)
if __name__=='__main__':main()
