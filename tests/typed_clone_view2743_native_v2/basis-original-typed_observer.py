"""Typed full clone Owner observer; every original structural predicate retained."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHAIN = Path('/data/heptatorch-26f138-clone2696-chain168-native-v1/source/tests/clone_chain_native_v1/chain_observer.py')
CHAIN_SHA = '760a88d4ee68259aa20aaba73268ac3d5508598fab0efb3acb2f6ab6ee809738'
raw = CHAIN.read_bytes()
if hashlib.sha256(raw).hexdigest() != CHAIN_SHA:
    raise ValueError('entire unchanged chain168 Owner observer')
spec = importlib.util.spec_from_file_location('typed_clone_complete_chain_observer', CHAIN)
chain = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chain)
basis = (HERE / 'basis-complete-chain-owner.py').read_bytes()
proof = json.loads((HERE / 'owner-derivation.json').read_bytes())
pin = lambda value: dict(bytes=len(value),sha256=hashlib.sha256(value).hexdigest())
if basis != chain.source.encode() or pin(basis) != proof['original']:
    raise ValueError('every original effective chain predicate byte')
source = basis.decode()
for edit in proof['edits']:
    if source.count(edit['before']) != edit['count'] or edit['after'] in source:
        raise ValueError('whole counted dtype/byte-width specialization')
    source = source.replace(edit['before'],edit['after'])
inverse = source
for edit in reversed(proof['edits']):
    if inverse.count(edit['after']) != edit['count']:
        raise ValueError('whole counted Owner decoder inverse')
    inverse = inverse.replace(edit['after'],edit['before'])
if inverse.encode() != basis or pin(source.encode()) != proof['derived'] or CHAIN.read_bytes() != raw:
    raise ValueError('entire original Owner decoder recovered and unchanged')
scope = dict(__name__='complete_typed_clone_owner',__file__=chain.scope['__file__'])
exec(compile(source,str(HERE/'derived-typed-chain-owner.py'),'exec'),scope)
Memory, VALUES, FLAGS = scope['Memory'],scope['VALUES'],scope['FLAGS']


def state(raw,leaf,clone,seed,owned,public):
    memory = Memory(raw)
    memory.population(owned,public,include_gradients=True)
    def snapshot(token):
        return None if token is None else memory.snapshot(token,leaf,require_public=token in public)
    node = memory.node(memory.row(1,leaf)[6])
    grad = None if not node[48] else memory.snapshot(memory.node(node[48])[24],leaf,require_public=False)
    return dict(leaf=snapshot(leaf),clone=snapshot(clone),seed=snapshot(seed),leaf_gradient=grad)


def compare(actual,expected,label):
    differences = []
    def check(name,left,right):
        if left != right:
            differences.append(dict(path=label+'.'+name,native=left,torch=right))
    pairs = []
    for name in ('leaf','clone','seed','leaf_gradient'):
        left,right = actual[name],expected[name]
        check(name+'.present',left is not None,right is not None)
        if left is None or right is None:
            continue
        pairs.append((name,left,right))
        for key in (*VALUES,'torch_dtype','shares_storage'):
            check(name+'.'+key,left[key],right[key])
        for key in FLAGS:
            check(name+'.identity.'+key,left['identity'][key],right['identity'][key])
    for index,(lname,left,lexpect) in enumerate(pairs):
        for rname,right,rexpect in pairs[index+1:]:
            for key in ('tensor_impl','storage_impl'):
                check(lname+':'+rname+'.same_'+key,
                    left['identity'][key]==right['identity'][key],
                    lexpect['identity'][key]==rexpect['identity'][key])
    check('complete_external_leaf_bytes',actual['leaf']['physical_hex'],expected['external_leaf_hex'])
    check('complete_external_seed_bytes',actual['seed']['physical_hex'],expected['external_seed_hex'])
    return differences
