"""Decode every chained F32 descriptor and its actual immediate graph owners."""
import hashlib
from pathlib import Path


HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "rankn_strided_autograd_v1/observer.py"
ORIGINAL_SHA256 = "c1823722fd026972268cc341e9983b87da1f7fa53b67c8d6218aeed48d49a295"


def derive():
    original = ORIGINAL.read_bytes()
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA256:
        raise ValueError("complete original direct-view physical decoder")
    edits = (
        ("parent == base_node and node[7] == 0 and node[9] == 1,",
         "parent > 0 and node[7] == 0 and node[9] == 1,"),
        ('"actual AsStrided graph operation and sole direct leaf edge"',
         '"actual AsStrided graph operation and sole immediate parent edge"'),
        ("            need(node[83] == 1 and node[75] == node[26] == node[11] == node[50] == 0,\n"
         '                 "view retains one root edge without unsupported view children or gradients")',
         "            immediate = self.node(parent)\n"
         "            need(0 < immediate[40] < node[40] and immediate[30] == immediate[38] == immediate[4] == 1\n"
         "                 and immediate[27:29] == node[27:29] and immediate[72] == dtype,\n"
         '                 "immediate graph parent has its own older live incarnation and shared storage")\n'
         "            need(parent == base_node or (immediate[5] == 44 and immediate[51] == 1\n"
         "                 and immediate[80:82] == node[80:82]),\n"
         '                 "intermediate graph parent is a true AsStrided view of the same root")\n'
         "            need(node[83] == 1 and node[75] == node[11] == node[50] == 0,\n"
         '                 "nonleaf view owns one root edge and no leaf, gradient or base-child references")'),
        ('        need(node[26] == node[11] + node[50] + node[75], "all internal references have declared graph/gradient/view owners")',
         "        if not is_view:\n"
         '            need(node[26] == node[11] + node[50] + node[75], "all leaf/gradient internal references have declared owners")\n'
         '        need(node[26] >= node[50] + node[75], "graph references cannot underflow other ownership")'),
        ("graph_references=node[11], gradient_references=node[50], view_children=node[75],",
         "graph_references=node[26] - node[50] - node[75], leaf_graph_references=node[11],\n"
         "            graph_parent_node=parent, gradient_references=node[50], view_children=node[75],"),
        ('graph = collections.Counter(value["base_node"] for value in tensors.values() if value["is_view"])',
         'graph = collections.Counter(value["graph_parent_node"] for value in tensors.values() if value["is_view"])'),
        ('                 and value["gradient_references"] == gradients[node]\n',
         '                 and value["gradient_references"] == gradients[node]\n'
         '                 and value["leaf_graph_references"] == (0 if value["is_view"] else graph[node])\n'),
        ('"public_count", "internal_references", "graph_references", "gradient_references",',
         '"public_count", "internal_references", "graph_references", "leaf_graph_references",\n'
         '                "graph_parent_node", "gradient_references",'),
    )
    source = original
    for old, new in edits:
        before, after = old.encode(), new.encode()
        if source.count(before) != 1 or after in source:
            raise ValueError("one exact chained physical-decoder edit")
        source = source.replace(before, after)
    restored = source
    for old, new in reversed(edits):
        if restored.count(new.encode()) != 1:
            raise ValueError("complete original physical-decoder inverse cardinality")
        restored = restored.replace(new.encode(), old.encode())
    if restored != original or ORIGINAL.read_bytes() != original:
        raise ValueError("every original geometry, descriptor and owner predicate recovered")
    return source


_source = derive()
_scope = {"__name__": "strided60016_physical_decoder", "__file__": str(ORIGINAL)}
exec(compile(_source, str(HERE / "derived-observer.py"), "exec"), _scope)
VALUES, FLAGS, need = (_scope[name] for name in ("VALUES", "FLAGS", "need"))
DERIVATION = {"original_sha256": ORIGINAL_SHA256,
              "derived_sha256": hashlib.sha256(_source).hexdigest(),
              "complete_original_inverse": True}


class Memory(_scope["Memory"]):
    def state(self, leaf, views, seed, owned, public):
        self.population(owned, public, include_gradients=True)
        root = self.snapshot(leaf, leaf, require_public=leaf in public)
        leaf_node = self.node(root["native_identity"]["node"])
        gradient = None if not leaf_node[48] else self.snapshot(
            self.node(leaf_node[48])[24], leaf, require_public=False)
        snapshots = [self.snapshot(view, leaf, require_public=view in public) for view in views]
        return dict(
            leaf=root, views=snapshots, leaf_gradient=gradient,
            view_gradients=[None] * len(snapshots),
            seed=None if seed is None else self.snapshot(seed, leaf, require_public=seed in public),
            relationships=[dict(
                view_base_is_leaf=view["identity"]["base_tensor_impl"] == root["identity"]["tensor_impl"],
                view_shares_storage=view["identity"]["storage_impl"] == root["identity"]["storage_impl"],
                view_and_leaf_version_equal=view["version"] == root["version"],
            ) for view in snapshots],
        )


def direct_state(value, index):
    """Project one observed view into the unchanged complete numerical comparator."""
    result = {name: value[name] for name in ("leaf", "leaf_gradient", "seed")}
    result.update(view=None if index is None else value["views"][index],
                  view_gradient=None if index is None else value["view_gradients"][index],
                  relationships=dict(view_base_is_leaf=False, view_shares_storage=False,
                                     view_and_leaf_version_equal=False) if index is None
                  else value["relationships"][index])
    for name in ("external_leaf_hex", "external_seed_hex"):
        if name in value:
            result[name] = value[name]
    return result


def compare_state(actual, expected, prefix):
    need(len(actual["views"]) == len(expected["views"])
         and len(actual["view_gradients"]) == len(expected["view_gradients"]),
         "every actual constructed graph view and nonleaf gradient is observed")
    indices = range(len(actual["views"])) if actual["views"] else (None,)
    differences = []
    for index in indices:
        differences.extend(_scope["compare_state"](
            direct_state(actual, index), direct_state(expected, index), prefix + ":view:" + str(index)))
    return differences
