from pathlib import Path
import hashlib,json
N=Path(__file__).resolve().parent
P=Path('/workspace/scratch/d5c0a953b5f8/r54-smallint-classify-v1/hia_model.py')
def pin(x):return {'bytes':len(x),'sha256':hashlib.sha256(x).hexdigest()}
before=P.read_bytes();b=before;rows=[]
def edit(a,c):
    global b
    x,y=a.encode(),c.encode();assert b.count(x)==1,a
    o=b.index(x);z=b[:o]+y+b[o+len(x):]
    rows.append({'offset':o,'before_utf8':a,'after_utf8':c,'input':pin(b),'output':pin(z)});b=z
edit('elif op in ("bool.and", "bool.or"):', 'elif op == "bool.not":\n                    need(types == ["bool"] and dtype == "bool" and not attrs, "boolean negation type")\n                elif op in ("bool.and", "bool.or"):')
edit('elif op in ("bit.and", "bit.or", "bit.xor", "int.add.wrap", "int.sub.wrap", "int.mul.wrap", "int.shl.checked", "int.shr.checked"):', 'elif op in ("bit.and", "bit.or", "bit.xor", "int.add.wrap", "int.sub.wrap", "int.mul.wrap", "int.shl.checked", "int.shr.checked", "int.div.checked", "int.rem.checked"):')
edit('elif op == "bool.or": result = a[0] or a[1]', 'elif op == "bool.or": result = a[0] or a[1]\n                    elif op == "bool.not": result = not a[0]')
edit('elif op in ("int.shl.checked", "int.shr.checked"):', 'elif op in ("int.div.checked", "int.rem.checked"):\n                        if a[1] == 0: raise Trap("division by zero")\n                        result = a[0] // a[1] if op == "int.div.checked" else a[0] % a[1]\n                    elif op in ("int.shl.checked", "int.shr.checked"):')
z=b
for r in reversed(rows):
    a,c=r['before_utf8'].encode(),r['after_utf8'].encode();o=r['offset']
    assert pin(z)==r['output'] and z[o:o+len(c)]==c
    z=z[:o]+a+z[o+len(c):];assert pin(z)==r['input']
assert z==before
(N/'HIA_VM.py').write_bytes(b)
(N/'inputs/HIA_VM_WHOLE_INVERSE.json').write_text(json.dumps({'schema':'r54.logical-not.typed-vm-extension.v1','before_path':str(P),'before_utf8':before.decode(),'after_utf8':b.decode(),'before':pin(before),'after':pin(b),'edits':rows,'complete_inverse':True,'scope':'Adds only bool.not and checked unsigned division/remainder. This interpreter is a local source-cut model, not native execution.'},sort_keys=True,indent=2)+'\n')
print(json.dumps({'before':pin(before),'after':pin(b),'edits':len(rows)}))
