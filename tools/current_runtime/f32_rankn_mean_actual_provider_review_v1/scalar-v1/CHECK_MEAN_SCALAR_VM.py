#!/usr/bin/env python3
"""Execute exact frozen scalar HIA providers in the original bounded source VM."""
import argparse,base64,hashlib,json,os,resource,signal,stat,sys,time,traceback,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(90,90))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.alarm(120)
os.nice(max(0,19-os.nice(0)))
cpu0=time.process_time();wall0=time.monotonic()
def need(v,msg):
 if not v:raise AssertionError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def physical(p):
 s=p.stat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),'regular input')
 return[str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')]
def doc(x):return(json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def write(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole output')
 need(p.read_bytes()==b,'whole output readback');return pin(b)
def rounded_ratio(P,Q,sign=0):
 need(P>=0 and Q>0,'positive exact rational magnitude')
 if P==0:return sign
 e=P.bit_length()-Q.bit_length()
 if (P<(Q<<e))if e>=0 else((P<<(-e))<Q):e-=1
 scale=max(e-23,-149)
 numerator,denominator=(P,Q<<scale)if scale>=0 else(P<<(-scale),Q)
 quotient,remainder=divmod(numerator,denominator)
 quotient+=int(2*remainder>denominator or(2*remainder==denominator and quotient%2==1))
 if quotient==0:return sign
 if quotient>=1<<24:quotient>>=1;scale+=1
 if scale>104:return sign|0x7f800000
 if quotient<1<<23:
  need(scale==-149,'subnormal scale');return sign|quotient
 exponent=scale+150
 need(1<=exponent<=254 and(1<<23)<=quotient<(1<<24),'normal exact rational rounding')
 return sign|(exponent<<23)|(quotient-(1<<23))
def oracle_div(bits,count):
 need(0<count<=262144,'admitted count')
 sign=bits&0x80000000;exponent=(bits>>23)&255;fraction=bits&0x7fffff
 if exponent==255:
  need(fraction==0,'NaN payloads are observations, not a Torch oracle');return sign|0x7f800000
 mantissa=fraction if exponent==0 else(1<<23)|fraction
 power=-149 if exponent==0 else exponent-150
 return rounded_ratio(mantissa<<max(power,0),count<<max(-power,0),sign)
ap=argparse.ArgumentParser();ap.add_argument('--bundle',type=Path,required=True);ap.add_argument('--bundle-sha256',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
before=physical(a.bundle);raw=a.bundle.read_bytes();need(physical(a.bundle)==before,'bundle stable');need(pin(raw)['sha256']==a.bundle_sha256,'complete frozen bundle')
bundle=json.loads(raw);files={}
for f in bundle['files']:
 b=base64.b64decode(f['base64'],validate=True);need(pin(b)==f['content'],'complete input decoded bytes')
 need(f['path']not in files,'unique input');files[f['path']]=b
need(set(files)=={'ORIGINAL_SOURCE_VM.py','SCALAR_PROVIDER_CONTEXT.json','PLAN.json','ORIGINAL_TORCH12_REPORT.json'},'complete four fixed inputs')
need(pin(files['ORIGINAL_SOURCE_VM.py'])==dict(bytes=7092,sha256='35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c',git_blob_sha='be8f6ebdd2f7eed5d037abc773f4ba2374912f0e'),'original source VM unchanged')
ctx=json.loads(files['SCALAR_PROVIDER_CONTEXT.json']);plan=json.loads(files['PLAN.json']);ref=json.loads(files['ORIGINAL_TORCH12_REPORT.json'])
need(plan['limits']==dict(CPU_seconds=90,worker_alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,maximum_source_steps=20000000,nice=19),'original resource limits')
for name,body in ctx['bodies'].items():need(pin(body.encode())==ctx['whole_body_pins'][name],'whole HIA body '+name)
need(pin(files['ORIGINAL_TORCH12_REPORT.json'])['sha256']==plan['fixed_reference']['report']['sha256'],'complete fixed reference')
vm_namespace={};exec(compile(files['ORIGINAL_SOURCE_VM.py'],'ORIGINAL_SOURCE_VM.py','exec'),vm_namespace)
vm=vm_namespace['VM'](ctx['bodies'],maximum_steps=20000000)
a.output.mkdir(parents=True,exist_ok=False)
observations=[];differences=[];exception=None
def compare(label,inputs,observed,expected):
 row=dict(label=label,inputs=inputs,observed_bits=observed,expected_bits=expected,equal=observed==expected)
 observations.append(row)
 if observed!=expected:differences.append(row)
try:
 converted={}
 for count in plan['count']:
  got=vm.run('fromu',[count]);expected=rounded_ratio(count,1)
  compare('count_to_F32',dict(count=count),got,expected);converted[count]=got
 for count in plan['positive_division_count']:
  for bits in plan['count_numerators_bits']:
   got=vm.run('native_softmax_exact_div',[bits,converted[count]])
   compare('exact_ratio_F32',dict(numerator_bits=bits,count=count),got,oracle_div(bits,count))
 for ci in [7,10,11]:
  case=ref['cases'][ci];need(case['case']==ci,'fixed reference case id')
  output_stages=[s for s in case['stages']if s['output']is not None]
  need([s['label']for s in output_stages]==['mean_omitted','mean_dim_none'],'fixed observed overloads')
  expected_words=[int.from_bytes(bytes.fromhex(s['output']['logical_hex']),'little')for s in output_stages]
  need(expected_words[0]==expected_words[1],'fixed reference overload equality')
  if ci==10:
   need(case['stages'][0]['input']['count']==0,'empty original reference')
   got=vm.run('native_softmax_exact_div',[0,converted[0]])
   compare('original_empty_reference',dict(reference_case=ci,count=0),got,expected_words[0])
  else:
   count=case['stages'][0]['input']['count']
   inp=bytes.fromhex(case['stages'][0]['input']['logical_hex'])
   need(len(inp)==4*count and all(inp[k:k+4]==b'\0\0\0\x80'for k in range(0,len(inp),4)),'original all-negative-zero input')
   acc=0
   for _ in range(count):acc=vm.run('native_softmax_exact_add',[acc,0x80000000])
   got=vm.run('native_softmax_exact_div',[acc,vm.run('fromu',[count])])
   compare('original_negative_zero_reference_scalar_components',dict(reference_case=ci,count=count),got,expected_words[0])
 for bits in plan['NaN_observation_bits']:
  for count in plan['NaN_observation_denominators']:
   got=vm.run('native_softmax_exact_div',[bits,converted[count]])
   need((got&0x7f800000)==0x7f800000 and(got&0x7fffff)!=0 and(got&0x400000)!=0,'division result is quiet NaN')
   observations.append(dict(label='NaN_payload_observation_not_Torch_qualification',inputs=dict(numerator_bits=bits,count=count),observed_bits=got,quiet_NaN=True,Torch_payload_comparison=False))
 for left,right in [(0x7f7fffff,0x7f7fffff),(0xff7fffff,0xff7fffff)]:
  summed=vm.run('native_softmax_exact_add',[left,right]);expected=(left&0x80000000)|0x7f800000
  compare('overflow_in_inherited_sum_scalar',dict(left=left,right=right),summed,expected)
  got=vm.run('native_softmax_exact_div',[summed,converted[2]])
  compare('overflow_sum_followed_by_division',dict(sum_bits=summed,count=2),got,expected)
except BaseException as e:
 exception=dict(type=type(e).__name__,message=str(e),hia_stack=getattr(e,'hia_stack',None),traceback=traceback.format_exc())
need(physical(a.bundle)==before and a.bundle.read_bytes()==raw,'whole bundle unchanged')
trace=dict(schema='heptatorch.mean-scalar-source-vm.complete-trace.v1',source_steps=vm.steps,calls=dict(vm.calls),blocks=[dict(function=k[0],block=k[1],visits=v)for k,v in sorted(vm.blocks.items())],returns=vm.returns,stores=vm.stores)
trace_bytes=doc(trace);trace_pin=write(a.output/'COMPLETE_VM_TRACE.json',trace_bytes);trace_z=zlib.compress(trace_bytes,9);trace_z_pin=write(a.output/'COMPLETE_VM_TRACE.json.zlib',trace_z)
zd=zlib.decompressobj();need(zd.decompress(trace_z)+zd.flush()==trace_bytes and zd.eof and not zd.unused_data and not zd.unconsumed_tail,'complete trace inverse')
observed_pin=write(a.output/'OBSERVATIONS.json',doc(observations))
failed=exception is not None or len(differences)!=0
report=dict(schema='heptatorch.mean-scalar-bounded-source-vm.actual-report.v1',status='FAIL'if failed else'PASS_BOUNDED_EXACT_SCALAR_COMPONENTS',process_id=os.getpid(),input_bundle=pin(raw),input_physical_before_after_equal_decimal_strings=before,decoded_inputs={k:pin(v)for k,v in files.items()},complete_HIA_provider_bodies=ctx['whole_body_pins'],fromu_cases=len(plan['count']),exact_non_NaN_division_cases=sum(x['label']=='exact_ratio_F32'for x in observations),fixed_original_reference_component_cases=sum(x['label'].startswith('original_')for x in observations),NaN_payload_observations=sum(x['label'].startswith('NaN_')for x in observations),observations=observed_pin,trace=trace_pin,trace_zlib=trace_z_pin,differences=differences,exception=exception,source_steps=vm.steps,limits=plan['limits'],CPU_seconds=time.process_time()-cpu0,wall_seconds=time.monotonic()-wall0,maximum_resident_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,HIA_VM_executed=True,whole_Tensor_or_Owner_execution=False,native_execution=False,Torch_execution=False,arbitrary_NaN_payload_Torch_equivalence=False,all_legal_layout_equivalence=False,component_scope=plan['scope'])
need(report['CPU_seconds']<90 and report['wall_seconds']<120,'original observed worker limits')
report_pin=write(a.output/'REPORT.json',doc(report))
print(json.dumps(dict(status=report['status'],report=report_pin,source_steps=vm.steps,differences=len(differences),exception=exception,CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'],observations=observed_pin,trace=trace_pin,trace_zlib=trace_z_pin)))
sys.exit(1 if failed else 0)
