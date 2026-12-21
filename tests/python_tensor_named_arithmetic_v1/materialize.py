"""Rebuild the exact five-method client and check its full source inverse."""
import argparse,ast,hashlib,json,os,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def ph(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink() and s.st_nlink==1
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);inputs={}
 def read(p):
  before=ph(p);b=p.read_bytes();assert ph(p)==before;inputs[str(p)]={'physical':before,**pin(b)};return b
 profile=json.loads(read(HERE/'profile.json'));before=read(HERE/'source-basis/_tensor.py');fragment=read(HERE/'delta/named_methods.py.txt');anchor=b'    def __add__(self, other):\n'
 assert pin(before)=={'bytes':39184,'sha256':'3b7e931dace4ddf47351fbb2fe73c476d58b0de546fe30643332fc9f492ca361'} and len(fragment)==856
 assert before.count(anchor)==1 and fragment not in before;after=before.replace(anchor,fragment+anchor,1)
 assert after==read(HERE/'bindings/python/heptatorch/_tensor.py') and after.replace(fragment,b'',1)==before
 assert pin(after)==profile['bindings']['_tensor.py']=={'bytes':40040,'sha256':'e533b08dd3acede18071e1b1f3f13a8ac293d76eb6c6a1fb22662fed80cfa611'}
 old=next(x for x in ast.parse(before).body if isinstance(x,ast.ClassDef) and x.name=='Tensor');new=next(x for x in ast.parse(after).body if isinstance(x,ast.ClassDef) and x.name=='Tensor')
 added=['add','sub','mul','div','matmul'];oldf={x.name:ast.dump(x,include_attributes=False) for x in old.body if isinstance(x,ast.FunctionDef)};newf={x.name:ast.dump(x,include_attributes=False) for x in new.body if isinstance(x,ast.FunctionDef)}
 assert set(newf)-set(oldf)==set(added) and all(newf[k]==v for k,v in oldf.items())
 for n in new.body:
  if isinstance(n,ast.FunctionDef) and n.name in added:
   assert [x.arg for x in n.args.args]==['self','other'] and not n.args.defaults and not n.args.kwonlyargs and n.args.kwarg is None and n.args.vararg is None
   assert isinstance(n.body[1],ast.ImportFrom) and n.body[1].module==('_functional_ops' if n.name=='matmul' else '_functional_binary') and n.body[1].level==1
   assert ast.dump(n.body[2].value)==ast.dump(ast.parse(n.name+'(self, other)',mode='eval').body)
 target=out/'bindings/python/heptatorch';target.mkdir(parents=True);products=[]
 for name,wanted in sorted(profile['bindings'].items()):
  b=after if name=='_tensor.py' else read(HERE/'bindings/python/heptatorch'/name);assert pin(b)==wanted;compile(b,name,'exec');p=target/name
  with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
  assert p.read_bytes()==read(HERE/'bindings/python/heptatorch'/name);products.append({'name':name,**pin(b)})
 for p,r in inputs.items():assert ph(Path(p))==r['physical'] and pin(Path(p).read_bytes())=={k:r[k] for k in ('bytes','sha256')}
 report={'status':'PASS_EXACT_NAMED_METHOD_SOURCE_REBUILD','products':products,'whole_before_after_inverse':True,'all_existing_Tensor_function_ASTs_unchanged':True,'added_methods':added,'ten_other_bindings_byte_identical':True,'all_inputs_physically_unchanged':True,'inputs':inputs,'native_executed':False,'Torch_executed':False}
 (out/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ('inputs','products')},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
