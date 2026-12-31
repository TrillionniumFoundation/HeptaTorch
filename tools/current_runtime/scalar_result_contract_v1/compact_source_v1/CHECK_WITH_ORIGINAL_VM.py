"""Independent concrete endpoint and exact byte-read/trap diagnostics using the
unchanged fixed original HIA parser and VM. Not a native or aggregate gate."""
from pathlib import Path
import collections,gzip,hashlib,importlib.util,json,os,re,struct,sys,time
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'original-vm-actual'
MASK=(1<<64)-1
EXPECTED={
 'ORIGINAL_HIA_EXTENSIONS.hepta':(11906,'e7ab752810e00ca0aeaa862397a42092c9cdd42e4e0c7e68fb2caa74f82c1dd0'),
 'COMPACT_HIA_EXTENSIONS.hepta':(11476,'1b9bf0e664f679e14ecd1cd0610e4ba32fe1e69833595ab1fa77fab02b510575'),
 'COMPLETE_TWO_FUNCTION_INVERSE.json':(32572,'b0942b200dcbd8987079b29ca98fe9102afb1dd1fe4e82c026558a7b48be25c3'),
 'basis/ORIGINAL_VM.py':(27185,'7af35bd187ba36ff09a26ea55b47257ce04c5b2f2502ecdd60a4d5efa15b4045'),
 'basis/ORIGINAL_VALUE_CLOSURE.hepta':(19512,'5f6bc4948c8d6c5eb25f48f48250c98f5d80084cda1ca7e40ee66676b1f51b99'),
 'PROVE_COMPACT_SOURCE_V2.js':(23028,'a8fd7f0b9a0d4d03df8c2215e475639e76ff18daeeda3bdb3f4b03a7b2e0a8c1'),
 'PROOF.json':(2463008,'c55b098402ae52f75efa93648bef3ddabdc46a7b7cf7198917aab2a6daca870e')}
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def encoded(x):return(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n').encode()
def main():
 started=time.monotonic();OUT.mkdir(exist_ok=False)
 raw={};identities={}
 for name,(size,sha)in EXPECTED.items():
  p=ROOT/name;s=p.stat();b=p.read_bytes();s2=p.stat()
  need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(s2.st_dev,s2.st_ino,s2.st_size,s2.st_mtime_ns,s2.st_ctime_ns),'stable whole input')
  need(len(b)==size and hashlib.sha256(b).hexdigest()==sha,'fixed complete input '+name)
  raw[name]=b;identities[name]=pin(b)
 spec=importlib.util.spec_from_file_location('fixed_original_hia_vm',ROOT/'basis/ORIGINAL_VM.py')
 M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
 before=M.parse(raw['ORIGINAL_HIA_EXTENSIONS.hepta'].decode());after=M.parse(raw['COMPACT_HIA_EXTENSIONS.hepta'].decode())
 for name,F in [('ORIGINAL_HIA_EXTENSIONS.hepta',before),('COMPACT_HIA_EXTENSIONS.hepta',after)]:
  need(len(F)==12 and ''.join(f['text']for f in F.values())==raw[name].decode().split('\n',1)[1],'original parser consumes all twelve complete bodies')
 closure=M.parse(raw['basis/ORIGINAL_VALUE_CLOSURE.hepta'].decode())
 need(closure['purescalar_argument_v1']['text']==before['purescalar_argument_v1']['text']==after['purescalar_argument_v1']['text'],'whole fixed address adapter')
 getr=closure['getr'];need(not getr['calls'],'fixed byte reader has no callees')
 A=dict(closure);A.update(before);B=dict(closure);B.update(after)
 proof=json.loads(raw['PROOF.json']);need(proof['status']=='PASS'and len(proof['proof_rows'])==738,'whole abstract proof rows')
 need([r['ordinal']for r in proof['proof_rows']if r['family']=='type']==list(range(450)),'complete type population')
 need([r['ordinal']for r in proof['proof_rows']if r['family']=='default']==list(range(288)),'complete default population')
 for family,bits in [('type',256),('default',512)]:
  need(sum(int(r['box_volume'])for r in proof['proof_rows']if r['family']==family)==1<<bits,'complete abstract volume')
 counts=collections.Counter();digest=hashlib.sha256();decoded=0;records=0;max_steps=0
 stream=(OUT/'COMPLETE_ORIGINAL_VM_RECORDS.jsonl.gz').open('xb')
 z=gzip.GzipFile(filename='',mode='wb',fileobj=stream,mtime=0)
 def record(j):
  nonlocal decoded,records,max_steps
  b=encoded(j);z.write(b);digest.update(b);decoded+=len(b);records+=1
  max_steps=max(max_steps,j['before']['instructions'],j['after']['instructions'])
 def run(F,name,args):
  vm=M.VM(F)
  try:value=vm.run(name,args);result=dict(return_value=value,first_trap=None)
  except M.Trap as e:result=dict(return_value=None,first_trap=e.data)
  return dict(outcome=result,events=vm.events,calls=dict(vm.calls),instructions=vm.steps)
 def expected_value(expr,values):
  if re.fullmatch(r'[0-9]+',expr):return int(expr)
  need(expr in values,'actual symbolic expression independently instantiated');return values[expr]
 try:
  for row in proof['proof_rows']:
   for endpoint in ('lo','hi'):
    words={k:int(v[endpoint])for k,v in row['opaque_words'].items()}
    if row['family']=='type':
     args=[int(v[endpoint])for v in row['arguments']];variables=dict(zip(('kind','lo','hi','dtype'),args))
     x=run(A,row['function'],args);y=run(B,row['function'],args);original=None
     need(not x['events']and not y['events'],'pure type complete VM has no memory events')
    else:
     buf=bytearray(64)
     for k,v in words.items():struct.pack_into('<Q',buf,8*int(k),v)
     original=bytes(buf);opcode=int(row['arguments'][2][endpoint]);dtype=int(row['arguments'][3][endpoint])
     variables=dict(dtype=dtype,opcode=opcode,**{'word'+k:v for k,v in words.items()})
     x=run(A,row['function'],[buf,0,opcode,dtype]);need(bytes(buf)==original,'old entire immutable read buffer')
     y=run(B,row['function'],[buf,0,opcode,dtype]);need(bytes(buf)==original,'new entire immutable read buffer')
     events=[['load',8*int(t['read_word'])+j,buf[8*int(t['read_word'])+j]]for t in row['before']['read_trace']for j in range(8)]
     need(x['events']==events,'full original eight-byte reads match abstract ordered word calls')
    need(x['outcome']==y['outcome']and x['events']==y['events'],'complete concrete results and all ordered reads')
    expected=expected_value(row['before']['result']['expr'],variables)
    need(x['outcome']==dict(return_value=expected,first_trap=None),'exact symbolic expression instantiated in independent VM')
    counts[row['family']+'_endpoints']+=1
    record(dict(family=row['family'],ordinal=row['ordinal'],endpoint=endpoint,arguments=args if row['family']=='type'else[0,opcode,dtype],input_hex=original.hex()if original is not None else None,before=x,after=y,expected=expected))
  positions=[0,1,8,MASK,MASK-7,MASK-23,MASK-31,MASK-55]
  for position in positions:
   for size in range(81):
    for pattern in range(2):
     buf=bytearray(size)if not pattern else bytearray((i*37+11)&255 for i in range(size))
     original=bytes(buf);opcode=61103 if pattern==0 else 61104;dtype=47 if pattern==0 else 7
     x=run(A,'purescalar_default_command_value_v1',[buf,position,opcode,dtype])
     need(bytes(buf)==original,'original complete fault buffer unchanged')
     y=run(B,'purescalar_default_command_value_v1',[buf,position,opcode,dtype])
     need(bytes(buf)==original,'candidate complete fault buffer unchanged')
     need(x['outcome']==y['outcome']and x['events']==y['events'],'all byte reads and first trap prefix including address wrap')
     counts['address_and_fault_cases']+=1;counts['first_traps']+=x['outcome']['first_trap']is not None
     record(dict(family='address_and_fault',position=position,size=size,pattern=pattern,opcode=opcode,dtype=dtype,input_hex=original.hex(),before=x,after=y))
 finally:z.close();stream.close()
 need(counts['type_endpoints']==900 and counts['default_endpoints']==576 and counts['address_and_fault_cases']==1296,'entire independent population')
 check=hashlib.sha256();nr=nb=0
 with gzip.open(OUT/'COMPLETE_ORIGINAL_VM_RECORDS.jsonl.gz','rb')as f:
  for line in f:json.loads(line);check.update(line);nb+=len(line);nr+=1
 need((nb,nr,check.hexdigest())==(decoded,records,digest.hexdigest()),'entire compressed record readback and EOF')
 for name in raw:need((ROOT/name).read_bytes()==raw[name],'all complete fixed source/input bytes unchanged')
 report=dict(schema='heptatorch.scalar-compact.original-vm-diagnostics.v1',status='PASS',elapsed_seconds=time.monotonic()-started,counts=dict(counts),records=records,maximum_vm_steps=max_steps,decoded=dict(bytes=decoded,sha256=digest.hexdigest()),archive=pin((OUT/'COMPLETE_ORIGINAL_VM_RECORDS.jsonl.gz').read_bytes()),fixed_inputs=identities,getr_whole=pin(getr['text'].encode()),all_sources_unchanged=True,source_abstract_proof_separate=True,native_executed=False,Torch_executed=False,aggregate_resource_admission=False,qualification_changed=False)
 (OUT/'REPORT.json').write_bytes(encoded(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
