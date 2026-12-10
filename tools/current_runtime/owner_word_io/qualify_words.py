#!/usr/bin/env python3
"""Compare actual original and unrolled HIA helpers, including checked traps and partial stores.

The fixed compiler produces both probe objects. The system linker makes callable
probe libraries only; complete runtime images use the fixed native HIA linker.
Each scalar argument occupies a 16-byte HIA ABI slot. A shared mapping captures
physical byte writes preceding a real SIGILL in the child process.
"""
import argparse,ctypes,hashlib,importlib.util,json,mmap,os,platform,resource,signal,struct,subprocess,sys,time
from pathlib import Path
BASE=139264;MASK=(1<<64)-1
HERE=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--parent-source',type=Path,required=True)
parser.add_argument('--candidate-source',type=Path,required=True)
parser.add_argument('--compiler',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
assert not sys.flags.optimize and sys.platform=='linux' and platform.machine()=='x86_64' and sys.byteorder=='little'
spec=importlib.util.spec_from_file_location('owner_word_io_project',HERE/'project.py')
project=importlib.util.module_from_spec(spec);spec.loader.exec_module(project)
parent=project.regular(args.parent_source);candidate=project.regular(args.candidate_source)
source_admission=project.verify(parent,candidate)
compiler=args.compiler.resolve(strict=True);compiler_bytes=compiler.read_bytes()
assert project.sha(compiler_bytes)=='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'
ROOT=args.output.absolute();ROOT.mkdir(parents=True,exist_ok=False)
bound={HERE/'project.py':(HERE/'project.py').read_bytes(),Path(__file__).resolve():Path(__file__).read_bytes(),args.parent_source:parent,args.candidate_source:candidate,compiler:compiler_bytes}
probe_receipts={}
for label,source in (('baseline',parent),('unrolled',candidate)):
 parts=project.bodies(source);names=('so_data_base','so_uget','object_address','getw','getr','so_uput','putw')
 raw=b'hia-asm.v1 hepta.hia.program.v8 word_io_probe\nexports('+','.join(names).encode()+b')\n'+b''.join(parts[n] for n in names)
 path=ROOT/(label+'-word-probe.hepta');path.write_bytes(raw)
 result=subprocess.run([str(compiler)],input=raw,capture_output=True,timeout=60)
 assert result.returncode==0 and not result.stderr,(result.returncode,result.stderr)
 obj=ROOT/(label+'-word-probe.o');obj.write_bytes(result.stdout)
 library=ROOT/(label+'-word-probe.so')
 linked=subprocess.run(['ld','-shared','-o',str(library),str(obj)],capture_output=True,timeout=60)
 assert linked.returncode==0,(linked.returncode,linked.stderr)
 (ROOT/(label+'-ld.stderr')).write_bytes(linked.stderr)
 probe_receipts[label]={'source_sha256':project.sha(raw),'object_sha256':project.sha(result.stdout),'shared_probe_sha256':project.sha(library.read_bytes()),'compiler_exit':0,'test_linker_exit':0}

resource.setrlimit(resource.RLIMIT_CORE,(0,0))
functions=('getw','so_uget','getr','putw','so_uput');write={'putw','so_uput'}
backing={};native={}
for label in ('baseline','unrolled'):
 lib=ctypes.CDLL(str(ROOT/(label+'-word-probe.so')));native[label]={}
 for name in functions:
  f=getattr(lib,name);f.argtypes=(ctypes.POINTER(ctypes.c_uint64),ctypes.POINTER(ctypes.c_uint64));f.restype=None;native[label][name]=f
 mapping=mmap.mmap(-1,256000,flags=mmap.MAP_SHARED,prot=mmap.PROT_READ|mmap.PROT_WRITE)
 backing[label]=(mapping,ctypes.addressof(ctypes.c_ubyte.from_buffer(mapping)))
counts={};digest=hashlib.sha256();t=time.perf_counter()

def check(category,name,raw,length,offset,at,value=0xfedcba9876543210):
 valid=0<=at<=length-8
 results=[]
 for label in ('baseline','unrolled'):
  mapping,address=backing[label];mapping[:len(raw)]=raw
  args=(ctypes.c_uint64*6)(address,length,offset,0,value,0);result=(ctypes.c_uint64*2)()
  if valid:
   native[label][name](args,result);status=0;returned=result[0]
  else:
   pid=os.fork()
   if pid==0:
    native[label][name](args,result);os._exit(0)
   _,wait=os.waitpid(pid,0)
   status=-os.WTERMSIG(wait) if os.WIFSIGNALED(wait) else os.WEXITSTATUS(wait)
   assert status==-signal.SIGILL,(category,name,label,length,offset,at,'expected checked-load/store SIGILL',status)
   returned=None
  results.append((status,returned,mapping[:len(raw)]))
 assert results[0]==results[1],(category,name,length,offset,at,'native differential mismatch')
 status,returned,after=results[0]
 expected=bytearray(raw)
 if name in write:
  word=value.to_bytes(8,'little')
  for j in range(8):
   index=(at+j)&MASK
   if not (0<=index<length):break
   expected[index]=word[j]
  if valid:assert returned==(0 if name=='so_uput' else value)
 elif valid:assert returned==int.from_bytes(raw[at:at+8],'little')
 assert after==expected,(category,name,length,offset,at,'physical mutation mismatch')
 counts[category]=counts.get(category,0)+1
 digest.update(struct.pack('<QQQQq',functions.index(name),length,offset,value,status));digest.update(after)

for name in functions:
 prefix=BASE if name.startswith('so_') else 0
 for length in range(66):
  raw=bytes((i*29+7)&255 for i in range(prefix+length+16))
  for off in range(max(0,length-7)):
   check('length_0_through_65_all_valid_offsets',name,raw,prefix+length,off,prefix+off)
  for off in sorted({max(0,length-k) for k in range(8)}|{length+1,length+8,65}):
   if off+8>length:check('length_0_through_65_invalid_ranges',name,raw,prefix+length,off,prefix+off)
 for pattern in range(256):
  value=int.from_bytes(bytes((pattern+29*j)&255 for j in range(8)),'little')
  raw=bytes((pattern+29*i)&255 for i in range(prefix+80))
  for off in range(8):check('all_byte_patterns_and_all_alignments',name,raw,prefix+80,off,prefix+off,value)
 print(name,dict(counts),round(time.perf_counter()-t,3),flush=True)
for name in ('so_uget','so_uput'):
 raw=bytes((i*29+7)&255 for i in range(96))
 for at in range(66):
  check('u64_base_address_wrap',name,raw,65,(-BASE+at)&MASK,at)
for slots in (4,64):
 start=BASE+144+552*slots
 for length in (0,1,7,8,9,15,16,63,64,65):
  raw=bytearray((i*29+7)&255 for i in range(start+length+16));struct.pack_into('<Q',raw,BASE+16,slots)
  for off in sorted(set(range(8))|{max(0,length-8),max(0,length-7),length,length+1}):
   for name in ('getw','putw'):check('tagged_relative_owner_addresses',name,raw,start+length,(1<<63)|off,start+off)
for name in functions:
 prefix=BASE if name.startswith('so_') else 0
 raw=bytes((i*29+7)&255 for i in range(BASE+256))
 for off in (MASK,MASK-1,MASK-7,(1<<63)-1):
  at=(prefix+off)&MASK
  if name in ('getw','putw') and off>>63:
   slots=int.from_bytes(raw[BASE+16:BASE+24],'little');at=(BASE+144+552*slots+(off&((1<<63)-1)))&MASK
  check('extreme_u64_offsets',name,raw,len(raw),off,at)
assert all(path.read_bytes()==raw for path,raw in bound.items())
report={'source_admission':source_admission,'probe_receipts':probe_receipts,'compiler_sha256':project.sha(compiler_bytes),'all_inputs_unchanged':True,'ffi_argument_slot_bytes':16,'ffi_arguments_only_no_python_tensor_execution':True,'production_runtime_linked_with_test_ld':False,'full_9672_runtime_gate_performed':False,'schema':'heptatorch.owner-word-io-native-differential.v1','status':'PASS_NATIVE_WORD_IO_DIFFERENTIAL','cases':sum(counts.values()),'case_categories':counts,'ordered_physical_results_sha256':digest.hexdigest(),'seconds':time.perf_counter()-t,'all_native_results_and_full_buffer_mutations_equal':True,'bad_ranges_actual_native_sigill_equal':True,'original_helper_source_sha256':hashlib.sha256((ROOT/'baseline-word-probe.hepta').read_bytes()).hexdigest(),'candidate_helper_source_sha256':hashlib.sha256((ROOT/'unrolled-word-probe.hepta').read_bytes()).hexdigest()}
(ROOT/'native-word-differential.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
