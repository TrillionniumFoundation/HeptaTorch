"""Read every native graph/Owner word for bounded chained AsStrided observations."""
import hashlib
import importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"rankn_strided_autograd_v1/observer.py"
ORIGINAL_SHA="c1823722fd026972268cc341e9983b87da1f7fa53b67c8d6218aeed48d49a295"
EDITS=(
    ('''            need(requires and node[5] == 44 and parent == base_node and node[7] == 0 and node[9] == 1,
                 "actual AsStrided graph operation and sole direct leaf edge")
''','''            need(requires and node[5] == 44 and parent != index and parent > 0 and node[7] == 0 and node[9] == 1,
                 "actual AsStrided graph operation and sole immediate parent edge")
            immediate = self.node(parent)
            need(immediate[40] < node[40] and immediate[30] == immediate[38] == immediate[4] == 1
                 and immediate[72] == dtype and immediate[27:29] == node[27:29],
                 "immediate graph parent is an older live AD Tensor with the same Storage/Version")
            need(parent == base_node or (immediate[51] == 1 and immediate[80:82] == node[80:82]),
                 "immediate graph parent has the same complete root incarnation")
'''),
    ('''            need(node[83] == 1 and node[75] == node[26] == node[11] == node[50] == 0,
                 "view retains one root edge without unsupported view children or gradients")
''','''            need(node[83] == 1 and node[75] == node[11] == node[50] == 0 and node[26] <= 0xffffffff,
                 "view owns one root edge, no leaf gradient references, and bounded internal incoming edges")
'''),
    ('''            graph_references=node[11], gradient_references=node[50], view_children=node[75],
''','''            graph_references=node[11], gradient_references=node[50], view_children=node[75],
            graph_parent_node=parent,
'''),
    ('''        graph = collections.Counter(value["base_node"] for value in tensors.values() if value["is_view"])
''','''        graph = collections.Counter(value["graph_parent_node"] for value in tensors.values() if value["is_view"])
        leaf_nodes = {value["node"] for value in tensors.values() if not value["is_view"]}
        leaf_graph = collections.Counter(value["graph_parent_node"] for value in tensors.values()
            if value["is_view"] and value["graph_parent_node"] in leaf_nodes)
'''),
    ('''        for value in tensors.values():
            node = value["node"]
''','''        for value in tensors.values():
            node = value["node"]
            if value["is_view"]:
                need(value["graph_parent_node"] in by_node, "every immediate graph edge belongs to a complete live Tensor row")
                parent = by_node[value["graph_parent_node"]]
                need(parent["incarnation"] < value["incarnation"] and parent["requires_grad"]
                     and parent["storage"] == value["storage"] and parent["version_handle"] == value["version_handle"],
                     "complete independent graph edge and generation census")
'''),
    ('''                "view_children", "base_handle", "base_incarnation", "version_snapshot", "geometry_hold",
''','''                "view_children", "graph_parent_node", "base_handle", "base_incarnation", "version_snapshot", "geometry_hold",
'''),
    ('''        need(node[26] == node[11] + node[50] + node[75], "all internal references have declared graph/gradient/view owners")
''','''        need((is_view and node[11] == node[50] == node[75] == 0)
             or (not is_view and node[26] == node[11] + node[50] + node[75]),
             "nonleaf internal graph references are fully counted by population; leaf references retain their original equation")
'''),
    ('''value["graph_references"] == graph[node]''','''value["graph_references"] == leaf_graph[node]'''),
)
raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:
    raise ValueError("whole frozen original 84-word native AD observer")
source=raw.decode()
for before,after in EDITS:
    if source.count(before)!=1 or after in source:
        raise ValueError("exact complete chained observer derivation")
    source=source.replace(before,after)
inverse=source
for before,after in reversed(EDITS):
    if inverse.count(after)!=1:
        raise ValueError("exact entire observer inverse")
    inverse=inverse.replace(after,before)
if inverse.encode()!=raw:
    raise ValueError("all original Owner and numerical predicates recover byte for byte")
scope={"__name__":"chain2411_complete_original_owner_observer","__file__":str(Path(__file__).resolve())}
exec(compile(source,str(HERE/"derived-complete-observer.py"),"exec"),scope)
need,VALUES,FLAGS=scope["need"],scope["VALUES"],scope["FLAGS"]
original_compare=scope["compare_state"]
DERIVATION=dict(original=dict(bytes=len(raw),sha256=ORIGINAL_SHA),
    derived=dict(bytes=len(source.encode()),sha256=hashlib.sha256(source.encode()).hexdigest()),
    complete_original_inverse=True,whole_physical_and_logical_byte_predicates_unchanged=True,
    edits=[dict(before=a,after=b,count=1) for a,b in EDITS])
if ORIGINAL.read_bytes()!=raw:
    raise ValueError("entire original observer unchanged through derivation")


class Memory(scope["Memory"]):
    def state(self,leaf,views,seed,owned,public):
        self.population(owned,public,include_gradients=True)
        root=self.snapshot(leaf,leaf,require_public=leaf in public)
        node=self.node(root["native_identity"]["node"])
        gradient=None if not node[48] else self.snapshot(self.node(node[48])[24],leaf,require_public=False)
        values=[self.snapshot(view,leaf,require_public=view in public) for view in views]
        seed_value=None if seed is None else self.snapshot(seed,leaf,require_public=seed in public)
        return dict(leaf=root,views=values,leaf_gradient=gradient,view_gradients=[None]*len(values),seed=seed_value,
            relationships=[dict(view_base_is_leaf=value["identity"]["base_tensor_impl"]==root["identity"]["tensor_impl"],
                view_shares_storage=value["identity"]["storage_impl"]==root["identity"]["storage_impl"],
                view_and_leaf_version_equal=value["version"]==root["version"]) for value in values])


def compare_state(actual,expected,label):
    differences=[]
    if len(actual["views"])!=len(expected["views"]):
        differences.append(dict(path=label+".views.length",native=len(actual["views"]),torch=len(expected["views"])))
    indices=range(max(1,min(len(actual["views"]),len(expected["views"]))))
    for index in indices:
        view=actual["views"][index] if index<len(actual["views"]) else None
        expected_view=expected["views"][index] if index<len(expected["views"]) else None
        left=dict(leaf=actual["leaf"],view=view,leaf_gradient=actual["leaf_gradient"],
            view_gradient=None if view is None else actual["view_gradients"][index],seed=actual["seed"],
            relationships=dict(view_base_is_leaf=False,view_shares_storage=False,view_and_leaf_version_equal=False)
                if view is None else actual["relationships"][index])
        right=dict(expected,view=expected_view,view_gradient=None if expected_view is None else expected["view_gradients"][index],
            relationships=dict(view_base_is_leaf=False,view_shares_storage=False,view_and_leaf_version_equal=False)
                if expected_view is None else expected["relationships"][index])
        differences.extend(original_compare(left,right,label+".edge-"+str(index)))
    return differences
