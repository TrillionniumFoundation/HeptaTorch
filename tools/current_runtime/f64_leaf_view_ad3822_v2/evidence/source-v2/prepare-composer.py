from pathlib import Path
import json,hashlib
OLD=Path('/run/heptatorch-f64-leafview-ad3815-v1/source-package');P=Path('/run/heptatorch-f64-leafview-ad3822-v2/source-package')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n');p.chmod(0o644)
old=(OLD/'compose.py').read_text();current=old;edits=[]
def edit(a,b):
 global current
 assert current.count(a)==1,(a,current.count(a));current=current.replace(a,b);edits.append(dict(before=a,after=b))
edit("len(current)==lock['functions']==3821","len(current)==lock['functions']==3822")
edit("'all3811 unrelated old bodies unchanged'","'all3810 unrelated old bodies unchanged'")
edit(" need(restored==parent,'whole parent inverse from actual candidate aliases')\n return out,old,current"," need(restored==parent,'whole parent inverse from actual candidate aliases')\n audit_alias='f64leafviewad_previous_dtype_audit_v2'\n prior=header+b''.join(rename(current[audit_alias],'f64_dtype_audit')if n=='f64_dtype_audit'else v for n,v in current.items()if n!=audit_alias)\n need(pin(prior)==lock['previous_candidate'],'whole previous3821 candidate inverse')\n return out,old,current")
edit(" for label,bad in bads:\n",''' bads.extend([
 ('audit-guard-removed',kernels.replace(b'branch leaf_view_ok next(leaf_view_s,leaf_view_index) invalid()',b'jump next(leaf_view_s,leaf_view_index)',1)),
 ('audit-predicate-weakened',kernels.replace(b'leaf_view_valid:u64 = call(leaf_view_s,leaf_view_index) {"function":"f64leafviewad_requires_v1"}',b'leaf_view_valid:u64 = call(leaf_view_s,leaf_view_index) {"function":"f64ad_geometry"}',1))])
 for label,bad in bads:
''')
edit("'heptatorch.f64-leaf-view-ad3821.source.v1'","'heptatorch.f64-leaf-view-ad3822.source.v2'")
edit('whole_parent_inverse=True,complete_original_image_admission',"whole_parent_inverse=True,whole_previous_candidate_inverse=lock['previous_candidate'],complete_original_image_admission")
inverse=current
for e in reversed(edits):
 assert inverse.count(e['after'])==1;inverse=inverse.replace(e['after'],e['before'])
assert inverse==old and len(edits)==6
(P/'basis-compose-v1.py').write_text(old);(P/'compose.py').write_text(current)
save(P/'composer-inverse.json',dict(schema='complete-composer-inverse-v2',before=pin(old.encode()),after=pin(current.encode()),edits=edits))
rows=[]
for p in sorted(P.rglob('*')):
 if p.is_file():p.chmod(0o644);rows.append(dict(path=p.relative_to(P).as_posix(),**pin(p.read_bytes())))
save(P/'source-lock.json',dict(schema='closed-leafview-ad-audit-source-v2',files=rows))
print(json.dumps(dict(source_files=len(rows)+1,compose=pin(current.encode())),sort_keys=True))
