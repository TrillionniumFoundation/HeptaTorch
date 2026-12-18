from pathlib import Path
import hashlib,json,os,stat,struct,subprocess,sys,time,traceback
C=json.loads(sys.stdin.read());R=Path(C['root']);os.umask(0o022);R.mkdir(exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns'));return b
def save(p,q):
 with p.open('x') as f:f.write(json.dumps(q,sort_keys=True,indent=2)+'\n')
(R/'controller.py').write_text(C.pop('controller_code'));save(R/'request.json',C)
compiler=Path(C['compiler']);original=read(compiler);assert pin(original)==C['compiler_pin']
results=[]
def body(name,count,op='int.add.wrap',blocks=1):
 assert count%blocks==0
 lines=[f'fn {name}(seed:u64) -> (u64) effects(trap) entry(b0)'];last='seed'
 for block in range(blocks):
  arg='seed' if block==0 else 'arg_'+str(block)
  lines.append(f'block b{block}({arg}:u64)')
  one='one_'+str(block);lines.append(f'  {one}:u64 = const() {{"value":1}}');last=arg
  for j in range(count//blocks-1):
   namev=f'sum_{block}_{j}'
   lines.append(f'  {namev}:u64 = {op}({last},{one})');last=namev
  lines.append(f'  ret({last})' if block==blocks-1 else f'  jump b{block+1}({last})')
 lines.append('end');return '\n'.join(lines)+'\n'
cases=[(f'single_{n}',n,1,1) for n in (1,32,128,256,512,1024,2048,4096,8192)]
cases.extend([('pair4096',4096,2,1),('sixteen512',512,16,1),('sixtyfour128',128,64,1),('single4096blocks64',4096,1,64)])
try:
 for label,count,functions,blocks in cases:
  names=['probe_'+str(i) for i in range(functions)]
  text='hia-asm.v1 hepta.hia.program.v8 '+label+'\nexports('+','.join(names)+')\n'+''.join(body(n,count,blocks=blocks) for n in names)
  raw=text.encode();assert raw.count(b' = ')==count*functions<=8192 and len(raw)<=1048576
  d=R/label;d.mkdir();(d/'unit.hepta').write_bytes(raw)
  started=time.monotonic();p=subprocess.Popen([str(compiler)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={'PATH':''})
  try:out,err=p.communicate(input=raw,timeout=120);timed_out=False
  except subprocess.TimeoutExpired:
   p.kill();out,err=p.communicate();timed_out=True
  (d/'object.o').write_bytes(out);(d/'stderr.bin').write_bytes(err)
  r=dict(label=label,pid=p.pid,exit_code=p.returncode,elapsed_seconds=time.monotonic()-started,timed_out=timed_out,
         started=True,stdout_EOF=True,stderr_EOF=True,input=pin(raw),output=pin(out),stderr=pin(err),
         definitions=functions,instructions=count*functions,instructions_per_function=count,blocks_per_function=blocks,
         valid_relocatable_ELF=bool(len(out)>=64 and out.startswith(b'\x7fELF') and struct.unpack_from('<H',out,16)[0]==1))
  save(d/'terminal.json',r);results.append(r)
  assert not timed_out and not err and p.returncode in (0,2) and (p.returncode!=0 or r['valid_relocatable_ELF'])
  print(json.dumps({k:r[k] for k in ('label','exit_code','input','output','valid_relocatable_ELF')}),flush=True)
 assert read(compiler)==original
 save(R/'report.json',dict(schema='heptatorch.native-unit-capacity.diagnostic.r132.v1',status='COMPLETE_ACTUAL_DIAGNOSTIC',cases=results,compiler=C['compiler_pin'],compiler_unchanged=True,numerical_qualification=False))
except BaseException:
 save(R/'failure.json',dict(error=traceback.format_exc(),cases=results));raise
