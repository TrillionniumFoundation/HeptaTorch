"""Prepare immutable baseline/candidate files and a finite independent factory fixture."""
import ast, hashlib, json, os, pathlib, stat
R=pathlib.Path("/var/tmp/HeptaTorch-root-remote-progress-v3")
O=pathlib.Path("/var/tmp/HeptaTorch-factory-none-dtype-root-v1")
B=pathlib.Path("/var/tmp/HeptaTorch-complex-construction-root-recovery-v1/public/materialized-replay/bindings/python")
I=pathlib.Path("/var/tmp/HeptaTorch-complex-construction-root-recovery-v1/cold/native/heptatorch")
W=R/"helpers/factory44_worker_v1.py"
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def phys(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink]
def read(p):
 a=phys(p);b=p.read_bytes();assert phys(p)==a;return b,dict(**pin(b),physical=a)
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 os.chmod(p,0o644)
wb,wp=read(W);assert pin(wb)==dict(bytes=10387,sha256="1299fe8b8b2cff0f105b0934e5d509001704c19590851050d3b237087c9c8625")
ast.parse(wb)
old,oldpin=read(B/"heptatorch/_tensor.py")
assert pin(old)==dict(bytes=36740,sha256="665eef4b0e38aed6bf48426cb03c1c9a79e378e21c71d70f6fc13009d1a830c3")
new=old
replacements=[]
for method,value in (("zeros",0),("ones",1)):
 before=("    def "+method+"(self, shape, *, dtype=float32, requires_grad=False):\n"+
         "        return self.full(shape, "+str(value)+", dtype=dtype, requires_grad=requires_grad)\n").encode()
 after=before.replace(b"        return ",b"        dtype = float32 if dtype is None else dtype\n        return ",1)
 assert new.count(before)==1
 new=new.replace(before,after,1);replacements.append(dict(method=method,before=before.decode(),after=after.decode()))
inverse=new
for row in reversed(replacements):
 assert inverse.count(row["after"].encode())==1
 inverse=inverse.replace(row["after"].encode(),row["before"].encode(),1)
assert inverse==old
def astmethods(b):
 mod=ast.parse(b)
 return {c.name+"."+m.name:ast.dump(m,include_attributes=False)
         for c in mod.body if isinstance(c,ast.ClassDef)
         for m in c.body if isinstance(m,(ast.FunctionDef,ast.AsyncFunctionDef))}
am,bm=astmethods(old),astmethods(new)
assert am.keys()==bm.keys()
assert sorted(k for k in am if am[k]!=bm[k])==["TensorSession.ones","TensorSession.zeros"]
paths=sorted((B/"heptatorch").rglob("*.py"))
assert len(paths)==10 and all(p.parent==B/"heptatorch" for p in paths)
before={str(p):read(p)[1]for p in paths+[W,I]}
assert pin(read(I)[0])==dict(bytes=13950976,sha256="ff86bbe333432d374c66caf54db42d7d85a9a8f0e4a91e40d179979ffec8636d")
O.mkdir(parents=True,exist_ok=False)
bindings={}
for kind in ("baseline","candidate"):
 root=O/kind/"bindings/python";files={}
 for p in paths:
  rel=p.relative_to(B/"heptatorch")
  data=new if kind=="candidate"and rel.as_posix()=="_tensor.py" else read(p)[0]
  save(root/"heptatorch"/rel,data);files[rel.as_posix()]=pin(data)
 bindings[kind]=dict(root=str(root),files=files)
cases=[]
shapes=[("scalar",[]),("matrix",[2,3]),("empty",[0,3]),("rank4",[1,1,2,3])]
for factory in ("zeros","ones"):
 for shape_name,shape in shapes:
  for mode in ("omitted","none"):
   for grad in (False,True):
    cases.append(dict(id=factory+"-"+shape_name+"-"+mode+("-grad"if grad else"-plain"),
                      factory=factory,shape=shape,dtype_mode=mode,requires_grad=grad))
 for dtype in ("float32","float64","int64","bool","complex64","complex128"):
  cases.append(dict(id=factory+"-explicit-"+dtype,factory=factory,shape=[2,3],
                    dtype_mode="explicit",dtype=dtype,requires_grad=False))
assert len(cases)==44 and len({c["id"]for c in cases})==44
fixture=dict(schema="heptatorch.factory-none-dtype.fixture.v1",cases=cases,
 scope="zeros/ones dtype omitted, explicit None, and six explicit dtypes; fixed default float32; CPU rank0..4")
fb=enc(fixture);fixture_path=O/"source/fixture.json";save(fixture_path,fb)
save(O/"source/run.py",wb)
config=dict(schema="heptatorch.factory-none-dtype.config.v1",worker=pin(wb),
 fixture=pin(fb),fixture_path=str(fixture_path),bindings=bindings,
 image=dict(path=str(I),**pin(read(I)[0])),
 source_sha256="902d0b4aad6db4500b1e6f0d72de63f4b2d1bab433a1a51f0993b91465572d65",
 reference=dict(executable="/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle/bin/python3.12",
 interpreter=dict(bytes=32185208,sha256="56806810ad6a207b93255214d1670999f117a6f1f402f1210f728c1093dc3574"),
 torch_version="2.15.0+cpu",torch_git_version="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
 torch_init_sha256="7ed81103f3d256de131b886e67be458b3205784e3b4af9c495041282391e19db",
 torch_C_sha256="b09d26e7781dffdf26001f7f89d85fc1e7866c9d241cde7ecc5277e11950d6e0"))
save(O/"source/config.json",enc(config))
save(O/"source/prepare.py",pathlib.Path(__file__).read_bytes())
save(O/"delta.json",enc(dict(before=pin(old),after=pin(new),replacements=replacements,
 ast_changed_methods=["TensorSession.ones","TensorSession.zeros"],whole_file_inverse_verified=True)))
after={str(p):read(p)[1]for p in paths+[W,I]};assert before==after
save(O/"inputs-before.json",enc(before));save(O/"inputs-after.json",enc(after))
report=dict(status="PASS_PREPARED_NOT_EXECUTED",cases=len(cases),fixture=pin(fb),
 baseline_tensor=pin(old),candidate_tensor=pin(new),worker=pin(wb),
 config=pin(enc(config)),source_inputs_unchanged=True,torch_executed=False,native_executed=False)
save(O/"prepare-report.json",enc(report));print(json.dumps(report,sort_keys=True))
