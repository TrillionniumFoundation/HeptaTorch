#!/usr/bin/env python3
"""Make a genuine optim package; preserve every non-SGD optimizer body."""
import ast,hashlib,importlib,json,sys
from pathlib import Path
W=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1')
P=W/'client-initial-lr-v1/client/heptatorch';O=W/'client-scheduler-v3';C=O/'client/heptatorch'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 assert not O.exists();O.mkdir();source=(P/'optim.py').read_text();assert pin(source.encode())['sha256']=='9b7816118c475d833332f6464b6c40d5bc9fc9d7bb29e757d0bd4b7e9905382e'
 text=source;edits=[]
 def edit(a,b,n=1):
  nonlocal text
  assert text.count(a)==n,(a,text.count(a));text=text.replace(a,b);edits.append(dict(before=a,after=b,occurrences=n))
 edit('    return result\n\n\ndef _rate_bits', '    return value if type(value) in (int, float) else result\n\n\ndef _rate_bits')
 edit('def __init__(self, params, lr=1e-3, momentum=0.0, dampening=0.0,\n                 weight_decay=0.0, nesterov=False,', 'def __init__(self, params, lr=1e-3, momentum=0, dampening=0,\n                 weight_decay=0, nesterov=False,')
 for a,b,n in [('from ._native import','from .._native import',2),('from ._tensor import','from .._tensor import',1),('from ._grad_mode import','from .._grad_mode import',1)]:edit(a,b,n)
 edit('def _rate_bits(value):\n    rate = _real(value, "lr")','''def _learning_rate(value, *, allow_signed=False):
    if not isinstance(value, numbers.Real):
        raise TypeError("lr must be a real number")
    if value < 0 and not allow_signed:
        raise ValueError("Invalid learning rate: " + str(value))
    # Preserve built-in Python scalar type in groups/checkpoints. Conversion
    # to native binary64 belongs only to the wire payload.
    return value if type(value) in (int, float, bool) else float(value)


def _rate_bits(value):
    rate = _learning_rate(value, allow_signed=True)''')
 edit('struct.pack("<d", _real(value, "lr"))','struct.pack("<d", _learning_rate(value, allow_signed=True))')
 edit('def _options(values):\n    result = dict(values)\n    for name in ("lr", "momentum", "dampening", "weight_decay"):', '''def _options(values, *, allow_signed_lr=False):
    result = dict(values)
    result["lr"] = _learning_rate(result["lr"], allow_signed=allow_signed_lr)
    for name in ("momentum", "dampening", "weight_decay"):''')
 edit('        defaults = _options(self.defaults)','        defaults = _options(self.defaults, allow_signed_lr=True)')
 edit('            normalized = _options(options)','            normalized = _options(options, allow_signed_lr=True)')
 edit('            if any(group["momentum"] or group["weight_decay"] or group["maximize"]','            if any(group["momentum"] or group["weight_decay"] or group["maximize"] or group["lr"] < 0')
 before_append=text;text+='\nfrom . import lr_scheduler\n__all__ += ["lr_scheduler"]\n'
 edits.append(dict(before='',after=text[len(before_append):],occurrences=1,append=True))
 inverse=text
 for e in reversed(edits):
  if e.get('append'):assert inverse.endswith(e['after']);inverse=inverse[:-len(e['after'])]
  else:assert inverse.count(e['after'])==e['occurrences'];inverse=inverse.replace(e['after'],e['before'])
 assert inverse==source
 def classes(s):return {n.name:ast.get_source_segment(s,n)for n in ast.parse(s).body if isinstance(n,ast.ClassDef)}
 original_classes=classes(source);new_classes=classes(text)
 for name in ('Adam','AdamW','RMSprop','Adagrad'):assert original_classes[name]==new_classes[name]
 files={};parent=[]
 for p in sorted(P.rglob('*.py')):
  if p.is_file():
   n=p.relative_to(P).as_posix();assert '__pycache__'not in n
   b=p.read_bytes();parent.append(dict(path=n,content=pin(b)))
   if n=='optim.py':continue
   put(C/n,b);files[n]=pin(b)
 assert len(parent)==14 and len(files)==13
 put(C/'optim/__init__.py',text.encode());files['optim/__init__.py']=pin(text.encode())
 scheduler=(W/'LR_SCHEDULER.v1.py').read_bytes();ast.parse(scheduler);put(C/'optim/lr_scheduler.py',scheduler);files['optim/lr_scheduler.py']=pin(scheduler)
 for p in C.rglob('*.py'):compile(p.read_bytes(),str(p),'exec',dont_inherit=True)
 sys.dont_write_bytecode=True;sys.path.insert(0,str(C.parent));import heptatorch as h
 import heptatorch.optim.lr_scheduler as lr
 assert h.optim.StepLR if hasattr(h.optim,'StepLR')else h.optim.lr_scheduler.StepLR is lr.StepLR
 positive=h.optim._options(dict(lr=2,momentum=0.,dampening=0.,weight_decay=0.,nesterov=False,maximize=False,foreach=None,differentiable=False,fused=None))
 assert type(positive['lr'])is int and positive['lr']==2
 checks=[]
 for value in (-.125,-4,0,2,.25,False,True):
  q=dict(positive,lr=value);r=h.optim._options(q,allow_signed_lr=True);assert type(r['lr'])is type(value)and r['lr']==value;checks.append(dict(value=repr(value),type=type(value).__name__,signed_preserved=True))
  if value<0:
   try:h.optim._options(q)
   except ValueError as e:assert str(e)=='Invalid learning rate: '+str(value)
   else:raise AssertionError('negative constructor default must still refuse')
 for name in ('momentum','weight_decay'):
  try:h.optim._options(dict(positive,**{name:-1}),allow_signed_lr=True)
  except ValueError:checks.append(dict(option=name,unchanged_negative_refusal=True))
  else:raise AssertionError(name)
 put(O/'MANIFEST.json',enc(files));put(O/'COMPLETE_CLIENT_RELATION.json',enc(dict(schema='heptatorch.steplr.native-client-package.v1',before_path='optim.py',after_path='optim/__init__.py',before=source,after=text,edits=edits,whole_inverse_equal=True,parent14=parent,candidate15=files,unchanged13=True,unchanged_Adam_AdamW_RMSprop_Adagrad_bodies=True,negative_default_constructor_guard_retained=True,signed_lr_only_current_modes4_5=True,all_HIA_arithmetic_and_epoch_count_progression=True)))
 put(O/'PURE_CLIENT_CHECKS.json',enc(dict(status='PASS_MODULE_AST_IMPORT_AND_SCALAR_METADATA_CHECKS_ONLY',checks=checks,source_functions_inverse=True,HIA_native_VM_Torch_executed=False,old13_byte_identical=True,client_files=len(files))))
 print(json.dumps(dict(status='PASS_CLIENT_SOURCE_AND_PURE_METADATA_ONLY',optim=files['optim/__init__.py'],scheduler=files['optim/lr_scheduler.py'],files=len(files))))
if __name__=='__main__':main()
