#!/usr/bin/env python3
"""Counted full-composer successor; keep the original numeric failure."""
from pathlib import Path
import hashlib,json,ast
old=Path('compose-clone-view2764-v4.py').read_bytes()
assert len(old)==27701 and hashlib.sha256(old).hexdigest()=='8b3e726d8ef387cc5c2c1e2974f971f473a265949df6a97d981bb0a43cf1e7af'
text=old.decode();edits=[]
def change(a,b,count=1):
 global text
 assert text.count(a)==count and b not in text,(a,text.count(a))
 text=text.replace(a,b);edits.append(dict(before=a,after=b,count=count))
change("    'dtype_original_graph_node_release': 'graph_release',\n","    'dtype_original_graph_node_release': 'graph_release',\n    'tvjp216_admit': 'vjp216_admit',\n    'typed_vjp214_admit': 'vjp214_admit',\n    'typed_vjp215_admit': 'vjp215_admit',\n    'tvjp213_admit': 'vjp213_admit',\n")
insertion="""    # The old VJP admission equated the base opcode to zero. A clone is a
    # legal base only after the whole typed leaf/clone ownership and geometry
    # validator accepts it. Every other VJP bound/shape/alias predicate stays.
    for old_admit, new_admit in (('tvjp216_admit','vjp216_admit'),
                                ('typed_vjp214_admit','vjp214_admit'),
                                ('typed_vjp215_admit','vjp215_admit'),
                                ('tvjp213_admit','vjp213_admit')):
        derive(old_admit, new_admit, [(
            b'  av46:bool = compare.eq(av44,av45)\\n',
            b'  cloneview_base_valid:u64 = call(av19,av21) {"function":"u1542_rankn_adview_base_valid"}\\n'
            b'  cloneview_positive:u64 = const() {"value":1}\\n'
            b'  av46:bool = compare.eq(cloneview_base_valid,cloneview_positive)\\n',
        )])

"""
anchor="    # The local child check intentionally contains no ancestor or owner census.\n"
change(anchor,insertion+anchor)
change("len(aliases) == 11 and len(helpers) == 5, 'exact eleven replacements and five helpers'","len(aliases) == 15 and len(helpers) == 5, 'exact fifteen replacements and five helpers'")
change("len(after) == 2764","len(after) == 2768")
change("== 2737, 'all2737 untouched whole parent functions identical'","== 2733, 'all2733 untouched whole parent functions identical'")
change("heptatorch.typed-clone-view2764.source.v4","heptatorch.typed-clone-view2768.source.v5")
change("parent_functions=2748,functions=2764","parent_functions=2748,functions=2768")
change("unchanged_parent_functions=2737","unchanged_parent_functions=2733")
inverse=text
for e in reversed(edits):
 assert inverse.count(e['after'])==e['count']
 inverse=inverse.replace(e['after'],e['before'])
assert inverse.encode()==old
ast.parse(text);compile(text,'compose-clone-view2768-v5.py','exec')
Path('compose-clone-view2768-v5.py').write_text(text)
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
report=dict(status='PASS_COMPLETE_COMPOSER_INVERSE_SOURCE_ONLY',before=pin(old),after=pin(text.encode()),edits=edits,complete_original_inverse=True,numerical_qualifications_transferred=False)
Path('compose2768-inverse.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='edits'}))

