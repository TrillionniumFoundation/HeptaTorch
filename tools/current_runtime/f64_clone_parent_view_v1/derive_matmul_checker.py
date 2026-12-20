"""Freeze the published coordinate oracle on one- and two-clone operand chains."""
from pathlib import Path
import ast,hashlib,importlib.util,json
W=Path('/workspace/scratch/d5c0a953b5f8/HeptaTorch-root-recovery-v1')
N=W/'f64-clone-parent-view-v1';parent=W/'f64-matmul-view-ad-v1/check_native.py'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 if not isinstance(b,bytes):b=(json.dumps(b,indent=2,sort_keys=True)+'\n').encode()
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
def main():
 original=parent.read_bytes();profile=json.loads((W/'f64-matmul-public-v1/profile.json').read_bytes())
 row=next(r for r in profile['files']if r['path']=='tools/current_runtime/f64_matmul_view_ad_v1/check_native.py')
 assert pin(original)=={k:row[k]for k in('bytes','sha256')}
 raw=original;edits=[]
 def replace(old,new):
  nonlocal raw
  old=old.encode();new=new.encode();assert raw.count(old)==1
  changed=raw.replace(old,new,1);assert changed.count(new)==1 and changed.replace(new,old,1)==raw
  edits.append(dict(old=old.decode(),new=new.decode()));raw=changed
 replace('def actual_case(session,ad,bd,mode,shared,same_view):','def actual_case(session,ad,bd,mode,shared,same_view,depth):')
 replace(" a=aroot if ad[1]is None else aroot.as_strided(ad[1],ad[2],ad[3])\n b=a if same_view else broot if bd[1]is None else broot.as_strided(bd[1],bd[2],bd[3])\n",
 " def chain(root):\n  nodes=[];value=root\n  for _ in range(depth):\n   previous=value;value=value.clone();nodes.append(value)\n   need(value.requires_grad and not value.is_leaf,'clone has a nonleaf reverse edge')\n   need(value.to_bytes()==previous.to_bytes(),'clone numerical copy')\n   need(value.metadata().storage_id!=previous.metadata().storage_id and value.metadata().version_id!=previous.metadata().version_id,'independent clone owner and version')\n  return nodes\n achain=chain(aroot);bchain=achain if shared else chain(broot)\n abase=achain[-1];bbase=bchain[-1]\n a=abase if ad[1]is None else abase.as_strided(ad[1],ad[2],ad[3])\n b=a if same_view else bbase if bd[1]is None else bbase.as_strided(bd[1],bd[2],bd[3])\n")
 replace('for tensor,root,desc in ((a,aroot,ad),(b,broot,bd)):','for tensor,root,desc in ((a,abase,ad),(b,bbase,bd)):')
 replace('  a.retain_grad();b.retain_grad();y.retain_grad()','  a.retain_grad();b.retain_grad();y.retain_grad()\n  for tensor in achain+(bchain if not shared else[]):tensor.retain_grad()')
 replace(' watch=dict(aroot=aroot,broot=broot,a=a,b=b,y=y,seed=seed,ag=aroot.grad,bg=broot.grad)',
 ' watch=dict(aroot=aroot,broot=broot,a=a,b=b,y=y,seed=seed,ag=aroot.grad,bg=broot.grad)\n watch.update({"left_clone%d"%i:t for i,t in enumerate(achain)})\n watch.update({"right_clone%d"%i:t for i,t in enumerate(bchain)})')
 replace('C.fill(broot,8.);before=C.snapshots(watch)','C.fill(bbase,8.);before=C.snapshots(watch)')
 replace('C.fill_command(broot,8.)','C.fill_command(bbase,8.)')
 replace(" if mode=='freed':\n  before=C.snapshots(watch);", " if mode=='retained':\n  for tensor in achain:need(tensor.grad is not None and tensor.grad.to_bytes()==packed([2.*v for v in ga]),'each retained left clone accumulates both backward traversals')\n  for tensor in bchain:need(tensor.grad is not None and tensor.grad.to_bytes()==packed([2.*v for v in gb]),'each retained right clone accumulates both backward traversals')\n else:\n  need(all(t.grad is None for t in achain+bchain),'ordinary nonleaf clone gradients stay unretained')\n if mode=='freed':\n  before=C.snapshots(watch);")
 replace(' for name,ad,bd,mode,shared,same in cases():',
 " frozen=[('clone%d_%s'%(d,name),ad,bd,mode,shared,same,d)for d in(1,2)for name,ad,bd,mode,shared,same in cases()]\n need(len(frozen)==36,'two depths across the frozen eighteen-case matmul population')\n for name,ad,bd,mode,shared,same,depth in frozen:")
 replace('actual_case(session,ad,bd,mode,shared,same);','actual_case(session,ad,bd,mode,shared,same,depth);')
 replace('heptatorch.f64-matmul-view.native-checks.v1','heptatorch.f64-clone-parent-view.matmul-native-checks.v1')
 inverse=raw
 for edit in reversed(edits):
  old=edit['old'].encode();new=edit['new'].encode();assert inverse.count(new)==1;inverse=inverse.replace(new,old,1)
 assert inverse==original;ast.parse(raw);save(N/'check_matmul.py',raw)
 save(N/'matmul-checker-derivation.json',dict(original=pin(original),derived=pin(raw),replacements=edits,whole_inverse_exact=True))
 mod=importlib.util.module_from_spec(importlib.util.spec_from_file_location('coordinate_reference',parent))
 exec(compile(original,str(parent),'exec'),mod.__dict__);expected=[]
 for depth in(1,2):
  for name,ad,bd,mode,shared,same in mod.cases():
   av=[float((i+1)*(-1 if i%3==1 else 1))for i in range(mod.math.prod(ad[0]))]
   bv=av if shared else[float(i+2)for i in range(mod.math.prod(bd[0]))]
   am=mod.address_map(ad);bm=mod.address_map(bd)
   shape,values,weights,da,db=mod.oracle(mod.logical_shape(ad),[av[i]for i in am],mod.logical_shape(bd),[bv[i]for i in bm])
   ga=[0.]*len(av);gb=ga if shared else[0.]*len(bv)
   for i,v in zip(am,da):ga[i]+=v
   for i,v in zip(bm,db):gb[i]+=v
   expected.append(dict(case='clone%d_%s'%(depth,name),depth=depth,left=ad,right=bd,mode=mode,shared=shared,same_view=same,output_shape=shape,output=values,seed=weights,left_view_vjp=da,right_view_vjp=db,left_root_vjp=ga,right_root_vjp=gb))
 save(N/'frozen-matmul-expectations.json',dict(checker=pin(raw),cases=expected,frozen_before_native_execution=True,independent_coordinate_oracle=True))
 print(json.dumps(dict(checker=pin(raw),cases=len(expected),whole_inverse_exact=True),sort_keys=True))
if __name__=='__main__':main()
