from pathlib import Path
import re,json,hashlib
p=Path('/tmp/HeptaTorch-inplace-logical-float-grad2788-source-v2/aggregate.hepta')
raw=p.read_bytes()
assert len(raw)==9143371 and hashlib.sha256(raw).hexdigest()=='c532fc9227d24e823c919991cfc90987540f92f28e16f6f47e42caad3d20024c'
matches=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',raw,re.M))
fs={m.group(1).decode():m.group(0) for m in matches}
assert len(fs)==len(matches)==2788
names=sorted(n for n in fs if 'descriptor_valid' in n)
extra=set()
for n in names:
 extra.update(x.decode() for x in re.findall(rb'"function":"([^"]+)"',fs[n]) if x.decode() in fs and ('valid' in x.decode() or 'structure' in x.decode() or 'geometry' in x.decode()))
names=sorted(set(names)|extra)
records={n:{'bytes':len(fs[n]),'sha256':hashlib.sha256(fs[n]).hexdigest(),'body':fs[n].decode()} for n in names}
out=Path('/tmp/HeptaTorch-inplace-grad-descriptor-chain-source-v1')
out.mkdir(exist_ok=False)
result={'schema':'heptatorch.inplace-grad.actual-descriptor-chain.v1','status':'PASS_EXACT_CURRENT_SOURCE_CAPTURE_ONLY','source':{'path':str(p),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'functions':len(fs)},'complete_functions':records,'native_executed':False}
b=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
assert len(b)<=1048576
(out/'report.json').write_bytes(b)
print(json.dumps({'report':str(out/'report.json'),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'names':names},sort_keys=True))
