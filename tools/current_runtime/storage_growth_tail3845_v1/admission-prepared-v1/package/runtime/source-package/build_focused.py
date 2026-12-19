#!/usr/bin/env python3
"""Compile complete before/after allocation closures with the fixed HIA tools."""
import argparse,hashlib,importlib.util,json,re,stat,struct,subprocess,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
TOOLS={'compiler':(729088,'b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'),
       'linker':(450560,'63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68')}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,x):
 b=x if isinstance(x,bytes)else(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
 p.write_bytes(b);p.chmod(0o644)
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in ('parent','candidate','compiler','linker','output'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 s=importlib.util.spec_from_file_location('growth_native_derive',HERE/'derive.py');D=importlib.util.module_from_spec(s);s.loader.exec_module(D)
 parent=a.parent.read_bytes();candidate=a.candidate.read_bytes();assert D.derive(parent)[0]==candidate
 inputs={}
 for name,want in TOOLS.items():
  path=getattr(a,name);before=path.lstat();b=path.read_bytes();assert stat.S_ISREG(before.st_mode)and not path.is_symlink()and before.st_nlink==1 and stat.S_IMODE(before.st_mode)==0o500
  assert (len(b),hashlib.sha256(b).hexdigest())==want;inputs[str(path)]=pin(b)
 a.output.mkdir(exist_ok=False);processes=[];products=[]
 def run(tool,payload,d,name):
  started=time.monotonic();r=subprocess.run([str(tool)],input=payload,capture_output=True,cwd=d,env={'PATH':''},timeout=120)
  save(d/(name+'.stdout'),r.stdout);save(d/(name+'.stderr'),r.stderr)
  row=dict(argv=[str(tool)],name=d.name+'-'+name,input=pin(payload),stdout=pin(r.stdout),stderr=pin(r.stderr),returncode=r.returncode,
    elapsed_seconds=time.monotonic()-started,timeout_seconds=120,both_EOF=True)
  processes.append(row);save(a.output/'processes.json',processes);assert r.returncode==0 and not r.stderr
  return r.stdout
 for side,raw in [('before',parent),('after',candidate)]:
  fs=D.functions(raw);needed=set();todo=['storage_capacity','getr']
  while todo:
   n=todo.pop()
   if n in needed:continue
   needed.add(n);todo.extend(x.decode()for x in re.findall(rb'"function":"(\w+)"',fs[n]))
  source=b'hia-asm.v1 hepta.hia.program.v8 storage_growth_probe\nexports(step,close)\n'+b''.join(b for n,b in fs.items()if n in needed)+(HERE/'probe.hepta').read_bytes()
  d=a.output/side;d.mkdir();save(d/'probe.hepta',source)
  obj=run(a.compiler,source,d,'compile');assert obj[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<H',obj,16)[0]==1 and len(obj)<=1048576
  request=b'HIACGS01'+struct.pack('<3Q',1,4,0)+b'step'+struct.pack('<Q',len(obj))+obj;save(d/'link.request.bin',request)
  image=run(a.linker,request,d,'link');assert image[:6]==b'\x7fELF\x02\x01' and struct.unpack_from('<H',image,16)[0]==2 and len(image)<=16777216
  save(d/'native',image);(d/'native').chmod(0o500);products.append(dict(side=side,source=pin(source),object=pin(obj),native=pin(image),complete_original_closure=sorted(needed)))
 for name,want in inputs.items():assert pin(Path(name).read_bytes())==want
 save(a.output/'report.json',dict(status='PASS_NATIVE_ALLOCATION_COMPONENT_BUILD_ONLY',source=pin(candidate),parent=pin(parent),products=products,processes=processes,
   inputs=inputs,original_tool_timeout_seconds=120,whole_runtime_executed=False,resource_regression_passed=False))
 print(json.dumps({'status':'PASS_NATIVE_ALLOCATION_COMPONENT_BUILD_ONLY','products':products},sort_keys=True))
if __name__=='__main__':main()
