"""Add recursive Module.apply and argument-insensitive Identity construction."""
import ast,copy,hashlib,json,os
from pathlib import Path
D=Path(__file__).resolve().parent
BASE=Path('/workspace/HeptaTorch-root-sequential-v1/candidate-v1/heptatorch')
MODULE=Path('/workspace/HeptaTorch-module-dict-api-v1/upstream/module.py')
LINEAR=Path('/workspace/HeptaTorch-linear-api-v1/upstream/linear.py')
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def named(text):return {n.name:n for n in ast.parse(text).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def methods(node):return {n.name:n for n in node.body if isinstance(n,ast.FunctionDef)}
def dump(n):return ast.dump(n,include_attributes=False)
def stripped(n):
    n=copy.deepcopy(n);n.returns=None
    for a in n.args.posonlyargs+n.args.args+n.args.kwonlyargs+[n.args.vararg,n.args.kwarg]:
        if a is not None:a.annotation=None
    if n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):n.body.pop(0)
    return dump(n)
def main():
    before=(BASE/'nn.py').read_text();assert pin(before.encode())['sha256']=='ad0ef4912758130cbccd3cfed112683a7742004f21af4d5281a320473589bd80'
    apply='    def apply(self, fn):\n        """Apply a callback to each child recursively, then to this module."""\n        for module in self.children():\n            module.apply(fn)\n        fn(self)\n        return self\n\n'
    marker='    def train(self, mode=True):';assert before.count(marker)==1
    after=before.replace(marker,apply+marker,1)
    imarker='class Identity(Module):\n';assert after.count(imarker)==1
    identity='    def __init__(self, *args, **kwargs):\n        super().__init__()\n\n'
    after=after.replace(imarker,imarker+identity,1)
    assert after.replace(imarker+identity,imarker,1).replace(apply+marker,marker,1)==before
    old,new=named(before),named(after);assert set(old)==set(new)
    for k in old:
        if k not in ('Module','Identity'):assert dump(old[k])==dump(new[k]),k;continue
        om,nm=methods(old[k]),methods(new[k]);extra={'apply'} if k=='Module' else {'__init__'}
        assert set(nm)==set(om)|extra
        for name in om:assert dump(om[name])==dump(nm[name]),(k,name)
    upstream_module=MODULE.read_bytes();upstream_linear=LINEAR.read_bytes()
    assert pin(upstream_module)['sha256']=='6e1d498b3b1997725aae48fcda347149d2fa093f4f5854490268bb4af75b1b81'
    assert stripped(methods(new['Module'])['apply'])==stripped(methods(named(upstream_module.decode())['Module'])['apply'])
    assert stripped(methods(new['Identity'])['__init__'])==stripped(methods(named(upstream_linear.decode())['Identity'])['__init__'])
    for p in sorted(BASE.glob('*.py')):put(D/'candidate/heptatorch'/p.name,after.encode() if p.name=='nn.py' else p.read_bytes())
    proof={'status':'PASS_SOURCE_MATCHED_MODULE_API_ADDITIONS','before':pin(before.encode()),'after':pin(after.encode()),
           'changed':['Module.apply added','Identity.__init__ added'],'all_existing_methods_AST_unchanged':True,
           'all_other_named_AST_unchanged':True,'all_other_ten_modules_byte_identical':True,'complete_source_inverse':True,
           'new_method_AST_equal_to_fixed_upstream_after_removing_only_docstrings_and_annotations':True,
           'upstream_module':pin(upstream_module),'upstream_linear':pin(upstream_linear),'new_Torch_execution':False,'new_native_execution':False}
    put(D/'change.json',(json.dumps(proof,sort_keys=True,indent=2)+'\n').encode());put(D/'before-nn.py',before.encode())
    print(json.dumps(proof))
if __name__=='__main__':main()
