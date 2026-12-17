"""Complete mixed noAD/clone Owner reader with whole frozen-source inverse.

No native or Torch code is evaluated. Original tensor decoders keep every
physical, logical and 84-word descriptor predicate. Only the global population
census admits noAD rows beside the already supported F32 graph rows.
"""
import copy
import hashlib
import importlib.util
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
TESTS = HERE.parent
FROZEN = {
    "rankn_clone_autograd_v1/observer.py": "641ebb3f9f1fca02ec7ba12a0d1500df463720e16981355d984e8e871b7ca0b3",
    "rankn_strided_chained_autograd_fix_v1/observer.py": "d592e2bad4c735b57b2cbcfea93b8d58b57ba8203f2592acc49b1a8c0ed16d4a",
    "rankn_strided_autograd_v1/observer.py": "c1823722fd026972268cc341e9983b87da1f7fa53b67c8d6218aeed48d49a295",
    "rankn_views/observer.py": "8af3e34c5612c7663446b378952912f98735b151099928ae8b0f373bbbec2881",
    "rankn_tensor/observer.py": "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547",
}


def source_paths():
    return (Path(__file__).resolve(), *(TESTS / name for name in FROZEN))


def _load(name, tag):
    path = TESTS / name
    spec = importlib.util.spec_from_file_location(tag, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_frozen_bytes = {name: (TESTS / name).read_bytes() for name in FROZEN}
for _name, _raw in _frozen_bytes.items():
    if hashlib.sha256(_raw).hexdigest() != FROZEN[_name]:
        raise ValueError("complete original observer changed: " + _name)
_clone = _load("rankn_clone_autograd_v1/observer.py", "mixed_compare_frozen_clone_owner")
_noad = _load("rankn_views/observer.py", "mixed_compare_frozen_noad_owner")
need, WIDTH, base = _noad.need, _noad.WIDTH, _noad.base
ORIGINAL_SOURCE = _clone.source
if hashlib.sha256(ORIGINAL_SOURCE.encode()).hexdigest() != "9b22e4ed192f849662c4a03963adcebbfea1388b49d03fdab1acf86f6aed4cb7":
    raise ValueError("whole previously derived clone observer identity")

EDITS = (
    ('''        graph = collections.Counter(value["graph_parent_node"] for value in tensors.values() if value["is_view"] or value["is_copy"])
''', '''        graph = collections.Counter(value["graph_parent_node"] for value in tensors.values()
            if value["requires_grad"] and (value["is_view"] or value["is_copy"]))
'''),
    ('''            if (value["is_view"] or value["is_copy"]) and value["graph_parent_node"] in leaf_nodes)
''', '''            if value["requires_grad"] and (value["is_view"] or value["is_copy"])
            and value["graph_parent_node"] in leaf_nodes)
'''),
    ('''            if value["is_view"]:
                need(value["graph_parent_node"] in by_node, "every immediate graph edge belongs to a complete live Tensor row")
''', '''            if value["requires_grad"] and value["is_view"]:
                need(value["graph_parent_node"] in by_node, "every immediate graph edge belongs to a complete live Tensor row")
'''),
    ('''            if value["is_copy"]:
                need(value["graph_parent_node"] in by_node, "every op17 parent belongs to complete live Tensor population")
''', '''            if value["requires_grad"] and value["is_copy"]:
                need(value["graph_parent_node"] in by_node, "every op17 parent belongs to complete live Tensor population")
'''),
    ('''        holds = {value["geometry_hold"]: value["node"] for value in tensors.values()}
''', '''        holds = {value["geometry_hold"]: value["node"] for value in tensors.values() if value["rank"] > 4}
'''),
    ('''        geometry_storages = [value["geometry_storage"] for value in tensors.values()]
''', '''        geometry_storages = [value["geometry_storage"] for value in tensors.values() if value["rank"] > 4]
'''),
)
source = ORIGINAL_SOURCE
for _before, _after in EDITS:
    if source.count(_before) != 1 or _after in source:
        raise ValueError("one complete mixed population specialization site")
    source = source.replace(_before, _after)
_inverse = source
for _before, _after in reversed(EDITS):
    if _inverse.count(_after) != 1:
        raise ValueError("one complete mixed population inverse site")
    _inverse = _inverse.replace(_after, _before)
if _inverse != ORIGINAL_SOURCE:
    raise ValueError("entire original clone observer restores byte for byte")
_scope = dict(__name__="mixed_compare_complete_union_owner", __file__=str(HERE / "derived-owner.py"))
exec(compile(source, str(HERE / "derived-owner.py"), "exec"), _scope)
_GraphMemory = _scope["Memory"]
for _name, _raw in _frozen_bytes.items():
    if (TESTS / _name).read_bytes() != _raw:
        raise ValueError("complete original observer changed while loading")

DERIVATION = dict(
    schema="heptatorch.rankn-mixed-compare.complete-owner-union.v1",
    original_files={name: dict(bytes=len(_frozen_bytes[name]), sha256=pin) for name, pin in FROZEN.items()},
    original_clone_derived_source=dict(bytes=len(ORIGINAL_SOURCE.encode()), sha256=hashlib.sha256(ORIGINAL_SOURCE.encode()).hexdigest()),
    derived_source=dict(bytes=len(source.encode()), sha256=hashlib.sha256(source.encode()).hexdigest()),
    complete_original_clone_source_inverse=True,
    original_tensor_decoder_bodies_modified=False,
    all_original_84_word_physical_logical_and_storage_predicates_preserved=True,
    original_complete_population_census_preserved=True,
    explicit_population_extensions=["noAD views retain only real base-child edges", "inline noAD rows have no private geometry"],
    low_rank_AD_scope="F32 nonview factory leaves supplied with complete source witness and unchanged verified factory tensor",
    low_rank_general_AD_or_gradient_decode_claimed=False,
    edits=[dict(before=before, after=after, occurrences=1) for before, after in EDITS])


def source_witness(memory, token):
    return _noad.source_witness(memory, token)


class Memory(_GraphMemory):
    def __init__(self, raw, inline_leaves=None):
        super().__init__(raw)
        need(inline_leaves is None or isinstance(inline_leaves, dict), "explicit inline leaf witness mapping")
        self.inline_leaves = copy.deepcopy({} if inline_leaves is None else inline_leaves)
        for token, record in self.inline_leaves.items():
            need(type(token) is int and token > 0 and isinstance(record, dict)
                 and set(record) == {"witness", "tensor"}, "one complete factory witness and tensor per inline leaf")

    def _noad_fields(self, value, token, *, inline_leaf=False):
        row = self.row(1, token)
        node = self.node(row[6])
        need(all(node[word] == 0 for word in (5, 6, 7, 9, 11, 45, 48, 49, 50)),
             "noAD or explicit factory leaf has no invented operation, graph or gradient edge")
        need(node[4] == int(inline_leaf), "only the declared inline leaf requires gradients")
        storage, _ = self.storage(node[27])
        version = self.row(3, node[28])
        header = []
        if node[0] > 4:
            hold = self.row(6, node[13])
            _, geometry = self.storage(hold[2])
            header = list(struct.unpack_from("<8Q", geometry))
        return dict(value, is_copy=False, graph_parent_node=0, graph_references=0,
            gradient_references=0, bound_gradient_node=0, bound_gradient_incarnation=0,
            descriptor_words=list(node), tensor_row_words=list(row), storage_row_words=list(storage),
            version_row_words=list(version), geometry_header_words=header)

    def tensor(self, token, *, require_public=True, inspect_base=True):
        row = self.row(1, token)
        node = self.node(row[6])
        if token in self.inline_leaves:
            record = self.inline_leaves[token]
            need(source_witness(self, token) == record["witness"], "every actual inline source byte equals the explicit factory-plus-flag witness")
            value = record["tensor"]
            need(0 <= node[0] <= 4 and node[72] == 0 and node[4] == 1 and node[51] == 0,
                 "explicit inline F32 differentiable nonview factory leaf")
            need(value["token"] == token and value["node"] == row[6]
                 and value["incarnation"] == node[40] and value["rank"] == node[0]
                 and value["dtype"] == 0 and value["requires_grad"] is False and value["is_view"] is False,
                 "original verified noAD factory tensor binds the actual inline leaf generation")
            need(not require_public or value["public_count"] > 0, "released explicit inline leaf is inaccessible")
            return self._noad_fields(dict(value, requires_grad=True), token, inline_leaf=True)
        if any(node[word] for word in (4, 5, 6, 7, 9, 11, 45, 48, 49, 50)):
            # In particular an owned F32 gradient has requires_grad=False and
            # node[50]==1, so it must keep the complete original graph decoder.
            return _GraphMemory.tensor(self, token, require_public=require_public, inspect_base=inspect_base)
        value = _noad.Memory.tensor(self, token, require_public=require_public, inspect_base=inspect_base)
        return self._noad_fields(value, token)
