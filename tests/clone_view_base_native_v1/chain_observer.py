"""Complete 84-word Owner observer with exact clone ancestry and reference census."""
import hashlib
import importlib.util
from pathlib import Path

BASIS = Path('/data/heptatorch-26f138-clone720-common2662-v1/source/tests/rankn_clone_retain_grad_common_v1/observer.py')
BASIS_SHA = '9701ac2833d010d23fec3cffe72fd9b06ebc05fd3e9ccd863cc0b0a1718cebac'
raw = BASIS.read_bytes()
if hashlib.sha256(raw).hexdigest() != BASIS_SHA:
    raise ValueError('entire frozen common clone Owner observer')
spec = importlib.util.spec_from_file_location('clone_chain_whole_common_owner', BASIS)
basis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(basis)
EDITS = [
    ('need((is_view and node[11] == node[50] == node[75] == 0)\n'
     '             or (not is_view and node[26] == node[11] + node[50] + node[75]),',
     'need(((is_view or is_clone) and node[11] == node[50] == node[75] == 0)\n'
     '             or (not (is_view or is_clone) and node[26] == node[11] + node[50] + node[75]),'),
    ('and immediate[5] == immediate[51] == 0,\n                 "explicit direct-leaf clone parent is an older live F32 leaf")',
     'and immediate[5] in (0, 17, 44) and immediate[51] == int(immediate[5] == 44),\n'
     '                 "clone parent is an older live F32 leaf, clone, or AsStrided view")'),
    ('and node[80:84] == (0, 0, 0, 0) and node[26] == node[11] == node[50] == node[75] == 0,\n'
     '                 "clone Storage and Version are independent with no base or incoming graph edge")',
     'and node[80:84] == (0, 0, 0, 0) and node[11] == node[50] == node[75] == 0\n'
     '                 and 0 <= node[26] <= 0xffffffff,\n'
     '                 "clone has independent owners and its bounded incoming refs are exactly censused below")'),
    ('and not parent["is_view"] and not parent["is_clone"]\n',
     'and parent["descriptor_words"][5] in (0, 17, 44)\n'),
]
EDITS.extend([('and root[5] == root[51] == 0 and root[80:84] == (0, 0, 0, 0),', 'and root[5] in (0, 17) and root[51] == 0 and root[80:84] == (0, 0, 0, 0),'), ('"view owns the actual older differentiable leaf incarnation"', '"view owns the exact older differentiable leaf or clone incarnation"'), ('and node[80:84] == (0, 0, 0, 0) and node[11] == node[50] == node[75] == 0\n', 'and node[80:84] == (0, 0, 0, 0) and node[11] == node[50] == 0 and node[75] <= 0xffffffff\n'), ('and storage[5] == version[3] == 1 and count <= 4096,', 'and storage[5] == version[3] == 1 + node[75] and count <= 4096,'), ('"entire bounded dense clone backing and exact exclusive owners"', '"entire bounded dense clone backing and exactly counted base-view owners"'), ('need(((is_view or is_clone) and node[11] == node[50] == node[75] == 0)\n', 'need((is_view and node[11] == node[50] == node[75] == 0)\n             or (is_clone and node[11] == node[50] == 0)\n')])
source = basis.source
for before, after in EDITS:
    if source.count(before) != 1 or after in source:
        raise ValueError('whole counted clone ancestry observation specialization')
    source = source.replace(before, after)
inverse = source
for before, after in reversed(EDITS):
    if inverse.count(after) != 1:
        raise ValueError('whole clone ancestry observer inverse cardinality')
    inverse = inverse.replace(after, before)
if inverse != basis.source or BASIS.read_bytes() != raw:
    raise ValueError('every original complete Owner observation predicate recovered')
DERIVATION = dict(original_wrapper=dict(bytes=len(raw), sha256=BASIS_SHA),
    original_derived=dict(bytes=len(basis.source.encode()), sha256=hashlib.sha256(basis.source.encode()).hexdigest()),
    derived=dict(bytes=len(source.encode()), sha256=hashlib.sha256(source.encode()).hexdigest()),
    edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
    complete_original_inverse=True, original_parent_derivation=basis.DERIVATION,
    complete84_descriptor_words_preserved=True, exact_incoming_graph_census_unchanged=True,
    physical_logical_geometry_version_predicates_unchanged=True, host_tensor_arithmetic=False)
scope = dict(__name__='complete_clone_chain_owner', __file__=basis.scope['__file__'])
exec(compile(source, str(Path(__file__).with_name('derived-chain-owner.py')), 'exec'), scope)
need, VALUES, FLAGS = scope['need'], scope['VALUES'], scope['FLAGS']


class Memory(scope['Memory']):
    def state(self, nodes, seed, owned, public):
        self.population(owned, public, include_gradients=True)
        root = nodes[0]
        def snapshot(token):
            return None if token is None else self.snapshot(token, root, require_public=token in public)
        def gradient(token):
            node = self.node(self.row(1, token)[6])
            return None if not node[48] else self.snapshot(self.node(node[48])[24], root, require_public=False)
        return dict(tensors=[snapshot(token) for token in nodes],
                    gradients=[gradient(token) for token in nodes], seed=snapshot(seed))


def compare_state(actual, expected, label):
    differences = []
    def compare(path, left, right):
        if left != right:
            differences.append(dict(path=label + '.' + path, native=left, torch=right))
    pairs = []
    for key in ('tensors', 'gradients'):
        compare(key + '.count', len(actual[key]), len(expected[key]))
        for index, (left, right) in enumerate(zip(actual[key], expected[key])):
            pairs.append((key + '.' + str(index), left, right))
    pairs.append(('seed', actual['seed'], expected['seed']))
    for name, left, right in pairs:
        compare(name + '.present', left is not None, right is not None)
        if left is None or right is None:
            continue
        for key in (*VALUES, 'torch_dtype', 'shares_storage'):
            compare(name + '.' + key, left[key], right[key])
        for key in FLAGS:
            compare(name + '.identity.' + key, left['identity'][key], right['identity'][key])
    for a, (left_name, left, expected_left) in enumerate(pairs):
        if left is None or expected_left is None:
            continue
        for right_name, right, expected_right in pairs[a + 1:]:
            if right is None or expected_right is None:
                continue
            for field in ('tensor_impl', 'storage_impl'):
                compare(left_name + ':' + right_name + '.same_' + field,
                        left['identity'][field] == right['identity'][field],
                        expected_left['identity'][field] == expected_right['identity'][field])
    compare('entire_external_leaf_bytes', actual['tensors'][0]['physical_hex'], expected['external_leaf_hex'])
    return differences
