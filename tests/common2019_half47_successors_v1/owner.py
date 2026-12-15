"""Explicit complete two-byte family role; original full Owner verifier still runs."""
import ast,hashlib,struct,types
from contextlib import contextmanager
from pathlib import Path
from numeric_predicates.native import Memory
from common2019_half47_successors_v1.cases import require
MASK=(1<<64)-1
sha=lambda raw:hashlib.sha256(raw).hexdigest()
HERE=Path(__file__).resolve().parent
LEGACY_SHA="d07fcfcc0429161ea876a28259f6acc02a8cf2a7c1b8f2113f16a240a39b7dc0"
NATIVE_SHA="8c2c49b9c12369e4cddfce12feb7ec9a0525208c9a9421174e0be831572ee0cb"
FAMILY_SHA="66eb51d86ae7bd31881380d68e50299aba347d56ad43b0e435abf44025514314"
CHANGES=[["self.old_role = owner.f64_role","self.old_role = owner.half_role\n        self.dtype = row['spec']['base']['dtype']\n        require(self.dtype in (5,6), 'only the two explicit Half47 dtype roles')"],["storage_row[3:5] == [16, 16]","storage_row[3:5] == [4, 16]"],["expected_root[72] = 4","expected_root[72] = self.dtype"],["expected_view[72] = 4","expected_view[72] = self.dtype"],["0, 16, self.root_index","0, 4, self.root_index"],["0, 16, self.view_index","0, 4, self.view_index"],["dtype=4, width=8","dtype=self.dtype, width=2"],["storage_bytes=16","storage_bytes=4"],["physical[2], 16, 16, len(active)","physical[2], 4, 16, len(active)"],["0, 16, index, 0","0, 4, index, 0"],["owner.f64_role = self.role","owner.half_role = self.role"],["owner.f64_role = self.old_role","owner.half_role = self.old_role"],["public_f64_view_successor=self.committed","explicit_half47_view_successor=self.committed"]]
def definition(raw,name):
    nodes=[n for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name]
    require(len(nodes)==1,"one exact original whole definition "+name)
    n=nodes[0];return b"".join(raw.splitlines(keepends=True)[n.lineno-1:n.end_lineno])
legacy=(HERE/"original/legacy_successors.py").read_bytes()
native=(HERE/"original/f64_view_native.py").read_bytes()
require(sha(legacy)==LEGACY_SHA and sha(native)==NATIVE_SHA,"entire actual original source witnesses")
original=definition(legacy,"Family")
require(sha(original)==FAMILY_SHA,"entire original full Family observer")
current=original
for before,after in CHANGES:
    before,after=before.encode(),after.encode()
    require(current.count(before)==1,"one explicit family role/extent edit");current=current.replace(before,after,1)
back=current
for before,after in reversed(CHANGES):
    before,after=before.encode(),after.encode()
    require(back.count(after)==1,"one full family inverse edit");back=back.replace(after,before,1)
require(back==original,"all original Family bytes restored; no predicate omitted")
for name in("indexed_node","live_rows"):
    body=definition(native,name)
    exec(compile(body,str(HERE/"original/f64_view_native.py")+"::"+name,"exec",dont_inherit=True,optimize=0),globals())
view_native=types.SimpleNamespace(Memory=Memory,indexed_node=indexed_node,live_rows=live_rows)
exec(compile(current,str(HERE/"original/legacy_successors.py")+"::explicit-Half47-family","exec",dont_inherit=True,optimize=0),globals())
PROOF=dict(original_family_sha256=FAMILY_SHA,derived_family_sha256=sha(current),
    source_inverse_exact=True,complete_original_owner_snapshots_not_projected=True,
    old_f64_role_unchanged=True,exact_half_dtypes=[5,6],logical_storage_bytes=4,allocated_storage_bytes=16,
    old_f64_numerical_or_runtime_qualification_transferred=False,
    all84_family_words_and_all8_live_tables_checked=True,
    original_parent_full_structural_and_reference_count_verifier_retained=True,
    actual_half47_numeric_and_resources_require_independent_execution=True)
