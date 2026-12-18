from pathlib import Path
import json,hashlib,re,shutil
base=Path('/tmp/HeptaTorch-root-recovery-v1/l1_loss3602_v3')
out=Path('/tmp/HeptaTorch-root-recovery-v1/mse_loss3608_v2');out.mkdir(exist_ok=False)
parent=Path('/tmp/HeptaTorch-root-recovery-v1/l1-v3-source-admission/aggregate.hepta').read_bytes()
assert len(parent)==11625678 and hashlib.sha256(parent).hexdigest()=='7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00'
functions=dict((m.group(1),m.group(0)) for m in re.finditer(r'^fn ([^(]+)\(.*?^end\n',parent.decode(),re.M|re.S))
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
derivations={}
def derived(filename,oldname,newname,changes):
 old=functions[oldname];body=old;steps=[]
 for before,after in [('fn '+oldname+'(','fn '+newname+'(')]+changes:
  count=body.count(before);assert count>0,(filename,before)
  body=body.replace(before,after);steps.append(dict(before=before,after=after,count=count))
 header='hia-asm.v1 hepta.hia.program.v8 mse_loss3608_'+filename.replace('.hepta','').replace('-','_')+'\n'
 raw=(header+body).encode();(out/filename).write_bytes(raw)
 inverse=body
 for step in reversed(steps):
  assert inverse.count(step['after'])==step['count'],(filename,step)
  inverse=inverse.replace(step['after'],step['before'])
 assert inverse==old
 derivations[filename]=dict(original_function=oldname,new_function=newname,original=pin(old.encode()),derived_body=pin(body.encode()),file=pin(raw),header=header,steps=steps)
derived('binary.hepta','l1loss3595_binary','mse3602_binary',[('"function":"l1loss3595_scalar_binary"','"function":"mse3602_scalar_binary"')])
derived('scalar-binary.hepta','l1loss3595_scalar_binary','mse3602_scalar_binary',[('"function":"mulf"','"function":"native_softmax_exact_mul"')])
old_abs='  abs_operation:u64 = const() {"value":26}\n  absolute_value:u64 = call(as,abs_operation,ad) {"function":"unary"}'
new_square='  square_operation:u64 = const() {"value":3}\n  absolute_value:u64 = call(as,square_operation,ad,ad) {"function":"mse3602_binary"}'
derived('tensor.hepta','l1loss3595_tensor','mse3602_tensor',[('"function":"l1loss3595_binary"','"function":"mse3602_binary"'),(old_abs,new_square)])
derived('wire.hepta','l1loss3595_command','mse3602_command',[('"function":"l1loss3595_tensor"','"function":"mse3602_tensor"'),('"function":"l1loss3595_emit"','"function":"mse3602_emit"')])
derived('emit.hepta','l1loss3595_emit','mse3602_emit',[('const() {"value":60120}','const() {"value":60121}')])
command=(base/'command.hepta').read_text().replace('l1_loss3599_command_v1','mse_loss3608_command_v1').replace('60120','60121').replace('l1loss3595_command','mse3602_command').replace('l1loss3595_previous_command','mse3602_previous_command')
(out/'command.hepta').write_text(command)
for name in ['basis-call-checker.py','basis-source-checker.py','basis-ssa-slot-checker.py','basis-dense-builder.py']:
 shutil.copyfile(base/name,out/name)
for name in ['Loss.cpp','LICENSE','source-index.json']:
 p=out/'official'/name;p.parent.mkdir(exist_ok=True);shutil.copyfile(base/'official'/name,p)
(out/'helper-derivations.json').write_text(json.dumps(derivations,sort_keys=True,indent=2)+'\n')
interface=dict(schema='heptatorch.mse-loss3608.interface.v1',parent=pin(parent),functions=3608,public_opcode=60121,record_words=['60121','1','1','input_handle','target_handle','reduction','0','0'],reductions=dict(none=0,mean=1,sum=2),input_dtype='F32',target_dtype='F32',computation=['exact local subtraction','exact local multiplication of the same difference tensor','original exact L1 sum/mean reduction'],autograd='Existing recorded subtract, multiply and reduction graphs; input and target broadcast reductions retained',source_scope='CPU F32 ordinary public handles with inherited geometry and broadcasting',source_only=True,native_built=False,public_API_qualified=False,full_PyTorch_rewrite_complete=False)
(out/'interface.json').write_text(json.dumps(interface,sort_keys=True,indent=2)+'\n')
print(json.dumps(dict(status='PREPARED_SIX_MSE_HELPERS_WITH_WHOLE_FIVE_HELPER_INVERSES',helpers=list(derivations),files=len(list(out.rglob('*')))),sort_keys=True))
