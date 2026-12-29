"""Independent analytical oracle for dyadic complex cast layout and accumulated gradients."""
import struct
def pack(v,width):
 return b"".join(struct.pack("<f"if width==4 else"<d",x)for x in v).hex()
def verify(examples):
 assert [e["case"]["id"]for e in examples]==[9910003,9910004]
 checks=[];mutants=[]
 for e,shape in zip(examples,([1,2,2,3],[2,3,2,3])):
  c=e["case"];N,C,H,W=shape;size=N*C*H*W;contiguous=[C*H*W,H*W,W,1];channels=[C*H*W,1,C*W,C]
  assert c["shape"]==c["base_shape"]==shape and c["source"]=="complex64"and c["target"]=="complex128"and c["requires_grad"]is True
  assert c["copy"]is True and c["memory_format"]=="channels_last"and c["layout"]=="dense"and c["rank"]==4
  assert c["as_strided"]is None and c["mutation"]is None and c["no_grad"]is False and c["permutation"]==[0,1,2,3]
  values=[];seeds=[[],[],[]];physical=[None]*size
  for n in range(N):
   for channel in range(C):
    for h in range(H):
     for w in range(W):
      k=((n*C+channel)*H+h)*W+w
      values.extend(((k+1)/4,(2*k-17)/8))
      physical[((n*H+h)*W+w)*C+channel]=k
      for j in range(3):
       seeds[j].extend((((-1)**j)*(k+1)*(j+1)/8,((-1)**(k+j))*(2*k+j+1)/16))
  assert sorted(physical)==list(range(size))and physical!=list(range(size))
  assert pack(values,4)==c["raw_hex"]
  assert len({tuple(values[2*k:2*k+2])for k in range(size)})==size
  common=dict(shape=shape,storage_offset=0)
  forward=dict(common,dtype="torch.complex128",is_leaf=False,requires_grad=True,strides=channels,version=0,raw_hex=pack(values,8))
  assert e["expected"]["forward"]["state"]["output"]==dict(kind="value",value=forward)
  totals=[0.0]*(2*size);assert len(c["backward"])==len(e["expected"]["backward"])==3
  arrays=[("forward",values,8)]
  for j,seed in enumerate(seeds):
   assert c["backward"][j]==dict(retain_graph=j==0,seed_dtype="complex128",seed_kind="normal",seed_raw_hex=pack(seed,8),seed_shape=shape)
   totals=[a+b for a,b in zip(totals,seed)]
   expected=dict(common,dtype="torch.complex64",is_leaf=True,requires_grad=False,strides=contiguous,version=j,raw_hex=pack(totals,4))
   assert e["expected"]["backward"][j]==dict(after=dict(root_grad=dict(kind="value",value=expected)),result=dict(kind="value",value=None,warnings=[]))
   arrays.extend((("seed"+str(j),seed,8),("gradient"+str(j),totals[:],4)))
  for name,values,width in arrays:
   wrong=[x for k in physical for x in values[2*k:2*k+2]]
   assert pack(wrong,width)!=pack(values,width)
   mutants.append(dict(case_id=c["id"],name="logical_order_replaced_with_physical_order_"+name,rejected=True))
  checks.append(dict(case_id=c["id"],shape=shape,elements=size,unique_complex_input_values=size,complete_forward_snapshot=True,complete_three_gradient_snapshots=True,physical_permutation_bijective=True))
 return dict(status="PASS_INDEPENDENT_DYADIC_ANALYTIC_ORACLE",cases=checks,ordering_mutants=mutants,original_3043_modified=False,torch_or_numpy_executed=False)
