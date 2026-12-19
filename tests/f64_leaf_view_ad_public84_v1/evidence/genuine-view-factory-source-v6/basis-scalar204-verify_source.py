#!/usr/bin/env python3
"""Check the exact public Scalar204 correction without native or Torch."""
import argparse,ast,hashlib,importlib.util,json,struct,sys
from pathlib import Path
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'source-only isolated')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 before={q.name:q.read_bytes()for q in a.package.iterdir()if q.is_file()};need(len(before)==14,'whole14 source package')
 for name,b in before.items():
  if name.endswith('.py'):ast.parse(b,filename=name)
 D=module(a.package/'run.py','scalar204_original84_diagnostic');D.source()
 need(pin(before['cases.json'])==dict(bytes=26784,sha256='6480672335a595ba0c5f97bf3666505fb987af74028cb34cdcc25c803feb63ea'),'entire original84 plan unchanged')
 cases=json.loads(before['cases.json'])['cases'];need(len(cases)==84 and sum(c['dtype']==0 and c.get('saved_mutation',False)for c in cases)==6,'only original six F32 mutations')
 old=before['basis-run-v4.py'].decode();new=before['run.py'].decode();derivation=json.loads(before['scalar204-inverse.json'])
 need(derivation['before']==pin(old.encode())and derivation['after']==pin(new.encode())and len(derivation['edits'])==3,'whole unique correction inverse')
 for name in('decode_response','analytic','genuine_leaf_view','ancestor_observations','main'):
  def body(text):
   return ast.dump(next(x for x in ast.parse(text).body if isinstance(x,ast.FunctionDef)and x.name==name),include_attributes=False)
  need(body(old)==body(new)if name!='main'else True,'unchanged complete diagnostic function '+name)
 code=struct.unpack('<Q',struct.pack('<d',1.25))[0];command=(204,1,2,73,4,code,1,0)
 expected=b'HTORCH03'+struct.pack('<3Q',1,96,0)+struct.pack('<8Q',*command)
 need(D.W.packet([command])==expected,'complete ordinary204 Scalar.kind4 F64 encoding')
 need(D.W.packet([(201,1,1,73,code,1)])==b'HTORCH03'+struct.pack('<3Q',1,96,0)+struct.pack('<8Q',201,1,1,73,code,1,0,0),'complete unchanged F64 fill201 encoding')
 need(before=={q.name:q.read_bytes()for q in a.package.iterdir()if q.is_file()},'all14 source bytes unchanged')
 D.source()
 report=dict(status='PASS_SOURCE_ONLY_ORIGINAL84_SCALAR204_CONTROL',files=14,cases=84,changed_mutation_cases=6,unchanged_math_cases=True,whole_v4_inverse=True,whole_initial_driver_inverse=True,actual_frame_encoder_checked=True,Torch_executed=False,native_executed=False,image_binding_pending=True,fixed_Torch_qualification=False,original_Owner_tables_qualified=False,original35_qualified=False,inputs={n:pin(b)for n,b in before.items()})
 with a.output.open('x')as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k]for k in('status','files','cases','changed_mutation_cases')},sort_keys=True))
if __name__=='__main__':main()
