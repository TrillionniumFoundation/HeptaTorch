from pathlib import Path
import re,json,hashlib
p=Path('/tmp/HeptaTorch-inplace-logical-float-grad2788-source-v2/aggregate.hepta')
raw=p.read_bytes()
assert len(raw)==9143371 and hashlib.sha256(raw).hexdigest()=='c532fc9227d24e823c919991cfc90987540f92f28e16f6f47e42caad3d20024c'
ms=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n',raw,re.M))
fs={m.group(1).decode():m.group(0) for m in ms}
assert len(fs)==len(ms)==2788
roots=['rankn_descriptor_valid','rankn_previous_public_node','version_can_bump','rankn_geometry_count','rankn_inplace_not_command','rankn_inplace_logical_float_tensor']
for n in roots: assert n in fs,n
calls={n:sorted(set(x.decode() for x in re.findall(rb'"function":"([^"]+)"',b))) for n,b in fs.items()}
todo=roots[:]; seen=set(); external=set()
while todo:
 n=todo.pop()
 if n in seen: continue
 seen.add(n)
 for c in calls[n]:
  if c in fs: todo.append(c)
  else: external.add(c)
records={n:{'bytes':len(fs[n]),'sha256':hashlib.sha256(fs[n]).hexdigest(),'calls':calls[n],'body':fs[n].decode()} for n in sorted(seen)}
out=Path('/tmp/HeptaTorch-inplace-grad-complete-admission-closure-v1')
out.mkdir(exist_ok=False)
result={'schema':'heptatorch.inplace-grad.complete-admission-closure.v1','status':'PASS_EXACT_CURRENT_SOURCE_CAPTURE_ONLY','source':{'path':str(p),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'functions':len(fs)},'roots':roots,'external_callees':sorted(external),'complete_functions':records,'native_executed':False}
b=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
assert len(b)<=4194304
(out/'report.json').write_bytes(b)
print(json.dumps({'report':str(out/'report.json'),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'functions':len(records),'external':sorted(external)},sort_keys=True))
