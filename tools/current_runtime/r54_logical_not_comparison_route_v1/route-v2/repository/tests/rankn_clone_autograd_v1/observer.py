"""Decode all 84 descriptor words and complete Owner tables for clone graphs."""
import hashlib
import importlib.util
from pathlib import Path

HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"rankn_strided_chained_autograd_fix_v1/observer.py"
ORIGINAL_SHA="d592e2bad4c735b57b2cbcfea93b8d58b57ba8203f2592acc49b1a8c0ed16d4a"
raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA: raise ValueError("entire original chained Owner observer")
spec=importlib.util.spec_from_file_location("clone_original_chain_owner",ORIGINAL)
chain=importlib.util.module_from_spec(spec);spec.loader.exec_module(chain)
original=chain.source
EDITS=(
('''        requires, is_view = bool(node[4]), bool(node[51])
''','''        requires, is_view = bool(node[4]), bool(node[51])
        is_copy = node[5] == 17
'''),
('''        else:
            need(node[5:8] == (0, 0, 0) and node[9] == 0 and node[80:84] == (0, 0, 0, 0),
                 "nonview descriptor has no graph operation or base edge")
''','''        elif is_copy:
            parent = node[6]
            need(requires and 0 < parent < index and node[7] == 0 and node[9] == 1
                 and node[80:84] == (0, 0, 0, 0), "actual independent op17 CloneBackward edge")
            immediate = self.node(parent)
            need(immediate[40] < node[40] and immediate[30] == immediate[38] == immediate[4] == 1
                 and immediate[72] == dtype and immediate[5] in (0, 44),
                 "copy retains an older admitted leaf/view parent, never another copy")
            need(node[27] != immediate[27] and node[28] != immediate[28]
                 and storage[5] == version[3] == 1 and offset == 0 and len(physical) == count * 4,
                 "compact copied data and Version are exclusive and independent of the source")
            need(node[11] == node[26] == node[45] == node[48] == node[49] == node[50] == node[75] == 0,
                 "copy has no incoming graph, retained gradient or view-root owner")
        else:
            need(node[5:8] == (0, 0, 0) and node[9] == 0 and node[80:84] == (0, 0, 0, 0),
                 "nonview descriptor has no graph operation or base edge")
'''),
('''            need(requires and not is_view and node[45] == 1 and node[50] == 0,
''','''            need(requires and not is_view and not is_copy and node[45] == 1 and node[50] == 0,
'''),
('''        expected[4:10] = (int(requires), 44 if is_view else 0, parent, 0, index, int(is_view))
''','''        expected[4:10] = (int(requires), 44 if is_view else 17 if is_copy else 0, parent, 0, index, int(is_view or is_copy))
'''),
('''            requires_grad=requires, is_view=is_view, base_handle=base_handle, base_node=base_node,
''','''            requires_grad=requires, is_view=is_view, is_copy=is_copy, base_handle=base_handle, base_node=base_node,
'''),
('''        graph = collections.Counter(value["graph_parent_node"] for value in tensors.values() if value["is_view"])
        leaf_nodes = {value["node"] for value in tensors.values() if not value["is_view"]}
        leaf_graph = collections.Counter(value["graph_parent_node"] for value in tensors.values()
            if value["is_view"] and value["graph_parent_node"] in leaf_nodes)
''','''        graph = collections.Counter(value["graph_parent_node"] for value in tensors.values() if value["is_view"] or value["is_copy"])
        leaf_nodes = {value["node"] for value in tensors.values() if not value["is_view"] and not value["is_copy"]}
        leaf_graph = collections.Counter(value["graph_parent_node"] for value in tensors.values()
            if (value["is_view"] or value["is_copy"]) and value["graph_parent_node"] in leaf_nodes)
'''),
('''            need(value["storage_references"] == storages[value["storage"]]
''','''            if value["is_copy"]:
                need(value["graph_parent_node"] in by_node, "every op17 parent belongs to complete live Tensor population")
                parent = by_node[value["graph_parent_node"]]
                need(parent["incarnation"] < value["incarnation"] and parent["requires_grad"]
                     and not parent["is_copy"] and parent["shape"] == value["shape"]
                     and parent["storage"] != value["storage"] and parent["version_handle"] != value["version_handle"],
                     "independent copy edge, generation, shape and Storage/Version census")
            need(value["storage_references"] == storages[value["storage"]]
'''),
('''                requires_grad=value["requires_grad"], grad_fn="AsStridedBackward0" if value["is_view"] else None,
                is_leaf=not value["requires_grad"] or not value["is_view"], retains_grad=False,
''','''                requires_grad=value["requires_grad"], grad_fn="AsStridedBackward0" if value["is_view"] else "CloneBackward0" if value["is_copy"] else None,
                is_leaf=not value["requires_grad"] or not (value["is_view"] or value["is_copy"]), retains_grad=False,
'''),
)
source=original
for before,after in EDITS:
    if source.count(before)!=1 or after in source: raise ValueError(("exact complete copy observer specialization",before))
    source=source.replace(before,after)
inverse=source
for before,after in reversed(EDITS):
    if inverse.count(after)!=1: raise ValueError("complete original observer inverse")
    inverse=inverse.replace(after,before)
if inverse!=original or ORIGINAL.read_bytes()!=raw: raise ValueError("all original observer byte predicates retained")
scope=dict(__name__="clone_complete_owner_observer",__file__=str(HERE/"derived-owner.py"))
exec(compile(source,str(HERE/"derived-owner.py"),"exec"),scope)
need,VALUES,FLAGS=scope["need"],scope["VALUES"],scope["FLAGS"]
DERIVATION=dict(original_sha256=ORIGINAL_SHA,original_derived_sha256=hashlib.sha256(original.encode()).hexdigest(),
    derived_sha256=hashlib.sha256(source.encode()).hexdigest(),complete_original_inverse=True,
    all_physical_and_logical_byte_predicates_unchanged=True,edits=[dict(before=a,after=b,count=1) for a,b in EDITS])


class Memory(scope["Memory"]):
    def state(self,leaf,views,copied,seed,owned,public):
        self.population(owned,public,include_gradients=True)
        root=self.snapshot(leaf,leaf,require_public=leaf in public)
        node=self.node(root["native_identity"]["node"])
        gradient=None if not node[48] else self.snapshot(self.node(node[48])[24],leaf,require_public=False)
        return dict(leaf=root,views=[self.snapshot(v,leaf,require_public=v in public) for v in views],
            copy=None if copied is None else self.snapshot(copied,leaf,require_public=copied in public),
            leaf_gradient=gradient,view_gradients=[None]*len(views),copy_gradient=None,
            seed=None if seed is None else self.snapshot(seed,leaf,require_public=seed in public))


def compare_state(actual,expected,label):
    differences=[]
    def compare(left,right,path):
        if left is None or right is None:
            if left!=right: differences.append(dict(path=path,native=left,torch=right))
            return
        for name in (*VALUES,"shares_storage"):
            if left[name]!=right[name]: differences.append(dict(path=path+"."+name,native=left[name],torch=right[name]))
        for name in FLAGS:
            if left["identity"][name]!=right["identity"][name]:
                differences.append(dict(path=path+".identity."+name,native=left["identity"][name],torch=right["identity"][name]))
    for name in ("leaf","copy","leaf_gradient","copy_gradient","seed"):
        compare(actual[name],expected[name],label+"."+name)
    for name in ("views","view_gradients"):
        if len(actual[name])!=len(expected[name]): differences.append(dict(path=label+"."+name+".length",native=len(actual[name]),torch=len(expected[name])))
        for i,(left,right) in enumerate(zip(actual[name],expected[name])): compare(left,right,label+"."+name+"."+str(i))
    return differences
