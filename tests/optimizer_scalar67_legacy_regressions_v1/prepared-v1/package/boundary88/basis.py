#!/usr/bin/env python3
"""Exercise the versioned binary64 constructor through complete public frames."""
import argparse,hashlib,importlib.util,json,struct,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
NATIVE={'bytes':12734464,'sha256':'998fe0299ee6c817db12fac8ea9a889f733ca380345fd4b7717a74f5096a7a15'}
SOURCE={'bytes':10952002,'sha256':'59a98317a91e5d020c42843dd7e295a6bf775a7db41bbfcd0d773d6e8bb2923a'}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open('x') as f:json.dump(v,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def load_wire():
 spec=importlib.util.spec_from_file_location('frozen_original_public_wire',HERE/'public_wire.py');W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
 def parse(raw):
  need(len(raw)>=32,'whole public response header')
  magic,version,count,status=struct.unpack_from('<8s3Q',raw)
  need(magic==b'HTORSP03' and version==3,'unchanged complete public response envelope')
  W.last_status=status;rows=[];at=32
  for _ in range(count):
   need(at+32<=len(raw),'whole public response record')
   opcode,error,value,size=struct.unpack_from('<4Q',raw,at);at+=32
   need(at+size<=len(raw),'whole public response payload')
   rows.append(dict(opcode=opcode,error=error,value=value,payload=raw[at:at+size]));at+=size
  need(at==len(raw),'every response byte consumed')
  return rows
 W.parse=parse;return W
def wide(W,commands,version=1):
 b=bytearray(W.packet(commands));b[:8]=b'HTOPT064';struct.pack_into('<Q',b,24,version);return bytes(b)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--binary',type=Path,required=True);ap.add_argument('--source',type=Path,required=True);ap.add_argument('--plan',type=Path,required=True);ap.add_argument('--plan-sha256',required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args()
 inputs={p.resolve():pin(p.read_bytes()) for p in (args.binary,args.source,args.plan,HERE/'public_wire.py',Path(__file__))}
 need(inputs[args.binary.resolve()]==NATIVE and inputs[args.source.resolve()]==SOURCE,'actual full source and native binding')
 need(inputs[args.plan.resolve()]['sha256']==args.plan_sha256,'whole frozen construction plan')
 plan=json.loads(args.plan.read_text());need(len(plan['cases'])==256,'all algorithms and override masks')
 args.output.mkdir(parents=True,exist_ok=False);W=load_wire();n=W.Session(args.binary,args.output/'session');rows=[];status='FAIL';failure=None
 def run(commands,versioned=False,error=0):
  body=wide(W,commands) if versioned else W.packet(commands)
  result=n.issue(body,[] if error else [c[0] for c in commands]);need(W.last_status==error,'exact expected public status')
  need(all(r['error']==0 for r in result),'all successful record statuses');return result
 def one(command,versioned=False,error=0):
  result=run([command],versioned,error);return result[0] if result else None
 def audit():need(one((53,))['value']==1,'full runtime audit')
 def group(opt,index,params,words):
  record=one((74,opt,index));other=one((74,opt,index),True);need(record==other,'identical old and versioned group inventory')
  raw=record['payload'];need(len(raw)==80+16*len(params),'whole group inventory extent')
  q=struct.unpack('<'+'Q'*(len(raw)//8),raw);need(q[:2]==(index,len(params)) and record['value']==len(params),'group position and count')
  need(list(q[2:10])==words,'every persisted binary64 option bit')
  for i,p in enumerate(params):
   generation,token=q[10+2*i:12+2*i];need(generation>0 and token==p,'whole public parameter identity')
   need(one((75,opt,index,i))['value']==p,'retained parameter publication')
   st=one((76,opt,index,i));sw=struct.unpack('<'+'Q'*(len(st['payload'])//8),st['payload'])
   need(len(sw)==8 and sw[0]>0 and all(v==0 for v in sw[1:]) and st['value']==0,'construction leaves every optimizer state lazy')
  return raw.hex()
 try:
  audit();tensor0=n.create(dict(shape=[2],values=[1.25,-2.5],requires=True,dtype=4));tensor1=n.create(dict(shape=[2],values=[3.5,4.25],requires=True,dtype=4));tensor2=n.create(dict(shape=[2],values=[5.5,-6.25],requires=True,dtype=4))
  original=[n.tensor(t) for t in (tensor0,tensor1,tensor2)]
  for case in plan['cases']:
   defaults=[int(x,16) for x in case['defaults']];overrides=[int(x,16) for x in case['overrides']];expected=[int(x,16) for x in case['expected']];mask=case['mask']
   initial=[1,1,mask,*[overrides[i] if mask&(1<<i) else 0 for i in range(8)],tensor0]
   created=one((71,case['algorithm'],W.Payload(W.Q(defaults)),W.Payload(W.Q(initial))),True);opt=created['value']
   need(opt>0 and struct.unpack('<4Q',created['payload'])==(1,1,1,0),'complete binary64 optimizer creation')
   first=group(opt,0,[tensor0],expected);audit()
   one((72,opt),False,4);one((72,opt),True,4)
   need(group(opt,0,[tensor0],expected)==first,'unsupported wide arithmetic leaves options and membership unchanged')
   complement=127-mask;added_words=[overrides[i] if complement&(1<<i) else defaults[i] for i in range(8)]
   added=one((79,opt,W.Payload(W.Q([1,complement,*[overrides[i] if complement&(1<<i) else 0 for i in range(8)],tensor1]))),True)
   need(struct.unpack('<4Q',added['payload'])==(2,2,2,0),'complete binary64 add-group inventory')
   second=group(opt,1,[tensor1],added_words);need(group(opt,0,[tensor0],expected)==first,'old group bits survive reallocating its optimizer blob')
   old_words=[0x3dcccccd,0x3f000000,0x3f400000,0x3089705f,0,0,0,0]
   one((79,opt,W.Payload(W.Q([1,0,*([0]*8),tensor2]))),False,7)
   one((79,opt,W.Payload(W.Q([1,0,*([0]*8),tensor0]))),True,7)
   need(group(opt,1,[tensor1],added_words)==second,'rejected legacy and duplicate groups leave persisted state unchanged')
   one((73,opt,0));one((73,opt,1),True);one((78,opt),bool(mask&1));audit()
   need([n.tensor(t) for t in (tensor0,tensor1,tensor2)]==original,'creation, refusals, zero-grad without gradients, and release preserve all parameter fields')
   rows.append(dict(name=case['name'],algorithm=case['algorithm'],mask=mask,first_group_hex=first,added_group_hex=second,status='PASS_PUBLIC_BITS_AND_LIFECYCLE'))
  # Check that legacy configuration objects keep their original carrier and routing.
  legacy=[0x3dcccccd,0x3f000000,0x3f400000,0x3089705f,0,0,0,0]
  old=one((71,1,W.Payload(W.Q(legacy)),W.Payload(W.Q([1,1,0,*([0]*8),tensor0]))));oldopt=old['value'];group(oldopt,0,[tensor0],legacy)
  one((79,oldopt,W.Payload(W.Q([1,0,*([0]*8),tensor1]))),True,7)
  one((72,oldopt));group(oldopt,0,[tensor0],legacy);one((78,oldopt));audit()
  # Numeric rejection and acceptance are planned independently of the executed HIA.
  negative=[]
  for item in plan['invalid_defaults']:
   default=[int(x,16) for x in item['words']]
   one((71,1,W.Payload(W.Q(default)),W.Payload(W.Q([1,1,0,*([0]*8),tensor0]))),True,7);audit();negative.append(item['name'])
  edge=[]
  for item in plan['valid_defaults']:
   default=[int(x,16) for x in item['words']]
   got=one((71,2,W.Payload(W.Q(default)),W.Payload(W.Q([1,1,0,*([0]*8),tensor0]))),True)
   group(got['value'],0,[tensor0],default);one((78,got['value']));audit();edge.append(item['name'])
  for version in (0,2,(1<<64)-1):
   need(n.issue(wide(W,[(53,)],version),[])==[] and W.last_status==100,'unsupported protocol version rejects before state change')
  audit()
  # Actual attached-gradient lifecycle and retained alias behavior.
  default=[int(x,16) for x in plan['cases'][0]['defaults']]
  got=one((71,2,W.Payload(W.Q(default)),W.Payload(W.Q([1,1,0,*([0]*8),tensor0]))),True);opt=got['value']
  grad=n.create(dict(shape=[2],values=[0.5,-0.25],requires=False,dtype=4));one((92,tensor0,grad));need(one((91,tensor0))['value']==grad,'published attached gradient alias')
  before=n.tensor(grad);one((72,opt),True,4);need(n.tensor(grad)==before,'unsupported step preserves the complete attached gradient')
  one((73,opt,0),True);zeroed=n.tensor(grad);need(zeroed['logical_hex']=='00000000000000000000000000000000' and zeroed['version']==before['version']+1,'wide zero_grad mutates retained gradient alias once')
  one((73,opt,1));need(one((91,tensor0))['value']==0,'set_to_none clears the attached gradient');need(n.tensor(grad)==zeroed,'retained gradient survives clear')
  one((78,opt));need(n.tensor(grad)==zeroed,'retained gradient survives optimizer drop');one((41,grad))
  for token in (tensor2,tensor1,tensor0):one((41,token))
  audit();status='PASS_BINARY64_PUBLIC_CONSTRUCTION_AND_LIFECYCLE'
 except BaseException:failure=traceback.format_exc()
 finally:
  try:terminal=n.finish()
  except BaseException:terminal={'failure':traceback.format_exc()};status='FAIL'
  unchanged=all(pin(p.read_bytes())==identity for p,identity in inputs.items())
  if not unchanged:status='FAIL'
  report=dict(schema='heptatorch.adam-scalar64-public-construction.v1',status=status,failure=failure,cases=len(rows),rows=rows,terminal=terminal,source=SOURCE,native=NATIVE,inputs={str(p):v for p,v in inputs.items()},all_inputs_unchanged=unchanged,only_public_protocol_used=True,process_memory_accessed=False,wide_optimizer_step_implemented=False,whole_pytorch_rewrite_complete=False)
  if status!='FAIL':report.update(invalid_defaults=negative,valid_defaults=edge,unsupported_versions=3,legacy_creation_and_no_gradient_step=True,attached_gradient_lifecycle=True)
  save(args.output/'report.json',report);print(json.dumps({k:report[k] for k in ('status','cases','failure')},sort_keys=True),flush=True)
 return int(status=='FAIL')
if __name__=='__main__':raise SystemExit(main())
