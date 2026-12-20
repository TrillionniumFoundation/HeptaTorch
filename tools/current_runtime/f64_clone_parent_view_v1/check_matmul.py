"""Native matmul through tracked F64 views, with an independent coordinate Jacobian."""
from pathlib import Path
import argparse,hashlib,importlib.util,itertools,json,math,struct,sys,traceback

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,message):
 if not ok:raise AssertionError(message)
def save(path,data):path.write_text(json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+'\n')
def packed(values):return struct.pack('<'+str(len(values))+'d',*values)
def coordinates(shape):return itertools.product(*(range(d)for d in shape))
def linear(shape,coordinate):
 index=0
 for d,i in zip(shape,coordinate):index=index*d+i
 return index
def address_map(desc):
 base,shape,strides,offset=desc
 return list(range(math.prod(base)))if shape is None else[offset+sum(i*s for i,s in zip(c,strides))for c in coordinates(shape)]
def logical_shape(desc):return desc[0]if desc[1]is None else desc[1]
def oracle(ashape,av,bshape,bv):
 # Enumerate output coordinates and differentiate each scalar multiply.
 avec=len(ashape)==1;bvec=len(bshape)==1
 aa=(1,ashape[0])if avec else ashape;bb=(bshape[0],1)if bvec else bshape
 need(aa[-1]==bb[-2],'independent contraction dimensions')
 width=max(len(aa),len(bb))-2
 ap=(1,)*(width-len(aa)+2)+aa[:-2];bp=(1,)*(width-len(bb)+2)+bb[:-2]
 batch=[]
 for x,y in zip(ap,bp):
  need(x==y or x==1 or y==1,'independent broadcast dimensions')
  batch.append(y if x==1 else x)
 output_shape=tuple(batch)+(()if avec else(aa[-2],))+(()if bvec else(bb[-1],))
 out=[];ga=[0.]*len(av);gb=[0.]*len(bv);weights=[]
 for batch_coord in coordinates(batch):
  ab=tuple(0 if d==1 else c for d,c in zip(ap,batch_coord))[-len(aa[:-2]):]if len(aa)>2 else()
  bc=tuple(0 if d==1 else c for d,c in zip(bp,batch_coord))[-len(bb[:-2]):]if len(bb)>2 else()
  for i in range(aa[-2]):
   for j in range(bb[-1]):
    weight=float(len(out)%7+1);value=0.
    for k in range(aa[-1]):
     ai=linear(ashape,(k,)if avec else ab+(i,k))
     bi=linear(bshape,(k,)if bvec else bc+(k,j))
     value+=av[ai]*bv[bi];ga[ai]+=weight*bv[bi];gb[bi]+=weight*av[ai]
    out.append(value);weights.append(weight)
 need(len(out)==math.prod(output_shape),'independent output population')
 return output_shape,out,weights,ga,gb
def descriptor(base,shape=None,strides=None,offset=0):return(base,shape,strides,offset)
def cases():
 left=descriptor((2,3),(3,2),(1,3));right=descriptor((4,2),(2,4),(1,2))
 overlap=descriptor((2,3),(2,3),(1,1),1)
 square=descriptor((2,3),(2,2),(3,1))
 return[
  ('left_permutation',left,descriptor((2,4)),'plain',False,False),
  ('right_permutation',descriptor((3,2)),right,'plain',False,False),
  ('both_permutation',left,right,'plain',False,False),
  ('left_overlap',overlap,descriptor((3,2)),'plain',False,False),
  ('right_overlap',descriptor((2,3)),descriptor((2,3),(3,2),(1,1),1),'plain',False,False),
  ('shared_parent',overlap,descriptor((2,3),(3,2),(1,1)),'plain',True,False),
  ('same_view',square,square,'plain',True,True),
  ('vector_dot',descriptor((6,),(3,),(2,),1),descriptor((3,)),'plain',False,False),
  ('matrix_vector',overlap,descriptor((3,)),'plain',False,False),
  ('vector_matrix',descriptor((6,),(3,),(2,)),descriptor((3,2),(3,2),(1,3)),'plain',False,False),
  ('broadcast_batch',descriptor((2,2,3),(2,3,2),(6,1,3)),descriptor((1,2,2)),'plain',False,False),
  ('rank4_broadcast',descriptor((2,1,2,3),(2,1,3,2),(6,6,1,3)),descriptor((1,2,2,2)),'plain',False,False),
  ('empty_rows',descriptor((2,3),(0,3),(3,1)),descriptor((3,2)),'plain',False,False),
  ('zero_stride',descriptor((2,3),(2,3),(0,1)),descriptor((3,2)),'plain',False,False),
  ('retained_shared',overlap,descriptor((2,3),(3,2),(1,1)),'retained',True,False),
  ('stale_saved',left,descriptor((2,4)),'stale',False,False),
  ('same_frame_rollback',left,descriptor((2,4)),'rollback',False,False),
  ('freed_retry',left,right,'freed',False,False),
 ]
def actual_case(session,ad,bd,mode,shared,same_view,depth):
 abase_values=[float((i+1)*(-1 if i%3==1 else 1))for i in range(math.prod(ad[0]))]
 bbase_values=abase_values if shared else[float(i+2)for i in range(math.prod(bd[0]))]
 aroot=session.from_bytes(packed(abase_values),ad[0],dtype=ht.float64,requires_grad=True)
 broot=aroot if shared else session.from_bytes(packed(bbase_values),bd[0],dtype=ht.float64,requires_grad=True)
 need(not shared or ad[0]==bd[0],'shared parent shape')
 def chain(root):
  nodes=[];value=root
  for _ in range(depth):
   previous=value;value=value.clone();nodes.append(value)
   need(value.requires_grad and not value.is_leaf,'clone has a nonleaf reverse edge')
   need(value.to_bytes()==previous.to_bytes(),'clone numerical copy')
   need(value.metadata().storage_id!=previous.metadata().storage_id and value.metadata().version_id!=previous.metadata().version_id,'independent clone owner and version')
  return nodes
 achain=chain(aroot);bchain=achain if shared else chain(broot)
 abase=achain[-1];bbase=bchain[-1]
 a=abase if ad[1]is None else abase.as_strided(ad[1],ad[2],ad[3])
 b=a if same_view else bbase if bd[1]is None else bbase.as_strided(bd[1],bd[2],bd[3])
 am=address_map(ad);bm=address_map(bd);av=[abase_values[i]for i in am];bv=[bbase_values[i]for i in bm]
 need(a.to_bytes()==packed(av)and b.to_bytes()==packed(bv),'native strided operand bytes')
 for tensor,root,desc in ((a,abase,ad),(b,bbase,bd)):
  if desc[1]is not None:
   need(tensor.requires_grad and not tensor.is_leaf,'tracked view has an actual reverse edge')
   need(tensor.metadata().storage_id==root.metadata().storage_id and tensor.metadata().version_id==root.metadata().version_id,'view aliases native storage and version')
 aroot.grad=session.full(ad[0],7.,dtype=ht.float64)
 if not shared:broot.grad=session.full(bd[0],13.,dtype=ht.float64)
 shape,values,weights,da,db=oracle(logical_shape(ad),av,logical_shape(bd),bv)
 y=a@b
 need(tuple(y.shape)==shape and y.to_bytes()==packed(values),'native matmul output equals coordinate contraction')
 seed=session.from_bytes(packed(weights),shape,dtype=ht.float64)
 if mode=='retained':
  a.retain_grad();b.retain_grad();y.retain_grad()
  for tensor in achain+(bchain if not shared else[]):tensor.retain_grad()
 watch=dict(aroot=aroot,broot=broot,a=a,b=b,y=y,seed=seed,ag=aroot.grad,bg=broot.grad)
 watch.update({"left_clone%d"%i:t for i,t in enumerate(achain)})
 watch.update({"right_clone%d"%i:t for i,t in enumerate(bchain)})
 if mode=='stale':
  C.fill(bbase,8.);before=C.snapshots(watch);C.refuses(6,lambda:y.backward(seed))
  need(C.snapshots(watch)==before,'Saved-version refusal preserves all tensors')
  return dict(mode=mode,status=6)
 if mode=='rollback':
  before=C.snapshots(watch);C.refuses(6,lambda:session.native.request([C.fill_command(bbase,8.),(57,y._handle,seed._handle,0)]))
  need(C.snapshots(watch)==before,'same-frame mutation and Saved refusal roll back all tensors')
 ga=[0.]*len(abase_values);gb=ga if shared else[0.]*len(bbase_values)
 for i,v in zip(am,da):ga[i]+=v
 for i,v in zip(bm,db):gb[i]+=v
 y.backward(seed,retain_graph=mode=='retained')
 need(aroot.grad.to_bytes()==packed([7.+v for v in ga]),'left parent VJP equals independent coordinate Jacobian')
 need(broot.grad.to_bytes()==packed([(7. if shared else 13.)+v for v in gb]),'right parent VJP equals independent coordinate Jacobian')
 if mode=='retained':
  need(a.grad.to_bytes()==packed(da)and b.grad.to_bytes()==packed(db)and y.grad.to_bytes()==packed(weights),'retained input and output gradient coordinates')
  y.backward(seed,retain_graph=True)
  need(aroot.grad.to_bytes()==packed([7.+2.*v for v in ga]),'repeated backward accumulates shared root once per incoming edge')
  need(broot.grad.to_bytes()==packed([(7. if shared else 13.)+2.*v for v in gb]),'repeated right root accumulation')
  need(a.grad.to_bytes()==packed([2.*v for v in da])and b.grad.to_bytes()==packed([2.*v for v in db])and y.grad.to_bytes()==packed([2.*v for v in weights]),'retained gradients accumulate in their own coordinates')
 if mode=='retained':
  for tensor in achain:need(tensor.grad is not None and tensor.grad.to_bytes()==packed([2.*v for v in ga]),'each retained left clone accumulates both backward traversals')
  for tensor in bchain:need(tensor.grad is not None and tensor.grad.to_bytes()==packed([2.*v for v in gb]),'each retained right clone accumulates both backward traversals')
 else:
  need(all(t.grad is None for t in achain+bchain),'ordinary nonleaf clone gradients stay unretained')
 if mode=='freed':
  before=C.snapshots(watch);C.refuses(5,lambda:y.backward(seed));need(C.snapshots(watch)==before,'freed retry is atomic')
 return dict(shape=shape,values=values,weights=weights,left_map=am,right_map=bm,left_vjp=ga,right_vjp=gb,mode=mode,shared=shared)

def main():
 global ht,C
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('repository','binary','runtime-source','output'):p.add_argument('--'+name,required=True,type=Path)
 p.add_argument('--sha256',required=True);a=p.parse_args()
 native=pin(a.binary.read_bytes());need(native['sha256']==a.sha256,'complete binary identity')
 sys.path.insert(0,str(a.repository/'bindings/python'))
 import heptatorch as ht
 helper_path=a.repository/'tests/f64_detach_leaf_v1/check_versions.py'
 C=importlib.util.module_from_spec(importlib.util.spec_from_file_location('frozen_version_helpers',helper_path))
 exec(compile(helper_path.read_bytes(),str(helper_path),'exec'),C.__dict__)
 paths=[Path(__file__).resolve(),helper_path,a.runtime_source]
 paths.extend(Path(m.__file__).resolve()for m in(ht,ht.optim,ht.nn,ht._tensor,ht._native,ht._tensor._rankn))
 sources={str(path):pin(path.read_bytes())for path in paths}
 a.output.mkdir(parents=True,exist_ok=False);(a.output/'executed-sources').mkdir()
 for i,path in enumerate(paths):
  if path!=a.runtime_source:(a.output/'executed-sources'/(str(i)+'-'+path.name)).write_bytes(path.read_bytes())
 rows=[]
 frozen=[('clone%d_%s'%(d,name),ad,bd,mode,shared,same,d)for d in(1,2)for name,ad,bd,mode,shared,same in cases()]
 need(len(frozen)==36,'two depths across the frozen eighteen-case matmul population')
 for name,ad,bd,mode,shared,same,depth in frozen:
  row=dict(case=name,status='FAIL')
  try:
   with ht.TensorSession(a.binary,expected_sha256=a.sha256,trace_directory=a.output/name,timeout=120)as session:
    row['observed']=actual_case(session,ad,bd,mode,shared,same,depth);need(session.audit(),'complete native audit after matmul VJP')
   row['frames']=C.check_trace(a.output/name,native);row['status']='PASS'
  except BaseException:row['error']=traceback.format_exc()
  save(a.output/(name+'.json'),row);rows.append(row)
  print(json.dumps({k:v for k,v in row.items()if k!='observed'},sort_keys=True),flush=True)
 unchanged=pin(a.binary.read_bytes())==native and all(pin(Path(path).read_bytes())==want for path,want in sources.items())
 result=dict(schema='heptatorch.f64-clone-parent-view.matmul-native-checks.v1',status='PASS'if unchanged and all(r['status']=='PASS'for r in rows)else'FAIL',total=len(rows),passed=sum(r['status']=='PASS'for r in rows),cases=[{k:v for k,v in r.items()if k!='observed'}for r in rows],sources=sources,native=native,all_inputs_unchanged=unchanged,host_tensor_arithmetic_fallback=False,torch_or_numpy_executed=False,full_pytorch_rewrite_complete=False)
 save(a.output/'report.json',result);print(json.dumps({k:result[k]for k in('status','total','passed')},sort_keys=True),flush=True)
 return 0 if result['status']=='PASS'else 1

if __name__=='__main__':raise SystemExit(main())
