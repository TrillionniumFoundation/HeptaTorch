#!/usr/bin/env python3
"""Derive public large-step consumers from the fully retained beta27 consumers."""
import ast
import hashlib
import json
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parent
BASIS=Path('/run/heptatorch-beta27-comparison-v1')
PLAN=dict(bytes=56552,sha256='44b24c0beaabb464a1ed6435c49bd71d571a68b0e6bb883ee4eea79852a1c592')
REFERENCE=dict(bytes=2401073,sha256='77fe082819bbe596f79bd038d4340d0842b01f7efecf4dde5638fc9c4695f08c')
OLD_PLAN=dict(bytes=53985,sha256='da08c0ce68f1ab97f9c435670c87ba57abd24dd7dad7d45aedf2af67b9087cf3')
OLD_REFERENCE=dict(bytes=2359675,sha256='da47d3740d6e13b083dbf1275972d1d1c022758d40ba2830296e421a7067825a')
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,obj):
    with path.open('x') as f:f.write(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def modify(raw,edits):
    text=raw.decode();records=[]
    for before,after,count in edits:
        assert text.count(before)==count,(before,text.count(before),count)
        text=text.replace(before,after);records.append(dict(before=before,after=after,count=count))
    inverse=text
    for r in reversed(records):
        assert inverse.count(r['after'])==r['count'],r['after']
        inverse=inverse.replace(r['after'],r['before'])
    assert inverse.encode()==raw
    ast.parse(text)
    return text.encode(),dict(original=pin(raw),derived=pin(text.encode()),edits=records,whole_original_inverse=True)

NATIVE_FILL='''            state_fills=[]
            for fill in cycle.get('public_step_fills',[]):
                need(set(fill)=={'parameter','value'} and type(fill['parameter']) is int and type(fill['value']) is int,
                     'declared public step fill uses an integer parameter and value')
                position=fill['parameter'];value=fill['value'];places=membership();held_key=f'{position}:step'
                need(0<=position<len(params) and 0<=value<2**32 and float(value)==value,
                     'exact representable public F64 step input')
                need(position in places and held_key in held_states and step_dtypes[position]==4,
                     'public fill uses an already published held scalar F64 state')
                token=held_states[held_key];gi,pi=places[position]
                published=n.one((77,opt,gi,pi,1))
                need(published['value']==token and not published['payload'],'public step identity before fill')
                fill_before=n.tensor(token)
                need(fill_before['dtype']==4 and fill_before['shape']==[] and fill_before['numel']==1,
                     'actual existing scalar F64 step before fill')
                scalar=struct.pack('<d',float(value));word=struct.unpack('<Q',scalar)[0]
                filled=n.one((204,1,2,token,4,word,1,0))
                need(filled['value']>0 and not filled['payload'],'ordinary successful public in-place fill')
                fill_after=n.tensor(token)
                published=n.one((77,opt,gi,pi,1))
                need(published['value']==token and not published['payload'] and held_states[held_key]==token,
                     'public fill retains every held state identity')
                need(fill_after['version']==fill_before['version']+1 and fill_after['logical_hex']==scalar.hex() and
                     {k:v for k,v in fill_after.items() if k not in ('version','logical_hex')}==
                     {k:v for k,v in fill_before.items() if k not in ('version','logical_hex')},
                     'one public fill version increment and all other metadata unchanged')
                state_fills.append(dict(parameter=position,value=value,before=fill_before,after=fill_after))
'''
CENSUS_FILL='''        for fill in cycle.get('public_step_fills',[]):
            need(set(fill)=={'parameter','value'} and type(fill['parameter']) is int and type(fill['value']) is int,
                 'declared complete public fill input')
            need(fill['parameter'] in ready and 0<=fill['value']<2**32 and
                 spec['expected_state_creation_dtypes'][fill['parameter']]==4,
                 'public fill follows actual lazy initialization of F64 state')
            snapshots+=2;count[77]+=2;count[204]+=1
'''
REPLAY_FILL='''            fills=wanted.get('public_step_fills',[])
            need(isinstance(event['state_fills'],list) and len(event['state_fills'])==len(fills),
                 'every declared public fill has exactly one complete event')
            for fill,record in zip(fills,event['state_fills'],strict=True):
                need(set(fill)=={'parameter','value'} and type(fill['parameter']) is int and type(fill['value']) is int,
                     'complete integer public fill declaration')
                position=fill['parameter'];value=fill['value'];key=f'{position}:step'
                need(set(record)=={'parameter','value','before','after'} and type(record['parameter']) is int and
                     type(record['value']) is int and record['parameter']==position and record['value']==value,
                     'reported fill target and value equal the exact frozen declaration')
                need(position in self.ready and key in self.held_states and self.step_dtypes[position]==4 and
                     0<=value<2**32 and float(value)==value,'existing held F64 step and exact public fill value')
                token=self.held_states[key];gi,pi=self.members()[position]
                self.one((77,self.optimizer,gi,pi,1),value=token)
                before=self.snapshot(token,record['before'])
                need(before['dtype']==4 and before['shape']==[] and before['numel']==1 and
                     struct.unpack('<d',bytes.fromhex(before['logical_hex']))[0]==self.steps[position],
                     'actual old public step value follows previous updates and fills')
                scalar=struct.pack('<d',float(value));word=struct.unpack('<Q',scalar)[0]
                need(self.one((204,1,2,token,4,word,1,0))[0]>0,'actual successful exact public fill command')
                after=self.snapshot(token,record['after'])
                self.one((77,self.optimizer,gi,pi,1),value=token)
                need(after['version']==before['version']+1 and after['logical_hex']==scalar.hex() and
                     {k:v for k,v in after.items() if k not in ('version','logical_hex')}==
                     {k:v for k,v in before.items() if k not in ('version','logical_hex')},
                     'saved fill has one version increment and preserves all other public fields')
                self.steps[position]=value
'''
EXTRA_CONTROLS='''   changed=copy.deepcopy(frames)
   fill_frame=next(f for f in changed if f['commands'][0][0]==204)
   command=list(fill_frame['commands'][0]);command[5]^=1;fill_frame['commands'][0]=tuple(command)
   try:C.SavedAdamDefaultReader(changed,nrow,declared).run()
   except (ValueError,AssertionError):controls.append('changed_public_fill_scalar_word_rejected')
   else:raise AssertionError('mutated fill command accepted')
   changed_row=copy.deepcopy(nrow);changed_row['cycles'][2]['state_fills'][0]['value']-=1
   try:C.SavedAdamDefaultReader(frames,changed_row,declared).run()
   except (ValueError,AssertionError):controls.append('changed_reported_public_fill_value_rejected')
   else:raise AssertionError('mutated fill event accepted')
'''

plan_raw=(ROOT/'reference-source/cases.json').read_bytes();assert pin(plan_raw)==PLAN
plan=json.loads(plan_raw)
assert (plan['expected_case_count'],plan['expected_cycle_count'],plan['expected_snapshot_count'])==(16,128,3136)
assert all(c['expected_state_creation_dtypes']==[4,4,4] and c['cycles'][2]['public_step_fills']==[dict(parameter=0,value=3845639950)] for c in plan['cases'])
for role in ('baseline','candidate'):
    basis=BASIS/(role+'-package-v1');out=ROOT/(role+'-package-v1');out.mkdir(exist_ok=False)
    (out/'basis').mkdir();proofs={};basis_inputs={}
    lock=json.loads((basis/'source-lock.json').read_bytes())
    for row in lock['files']:
        raw=(basis/row['path']).read_bytes();assert pin(raw)=={k:row[k] for k in ('bytes','sha256')}
        basis_inputs[row['path']]=pin(raw)
    (out/'cases.json').write_bytes(plan_raw)
    for name in ('native.py','reader.py','public_wire.py','run_native.py','compare_component.py'):
        raw=(basis/name).read_bytes();(out/'basis'/name).write_bytes(raw)
        if name=='native.py':
            marker="            before=phase();group_rows=inventory();stepped=n.one((72,opt));"
            edits=[(marker,NATIVE_FILL+marker,1),
                   ("events.append(dict(index=index,action=action,groups=group_rows,before=before,after=after))",
                    "events.append(dict(index=index,action=action,groups=group_rows,before=before,after=after,state_fills=state_fills))",1)]
        elif name=='reader.py':
            marker="        phase();inventory();count[72]+=1"
            marker2="            self.phase(event['before']);self.inventory(event['groups'])"
            edits=[(marker,CENSUS_FILL+marker,1),
                   ("set(event)=={'index','action','groups','before','after'}",
                    "set(event)=={'index','action','groups','before','after','state_fills'}",1),
                   (marker2,REPLAY_FILL+marker2,1)]
        elif name=='run_native.py':
            old="dict(bytes=53985,sha256='"+OLD_PLAN['sha256']+"')"
            new="dict(bytes=56552,sha256='"+PLAN['sha256']+"')"
            edits=[(old,new,1),("plan['expected_snapshot_count']==3104","plan['expected_snapshot_count']==3136",1),
                   ('heptatorch.scalar65.beta27-native-component.v1','heptatorch.scalar65.large-step-native-component.v1',1),
                   ('PASS_COMPLETE_PUBLIC16_BETA27_NATIVE_OBSERVATIONS','PASS_COMPLETE_PUBLIC16_LARGE_STEP_NATIVE_OBSERVATIONS',1),
                   ('FAIL_PUBLIC16_BETA27_NATIVE','FAIL_PUBLIC16_LARGE_STEP_NATIVE',1)]
        elif name=='compare_component.py':
            old="dict(bytes=53985,sha256='"+OLD_PLAN['sha256']+"')"
            new="dict(bytes=56552,sha256='"+PLAN['sha256']+"')"
            oldref="dict(bytes=2359675,sha256='"+OLD_REFERENCE['sha256']+"')"
            newref="dict(bytes=2401073,sha256='"+REFERENCE['sha256']+"')"
            marker="   else:raise AssertionError('mutated ledger accepted')\n"
            edits=[(old,new,1),(oldref,newref,1),
                   ('OBSERVED_FIXED_TORCH_ADAM_BETA27_POWER_F64_PUBLIC16','OBSERVED_FIXED_TORCH_ADAM_LARGE_STEP_F64_PUBLIC16',1),
                   ('PASS_COMPLETE_PUBLIC16_BETA27_NATIVE_OBSERVATIONS','PASS_COMPLETE_PUBLIC16_LARGE_STEP_NATIVE_OBSERVATIONS',1),
                   ("reference['snapshots']==native['snapshots']==3104","reference['snapshots']==native['snapshots']==3136",1),
                   ("len(snapshots)==3104 and total_fields==3104*12","len(snapshots)==3136 and total_fields==3136*12",1),
                   (marker,marker+EXTRA_CONTROLS,1),
                   (" assert C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)",
                    " assert native['frames']==12616 and len(controls)==5\n assert C.AUDIT==dict(process_attempts=0,Torch_import_attempts=0)",1),
                   ('heptatorch.scalar65.beta27-exact-component.v1','heptatorch.scalar65.large-step-exact-component.v1',1)]
        else:edits=[]
        result,proof=modify(raw,edits);(out/name).write_bytes(result);proofs[name]=proof
    save(out/'whole-source-inverses.json',proofs)
    config=json.loads((basis/'beta27-derivation.json').read_bytes())
    save(out/'large-step-derivation.json',dict(schema='heptatorch.large-step.public-consumer-derivation.v1',role=role,root=config['root'],plan=PLAN,fixed_reference=REFERENCE,reference_status='OBSERVED_FIXED_TORCH_ADAM_LARGE_STEP_F64_PUBLIC16',basis_root=str(basis),basis_inputs=basis_inputs,whole_source_inverse=True,public_wire_unchanged=True,comparison_policy_unchanged=True,new_public_operation='existing F64 state fill via opcode204 with identity opcode77',expected_cases=16,expected_cycles=128,expected_snapshots=3136,expected_frames=12616,expected_fields=37632,original14_qualified=False,original35_qualified=False,full_pytorch_rewrite_complete=False))
    files=[dict(path=str(p.relative_to(out)),**pin(p.read_bytes())) for p in sorted(out.rglob('*')) if p.is_file()]
    save(out/'source-lock.json',dict(schema='heptatorch.large-step.closed-consumer.v1',files=files))
    print(json.dumps(dict(role=role,files=len(files)+1,plan=PLAN,fixed_reference=REFERENCE,whole_source_inverses=True)),flush=True)

raw=(BASIS/'basis-process.py').read_bytes();assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
(ROOT/'basis-process.py').write_bytes(raw)
old=(BASIS/'supervise.py').read_bytes()
edits=[("d=json.loads((package/'beta27-derivation.json').read_bytes())","d=json.loads((package/'large-step-derivation.json').read_bytes())",1),
       ("reference=Path('/run/heptatorch-optimizer-f64-workbench-v4/beta27-complete-fixed-reference-report.json')",
        "reference=Path('/run/heptatorch-optimizer-f64-workbench-v4/large-step-complete-fixed-reference-report.json')",1)]
derived,proof=modify(old,edits);(ROOT/'basis-supervise.py').write_bytes(old);(ROOT/'supervise.py').write_bytes(derived);save(ROOT/'supervisor-inverse.json',proof)
save(ROOT/'preparation.json',dict(status='PASS_COMPLETE_SOURCE_INVERSES_AND_FIXED_REFERENCE_PIN',plan=PLAN,reference=REFERENCE,native_executed=False,Torch_executed=False,reference_resampled=False))
