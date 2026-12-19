"""Emit exact private cumsum VJP alongside the complete unchanged parent and cumprod math."""
from pathlib import Path
import argparse,hashlib,json,re,stat,sys
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(p,want=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary independent whole source')
 b=p.read_bytes();need((s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==tuple(getattr(p.lstat(),k)for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable source')
 if want is not None:need(pin(b)==want,'whole source pin')
 return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,'whole new source readback')
def funcs(b):return{m.group(1).decode():m.group(0)for m in re.finditer(rb'^fn (\w+)\([^\n]*\n.*?^end\n',b,re.M|re.S)}
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--parent-source',type=Path,required=True);p.add_argument('--cumprod-math',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated source-only emission')
 lockraw=read(HERE/'source-lock.json');lock=json.loads(lockraw);need(lock['schema']=='heptatorch.cumsum63321.private-source.v1','source contract')
 actual={q.relative_to(HERE).as_posix()for q in HERE.rglob('*')if q.is_file()};need(actual==set(lock['files'])|{'source-lock.json'},'closed whole source package')
 inputs={r:read(HERE/r,w)for r,w in lock['files'].items()}
 parent=read(a.parent_source,dict(bytes=12613081,sha256='096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6'))
 cumprod=read(a.cumprod_math,dict(bytes=46590,sha256='d3e39e7df4ed28456dc793abccca2b3b9b506901e878f730a63f340cb8eee7c6'))
 old=funcs(parent);cm=funcs(cumprod);need(len(old)==3845 and len(cm)==16 and not(set(old)&set(cm)),'whole original3845 and new16 names')
 vjp=inputs['vjp.hepta'];lane=inputs['lane.hepta'];recipe=json.loads(inputs['inverse.json']);b=vjp
 need(pin(b)==recipe['derived'],'entire derived VJP')
 for e in reversed(recipe['replacements']):
  after=e['after'].encode();before=e['before'].encode();need(b.count(after)==e['count'],'exact inverse anchor');b=b.replace(after,before,e['count'])
 need(b==inputs['basis-vjp.hepta']==cm['cumprodad3845_vjp']and pin(b)==recipe['basis'],'complete original VJP inverse')
 need(b'Tensor cumsum_backward(const Tensor& grad, int64_t dim)'in inputs['official/FunctionsManual.cpp'],'original pinned upstream source included')
 new=lane+vjp;nf=funcs(new);need(set(nf)=={'cumsumad3845_lane','cumsumad3845_vjp'}and not(set(nf)&(set(old)|set(cm))),'exact2 private cumsum functions')
 math=cumprod+new;aggregate=parent+math;af=funcs(aggregate);need(len(af)==3863 and all(af[n]==v for n,v in old.items()),'all3845 complete old bodies unchanged')
 calls=set(re.findall(rb'"function":"([^"]+)"',math));need(all(n.decode()in af for n in calls),'all full callee bodies present')
 maxblock=max(len(m.group(1).split(b','))if m.group(1)else 0 for m in re.finditer(rb'^block [^(]+\(([^)]*)\)',math,re.M));need(maxblock<=16,'original block ABI limit')
 a.output.mkdir(parents=True,exist_ok=False);save(a.output/'functions.hepta',math);save(a.output/'aggregate.hepta',aggregate)
 for n,b in nf.items():save(a.output/'functions'/(n+'.hepta'),b)
 report=dict(status='PASS_EXACT18_PRIVATE_SCAN_MATH_SOURCE_AND_UNCHANGED3845_PARENT_ONLY',parent=pin(parent),cumprod_math=pin(cumprod),private_math=pin(math),aggregate=pin(aggregate),functions=3863,original_functions_unchanged=3845,new_functions=18,new_cumsum_functions={n:pin(b)for n,b in nf.items()},maximum_block_parameters=maxblock,public_entry_changed=False,native_executed=False,Torch_executed=False,public_scan_autograd_qualified=False,numerical_qualification=False,full_PyTorch_rewrite_complete=False,upstream=dict(repository='pytorch/pytorch',commit='d0f2af8b66b20da4baa50644c0cd3f887a2eae2e',file='torch/csrc/autograd/FunctionsManual.cpp',source=pin(inputs['official/FunctionsManual.cpp'])))
 for r,b in inputs.items():need(read(HERE/r)==b,'all frozen source bytes unchanged')
 need(read(a.parent_source)==parent and read(a.cumprod_math)==cumprod,'whole complete parents unchanged')
 save(a.output/'report.json',enc(report));print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
