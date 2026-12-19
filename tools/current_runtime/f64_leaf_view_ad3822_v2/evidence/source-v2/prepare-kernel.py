from pathlib import Path
import json,re,hashlib
OLD=Path('/run/heptatorch-f64-leafview-ad3815-v1');R=Path('/run/heptatorch-f64-leafview-ad3822-v2');P=R/'source-package';P.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n');p.chmod(0o644)
parent=(OLD/'source-v1/aggregate.hepta').read_bytes();assert pin(parent)==dict(bytes=12491391,sha256='c3a05a98bfefb19d1eeafef1dfe202192d089e0175de8de3c6ef005b5f0163bf')
f={m[1].decode():m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',parent,re.M)};original=f['f64_dtype_audit']
before=b'  branch invalid_state8 invalid() next(s8,index8)\n'
after=b'''  branch invalid_state8 genuine_leaf_view(s8,index8) next(s8,index8)
block genuine_leaf_view(leaf_view_s:mutbuf,leaf_view_index:u64)
  leaf_view_valid:u64 = call(leaf_view_s,leaf_view_index) {"function":"f64leafviewad_requires_v1"}
  leaf_view_one:u64 = const() {"value":1}
  leaf_view_ok:bool = compare.eq(leaf_view_valid,leaf_view_one)
  branch leaf_view_ok next(leaf_view_s,leaf_view_index) invalid()
'''
assert original.count(before)==1 and after not in original;updated=original.replace(before,after);assert updated.replace(after,before)==original
alias_name='f64leafviewad_previous_dtype_audit_v2';alias=re.sub(rb'^fn \w+\(',b'fn '+alias_name.encode()+b'(',original,count=1)
assert re.sub(rb'^fn \w+\(',b'fn f64_dtype_audit(',alias,count=1)==original
(P/'originals').mkdir()
for p in (OLD/'source-package/originals').iterdir():(P/'originals'/p.name).write_bytes(p.read_bytes())
(P/'originals/f64_dtype_audit.hepta').write_bytes(original)
(P/'kernels.hepta').write_bytes((OLD/'source-package/kernels.hepta').read_bytes()+updated+alias)
lock=json.loads((OLD/'source-package/graft-lock.json').read_bytes());lock['schema']='f64-genuine-leaf-view-ad-audit-functions-v2';lock['functions']=3822
lock['changed']['f64_dtype_audit']=dict(before=pin(original),after=pin(updated),alias=alias_name,alias_pin=pin(alias));lock['added'][alias_name]=pin(alias);lock['previous_candidate']=pin(parent)
lock['domain']+=' Only the old F64 dtype view-state rejection gains the complete tracked genuine-leaf-view predicate; every old accepted branch and error remains.'
for n in ['to_view_audit','graph_audit','gradient_audit','dtype_original_gradient_audit']:lock['preserved'][n]=pin(f[n])
save(P/'graft-lock.json',lock)
save(P/'audit-inverse.json',dict(schema='whole-f64-dtype-audit-leaf-view-v2',before=pin(original),after=pin(updated),edits=[dict(before=before.decode(),after=after.decode())],old_accepted_branch_unchanged=True,old_error_retained=True,Saved_checks_unchanged=True))
print(json.dumps(dict(root=str(R),audit_before=pin(original),audit_after=pin(updated)),sort_keys=True))
