#!/usr/bin/env python3
import hashlib, json, pathlib, re
import apply as P
H=pathlib.Path(__file__).resolve().parent
raw=(H/'basis-functions.hepta').read_bytes();inv=json.loads((H/'lane-inverse.json').read_bytes())
if P.pin(raw)!=inv['complete_functions_before']: raise ValueError('whole original 18 pin')
out,proof=P.apply(raw,inv['complete_functions_before']['sha256'],18)
if P.pin(out)!=inv['complete_functions_after']: raise ValueError('whole successor 18 pin')
a=re.findall(rb'^fn [\s\S]*?^end\n?',raw,re.M);b=re.findall(rb'^fn [\s\S]*?^end\n?',out,re.M)
if len(a)!=18 or len(b)!=18: raise ValueError('18 bodies')
changes=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
if len(changes)!=1 or not a[changes[0]].startswith(b'fn cumprodad3845_lane('): raise ValueError('one target only')
old=inv['edit']['old'].encode();new=inv['edit']['new'].encode()
if a[changes[0]].replace(old,new)!=b[changes[0]]: raise ValueError('only final product operands')
controls=[]
variants=[('wrong parent SHA',raw,'0'*64,18),('wrong census',raw,hashlib.sha256(raw).hexdigest(),19)]
for label,v in [('missing target',raw.replace((H/'lane-before.hepta').read_bytes(),b'')),('duplicate target',raw+(H/'lane-before.hepta').read_bytes()),('changed original operand',raw.replace(old,b'call(q30,q30,later_zero_dtype,q31)')),('successor is not original',out)]: variants.append((label,v,hashlib.sha256(v).hexdigest(),len(re.findall(rb'^fn ',v,re.M))))
for label,v,h,n in variants:
 try: P.apply(v,h,n)
 except (ValueError,AssertionError): controls.append(label)
 else: raise ValueError('negative control accepted '+label)
report={'schema':'cumprod-final-product-source-check-v1','status':'PASS','proof':proof,'controls':controls,'original_compiler_reused':False,'successor_compiler':'pending','numeric_native':'pending'}
print(json.dumps(report,sort_keys=True,indent=2))
