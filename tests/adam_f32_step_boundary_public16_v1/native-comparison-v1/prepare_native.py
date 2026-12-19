#!/usr/bin/env python3
"""Derive complete public F32-step readers from immutable large-step consumers."""
import argparse,ast,hashlib,importlib.util,json,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
BASIS=Path('/run/heptatorch-large-step-comparison-v1/candidate-package-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
def edit(raw,changes):
 s=raw.decode();records=[]
 for before,after,count in changes:
  assert s.count(before)==count,(before,s.count(before),count);s=s.replace(before,after);records.append(dict(before=before,after=after,count=count))
 reverse=s
 for row in reversed(records):
  assert reverse.count(row['after'])==row['count'],row;reverse=reverse.replace(row['after'],row['before'])
 assert reverse.encode()==raw;ast.parse(s)
 return s.encode(),dict(original=pin(raw),derived=pin(s.encode()),changes=records,whole_forward_and_reverse=True)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--reference',type=Path,required=True);a=ap.parse_args()
 raw=a.reference.read_bytes();reference=json.loads(raw);assert reference['status']=='OBSERVED_FIXED_TORCH_ADAM_F32_STEP_BOUNDARY_PUBLIC16'and reference['cases']==16 and reference['snapshots']==3168
 planraw=(ROOT/'reference-source-v1/cases.json').read_bytes();assert pin(planraw)==dict(bytes=58691,sha256='546f02450f64bb9a761db8aacf03aaae820d07bb520d21924ff1bb5db467e9ea')and reference['case_source']==pin(planraw)
 P=ROOT/'native-package-v1';P.mkdir(exist_ok=False);shutil.copytree(BASIS,P/'basis');(P/'cases.json').write_bytes(planraw);proofs={}
 oldplan="dict(bytes=56552,sha256='44b24c0beaabb464a1ed6435c49bd71d571a68b0e6bb883ee4eea79852a1c592')";newplan=repr(pin(planraw));oldref="dict(bytes=2401073,sha256='77fe082819bbe596f79bd038d4340d0842b01f7efecf4dde5638fc9c4695f08c')";newref=repr(pin(raw))
 for name in('native.py','public_wire.py','reader.py','run_native.py','compare_component.py'):
  original=(BASIS/name).read_bytes();s=original.decode();changes=[]
  def add(before,after,count=1):changes.append((before,after,count))
  if name=='native.py':
   add("SOURCE={'bytes': 12464498, 'sha256': '73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859'}","SOURCE={'bytes': 12532492, 'sha256': 'bd87beab1f2916bdd0335d06a451a36e07f33560ed5f1f0c434a605349a21406'}")
   add("NATIVE={'bytes': 13209600, 'sha256': '8b007c312300b34c4f3411b378c38bd66db1ee064969806761d3f36bac84aef3'}","NATIVE={'bytes': 13320192, 'sha256': '0999296c7173ca5fe216fa0a871fd975c0b8219a44b81a449292ba1b4975a9fd'}")
   add('0<=value<2**32 and float(value)==value','0<=value<=2**32 and struct.unpack(\'<f\',struct.pack(\'<f\',float(value)))[0]==value');add('step_dtypes[position]==4','step_dtypes[position]==0');add("fill_before['dtype']==4","fill_before['dtype']==0")
   add("scalar=struct.pack('<d',float(value));word=struct.unpack('<Q',scalar)[0]","scalar=struct.pack('<f',float(value));word=struct.unpack('<I',scalar)[0]");add('(204,1,2,token,4,word,1,0)','(204,1,2,token,0,word,1,0)')
   for before in('exact representable public F64 step input','published held scalar F64 state','existing scalar F64 step before fill'):add(before,before.replace('F64','F32'))
  elif name=='public_wire.py':add("b'HTOPT065'","b'HTOPT067'")
  elif name=='reader.py':
   add('b"HTOPT065"','b"HTOPT067"');add("0<=fill['value']<2**32","0<=fill['value']<=2**32");add("spec['expected_state_creation_dtypes'][fill['parameter']]==4","spec['expected_state_creation_dtypes'][fill['parameter']]==0");add('self.step_dtypes[position]==4','self.step_dtypes[position]==0');add("0<=value<2**32 and float(value)==value","0<=value<=2**32 and struct.unpack('<f',struct.pack('<f',float(value)))[0]==value")
   add("before['dtype']==4 and before['shape']==[]","before['dtype']==0 and before['shape']==[]");add("struct.unpack('<d',bytes.fromhex(before['logical_hex']))[0]","struct.unpack('<f',bytes.fromhex(before['logical_hex']))[0]")
   add("scalar=struct.pack('<d',float(value));word=struct.unpack('<Q',scalar)[0]","scalar=struct.pack('<f',float(value));word=struct.unpack('<I',scalar)[0]");add('(204,1,2,token,4,word,1,0)','(204,1,2,token,0,word,1,0)')
   add('self.steps[i]+=1',"fmt='<f' if self.step_dtypes[i]==0 else '<d'\n                self.steps[i]=struct.unpack(fmt,struct.pack(fmt,float(self.steps[i])+1.0))[0]")
   add('lazy initialization of F64 state','lazy initialization of F32 state');add('existing held F64 step','existing held F32 step');add('one scalar-step increment for each defined registered gradient','one rounded scalar-step addition for each defined registered gradient')
  elif name=='run_native.py':
   add("root/'build-v2/","root/'native-v2/build/",s.count("root/'build-v2/"));add("root/'source-v2/aggregate.hepta'","root/'source-v3/aggregate.hepta'");add(oldplan,newplan);add('==3136','==3168');add('LARGE_STEP','F32_STEP_BOUNDARY',s.count('LARGE_STEP'));add('large-step-native','f32-step-boundary-native')
   marker=" pair=json.loads(admit(root/'build-v2/paired.json'))\n";marker=marker.replace("root/'build-v2/","root/'native-v2/build/")
   insertion=" spec_a=importlib.util.spec_from_file_location('f32_step_complete_image_admission',HERE/'image_admission.py');A=importlib.util.module_from_spec(spec_a);spec_a.loader.exec_module(A)\n complete_admission=A.admit(root,admit)\n"
   add(marker,insertion+marker)
   add("plan=pin(raw),public_stdio_only=True","plan=pin(raw),complete_image_admission=complete_admission,public_stdio_only=True")
  else:
   add(oldplan,newplan);add(oldref,newref);add('==3136','==3168',s.count('==3136'));add('native[\'frames\']==12632',"native['frames']==12728");add('LARGE_STEP','F32_STEP_BOUNDARY',s.count('LARGE_STEP'));add('large-step-exact','f32-step-boundary-exact')
  new,proof=edit(original,changes);(P/name).write_bytes(new);proofs[name]=proof
 shutil.copyfile(ROOT/'image_admission.py',P/'image_admission.py');save(P/'whole-source-inverses.json',proofs)
 for p in P.rglob('*'):
  if p.is_file():p.chmod(0o644)
 save(P/'source-lock.json',dict(files=[dict(path=p.relative_to(P).as_posix(),**pin(p.read_bytes()))for p in sorted(P.rglob('*'))if p.is_file()]))
 spec=importlib.util.spec_from_file_location('f32_step_frozen_plan_reader',P/'reader.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
 census=[C.plan_census(c)for c in json.loads(planraw)['cases']];assert sum(x['frames']for x in census)==12728 and sum(x['snapshots']for x in census)==3168
 save(ROOT/'native-preparation.json',dict(status='PASS_COMPLETE_F32_STEP_CONSUMER_SOURCE_ONLY',reference=pin(raw),plan=pin(planraw),cases=16,cycles=128,snapshots=3168,fields=38016,frames=12728,census=census,source_lock=pin((P/'source-lock.json').read_bytes()),whole_inverses=proofs,native_executed=False,Torch_executed=False))
 print(json.dumps(dict(status='PASS_COMPLETE_F32_STEP_CONSUMER_SOURCE_ONLY',cases=16,cycles=128,snapshots=3168,fields=38016,frames=12728)))
if __name__=='__main__':main()
