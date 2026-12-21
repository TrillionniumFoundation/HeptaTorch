#!/usr/bin/env python3
"""Finite operation-order model; never substitutes for native verification."""
import argparse,ast,hashlib,json,math,os,stat,struct,time
from pathlib import Path

def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
 s=p.lstat();assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink()
 return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--root',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 assert __debug__;O=a.output;O.mkdir(parents=True,exist_ok=False);R=a.root;ledger={};whole={};started=time.monotonic()
 def read(p,pin=None):
  before=physical(p);raw=p.read_bytes();assert before==physical(p)
  if pin:assert sha(raw)==pin,(p,sha(raw))
  ledger[str(p)]=dict(bytes=len(raw),sha256=sha(raw),physical=before);whole[str(p)]=raw
  return raw
 read(Path(__file__).resolve());fixture=json.loads(read(R/'cases-v1.json','312271e8c2c7b3e612bee493c13d1566947c8be6d68f5c3479ff50bc5782b353'))
 comparison=json.loads(read(R/'comparison-v1/case-comparisons.json','0049e719a8ac9939e158cb44ef81db3c61fa45d41e8378e56d894300d2ab4357'))
 verifier=read(R/'verify_ieee.py','5fe659fa59da7f1497cd7a12e1c2e022ddc804031dd332d11c9f84cd1ecb1964')
 tree=ast.parse(verifier);functions=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in('classify','compare_component')]
 assert len(functions)==2;namespace=dict(struct=struct,math=math)
 exec(compile(ast.Module(body=functions,type_ignores=[]),'<exact-frozen-comparator-functions>','exec'),namespace)
 classify=namespace['classify'];compare=namespace['compare_component']
 assert len(fixture['cases'])==len(comparison)==640
 details=[];groups={};failures={k:[]for k in('original_vs_native','candidate_vs_torch','rejected_negative_zero_alpha_vs_torch')}
 for spec,observed in zip(fixture['cases'],comparison,strict=True):
  assert spec['id']==observed['id'];width=4 if spec['dtype']=='float32'else 8;fmt='<f'if width==4 else'<d'
  def pack(x):
   try:return struct.pack(fmt,x)
   except OverflowError:return struct.pack(fmt,math.copysign(math.inf,x))
  def rounded(x):return struct.unpack(fmt,pack(x))[0]
  def add(x,y):return rounded(x+y)
  def sub(x,y):return rounded(x-y)
  def mul(x,y):return rounded(x*y)
  def div(x,y):
   if y==0:
    if math.isnan(x)or x==0:return rounded(math.nan)
    return math.copysign(math.inf,math.copysign(1.0,x)*math.copysign(1.0,y))
   return rounded(x/y)
  def lane(op,a,b):
   ar,ai=a;br,bi=b
   if op=='add':return add(ar,br),add(ai,bi)
   if op=='sub':return sub(ar,br),sub(ai,bi)
   if op=='mul':return sub(mul(ar,br),mul(ai,bi)),add(mul(ar,bi),mul(ai,br))
   assert op=='div'
   ab=int.from_bytes(pack(br),'little')&((1<<(8*width-1))-1)
   bb=int.from_bytes(pack(bi),'little')&((1<<(8*width-1))-1)
   if ab>=bb:
    if ab==0 and bb==0:return div(ar,0.0),div(ai,0.0)
    rat=div(bi,br);scl=div(1.0,add(br,mul(bi,rat)))
    return mul(add(ar,mul(ai,rat)),scl),mul(sub(ai,mul(ar,rat)),scl)
   rat=div(br,bi);scl=div(1.0,add(bi,mul(br,rat)))
   return mul(add(mul(ar,rat),ai),scl),mul(sub(mul(ai,rat),ar),scl)
  real=struct.unpack(fmt,bytes.fromhex(spec['real_words']))[0]
  raw=bytes.fromhex(spec['complex_words']);scalar=tuple(struct.unpack(fmt,raw[i:i+width])[0]for i in(0,width))
  op=spec['op'];reverse=spec['direction']=='reverse';realc=(real,0.0)
  original=lane(op,scalar if reverse else realc,realc if reverse else scalar)
  def candidate(negative_zero_alpha=False):
   if op=='add':return lane('add',realc,lane('mul',(1.0,0.0),scalar))
   if op=='sub':
    alpha=(-1.0,-0.0 if negative_zero_alpha else 0.0)
    return lane('add',scalar if reverse else realc,lane('mul',alpha,realc if reverse else scalar))
   if op=='div'and reverse:return lane('mul',(div(1.0,real),0.0),scalar)
   return original
  results={};modelwords={}
  for name,value,target in(('original_vs_native',original,observed['native_output']),('candidate_vs_torch',candidate(),observed['reference_output']),('rejected_negative_zero_alpha_vs_torch',candidate(True),observed['reference_output'])):
   data=b''.join(pack(x)for x in value);wanted=bytes.fromhex(target);modelwords[name]=data.hex()
   rows=[compare(classify(data[i:i+width]),classify(wanted[i:i+width]))for i in(0,width)]
   passed=all(r['passed']for r in rows);results[name]=dict(passed=passed,components=rows)
   if not passed:failures[name].append(spec['id'])
  key='/'.join((spec['dtype'],spec['direction'],spec['op']));g=groups.setdefault(key,dict(cases=0,original_model_matches_native=0,candidate_matches_torch=0))
  g['cases']+=1;g['original_model_matches_native']+=results['original_vs_native']['passed'];g['candidate_matches_torch']+=results['candidate_vs_torch']['passed']
  details.append(dict(id=spec['id'],input_words=dict(real=spec['real_words'],complex=spec['complex_words']),native_words=observed['native_output'],torch_words=observed['reference_output'],model_words=modelwords,results=results))
 for p,row in ledger.items():assert physical(Path(p))==row['physical']and Path(p).read_bytes()==whole[p]
 report=dict(schema='heptatorch.complex-ieee640.operation-order-model.v1',status='PASS_FINITE_MODEL'if not failures['original_vs_native']and not failures['candidate_vs_torch']else'FAIL_FINITE_MODEL',cases=640,groups=groups,failures=failures,all_inputs_physically_unchanged=True,policy=fixture['comparison_policy'],candidate_alpha_imaginary='positive_zero_in_both_add_and_sub',negative_zero_sub_alpha_hypothesis_retained=True,source33_qualified=False,original35_qualified=False,full_ieee_qualified=False,native_executed=False,torch_executed=False,elapsed_seconds=time.monotonic()-started)
 (O/'case-models.json').write_bytes(enc(details));(O/'report.json').write_bytes(enc(report));(O/'inputs.json').write_bytes(enc(ledger))
 print(json.dumps(dict(status=report['status'],cases=640,failures={k:len(v)for k,v in failures.items()},report=dict(bytes=len(enc(report)),sha256=sha(enc(report)))),sort_keys=True),flush=True)
 return int(report['status']!='PASS_FINITE_MODEL')
if __name__=='__main__':raise SystemExit(main())
