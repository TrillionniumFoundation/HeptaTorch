#!/usr/bin/env python3
"""Exact old physical decoder with two explicit creator tags and depth8."""
import hashlib,inspect,textwrap
from pathlib import Path
import support
HERE=Path(__file__).resolve().parent
path=HERE/"frozen/observer221.py";raw=path.read_bytes()
support.need(support.sha(raw)=="f2315daaa3018aae680ca1150893c6e5b71aa09526adeffb561d4d4006bd1ec1","whole original221 Owner decoder")
original=support.load(path,"cross_frozen221_owner")
before=inspect.getsource(original.Memory.view)
old='words==(MAGIC,1,p["node"],p["incarnation"],n[6],parent[40],words[6],n[80])and 1<=words[6]<=64'
new='words[0]in(MAGIC,MAGIC_217)and words==(words[0],1,p["node"],p["incarnation"],n[6],parent[40],words[6],n[80])and 1<=words[6]<=8'
support.need(before.count(old)==1,"exact complete metadata predicate")
after=before.replace(old,new,1)
support.need(after.count(new)==1 and after.replace(new,old,1)==before,"whole view decoder inverse")
namespace=dict(original.__dict__);namespace["MAGIC_217"]=0x4849414358323137
exec(compile(textwrap.dedent(after),str(path)+":explicit-creator-tags","exec",dont_inherit=True,optimize=0),namespace)
class Memory(original.Memory):pass
Memory.view=namespace["view"]
ADMISSION=dict(original_sha256=support.sha(raw),before_method_sha256=support.sha(before.encode()),
    after_method_sha256=support.sha(after.encode()),whole_view_method_inverse=True,
    all_eight_metadata_words_and_original_Tensor_Storage_Version_UID_parent_Hold_predicates_preserved=True,
    exact_per_node_creator_and_canonical_geometry_checked_by_gate=True)
