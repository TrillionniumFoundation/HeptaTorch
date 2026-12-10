#!/usr/bin/env python3
"""Time actual HIA word helpers in alternating native loops after the full helper differential gate."""
import argparse,ctypes,subprocess,json,time,hashlib,sys,statistics
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--probe-output',type=Path,required=True)
parser.add_argument('--compiler',type=Path,required=True)
parser.add_argument('--calls',type=int,default=1000000)
parser.add_argument('--trials',type=int,default=4)
args=parser.parse_args();assert not sys.flags.optimize and args.calls>0 and args.trials>=4
ROOT=args.probe_output.absolute();COMPILER=args.compiler.resolve(strict=True)
assert hashlib.sha256(COMPILER.read_bytes()).hexdigest()=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
qualification=json.loads((ROOT/'native-word-differential.json').read_text())
assert qualification['status']=='PASS_NATIVE_WORD_IO_DIFFERENTIAL' and qualification['cases']==22838
for variant in ('baseline','unrolled'):
 assert hashlib.sha256((ROOT/(variant+'-word-probe.hepta')).read_bytes()).hexdigest()==qualification['probe_receipts'][variant]['source_sha256']

functions=('getw','so_uget','getr','putw','so_uput');libraries={}
for label in ('baseline','unrolled'):
 source=(ROOT/(label+'-word-probe.hepta')).read_bytes()
 source=source.replace(b'exports(',b'exports('+','.join('bench_'+n for n in functions).encode()+b',',1)
 for name in functions:
  kind='readbuf' if name=='getr' else 'mutbuf';write=name in ('putw','so_uput');call='s2,at2,value2' if write else 's2,at2'
  body=f'''fn bench_{name}(s:{kind},at:u64,value:u64,count:u64) -> (u64) effects(read,write,trap) entry(b0)
block b0(s:{kind},at:u64,value:u64,count:u64)
  zero:u64 = const() {{"value":0}}
  jump loop(s,at,value,count,zero)
block loop(s1:{kind},at1:u64,value1:u64,count1:u64,sum1:u64)
  zero1:u64 = const() {{"value":0}}
  more:bool = compare.ne(count1,zero1)
  branch more body(s1,at1,value1,count1,sum1) done(sum1)
block body(s2:{kind},at2:u64,value2:u64,count2:u64,sum2:u64)
  got:u64 = call({call}) {{"function":"{name}"}}
  next:u64 = int.add.wrap(sum2,got)
  one:u64 = const() {{"value":1}}
  remaining:u64 = int.sub.wrap(count2,one)
  jump loop(s2,at2,value2,remaining,next)
block done(sum3:u64)
  ret(sum3)
end
'''.encode();source+=body
 (ROOT/(label+'-word-bench.hepta')).write_bytes(source)
 p=subprocess.run([str(COMPILER)],input=source,capture_output=True);assert p.returncode==0,(p.returncode,p.stderr,p.stdout[:2000])
 obj=ROOT/(label+'-word-bench.o');obj.write_bytes(p.stdout)
 out=ROOT/(label+'-word-bench.so');subprocess.run(['ld','-shared','-o',str(out),str(obj)],check=True,capture_output=True)
 lib=ctypes.CDLL(str(out));libraries[label]={}
 for name in functions:
  f=getattr(lib,'bench_'+name);f.argtypes=(ctypes.POINTER(ctypes.c_uint64),ctypes.POINTER(ctypes.c_uint64));f.restype=None;libraries[label][name]=f
results=[];count=args.calls;mask=(1<<64)-1
for name in functions:
 raw=ctypes.create_string_buffer(bytes((i*29+7)&255 for i in range(139520)))
 at=3 if name.startswith('so_') else 139267
 value=0xfedcba9876543210
 want=0 if name=='so_uput' else value if name=='putw' else int.from_bytes(raw[139267:139275],'little')
 call_args=(ctypes.c_uint64*8)(ctypes.addressof(raw),139520,at,0,value,0,count,0);result=(ctypes.c_uint64*2)()
 for trial in range(args.trials):
  for label in (('baseline','unrolled') if trial%2==0 else ('unrolled','baseline')):
   wall=time.perf_counter();cpu=time.process_time();libraries[label][name](call_args,result);cpu=time.process_time()-cpu;wall=time.perf_counter()-wall
   assert result[0]==(count*want)&mask,(name,label,result[0],want)
   row=dict(function=name,trial=trial,variant=label,calls=count,seconds=wall,cpu_seconds=cpu,result=result[0]);results.append(row);print(json.dumps(row),flush=True)
speedups={name:statistics.median(next(row['cpu_seconds'] for row in results if row['function']==name and row['trial']==trial and row['variant']=='baseline') / next(row['cpu_seconds'] for row in results if row['function']==name and row['trial']==trial and row['variant']=='unrolled') for trial in range(args.trials)) for name in functions}
print(json.dumps({'median_paired_cpu_speedup':speedups}),flush=True)
(ROOT/'native-word-benchmark.json').write_text(json.dumps(dict(schema='heptatorch.owner-word-io-native-benchmark.v1',status='PASS_NATIVE_WORD_IO_BENCHMARK',results=results,median_paired_cpu_speedup=speedups,full_runtime_speedup_claimed=False),indent=2)+'\n')
