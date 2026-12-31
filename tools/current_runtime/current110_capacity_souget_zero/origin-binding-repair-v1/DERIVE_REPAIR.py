"""Rebind one proven source origin and every transitive strict controller identity."""
import ast,copy,gzip,hashlib,json,shutil
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-capacity-zero-origin-binding-repair-v1')
DURABLE=Path('/workspace/heptatorch-capacity-zero-origin-binding-repair-v1')
PREFIX='runtime/current110_capacity_souget_zero'
TEST='tests/current110_capacity_souget_zero/origin-binding-repair-v1'
OLD_ORIGIN={'bytes':42712,'sha256':'b21a7167aac74c5c2f473ce99fd50464606008bbc4a0f2483db628f913086a7c'}
NEW_ORIGIN={'bytes':23305,'sha256':'75e0894da68bb939a41187b8dec61cf6292f7266b4269613c3ba585f04e307fb'}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def literal(b,n):
 t=ast.parse(b);rows=[x for x in t.body if isinstance(x,ast.Assign)and any(isinstance(y,ast.Name)and y.id==n for y in x.targets)];need(len(rows)==1,'unique literal assignment '+n);return ast.literal_eval(rows[0].value)
def segment(b,n):
 s=b.decode();t=ast.parse(s);rows=[x for x in t.body if isinstance(x,ast.Assign)and any(isinstance(y,ast.Name)and y.id==n for y in x.targets)];need(len(rows)==1,'unique assignment segment '+n);return ast.get_source_segment(s,rows[0])
def main():
 prior=ROOT/'prior';repo=ROOT/'repaired';need(not repo.exists(),'create-only repaired checkout');shutil.copytree(prior,repo)
 constants=json.loads((ROOT/'PRIOR_CHECK_CONSTANTS.json').read_bytes());paths=constants['PATHS'];doc=json.loads((ROOT/'PRIOR_COMPLETE_OVERLAY_INVERSES.json').read_bytes());chains={r['name']:r for r in doc['files']};changes={};records={}
 def edit(path,a,b,label):
  raw=(repo/path).read_bytes();a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b
  need(raw.count(a)==1,'one exact repair site '+label);at=raw.index(a);result=raw[:at]+b+raw[at+len(a):];need(result[:at]+a+result[at+len(b):]==raw,'entire immediate inverse '+label)
  row=dict(offset=at,before=pin(raw),after=pin(result),before_utf8=a.decode(),after_utf8=b.decode())
  if path not in changes:changes[path]=dict(before=dict(pin(raw),whole_utf8=raw.decode()),steps=[])
  changes[path]['steps'].append(row);changes[path]['after']=dict(pin(result),whole_utf8=result.decode());(repo/path).write_bytes(result)
  names=[n for n,p in paths.items()if p==path]
  if names:
   need(len(names)==1,'unique chain name');c=chains[names[0]];need(c['after']['whole_utf8'].encode()==raw,'prior full inverse endpoint');c['steps'].append(copy.deepcopy(row));c['after']=dict(pin(result),whole_utf8=result.decode())
  return result
 def assign(name,key,value):
  path=paths[name];raw=(repo/path).read_bytes();return edit(path,segment(raw,key),key+' = '+repr(value),name+'.'+key)
 old_fragment='profile["source_origin_index"] == '+json.dumps(OLD_ORIGIN)
 new_fragment='profile["source_origin_index"] == '+json.dumps(NEW_ORIGIN)
 machine=edit(paths['machine'],old_fragment,new_fragment,'the entire strict origin literal')
 gate_path=paths['gate'];gate_old=(repo/gate_path).read_bytes();v=literal(gate_old,'CI_CONTROLLER_PINS');need(v['machine']==pin((prior/paths['machine']).read_bytes()),'prior complete machine admission pin');v['machine']=pin(machine);gate=assign('gate','CI_CONTROLLER_PINS',v)
 frozen_path=paths['frozen'];old_frozen=(repo/frozen_path).read_bytes();f=json.loads(old_frozen);need({k:f['shared_ci_admission'][k]for k in ('bytes','sha256')}==pin(gate_old),'original admission binding');f['shared_ci_admission'].update(pin(gate));frozen=edit(frozen_path,old_frozen,enc(f),'complete frozen document with only shared admission identity updated')
 bridge=assign('original3043','FROZEN_IDENTITY',pin(frozen))
 for name,b in [('MACHINE_PIN',machine),('ORIGINAL3043_PIN',bridge),('ORIGINAL3043_INPUTS_PIN',frozen)]:assign('ci',name,(len(b),pin(b)['sha256']))
 wfpath='.github/workflows/current110-capacity-souget-zero.yml';wfraw=(repo/wfpath).read_bytes();wf=json.loads(wfraw);oldwf=copy.deepcopy(wf);wf['name']+='; exact source-origin binding'
 steps=wf['jobs']['cold-build']['steps'];check=[x for x in steps if 'CHECK_FORMAL.py'in x.get('run','')];need(len(check)==1,'one original formal preflight command');check[0]['run']+='python3 -I -S -B '+TEST+'/CHECK_ACTUAL_CONDITION.py --repo "$GITHUB_WORKSPACE" --output "$CURRENT110_CI_ROOT/origin-binding-regression.json"\n'
 same=copy.deepcopy(wf);same['name']=oldwf['name'];next(x for x in same['jobs']['cold-build']['steps']if 'CHECK_FORMAL.py'in x.get('run',''))['run']=next(x for x in oldwf['jobs']['cold-build']['steps']if 'CHECK_FORMAL.py'in x.get('run',''))['run'];need(same==oldwf,'every original workflow stage cap and command unchanged')
 edit(wfpath,wfraw,enc(wf),'complete workflow, only name and pure regression added')
 for row in doc['files']:
  b=row['before']['whole_utf8'].encode();value=b
  for s in row['steps']:
   a,c=s['before_utf8'].encode(),s['after_utf8'].encode();o=s['offset'];need(pin(value)==s['before']and value[o:o+len(a)]==a,'whole forward chain');value=value[:o]+c+value[o+len(a):];need(pin(value)==s['after'],'whole forward result')
  need(value==row['after']['whole_utf8'].encode()==(repo/paths[row['name']]).read_bytes(),'entire14 final output')
  for s in reversed(row['steps']):
   a,c=s['before_utf8'].encode(),s['after_utf8'].encode();o=s['offset'];need(pin(value)==s['after']and value[o:o+len(c)]==c,'whole reverse chain');value=value[:o]+a+value[o+len(c):];need(pin(value)==s['before'],'whole reverse result')
  need(value==b,'complete canonical restoration')
 inverse_path='tools/current_runtime/current110_capacity_souget_zero/COMPLETE_OVERLAY_INVERSES.json.gz';inverse=gzip.compress(enc(doc),mtime=0);(repo/inverse_path).write_bytes(inverse)
 expected={n:pin((repo/n).read_bytes())for n in constants['EXPECTED']};need(len(expected)==25,'same complete25 prepared overlay')
 checkerpath='tests/current110_capacity_souget_zero/CHECK_FORMAL.py'
 for name,value in [('EXPECTED',expected),('INVERSE',pin(inverse))]:
  raw=(repo/checkerpath).read_bytes();edit(checkerpath,segment(raw,name),name+'='+repr(value),'preflight '+name)
 target="  need(pydefs(pairs[n][0])==pydefs(candidate),'all full original algorithms with only exact derived count literals '+n)"
 replacement="""  if n=='machine':
   old_origin = __OLD_FRAGMENT__
   new_origin = __NEW_FRAGMENT__
   need(candidate.count(new_origin)==1 and pairs[n][0].count(old_origin)==1,'one exact whole source-origin binding correction')
   candidate=candidate.replace(new_origin,old_origin)
  need(pydefs(pairs[n][0])==pydefs(candidate),'all full original algorithms with only exact derived count literals and proven source-origin binding '+n)""".replace('__OLD_FRAGMENT__',repr(old_fragment.encode())).replace('__NEW_FRAGMENT__',repr(new_fragment.encode()))
 edit(checkerpath,target,replacement,'normalize only the exact actual-origin literal for canonical algorithm comparison')
 for n,r in changes.items():
  value=r['after']['whole_utf8'].encode()
  for s in reversed(r['steps']):
   a,b=s['before_utf8'].encode(),s['after_utf8'].encode();at=s['offset'];need(pin(value)==s['after']and value[at:at+len(b)]==b,'whole repair reverse');value=value[:at]+a+value[at+len(b):];need(pin(value)==s['before'],'whole repair reverse pin')
  need(value==r['before']['whole_utf8'].encode()==(prior/n).read_bytes(),'complete cp107 controller recovered')
  if n.endswith('.py'):ast.parse((repo/n).read_bytes());compile((repo/n).read_bytes(),n,'exec')
 profile=(repo/PREFIX/'PROFILE.json').read_bytes();p=json.loads(profile);need(profile==(prior/PREFIX/'PROFILE.json').read_bytes(),'complete profile unchanged')
 for n,r in p['files'].items():need((repo/PREFIX/n).read_bytes()==(prior/PREFIX/n).read_bytes()and pin((repo/PREFIX/n).read_bytes())==r,'all110 whole bytes unchanged')
 for n in ('machine','gate','frozen','original3043','ci'):
  raw=(repo/paths[n]).read_bytes()
  for stale in [pin((prior/paths[x]).read_bytes())['sha256']for x in ('machine','gate','frozen','original3043')]:need(stale.encode()not in raw,'no stale active transitive identity '+n)
 need(OLD_ORIGIN['sha256'].encode()not in (repo/paths['machine']).read_bytes(),'no stale active origin literal')
 report=dict(schema='heptatorch.capacity-zero.machine-origin-repair.full-derivation.v1',status='PASS_EXACT_ORIGIN_AND_TRANSITIVE_BINDINGS',prior_commit='6c96bf2c8bd20bc866a665dff8353be49973835a',old_origin=OLD_ORIGIN,new_origin=NEW_ORIGIN,changed_files=changes,inverse_before=constants['INVERSE'],inverse_after=pin(inverse),complete_inverse_chains=len(doc['files']),complete_inverse_steps=sum(len(r['steps'])for r in doc['files']),all110_complete_bytes_unchanged=True,all14_limits=p['original14_limits'],workflow_stages_and_budgets_unchanged=True,original3043_population=3043,batches=24,children=48,worker_seconds=1200,outer_seconds=1300,memory_bytes=4294967296,native_or_CI_executed=False)
 regression=dict(fixtures=json.loads((ROOT/'FIXTURES.json').read_bytes()),controls={n:dict(path=paths[n],**pin((repo/paths[n]).read_bytes()))for n in ('machine','entry','supervisor','gate','frozen','original3043','ci')},profile=dict(path=PREFIX+'/PROFILE.json',**pin(profile)),checker=dict(path=checkerpath,**pin((repo/checkerpath).read_bytes())))
 (DURABLE/'COMPLETE_REPAIR_DERIVATION.json').write_bytes(enc(report))
 (ROOT/'REPAIRED_EXPECTED.json').write_bytes(enc(expected))
 (ROOT/'REGRESSION_INPUTS.json').write_bytes(enc(regression))
 print(json.dumps(dict(status=report['status'],changed_files=len(changes),inverse=pin(inverse),steps=report['complete_inverse_steps'],report=pin(enc(report))),sort_keys=True))
if __name__=='__main__':main()
