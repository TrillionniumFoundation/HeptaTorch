#!/usr/bin/env python3
"""Capture actual pinned Torch words for high-active-axis as_strided backward."""
import argparse,hashlib,importlib,json,math,os,stat,struct,sys,traceback
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def js(q):return(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
P=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns');watch={}
def read(path,expected=None):
 p=Path(path);st=p.lstat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not any(x.is_symlink()for x in(p,*p.parents)),'direct input')
 raw=p.read_bytes();meta={**pin(raw),'physical':{k:str(getattr(st,k))for k in P}}
 need(meta['physical']=={k:str(getattr(p.lstat(),k))for k in P},'stable read')
 if expected:need(meta['sha256']==expected,'pinned input')
 if str(p)in watch:need(watch[str(p)]==meta,'same input identity')
 watch[str(p)]=meta;return raw
def save(path,q):
 b=js(q);path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 return pin(b)
def shape_rank(shape,rank):return(1,)*(rank-len(shape))+tuple(shape)
def pack(t):
 vals=t.detach().contiguous().reshape(-1).tolist();return struct.pack('<'+str(len(vals))+'d',*vals).hex()
def snap(t):return {'shape':list(t.shape),'strides':list(t.stride()),'data_hex':pack(t),'dtype':str(t.dtype),'requires_grad':t.requires_grad,'is_leaf':t.is_leaf,'version':t._version,'offset_elements':t.storage_offset(),'storage_bytes':t.untyped_storage().nbytes()}
def create(torch,spec,rank,tracked):
 raw=bytes.fromhex(spec['data_hex']);vals=struct.unpack('<'+str(len(raw)//8)+'d',raw)
 b=torch.tensor(vals,dtype=torch.float64).reshape(shape_rank(spec['shape'],rank)).requires_grad_(tracked)
 v=spec['view'];s=shape_rank(v['size'],rank);steps=(math.prod(spec['shape']),)*(rank-len(v['size']))+tuple(v['stride'])
 return b,torch.as_strided(b,s,steps,v['offset'])
def main():
 p=argparse.ArgumentParser();p.add_argument('--plan',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.no_site and not sys.flags.optimize,'-I -B site-enabled unoptimized oracle')
 need(a.plan.is_absolute()and a.output.is_absolute()and not a.output.exists(),'fresh absolute output')
 read(Path(__file__).absolute());planraw=read(a.plan);plan=json.loads(planraw)
 prefix=Path('/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle')
 modules={'torch':(prefix/'lib/python3.12/site-packages/torch/__init__.py','7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db'),'torch_C':(prefix/'lib/python3.12/site-packages/torch/_C.cpython-312-x86_64-linux-gnu.so','b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0')}
 for path,sha in modules.values():read(path,sha)
 torch=importlib.import_module('torch')
 need(torch.__version__=='2.15.0+cpu'and torch.version.git_version=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e','pinned actual Torch build')
 need(str(Path(torch.__file__).resolve())==str(modules['torch'][0])and str(Path(torch._C.__file__).resolve())==str(modules['torch_C'][0]),'actual import paths')
 torch.set_num_threads(1);need(torch.backends.cpu.get_cpu_capability()=='AVX512','original oracle CPU dispatch capability')
 a.output.mkdir(parents=True,exist_ok=False);save(a.output/'request.json',{'argv':sys.argv,'plan':pin(planraw),'inputs_before':watch.copy()})
 rows=[]
 for case in plan['cases']:
  row={'id':case['id'],'rank':case['rank'],'kind':case['kind'],'status':'FAIL','case':case}
  try:
   rank=case['rank'];spec=case['original_case'];base,view=create(torch,spec['right'],rank,True);sb,seed=create(torch,spec['seed'],rank,False);view.retain_grad()
   before={k:snap(t)for k,t in [('right_base',base),('right',view),('seed_base',sb),('seed',seed)]};hooks=[]
   view.register_hook(lambda t:hooks.append(snap(t)))
   events=[];held=[];reset=[];previous_leaf=None
   for step in range(3):
    if step==2:
     reset=[(base.grad,snap(base.grad)),(view.grad,snap(view.grad))];base.grad=None;view.grad=None;previous_leaf=None
    view.backward(seed,retain_graph=step<2);leaf,retained=base.grad,view.grad
    need(leaf is not None and retained is not None and not leaf.requires_grad and not retained.requires_grad,'detached actual gradients')
    need(previous_leaf is None or previous_leaf is leaf,'stable leaf identity');previous_leaf=leaf
    need(not held or held[-1][0]is not retained,'fresh retained identity')
    for t,prior in held+reset:need(snap(t)==prior,'held previous gradient unchanged')
    events.append({'right_base':snap(leaf),'right':snap(retained),'round':step,'leaf_identity_stable':True,'retained_fresh_identity':True});held.append((retained,snap(retained)))
    need({k:snap(t)for k,t in [('right_base',base),('right',view),('seed_base',sb),('seed',seed)]}==before,'forward and seed bytes/version unchanged')
   gb,gv=create(torch,spec['right'],rank,True);gv.backward(seed.contiguous());gather=pack(gb.grad)
   actual=events[0]['right_base']['data_hex'];different=[i for i in range(len(actual)//16)if actual[16*i:16*(i+1)]!=gather[16*i:16*(i+1)]]
   row.update(status='PASS',expected_before=before,expected_rounds=events,backward_input_hooks=hooks,gather_first_leaf_hex=gather,gather_first_different_words=different)
  except BaseException as e:row['error']={'type':type(e).__name__,'message':str(e),'traceback':traceback.format_exc()}
  rows.append(row);save(a.output/'cases'/case['id']/'result.json',row)
  print(json.dumps({'id':row['id'],'status':row['status'],'gather_first_different_words':row.get('gather_first_different_words'),'error':row.get('error')}),flush=True)
 for path,meta in list(watch.items()):read(path,meta['sha256']);need(watch[path]==meta,'all byte/physical identities unchanged')
 result=save(a.output/'reference.json',{'schema':'heptatorch.rankn-seed-axes.actual-torch-reference.r41.v1','plan':pin(planraw),'cases':rows,'native_results_used':False})
 passed=sum(x['status']=='PASS'for x in rows)
 report={'schema':'heptatorch.rankn-seed-axes.torch-capture.r41.v1','status':'PASS_ACTUAL_TORCH14'if passed==14 else'FAILURES_PRESERVED','cases':len(rows),'passed':passed,'failed':len(rows)-passed,'reference':result,'inputs_after':watch,'complete_input_bytes_and_nine_fields_unchanged':True,'complete_installation_revalidated':False,'torch_version':torch.__version__,'torch_git_version':torch.version.git_version,'python':sys.executable,'torch_file':str(torch.__file__),'torch_extension':str(torch._C.__file__),'cpu_capability':torch.backends.cpu.get_cpu_capability(),'num_threads':torch.get_num_threads(),'environment':{k:os.environ.get(k)for k in('ATEN_CPU_CAPABILITY','OMP_NUM_THREADS','MKL_NUM_THREADS')},'comparison':'exact binary64 words without tolerance or zero normalization','native_executions':0}
 rp=save(a.output/'report.json',report);print(json.dumps({'status':report['status'],'reference':result,'report':rp}),flush=True);return 0 if passed==14 else 2
if __name__=='__main__':raise SystemExit(main())
