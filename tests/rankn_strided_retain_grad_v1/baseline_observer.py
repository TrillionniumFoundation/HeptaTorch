"""Complete chained Owner decoder with observed native retained-row flags."""
import hashlib
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE.parent/"rankn_strided_chained_autograd_fix_v1/observer.py"
ORIGINAL_SHA="d592e2bad4c735b57b2cbcfea93b8d58b57ba8203f2592acc49b1a8c0ed16d4a"
raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise ValueError("complete frozen chained Owner decoder")
spec=importlib.util.spec_from_file_location("retained1908_frozen_chained_owner",ORIGINAL)
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
original=base.source
EDITS=(
('''        need(row[5] == max(len(physical) - node[29], 0) and row[7] == 0,
             "entire Tensor span and absence of unqualified retained-row flags")
''','''        need(row[5] == max(len(physical) - node[29], 0) and row[7] in (0, 1),
             "entire Tensor span and exact original retained-row bit")
        need(row[7] == 0 or (node[4] == 1 and node[51] == 1 and node[5] == 44),
             "only a live differentiable nonleaf AsStrided view carries the retained bit")
'''),
('''            requires_grad=requires, is_view=is_view, base_handle=base_handle, base_node=base_node,
''','''            requires_grad=requires, is_view=is_view, retains_grad=bool(row[7]), base_handle=base_handle, base_node=base_node,
'''),
('''                is_leaf=not value["requires_grad"] or not value["is_view"], retains_grad=False,
''','''                is_leaf=not value["requires_grad"] or not value["is_view"], retains_grad=value["retains_grad"],
'''),
)
source=original
for before,after in EDITS:
    if source.count(before)!=1 or after in source:raise ValueError("exact complete retained-row decoder edit")
    source=source.replace(before,after)
inverse=source
for before,after in reversed(EDITS):
    if inverse.count(after)!=1:raise ValueError("whole retained-row decoder inverse")
    inverse=inverse.replace(after,before)
if inverse!=original:raise ValueError("every original numerical and ownership predicate recovered")
scope={"__name__":"retained1908_original2436_complete_owner","__file__":str(HERE/"baseline_observer.py")}
exec(compile(source,str(HERE/"derived-baseline-observer.py"),"exec"),scope)
need,VALUES,FLAGS=scope["need"],scope["VALUES"],scope["FLAGS"]
DERIVATION=dict(original=dict(bytes=len(raw),sha256=ORIGINAL_SHA),
    chained_derivation=base.DERIVATION,
    derived=dict(bytes=len(source.encode()),sha256=hashlib.sha256(source.encode()).hexdigest()),
    edits=[dict(before=a,after=b,count=1) for a,b in EDITS],complete_original_inverse=True,
    physical_logical_and_version_comparisons_unchanged=True,
    old_image_nonleaf_binding_contract_unchanged=True)
if ORIGINAL.read_bytes()!=raw:raise ValueError("complete original decoder unchanged")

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
compare_state=base.compare_state
