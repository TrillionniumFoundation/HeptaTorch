"""Add only the private native-copy method and ordinary default loader."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def main():
    p=argparse.ArgumentParser();p.add_argument('--basis',type=Path,required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    a.output.mkdir(parents=True,exist_ok=False);target=a.output/'heptatorch';target.mkdir()
    before={x.name:x.read_bytes() for x in sorted(a.basis.glob('*.py'))};assert len(before)==12
    after=dict(before)
    tensor=before['_tensor.py'].decode();marker='    def fill_(self, value):\n';assert tensor.count(marker)==1
    method=(a.source/'tensor_state_copy.py').read_text();tensor=tensor.replace(marker,method+'\n'+marker,1);after['_tensor.py']=tensor.encode()
    nn=before['nn.py'].decode();old='from collections import OrderedDict\n';new='from collections import OrderedDict, namedtuple\n';assert nn.count(old)==1;nn=nn.replace(old,new,1)
    marker='class Module:';assert nn.count(marker)==1;helper=(a.source/'incompatible_keys.py').read_text();nn=nn.replace(marker,helper+marker,1)
    # Only the first extra_repr belongs to Module.
    marker='    def extra_repr(self):\n';assert marker in nn;methods=(a.source/'module_load_state_dict.py').read_text();nn=nn.replace(marker,methods+'\n'+marker,1);after['nn.py']=nn.encode()
    assert tensor.replace(method+'\n','',1).encode()==before['_tensor.py']
    assert nn.replace(methods+'\n','',1).replace(helper,'',1).replace(new,old,1).encode()==before['nn.py']
    checks={}
    for name in before:
        btree=ast.parse(before[name]);atree=ast.parse(after[name]);compile(atree,name,'exec')
        if name=='_tensor.py':
            c=next(n for n in atree.body if isinstance(n,ast.ClassDef) and n.name=='Tensor');c.body=[n for n in c.body if not(isinstance(n,ast.FunctionDef) and n.name=='_copy_state_no_grad_')]
        elif name=='nn.py':
            atree.body=[n for n in atree.body if not(isinstance(n,ast.ClassDef) and n.name=='_IncompatibleKeys')]
            imp=next(n for n in atree.body if isinstance(n,ast.ImportFrom) and n.module=='collections');imp.names=[n for n in imp.names if n.name!='namedtuple']
            c=next(n for n in atree.body if isinstance(n,ast.ClassDef) and n.name=='Module');c.body=[n for n in c.body if not(isinstance(n,ast.FunctionDef) and n.name in ['_load_from_state_dict','load_state_dict'])]
        assert ast.dump(atree)==ast.dump(btree)
        (target/name).write_bytes(after[name]);checks[name]={'before':pin(before[name]),'after':pin(after[name]),'original_AST_unchanged':True}
    for kind,table in [('before',before),('after',after)]:
        (a.output/kind).mkdir()
        for name in ['_tensor.py','nn.py']:(a.output/kind/name).write_bytes(table[name])
    (a.output/'report.json').write_text(json.dumps({'status':'PASS_WHOLE_FILE_AST_INVERSE','files':checks,'changed':['_tensor.py','nn.py'],'native_executed':False,'torch_executed':False},sort_keys=True,indent=2)+'\n')
    print(json.dumps({'status':'PASS_WHOLE_FILE_AST_INVERSE','changed':{k:pin(after[k]) for k in ['_tensor.py','nn.py']}}))
if __name__=='__main__':main()
