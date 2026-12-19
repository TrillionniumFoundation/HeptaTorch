#!/usr/bin/env python3
"""Freeze a separate F32 step boundary matrix from the complete old F64 reference."""
import ast,copy,hashlib,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASIS=Path('/run/heptatorch-optimizer-f64-workbench-v4/large-step-reference-source-v2')
OUT=ROOT/'reference-source-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n');p.chmod(0o644)
def edit(old,changes):
 text=old.decode();rows=[]
 for before,after,count in changes:
  assert text.count(before)==count,(before,text.count(before),count)
  text=text.replace(before,after);rows.append(dict(before=before,after=after,count=count))
 new=text.encode();reverse=text
 for r in reversed(rows):
  assert reverse.count(r['after'])==r['count'];reverse=reverse.replace(r['after'],r['before'])
 assert reverse.encode()==old
 ast.parse(new)
 return new,dict(original=pin(old),derived=pin(new),changes=rows,whole_forward_and_reverse=True)
assert pin((BASIS/'cases.json').read_bytes())==dict(bytes=56552,sha256='44b24c0beaabb464a1ed6435c49bd71d571a68b0e6bb883ee4eea79852a1c592')
OUT.mkdir(exist_ok=False,parents=True);shutil.copytree(BASIS,OUT/'basis-reference')
old=json.loads((BASIS/'cases.json').read_bytes());plan=copy.deepcopy(old)
plan['schema']='heptatorch.adam-f32-step-boundary.public16-plan.v1'
plan['expected_snapshot_count']=3168;plan['step_dtypes']=[0]
plan['known_step_exponent_domain']='parameter0: warmup1, fill16777215 then actual16777216 and stall; fill4294967296 then two actual stalls; version increments on each real update'
plan['power_boundary']=dict(fixed_Torch_required=True,precomputed_power_or_update_values_used_as_expectations=False,parameter_dtype=4,step_dtype=0,public_step_fills=[dict(cycle_index=2,parameter=0,value=16777215),dict(cycle_index=6,parameter=0,value=4294967296)],snapshot_increment_relative_to_parent=2)
rows=[]
for i,c in enumerate(plan['cases']):
 before=copy.deepcopy(c);c['name']=c['name'].replace('_large_step_3845639951','_f32_step_2pow24_and_2pow32')
 c['default_scalar_dtype']=0;c['expected_state_creation_dtypes']=[0,0,0]
 c['cycles'][2]['default_scalar_dtype']=0;c['cycles'][5]['default_scalar_dtype']=0
 c['cycles'][2]['public_step_fills']=[dict(parameter=0,value=16777215)]
 c['cycles'][6]['public_step_fills']=[dict(parameter=0,value=4294967296)]
 c['expected_snapshot_count']+=2
 rows.append(dict(index=i,original=before,derived=copy.deepcopy(c)))
dump(OUT/'cases.json',plan)
dump(OUT/'case-derivation.json',dict(original=pin((BASIS/'cases.json').read_bytes()),derived=pin((OUT/'cases.json').read_bytes()),source_case_indices=list(range(16)),rows=rows))
driver_edits=[("0<=value<2**32 and float(value)==value,","0<=value<=2**32 and struct.unpack('<f',struct.pack('<f',float(value)))[0]==value,",1),("exact representable public F64 step input","exact representable public F32 step input",1),("step.dtype==torch.float64 and step.device.type=='cpu'","step.dtype==torch.float32 and step.device.type=='cpu'",1),("public fill preserves the held scalar F64 state object","public fill preserves the held scalar F32 state object",1),("struct.pack('<d',float(value)).hex()","struct.pack('<f',float(value)).hex()",1)]
raw,proof=edit((BASIS/'driver.py').read_bytes(),driver_edits);(OUT/'driver.py').write_bytes(raw);dump(OUT/'driver-inverse.json',proof)
common=[('adam-large-step-f64','adam-f32-step-boundary'),('adam_large_step_f64','adam_f32_step_boundary'),('ADAM_LARGE_STEP_F64','ADAM_F32_STEP_BOUNDARY')]
for name in ('collect.py','run.py'):
 oldraw=(BASIS/name).read_bytes();text=oldraw.decode();edits=[]
 for before,after in common:
  count=text.count(before);assert count;edits.append((before,after,count));text=text.replace(before,after)
 before='specs["expected_snapshot_count"]==3136' if name=='collect.py' else 'plan["expected_snapshot_count"]==3136'
 after=before.replace('3136','3168');assert text.count(before)==1;edits.append((before,after,1))
 new,proof=edit(oldraw,edits);(OUT/name).write_bytes(new);dump(OUT/(name[:-3]+'-inverse.json'),proof)
shutil.copyfile(BASIS/'environment-identity.json',OUT/'environment-identity.json')
contract=copy.deepcopy(json.loads((BASIS/'contract.json').read_bytes()))
contract.update(schema='heptatorch.adam-f32-step-boundary.reference-contract.v1',case_source=pin((OUT/'cases.json').read_bytes()),planned_snapshots=3168,step_dtypes=[0],power_boundary=plan['power_boundary'],known_step_exponent_domain=plan['known_step_exponent_domain'],original_large_step_reference=dict(bytes=2401073,sha256='77fe082819bbe596f79bd038d4340d0842b01f7efecf4dde5638fc9c4695f08c'),original_large_step_reference_resampled=False)
dump(OUT/'contract.json',contract);shutil.copyfile(ROOT/'check_source.py',OUT/'check_source.py')
(OUT/'README.md').write_text('# F32 step boundary reference16\n\nThis separate fixed-Torch matrix preserves all 16 parent Adam/AdamW, AMSGrad and maximize combinations. Parameters remain F64. All lazy scalar step states use F32. Public fill_ creates the exact inputs 2**24-1 and 2**32; real optimizer steps observe the crossing, rounded stalls, state identity and version increments. All 128 cycles, held objects and fourteen original reference fields remain. There are 3,168 snapshots. Source preparation alone grants no numerical qualification.\n\nThe unchanged original eleven provenance predicates, whole before/after custody, private lock, 1200-second child and 3600-second outer limits remain mandatory. Original F64 reference bytes are retained without resampling.\n')
for p in OUT.rglob('*'):
 if p.is_file():p.chmod(0o644)
dump(OUT/'source-index.json',dict(schema='heptatorch.adam-f32-step-boundary.reference-source.v1',files={p.relative_to(OUT).as_posix():pin(p.read_bytes())for p in sorted(OUT.rglob('*'))if p.is_file()}))
print(json.dumps(dict(status='PREPARED_SOURCE_ONLY',files=sum(p.is_file() for p in OUT.rglob('*')),source_manifest=pin((OUT/'source-index.json').read_bytes()),cases=pin((OUT/'cases.json').read_bytes())),sort_keys=True))
