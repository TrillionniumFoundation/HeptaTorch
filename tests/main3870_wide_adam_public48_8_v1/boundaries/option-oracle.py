from pathlib import Path
import argparse,hashlib,json,math,random,struct
parser=argparse.ArgumentParser(allow_abbrev=False)
parser.add_argument('--output',type=Path,required=True)
R=parser.parse_args().output
R.mkdir(parents=True,exist_ok=False)
def word(x):return struct.unpack('<Q',struct.pack('<d',x))[0]
def value(x):return struct.unpack('<d',struct.pack('<Q',x))[0]
def option(field,bits):
 x=value(bits)
 return int(field<=4 and (0.0<=x<1.0 if field in (1,2) else 0.0<=x))
def defaults(args):return int(all(option(i,args[i]) for i in range(5)) and args[5] in (0,1) and args[6] in (0,1) and args[7]==0)
edges=[word(x) for x in [0.0,-0.0,math.ulp(0.0),-math.ulp(0.0),0.5,0.9,0.999,1e-8,1e-3,math.nextafter(1.0,0.0),1.0,math.nextafter(1.0,2.0),-0.5,-1.0,float('inf'),-float('inf'),float.fromhex('0x1.fffffffffffffp+1023'),float.fromhex('0x1p-1022'),float.fromhex('0x0.fffffffffffffp-1022')]]
edges += [0x7ff0000000000001,0x7ff8000000000000,0x7fffffffffffffff,0xfff0000000000001,0xfff8000000000000,0xffffffffffffffff,word(1.0-2.0**-26),word(2.0**-1073),word(-1e-8)]
assert len(edges)==28 and len(set(edges))==28
cases=[];seen=set()
def case(fn,args,expected):
 key=(fn,tuple(args))
 if key in seen:return
 seen.add(key);cases.append(dict(function=fn,arguments=args,expected=dict(status='returned',values=[expected])))
for f in range(5):
 for b in edges:case('adam_scalar64_option_valid',[f,b],option(f,b))
for f in [5,6,7,(1<<64)-1]:
 for b in [0,word(0.5),0x7ff8000000000000]:case('adam_scalar64_option_valid',[f,b],option(f,b))
rng=random.Random(370064)
for _ in range(128):
 f=rng.randrange(0,8);b=rng.getrandbits(64);case('adam_scalar64_option_valid',[f,b],option(f,b))
base=[word(1e-3),word(0.9),word(0.999),word(1e-8),word(0.0),0,0,0]
case('adam_scalar64_defaults_valid',base,defaults(base))
for f in range(5):
 for b in edges:
  args=base.copy();args[f]=b;case('adam_scalar64_defaults_valid',args,defaults(args))
for f in [5,6,7]:
 for v in [0,1,2,(1<<64)-1]:
  args=base.copy();args[f]=v;case('adam_scalar64_defaults_valid',args,defaults(args))
for a in (0,1):
 for m in (0,1):
  args=base.copy();args[5]=a;args[6]=m;case('adam_scalar64_defaults_valid',args,defaults(args))
assert len(cases)<=512
work=dict(schema='hepta.hia.agent.workload.v1',cases=cases,warmup_iterations=0,repetitions=1)
raw=(json.dumps(work,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
(R/'workload.json').write_bytes(raw)
compact=(json.dumps(work,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
assert len(cases)==426 and len(compact)==62903 and hashlib.sha256(compact).hexdigest()=='afd034c4daac1d5b4b65a8482c5c8ab8abc2641684f9b62bf7ea055651f54687'
(R/'workload-compact.json').write_bytes(compact)
obj=dict(schema='hepta.hia.agent.objective.v1',metric='artifact_bytes',required_claims=['core_admission','encoding_check'],allow_unchanged=True,min_improvement_ratio=0.0,require_net_benefit=False)
cost=dict(schema='hepta.hia.agent.cost-policy.v1',expected_invocations='0',external_costs=dict(model_tokens=None,model_wall_ns=None,discovery_wall_ns=None),external_costs_complete=False)
for n,x in [('objective.json',obj),('cost-policy.json',cost)]: (R/n).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
f32=lambda x:struct.unpack('<f',struct.pack('<f',x))[0]
bits32=lambda x:struct.unpack('<I',struct.pack('<f',x))[0]
demos=[]
for beta in [0.9,0.999,math.nextafter(1.0,0.0),1.0-2.0**-26]:
 demos.append(dict(beta64_bits=f'{word(beta):016x}',premature_beta32_bits=f'{bits32(beta):08x}',correct_complement32_bits=f'{bits32(1.0-beta):08x}',premature_complement32_bits=f'{bits32(1.0-f32(beta)):08x}',scalar64_constructor_accepts=bool(0.0<=beta<1.0),premature32_constructor_accepts=bool(0.0<=f32(beta)<1.0)))
meta=dict(schema='heptatorch.adam-scalar64-options-independent-oracle.v1',status='ORACLE_PREPARED_NATIVE_VALIDATION_PENDING',cases=len(cases),option_cases=sum(x['function']=='adam_scalar64_option_valid' for x in cases),defaults_cases=sum(x['function']=='adam_scalar64_defaults_valid' for x in cases),oracle='CPython IEEE binary64 comparisons after struct.unpack from exact uint64 payload; no HIA implementation imported',pytorch_commit='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',pytorch_path='torch/optim/adam.py',native_executed=False,Torch_executed=False,workload=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),regressions=demos,complete_optimizer_qualification=False)
(R/'oracle.json').write_text(json.dumps(meta,sort_keys=True,indent=2)+'\n')
print(json.dumps(meta,sort_keys=True))
