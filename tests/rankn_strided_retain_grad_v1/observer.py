"""Read all native retained nonleaf gradient bindings and complete Owner rows."""
import hashlib
import importlib.util
from pathlib import Path
HERE=Path(__file__).resolve().parent
ORIGINAL=HERE/"baseline_observer.py"
ORIGINAL_SHA="5e480f622aa9cd7fa20b3063a83f73112561e6b2dc827a7e4520c9469ef0bd98"
raw=ORIGINAL.read_bytes()
if hashlib.sha256(raw).hexdigest()!=ORIGINAL_SHA:raise ValueError("entire original retained-row baseline decoder")
spec=importlib.util.spec_from_file_location("retained1908_whole_baseline_owner",ORIGINAL)
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)
original=base.source
EDITS=(
('''            need(requires and not is_view and node[45] == 1 and node[50] == 0,
                 "only a direct leaf owns a bound first-order gradient")
''','''            need(requires and (not is_view or row[7] == 1) and node[45] == 1 and node[50] == 0,
                 "only a differentiable leaf or enabled retained nonleaf owns its first-order gradient")
'''),
)
source=original
for before,after in EDITS:
    if source.count(before)!=1 or after in source:raise ValueError("exact complete retained binding decoder edit")
    source=source.replace(before,after)
inverse=source
for before,after in reversed(EDITS):
    if inverse.count(after)!=1:raise ValueError("whole retained binding decoder inverse")
    inverse=inverse.replace(after,before)
if inverse!=original:raise ValueError("all original numerical and complete Owner predicates recovered")
scope={"__name__":"retained1908_complete_native_owner","__file__":str(HERE/"observer.py")}
exec(compile(source,str(HERE/"derived-complete-observer.py"),"exec"),scope)
need,VALUES,FLAGS=scope["need"],scope["VALUES"],scope["FLAGS"]
DERIVATION=dict(original=dict(bytes=len(raw),sha256=ORIGINAL_SHA),baseline_derivation=base.DERIVATION,
    derived=dict(bytes=len(source.encode()),sha256=hashlib.sha256(source.encode()).hexdigest()),
    edits=[dict(before=a,after=b,count=1) for a,b in EDITS],complete_original_inverse=True,
    physical_logical_and_version_comparisons_unchanged=True,all_original_owner_reference_equations_preserved=True,
    actual_nonleaf_bindings_read_from_full_native_descriptors=True)
if ORIGINAL.read_bytes()!=raw:raise ValueError("entire original retained-row decoder unchanged")

class Memory(scope["Memory"]):
    def state(self,leaf,views,seed,owned,public):
        self.population(owned,public,include_gradients=True)
        root=self.snapshot(leaf,leaf,require_public=leaf in public)
        node=self.node(root["native_identity"]["node"])
        gradient=None if not node[48] else self.snapshot(self.node(node[48])[24],leaf,require_public=False)
        values=[self.snapshot(view,leaf,require_public=view in public) for view in views]
        gradients=[]
        for view in views:
            descriptor=self.node(self.row(1,view)[6])
            gradients.append(None if not descriptor[48]
                else self.snapshot(self.node(descriptor[48])[24],leaf,require_public=False))
        seed_value=None if seed is None else self.snapshot(seed,leaf,require_public=seed in public)
        return dict(leaf=root,views=values,leaf_gradient=gradient,view_gradients=gradients,seed=seed_value,
            relationships=[dict(view_base_is_leaf=value["identity"]["base_tensor_impl"]==root["identity"]["tensor_impl"],
                view_shares_storage=value["identity"]["storage_impl"]==root["identity"]["storage_impl"],
                view_and_leaf_version_equal=value["version"]==root["version"]) for value in values])
compare_state=base.compare_state
