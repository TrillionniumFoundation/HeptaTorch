"""Count every external reference while preserving the complete original physical reader."""
import ast
from collections import Counter
import hashlib
import importlib.util
from pathlib import Path
import struct
HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("unchanged_rankn_owner_basis",HERE/"basis/owner.py")
O=importlib.util.module_from_spec(spec);spec.loader.exec_module(O)
PUBLIC=[]
def set_public(refs):
    global PUBLIC
    PUBLIC=refs
def require(v,m):
    if not v:raise ValueError(m)
def count_agrees(token,count):
    expected=Counter(PUBLIC)[token]
    encoded=1 if expected==1 else (1<<32)|expected
    require(0<expected<=4294967295 and count==encoded,
            "complete public descriptor count equals every actual outstanding returned reference")
    return True
path=HERE/"basis/observer-basis/original/basis-half-native.py"
raw=path.read_bytes()
require(hashlib.sha256(raw).hexdigest()=="9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f",
        "complete original 29406-byte Owner source")
original=raw.decode()
before="values[25] == 1";after="count_agrees(token, values[25])"
require(original.count(before)==1,"unique original literal singleton public-count check")
offset=original.index(before);derived=original.replace(before,after)
require(derived[:offset]+before+derived[offset+len(after):]==original,"entire original source inverse")
MEMORY_INVERSE=dict(original=O.pin(raw),derived=O.pin(derived.encode()),
    edits=[dict(offset=offset,before=before,after=after)],whole_original_inverse=True,
    replacement_checks_exact_actual_outstanding_reference_multiplicity=True)
tree=ast.parse(derived,filename=str(path));selected=[]
for node in tree.body:
    if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ("BASE","MASK"):selected.append(node)
    if isinstance(node,ast.ClassDef) and node.name=="Memory":selected.append(node)
require(len(selected)==3,"same entire original Memory class and two constants")
exec(compile(ast.Module(body=selected,type_ignores=[]),str(path)+":exact-public-reference-census","exec"),globals())
O.memory.Memory=Memory
for name in ("P","PINS","INVERSE","Observer","wire","memory","life","pin"):
    globals()[name]=getattr(O,name)
