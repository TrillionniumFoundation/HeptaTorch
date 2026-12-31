#!/usr/bin/env python3
"""Preserve all original verifier algorithms in one static, unregistered source."""
import ast,hashlib,io,json,tokenize
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'heptatorch-current110-scalartype-v1/prepared'
PINS={'ORIGINAL_R53_VERIFIER.py':(116572,'9a15aee9371521337ae540b2efc848c1b1188eefdb5f7dfa7466933435356cf6'),'CURRENT110_COLD_PAIR.py':(23107,'0b9351277918e5cd685877dcd61b940d5eb1a03e70c1e5dee3ed30af50207256'),'PAGE_STACK_SOURCE.py':(7824,'d523e6247aabd41b1ff2855df0bcd137abbaee685a979f62f4bbf507bfc38e4c')}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def rename(text,prefix):
    lines=text.splitlines(keepends=True);offsets=[0]
    for line in lines:offsets.append(offsets[-1]+len(line))
    edits=[]
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        if t.type==tokenize.NAME and t.string in ('need','pin'):
            start=offsets[t.start[0]-1]+t.start[1];end=offsets[t.end[0]-1]+t.end[1]
            need(text[start:end]==t.string,'exact complete Python name token')
            edits.append({'start':start,'end':end,'before':t.string,'after':prefix+'_'+t.string})
    after=text
    for row in reversed(edits):after=after[:row['start']]+row['after']+after[row['end']:]
    shift=0;back=after
    positioned=[]
    for row in edits:
        positioned.append({**row,'after_start':row['start']+shift});shift+=len(row['after'])-len(row['before'])
    for row in reversed(positioned):
        at=row['after_start'];need(back[at:at+len(row['after'])]==row['after'],'whole namespace inverse token')
        back=back[:at]+row['before']+back[at+len(row['after']):]
    need(back==text,'entire original module restored; strings and all other tokens unchanged')
    return after,positioned
originals={}
for name,(size,digest) in PINS.items():
    b=(SOURCE/name).read_bytes();need(pin(b)=={'bytes':size,'sha256':digest},'entire source-owned original algorithm');originals[name]=b
base=originals['ORIGINAL_R53_VERIFIER.py'].decode();tree=ast.parse(base)
node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='check_behaviour')
before=ast.get_source_segment(base,node);need(before.count('4463')==2,'two exact original full-source count bindings')
after=before.replace('4463','4470');need(after.replace('4470','4463')==before,'whole original behaviour body inverse')
derived=base.replace(before,after,1);need(derived.replace(after,before,1)==base,'entire original R53 verifier inverse')
rows=[{'source':'ORIGINAL_R53_VERIFIER.py','before':dict(**pin(base.encode()),utf8=base),'after':dict(**pin(derived.encode()),utf8=derived),'changed_function':'check_behaviour','before_function':before,'after_function':after,'only_source_function_count_literals_changed':True}]
parts=[derived]
for name,prefix in [('CURRENT110_COLD_PAIR.py','cold'),('PAGE_STACK_SOURCE.py','page')]:
    old=originals[name].decode();new,edits=rename(old,prefix);parts.append(new)
    rows.append({'source':name,'before':dict(**pin(old.encode()),utf8=old),'after':dict(**pin(new.encode()),utf8=new),'namespace_only_name_tokens':edits,'all_original_predicates_and_refusals_retained':True})
joined='\n\n# Complete source-owned component boundary.\n\n'.join(parts).encode()
compile(joined,'unregistered-current110-foundation','exec',dont_inherit=True,optimize=0)
banned={'exec','eval','compile','open','__import__'}
need(not [n.func.id for n in ast.walk(ast.parse(joined)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in banned],'static complete algorithms execute no evidence code or filesystem opens')
out=HERE/'verifier-foundation-01';need(not out.exists(),'fresh full-algorithm source preparation');out.mkdir()
(out/'CURRENT110_VERIFIER_BASE.source').write_bytes(joined)
proof={'schema':'heptatorch.current110.scalartype.static-complete-verifier-foundation.v1','source_components':rows,'combined':pin(joined),'complete_original_r53_predicates_retained':True,'complete_original_two_cold64_ELF_algorithms_retained':True,'whole_page_stack_source_forward_inverse_retained':True,'registered':False,'actual_current110_native_pins_frozen':False,'current110_contract_admitted':False}
raw=enc(proof);(out/'COMPLETE_SOURCE_INVERSES.json').write_bytes(raw)
need((out/'CURRENT110_VERIFIER_BASE.source').read_bytes()==joined and (out/'COMPLETE_SOURCE_INVERSES.json').read_bytes()==raw,'entire prepared sources and inverses readback')
print(json.dumps({'foundation':pin(joined),'inverse':pin(raw),'registered':False,'actual_current110_native_pins_frozen':False},sort_keys=True))
