"""Seven finite comparisons against actually executed installed Torch results."""
import hashlib,json,os,stat,struct,sys,traceback,time
from pathlib import Path
R=Path(__file__).resolve().parent;N=Path('/tmp/HeptaTorch-numeric-native-fix-v1/native-first-v1');B=Path('/tmp/heptatorch-root-flatten-review-v1/work/bindings/python/heptatorch')
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phy(p):
 s=p.lstat();return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def read(p):
 a=phy(p);assert stat.S_ISREG(a[2])and a[3]==1 and p.resolve()==p;b=p.read_bytes();assert phy(p)==a;return b
def put(p,b,mode=420):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 p.chmod(mode);assert read(p)==b
def snap(paths):return[dict(path=str(p),physical=phy(p),**pin(read(p)))for p in paths]
def main():
 assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 at=time.monotonic();ref=json.loads(read(R/'installed-torch-reference.json'));assert ref['case_groups']==7 and ref['torch_git_version']=='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e'
 tc=json.loads(read(R/'upstream/target-commit.json'));oc=json.loads(read(R/'upstream/oracle-commit.json'));assert len(tc['parents'])==1 and tc['parents'][0]['sha']==oc['sha']==ref['torch_git_version']
 ts=json.loads(read(R/'upstream/target-tree.json'));osrc=json.loads(read(R/'upstream/oracle-tree.json'));assert ts['sha']==tc['tree']['sha']and osrc['sha']==oc['tree']['sha']
 a={x['path']:(x['mode'],x['type'],x['sha'])for x in osrc['tree']};b={x['path']:(x['mode'],x['type'],x['sha'])for x in ts['tree']};assert len(a)==len(b)==74 and a.keys()==b.keys()and[k for k in a if a[k]!=b[k]]==['pyproject.toml']
 old=read(R/'upstream/oracle-pyproject.toml');new=read(R/'upstream/target-pyproject.toml');d=json.loads(read(R/'reference-source-relation.json'))['exact_difference']
 for data,sha in((old,a['pyproject.toml'][2]),(new,b['pyproject.toml'][2])):assert hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()==sha
 assert pin(old)==d['oracle']and pin(new)==d['target']and d['removed']==''
 pos=d['common_prefix_chars'];assert old[:pos]+d['added'].encode()+old[pos:]==new and d['added'].endswith('target-version = "py310"\n')
 original=[N/'heptatorch',N/'build.json',*sorted(B.glob('*.py'))];before=snap(original);put(R/'original-before.json',enc(before))
 image=read(N/'heptatorch');assert pin(image)==dict(bytes=13803520,sha256='69b2bb5bab65c6b917da22b7e9f61ba7bf9d07be3ef9fd297d5e6aea73cce39b')
 build=json.loads(read(N/'build.json'));assert build['source_sha256']=='d6669f15cb2d25234434ff8ba48c1bcd2339d5c814adedbf8c528eccaafa2a53'and build['native_sha256']==pin(image)['sha256']and build['all_inputs_unchanged']and not build['objects_reused']
 assert len(build['processes'])==32 and all(p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and p['stderr_bytes']==0 for p in build['processes'])
 binary=R/'inputs/heptatorch';put(binary,image,stat.S_IMODE((N/'heptatorch').lstat().st_mode));put(R/'inputs/build.json',read(N/'build.json'))
 for p in B.glob('*.py'):put(R/'inputs/bindings/heptatorch'/p.name,read(p),stat.S_IMODE(p.lstat().st_mode))
 controls=sorted(p for p in R.rglob('*')if p.is_file());cb=snap(controls);put(R/'inputs-before.json',enc(cb));sys.path.insert(0,str(R/'inputs/bindings'));import heptatorch as ht
 assert Path(ht.__file__).resolve()==R/'inputs/bindings/heptatorch/__init__.py'
 rows=[];terminals=[]
 def case(name,fn):
  path=R/'cases'/name
  with ht.TensorSession(binary,expected_sha256=build['native_sha256'],trace_directory=path)as s:row=fn(s);assert s.audit()
  t=json.loads(read(path/'transport.json'));assert t['exit_code']==0 and t['clean_eof']and t['process_stopped']and not t['cleanup_errors']and t['binary_before']==t['binary_after']==pin(read(binary));rows.append(row);terminals.append(dict(name=name,frames=t['completed_frames'],clean_exit=True))
 for dt in(ht.float32,ht.float64,ht.int64,ht.bool):
  def dense(s,dt=dt):
   vals=[[1,2,3],[4,5,6]]if dt is not ht.bool else[[False,True,False],[True,False,True]]
   x=s.tensor(vals,dtype=dt);y=x.flatten();z=x.transpose(0,1).flatten();xm=x.metadata();ym=y.metadata();zm=z.metadata();assert ym.shape==(6,)and ym.version_id==xm.version_id and zm.version_id!=xm.version_id
   return dict(case='dense_and_transpose_torch.'+dt.name,values=list(struct.unpack('<6'+dt.format,y.to_bytes())),transpose_values=list(struct.unpack('<6'+dt.format,z.to_bytes())),dense_alias=ym.storage_id==xm.storage_id,transpose_copy=zm.storage_id!=xm.storage_id)
  case('dense_'+dt.name,dense)
 def empty(s):
  x=s.from_bytes(b'',(0,1,3,0),dtype=ht.float64);return dict(case='zero_size_partial',shape=list(x.flatten(1,2).shape))
 case('zero_size_partial',empty)
 def scalar(s):
  x=s.tensor(3.,dtype=ht.float64,requires_grad=True);y=x.flatten();y.backward(s.tensor([7.],dtype=ht.float64));return dict(case='scalar_f64_gradient',shape=list(y.shape),gradient=struct.unpack('<d',x.grad.to_bytes())[0])
 case('scalar_f64_gradient',scalar)
 def wide(s):
  x=s.tensor([[1.,2.,3.],[4.,5.,6.]],dtype=ht.float64,requires_grad=True);y=x.flatten();w=[2.0**-30,1.+2.0**-40,-3.,4.,5.,6.];y.backward(s.tensor(w,dtype=ht.float64));raw=x.grad.to_bytes();v=list(struct.unpack('<6d',raw));return dict(case='tracked_f64_leaf_flatten',shape=list(y.shape),weights=w,gradient=[v[:3],v[3:]],gradient_words=raw.hex(),alias=y.metadata().storage_id==x.metadata().storage_id)
 case('tracked_f64_leaf_flatten',wide)
 put(R/'native-cases.json',enc(rows));assert rows==ref['cases'];after=snap(original);ca=snap(controls);put(R/'original-after.json',enc(after));put(R/'inputs-after.json',enc(ca));assert before==after and cb==ca
 report=dict(status='PASS_SEVEN_FINITE_INSTALLED_TORCH_NATIVE_COMPARISONS',groups=7,sessions=terminals,frames=sum(t['frames']for t in terminals),native=pin(read(binary)),source_sha256=build['source_sha256'],all_original_copied_control_inputs_physically_unchanged=True,target_runtime_source_relation_verified=True,exact_git_version_match=False,strict_interoperability_qualified=False,complete_oracle_distribution_qualified=False,source33_admitted=False,original35_qualified=False,default_promoted=False,elapsed_seconds=time.monotonic()-at);put(R/'report.json',enc(report));print(json.dumps(report,sort_keys=True))
try:main()
except BaseException:
 put(R/'failure.json',enc(dict(traceback=traceback.format_exc(),qualified=False)));raise
