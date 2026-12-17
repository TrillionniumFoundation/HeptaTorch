"""Complete Owner decoder: original 84-word views plus direct-leaf clone graph edges."""
import hashlib
from pathlib import Path
# Original profile supplied only the physical decoder path below.

HERE = Path(__file__).resolve().parent
BASIS = HERE / 'basis-owner.py'
BASIS_SHA = '8487397074e1163437b3f447dd52058f244febc1fbf3cf081911772e054c0a28'
EDITS = [
    ('''        need(row[7] == 0 or (node[4] == 1 and node[51] == 1 and node[5] == 44),
             "only a live differentiable nonleaf AsStrided view carries the retained bit")
''', '''        need(row[7] == 0 or (node[4] == 1 and node[5] in (17, 44) and node[51] == int(node[5] == 44)),
             "only an exact live differentiable AsStrided view or clone carries the retained bit")
'''),
    ('''        requires, is_view = bool(node[4]), bool(node[51])
''', '''        requires, is_view = bool(node[4]), bool(node[51])
        is_clone = node[5] == 17
'''),
    ('''        else:
            need(node[5:8] == (0, 0, 0) and node[9] == 0 and node[80:84] == (0, 0, 0, 0),
                 "nonview descriptor has no graph operation or base edge")
''', '''        elif is_clone:
            parent = node[6]
            need(requires and 0 < parent < index and node[7] == 0 and node[9] == 1,
                 "clone has exactly one earlier differentiable graph parent")
            immediate = self.node(parent)
            need(immediate[30] == immediate[38] == immediate[4] == 1
                 and immediate[40] < node[40] and immediate[72] == dtype
                 and immediate[5] == immediate[51] == 0,
                 "explicit direct-leaf clone parent is an older live F32 leaf")
            need(immediate[27] != node[27] and immediate[28] != node[28]
                 and node[80:84] == (0, 0, 0, 0) and node[26] == node[11] == node[50] == node[75] == 0,
                 "clone Storage and Version are independent with no base or incoming graph edge")
            dense, span = True, 1
            if count > 1:
                for step, size in sorted((step, size) for size, step in zip(shape, strides) if size > 1):
                    dense = dense and step == span
                    span *= size
                dense = dense and span == count
            need(dense and offset == 0 and len(physical) == count * 4
                 and storage[5] == version[3] == 1 and count <= 4096,
                 "entire bounded dense clone backing and exact exclusive owners")
        else:
            need(node[5:8] == (0, 0, 0) and node[9] == 0 and node[80:84] == (0, 0, 0, 0),
                 "nonview descriptor has no graph operation or base edge")
'''),
    ('''            need(requires and (not is_view or row[7] == 1) and node[45] == 1 and node[50] == 0,
''', '''            need(requires and (node[5] == 0 or row[7] == 1) and node[45] == 1 and node[50] == 0,
'''),
    ('''        expected[4:10] = (int(requires), 44 if is_view else 0, parent, 0, index, int(is_view))
''', '''        expected[4:10] = (int(requires), 44 if is_view else 17 if is_clone else 0, parent, 0, index, int(is_view or is_clone))
'''),
    ('''            requires_grad=requires, is_view=is_view, retains_grad=bool(row[7]), base_handle=base_handle, base_node=base_node,
''', '''            requires_grad=requires, is_view=is_view, is_clone=is_clone, retains_grad=bool(row[7]), base_handle=base_handle, base_node=base_node,
'''),
    ('''        graph = collections.Counter(value["graph_parent_node"] for value in tensors.values() if value["is_view"])
        leaf_nodes = {value["node"] for value in tensors.values() if not value["is_view"]}
        leaf_graph = collections.Counter(value["graph_parent_node"] for value in tensors.values()
            if value["is_view"] and value["graph_parent_node"] in leaf_nodes)
''', '''        graph = collections.Counter(value["graph_parent_node"] for value in tensors.values() if value["is_view"] or value["is_clone"])
        leaf_nodes = {value["node"] for value in tensors.values() if not value["is_view"] and not value["is_clone"]}
        leaf_graph = collections.Counter(value["graph_parent_node"] for value in tensors.values()
            if (value["is_view"] or value["is_clone"]) and value["graph_parent_node"] in leaf_nodes)
'''),
    ('''            need(value["storage_references"] == storages[value["storage"]]
''', '''            if value["is_clone"]:
                need(value["graph_parent_node"] in by_node, "clone parent owns a complete live Tensor row")
                parent = by_node[value["graph_parent_node"]]
                need(parent["incarnation"] < value["incarnation"] and parent["requires_grad"]
                     and not parent["is_view"] and not parent["is_clone"]
                     and parent["shape"] == value["shape"] and parent["dtype"] == value["dtype"]
                     and parent["storage"] != value["storage"] and parent["version_handle"] != value["version_handle"],
                     "clone edge independently binds the complete parent geometry and independent owners")
            need(value["storage_references"] == storages[value["storage"]]
'''),
    ('''                requires_grad=value["requires_grad"], grad_fn="AsStridedBackward0" if value["is_view"] else None,
                is_leaf=not value["requires_grad"] or not value["is_view"], retains_grad=value["retains_grad"],
''', '''                requires_grad=value["requires_grad"], grad_fn="AsStridedBackward0" if value["is_view"] else "CloneBackward0" if value["is_clone"] else None,
                is_leaf=not value["requires_grad"] or not (value["is_view"] or value["is_clone"]), retains_grad=value["retains_grad"],
'''),
    ('''    for name in ("leaf", "view", "leaf_gradient", "view_gradient", "seed"):
''', '''    for name in ("leaf", "alias", "clone", "leaf_gradient", "clone_gradient", "seed"):
'''),
]


def derive():
    raw = BASIS.read_bytes()
    if hashlib.sha256(raw).hexdigest() != BASIS_SHA:
        raise ValueError('whole original qualified retained Owner decoder')
    source = raw.decode()
    for before, after in EDITS:
        if source.count(before) != 1 or after in source:
            raise ValueError(('exact complete clone Owner decoder edit', before))
        source = source.replace(before, after)
    inverse = source
    for before, after in reversed(EDITS):
        if inverse.count(after) != 1:
            raise ValueError('whole Owner decoder inverse cardinality')
        inverse = inverse.replace(after, before)
    if inverse.encode() != raw or BASIS.read_bytes() != raw:
        raise ValueError('all original descriptor, table, geometry and physical comparison predicates recovered')
    return source, dict(original=dict(bytes=len(raw), sha256=BASIS_SHA),
        derived=dict(bytes=len(source.encode()), sha256=hashlib.sha256(source.encode()).hexdigest()),
        complete_original_inverse=True, edits=[dict(before=a, after=b, count=1) for a, b in EDITS],
        descriptor_words=84, all_tables_and_owner_census_preserved=True,
        original_physical_logical_geometry_version_predicates_preserved=True,
        clone_parent_edges_counted_from_complete_rows=True, host_tensor_arithmetic=False)


source, DERIVATION = derive()
scope = dict(__name__='clone720_complete_native_owner', __file__=str(HERE.parent / 'rankn_strided_retain_grad_v1' / 'observer.py'))
exec(compile(source, str(HERE / 'derived-clone-owner.py'), 'exec'), scope)
need, VALUES, FLAGS = scope['need'], scope['VALUES'], scope['FLAGS']
compare_state = scope['compare_state']


class Memory(scope['Memory']):
    def state(self, leaf, alias, clone, seed, owned, public):
        self.population(owned, public, include_gradients=True)
        def snapshot(token):
            return None if token is None else self.snapshot(token, leaf, require_public=token in public)
        def gradient(token):
            if token is None:
                return None
            node = self.node(self.row(1, token)[6])
            return None if not node[48] else self.snapshot(self.node(node[48])[24], leaf, require_public=False)
        root, aliased, copied, seed_value = map(snapshot, (leaf, alias, clone, seed))
        return dict(leaf=root, alias=aliased, clone=copied, leaf_gradient=gradient(leaf),
            clone_gradient=gradient(clone), seed=seed_value, relationships=dict(
                clone_is_leaf=False if copied is None else copied['identity']['tensor_impl'] == root['identity']['tensor_impl'],
                clone_shares_storage=False if copied is None else copied['shares_storage'],
                clone_base_is_leaf=False if copied is None else copied['identity']['base_is_input'],
                clone_and_leaf_version_equal=False if copied is None else copied['version'] == root['version']))
