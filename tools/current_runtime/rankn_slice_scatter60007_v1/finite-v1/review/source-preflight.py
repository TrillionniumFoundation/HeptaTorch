"""Freeze only new public finite sources and read this candidate's original cold."""
from pathlib import Path
import ast,collections,hashlib,importlib.util,json,struct,sys
ROOT=Path('/tmp/heptatorch_slice_scatter60007_v1')
HERE=ROOT/'finite-v1'
def pin(b):
 return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(path,value):
 with path.open('x') as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def functions(text):
 return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
sources={}
for path in sorted((HERE/'qualification').glob('*.py')):
 raw=path.read_bytes();ast.parse(raw,filename=str(path));compile(raw,str(path),'exec');sources[path.name]=pin(raw)
cases=module(HERE/'qualification/cases.py','slice_scatter_finite_preflight_cases')
core=module(HERE/'qualification/native_core.py','slice_scatter_finite_preflight_core')
plan=cases.plan()
assert len(plan['cases'])==37 and len(plan['controls'])==14
assert len({r['id']for r in plan['cases']+plan['controls']})==51
totals=collections.Counter()
for control,rows,orders in [(False,plan['cases'],cases.RELEASE_ORDERS),(True,plan['controls'],cases.CONTROL_RELEASE_ORDERS)]:
 for row in rows:
  for order in orders:totals.update(cases.counts(row,control))
expected=dict(frames=1890,owners=2810,snapshots=1186,fields=20162,relations=1588,relation_values=6352,refusals=546,late_rollback=102,stale_refusals=272)
assert dict(totals)==expected
geometry=[];raw_bits=[]
for row in plan['cases']:
 base=row['base'];axis=row['dim']%len(base['shape'])
 a,b,step,n=cases.slice_parameters(base['shape'][axis],row['start'],row['end'],row['step'])
 aa,bb,ss=slice(row['start'],row['end'],row['step']).indices(base['shape'][axis])
 assert (a,step,n)==(aa,ss,len(range(aa,bb,ss)))
 out=cases.expected_output(row);source=cases.source_row(row)
 assert set(cases.snapshot(out,0))==set(cases.FIELDS) and len(cases.FIELDS)==17
 geometry.append(dict(id=row['id'],clamped_start=a,clamped_end=b,step=step,length=n,public_python_slice_geometry_equal=True))
 if row.get('raw_bit_observation'):
  values=lambda r:list(struct.unpack('<'+'I'*(len(bytes.fromhex(r['physical_hex']))//4),bytes.fromhex(r['physical_hex'])))
  raw_bits.append(dict(id=row['id'],base_bits=values(base),source_bits=values(source),output_bits=values(out),raw_only=True))
 # This is serialization of ordinary operation arguments only; no process runs.
 class Wire:
  Payload=bytes
 command=core.operation(Wire,101,202,row['dim'],row['start'],row['end'],row['step'])
 assert command[:5]==(60007,1,1,101,202) and command[7]==32
 flags,start,end,step=struct.unpack('<4Q',command[6])
 assert flags==int(row['start'] is not None)|(int(row['end'] is not None)<<1)
 assert step==row['step']
assert len(raw_bits)==5
common=('digest','canonical','coordinates','data','tensor','logical','snapshot','zeroed')
old=functions((HERE/'templates/cases.py').read_text());new=functions((HERE/'qualification/cases.py').read_text())
assert all(old[n]==new[n] for n in common)
inverse=json.loads((HERE/'review/core-whole-inverse.json').read_text())
gate_inverse=json.loads((HERE/'review/gate-whole-inverses.json').read_text())
for name,row in gate_inverse['files'].items():
 assert (HERE/'qualification'/name).read_text()==row['after']
 back=row['after']
 for e in reversed(row['edits']):
  assert back.count(e['new'])==e['count'];back=back.replace(e['new'],e['old'])
 assert back==row['before']==(HERE/'templates'/name).read_text()
save(HERE/'qualification/plan.json',plan)
oldlock=json.loads((HERE/'templates/source-lock.json').read_text())
repository={}
for rel,fact in oldlock['repository'].items():
 raw=(ROOT/'repository'/rel).read_bytes();actual=pin(raw)
 assert all(actual[k]==v for k,v in fact.items());repository[rel]=actual
cold=json.loads((ROOT/'own-cold-v1/report.json').read_text())
package={}
for absolute,fact in cold['inputs'].items():
 path=Path(absolute);assert path.is_relative_to(ROOT)
 actual=pin(path.read_bytes());assert all(actual[k]==v for k,v in fact.items())
 package[str(path.relative_to(ROOT))]=actual
assert len(package)==89
for rel in ['own-cold-v1/report.json','own-cold-v1/native/build.json','own-cold-v1/native/manifest.json','own-cold-v1/native/heptatorch']:
 package[rel]=pin((ROOT/rel).read_bytes())
sources['plan.json']=pin((HERE/'qualification/plan.json').read_bytes())
lock=dict(schema='heptatorch.slice-scatter60007.qualification-sources.v1',qualification=sources,repository=repository,source_package=package)
save(HERE/'qualification/source-lock.json',lock)
binding=module(HERE/'qualification/binding.py','slice_scatter_preflight_own_cold')
binding.activate(ROOT/'repository',ROOT)
bound=binding.bind_build(ROOT/'own-cold-v1/native/build.json',ROOT/'own-cold-v1/native/heptatorch')
assert len(bound['artifacts'])==135 and bound['native_sha256']=='2dbac393a3e338a71e7feaa60002e5e32a03f60720ff57daa5e108de75804d1c'
report=dict(schema='heptatorch.slice-scatter60007.finite-source-preflight.v1',status='PASS_SOURCE_ONLY_AND_ORIGINAL_COLD_READ',
 native_executed=False,Torch_executed=False,native_lifecycles_planned=102,totals=expected,
 accepted_recipes=37,control_recipes=14,same_tensor_recipes=3,explicit_raw_bit_recipes=5,
 source_lock=pin((HERE/'qualification/source-lock.json').read_bytes()),qualification=sources,
 repository_helpers=len(repository),source_package_inputs=len(package),original_cold_artifacts=len(bound['artifacts']),
 common_case_functions_byte_equal=list(common),all_gate_whole_inverses=True,core_inverse=pin((HERE/'review/core-whole-inverse.json').read_bytes()),
 geometry=geometry,raw_bit_observations=raw_bits,
 official_comparison_performed=False,official_output_version_and_is_view=None,
 argument_and_candidate_arithmetic_boundary_categories=collections.Counter(r['category']for r in plan['controls']))
save(HERE/'review/source-preflight-report.json',report)
print(json.dumps({k:report[k]for k in ['status','source_lock','native_lifecycles_planned','totals','repository_helpers','source_package_inputs','original_cold_artifacts']},sort_keys=True))
