from pathlib import Path
import fcntl,hashlib,json,os,sys,time
base=Path('/home/qq/heptatorch-work/20261210-96be4b2d');pool=Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1');output=base/'glu-fixed-oracle-semantics-v1';output.mkdir(exist_ok=False)
assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
lock=(pool/'strict-oracle.lock').open('a+b');fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
import torch
assert torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
assert str(torch.__file__).startswith(str(pool))
source=Path('/home/qq/.local/state/hepta-runtime-mac-worker/jobs')
def meta(t):return dict(shape=list(t.shape),stride=list(t.stride()),offset=t.storage_offset(),version=t._version,is_leaf=t.is_leaf,requires_grad=t.requires_grad,numel=t.numel())
def as_strided(shape,stride):
 size=0 if 0 in shape else 1+sum((n-1)*s for n,s in zip(shape,stride));root=torch.arange(max(1,size),dtype=torch.float32)/17-1
 return root.as_strided(shape,stride).detach().requires_grad_()
rows=[]
def run(name,x,dim):
 a,b=x.chunk(2,dim);y=torch.nn.functional.glu(x,dim);g=torch.full_like(y,0.75)
 direct=torch.ops.aten.glu_backward.default(g,x,dim)
 dx=torch.autograd.grad(y,x,g,retain_graph=True)[0]
 y.backward(g,retain_graph=True);first=meta(x.grad)
 y.backward(g,retain_graph=True);second=meta(x.grad)
 row=dict(name=name,dim=dim,input=meta(x),half_a=meta(a),half_b=meta(b),output=meta(y),seed=meta(g),aten_glu_backward=meta(direct),autograd_grad=meta(dx),leaf_grad_first=first,leaf_grad_second=second,direct_equals_autograd=bool(torch.equal(direct,dx)))
 rows.append(row);print(json.dumps(row,sort_keys=True),flush=True)
for name,shape,stride,dim in [
 ('dense-rank1',(6,),(1,),0),('dense-rank2',(2,6),(6,1),-1),
 ('transpose-split-leading',(6,4),(1,6),0),('nondense-split-leading',(6,4),(2,20),0),
 ('zero-stride',(6,4),(0,1),0),('empty-split-axis',(2,0),(1,2),-1),
 ('empty-other-axis',(0,4),(4,1),-1),('singleton-rank3',(2,1,6),(1,100,2),-1),
 ('channels-last-rank4',(2,4,3,2),(24,1,8,4),1),('empty-rank4',(2,4,0,2),(8,1,8,4),1)]:run(name,as_strided(shape,stride),dim)
result=dict(status='OBSERVED_FIXED_ORACLE_GLU_VERSION_AND_LAYOUT',torch_version=torch.__version__,torch_git=torch.version.git_version,torch_file=torch.__file__,python=sys.version,oracle_lock=str(pool/'strict-oracle.lock'),scope='reference-only exploratory semantics; no native or full qualification claim',rows=rows)
raw=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();(output/'report.json').write_bytes(raw);print(json.dumps(dict(report=str(output/'report.json'),sha256=hashlib.sha256(raw).hexdigest(),cases=len(rows))),flush=True)
