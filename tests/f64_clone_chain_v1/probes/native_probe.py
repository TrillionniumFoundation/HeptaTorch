#!/usr/bin/env python3
"""New bounded counterexample only; no previous or broader native qualification is granted."""
import argparse,hashlib,importlib.util,json,os,stat,struct,sys
from pathlib import Path
ROOT=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch')
BASE=Path('/tmp/HeptaTorch-f64clone-chain-gap-v1')
BINARY=BASE/'candidate/native/heptatorch'
SHA='00c8f0d11438db1f8e38886fe2946dac16396c1ad1b61487b89d9ef34bde1a37'
ORIGINAL=ROOT/'tests/f64_clone_autograd_smoke_v1'
def hashfile(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
assert hashfile(BINARY)==SHA
assert hashfile(ORIGINAL/'binding.py')=='b1db8fec245232e136c06ba4e580bfcd383e4685c384412eb318489f80d79d9b'
sys.path.insert(0,str(ORIGINAL))
import binding
native,wire=binding.native_modules()
transport=binding.load(ROOT/'tests/common2699_f64_factory_successor_v1/transport.py','f64chain_existing_full_transport')
assert hashfile(ROOT/'tests/common2699_f64_factory_successor_v1/transport.py')=='d1eb6550440e610fac48db70843d7d59ede9c601ed6c82bd828c152a78622d44'
Live,Replay=transport.classes(native)
p=argparse.ArgumentParser(allow_abbrev=False)
p.add_argument('--mode',choices=('native','replay'),required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--evidence',type=Path)
a=p.parse_args()
assert bool(a.evidence)==(a.mode=='replay')
a.output.mkdir(parents=True,exist_ok=False)
lock=json.loads((ROOT/'tests/common2699_f64_factory_successor_v1/source-lock.json').read_bytes())
pins={rel:pin for rel,pin in lock['fixed_sources'].items() if rel.startswith(('tests/numeric_predicates/','tests/half_logical/','tests/differentiable_view_native_review/'))}
for rel in ('tests/f64_clone_autograd_smoke_v1/binding.py','tests/common2699_f64_factory_successor_v1/transport.py','tests/common2699_f64_factory_successor_v1/source-lock.json'):
 pins[rel]=binding.identity(ROOT/rel)
for rel,pin in pins.items():
 assert binding.identity(ROOT/rel)==pin
 target=a.output/'producer'/rel;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/rel).read_bytes())
expected=json.loads((a.evidence/'report.json').read_bytes()) if a.evidence else None
results=[]
for index,(shape,data,op) in enumerate((([2],struct.pack('<2d',1.,-2.),18),([],struct.pack('<d',1.),143))):
 directory=(a.evidence if a.evidence else a.output)/('case-%02d'%index)
 s=(Replay if a.evidence else Live)(BINARY,wire,directory,binding.read)
 n=native.Observer(s,wire,{})
 try:
  g,rng=n.begin()
  leaf=n.create(4,shape,data,True)
  first=n.one(op,leaf,*(() if op==18 else (1,)))['value']
  before=n.s.owner();memory=native.Memory(before['bytes']);node=memory.node(first);parent=memory.node(leaf)
  n.check('actual first clone op17/parent/requires', [node[4],node[5],node[6],node[9]],[1,17,parent[8],1])
  n.check('actual first independent Storage and Version',[node[27]!=parent[27],node[28]!=parent[28]],[True,True])
  first_observation={'descriptor84':list(node),'parent_descriptor84':list(parent),'owner_sha256':binding.sha(before['bytes'])}
  refusals=[]
  for second in (18,143):
   command=(second,first) if second==18 else (second,first,1)
   request=wire.packet([command])
   status,records,old,new=n.issue(request)
   n.check('real missing clone-chain behavior status',status,7)
   n.check('complete refusal whole Owner equality',new,old)
   n.check('no successful partial clone result',records,[])
   refusals.append({'command':list(command),'status':status,'records':records,
                    'request_sha256':binding.sha(request),'owner_before_sha256':binding.sha(old['bytes']),
                    'owner_after_sha256':binding.sha(new['bytes']),'complete_owner_equal':new==old})
  n.one(41,first);n.one(41,leaf);n.end(g,rng)
  result={'case':index,'shape':shape,'first_clone_opcode':op,'first_clone':first_observation,
          'second_clone_refusals':refusals,'checks':n.checks}
 finally:finished=s.finish()
 record={'result':result,'transport':finished};results.append(record)
 if expected is not None:assert record==expected['results'][index]
 binding.save(a.output/('result-%02d.json'%index),record)
for rel,pin in pins.items():
 assert binding.identity(ROOT/rel)==pin==binding.identity(a.output/'producer'/rel)
assert hashfile(BINARY)==SHA
report={'status':'OBSERVED_F64_CLONE_CHAIN_COMPATIBILITY_BLOCKER' if a.mode=='native' else 'PASS_FULL_RAW_COUNTEREXAMPLE_REPLAY',
        'mode':a.mode,'candidate_source_sha256':'e3495440def4f7572ba1fbe78a29e482f69744f6b90a44eb8089d0194dcbc538',
        'candidate_native_sha256':SHA,'sessions':2,'first_clones_succeeded':2,'second_clones_refused':4,
        'refusal_status':7,'results':results,'source_files':pins,
        'frames':sum(r['transport']['frames'] for r in results),
        'owner_reads':sum(r['transport']['owner_reads'] for r in results),
        'compatibility_or_full_PyTorch_pass_claimed':False,
        'original_native_predicates_and_transport_unchanged':True}
binding.save(a.output/'report.json',report)
print(json.dumps({k:report[k] for k in ('status','sessions','second_clones_refused','frames','owner_reads')}))

