#!/usr/bin/env python3
"""Restore exact complete canonical current110 from its successful CI artifact."""
import argparse,hashlib,io,json,re,zipfile
from pathlib import Path,PurePosixPath
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--zip',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(not a.output.exists(),'fresh canonical directory');raw=a.zip.read_bytes()
 expected={'bytes':73749709,'sha256':'aa983c58398ea032710c6a401c5f42209aa1ff1ee4ff4644e41dd6b3d67725cd'}
 need(pin(raw)==expected,'entire exact original successful archive')
 with zipfile.ZipFile(io.BytesIO(raw))as z:
  pr=z.read('restored/PROFILE.json')
  need(pin(pr)=={'bytes':21724,'sha256':'f7066be330237dbb7270c1acfca4f1d15fed6d295e01c46bbba353532d986431'},'canonical PROFILE')
  profile=json.loads(pr);need(len(profile['files'])==110,'all original110')
  files={}
  for name,want in profile['files'].items():
   p=PurePosixPath(name);need(not p.is_absolute()and '..'not in p.parts,'canonical path')
   b=z.read('restored/'+name);need(pin(b)==want,'complete input '+name);files[name]=b
  runtime=files['source82/tools/current_runtime/source/runtime.hepta']
  need(pin(runtime)=={'bytes':15697409,'sha256':'38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'},'canonical aggregate')
 a.output.mkdir()
 for name,b in files.items():
  p=a.output/name;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open('xb')as f:f.write(b)
  need(p.read_bytes()==b,'complete output '+name)
 with(a.output/'PROFILE.json').open('xb')as f:f.write(pr)
 selected={}
 for name in ['rankn_typed_classify_common_tensor','rankn_typed_classify_layout']:
  ms=list(re.finditer(rb'^fn '+name.encode()+rb'\([^\n]*\n.*?^end\n',runtime,re.M|re.S));need(len(ms)==1,'one complete selected function')
  m=ms[0];selected[name]={'offset':m.start(),**pin(m[0]),'whole_utf8':m[0].decode()}
 need(a.zip.read_bytes()==raw,'complete artifact unchanged')
 report={'schema':'heptatorch.integer-classification.current110-recovery.v1','artifact':expected,'profile':pin(pr),'files':{n:pin(b)for n,b in files.items()},'whole_source_files':110,'whole_source_bytes':sum(len(b)for b in files.values()),'runtime':pin(runtime),'selected_functions':selected,'native_execution':False,'qualification':None}
 (a.output/'RECOVERY_REPORT.json').write_bytes(enc(report))
 print(json.dumps({k:report[k]for k in ['schema','whole_source_files','whole_source_bytes','runtime','native_execution']},sort_keys=True))
if __name__=='__main__':main()
