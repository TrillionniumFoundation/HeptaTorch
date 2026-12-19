#!/usr/bin/env python3
"""Freeze two independent complete consumers; no compiler, native, or Torch execution."""
import argparse,ast,copy,difflib,hashlib,json,os,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=11914640,sha256='756947746ecafa7a5f07683e954d894c5a85fb4e498487f4e26807ae316f33bc')
NATIVE=dict(bytes=13488128,sha256='e1a433e507cf5aad12b93505752e75ce879515341028767e5d5619b447b4378d')
BUILD='/tmp/HeptaTorch-combined-core3708-adam-f64-native-H-v1/native-sampled-v1'
PRODUCTION='/tmp/HeptaTorch-combined-core3708-adam-f64-native-H-v1/package'
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path):
 a=path.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink() and stat.S_IMODE(a.st_mode)==0o644
 raw=path.read_bytes();b=path.lstat();assert all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_size','st_nlink','st_mtime_ns','st_ctime_ns'));return raw
def closed(root,index_name,identity,count):
 raw=read(root/index_name);assert pin(raw)==identity
 expected={**json.loads(raw)['files'],index_name:pin(raw)}
 assert len(expected)==count and {p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file()}==set(expected)
 rows={}
 for name,want in expected.items():
  value=read(root/name);assert pin(value)==want;rows[name]=value
 return rows
def inverse(before,after,before_path,after_path):
 a,b=before.decode(),after.decode();assert a!=b
 for context in (3,8,32,128,100000):
  old,new=a.splitlines(keepends=True),b.splitlines(keepends=True)
  groups=list(difflib.SequenceMatcher(None,old,new,autojunk=False).get_grouped_opcodes(context));changes=[]
  for group in groups:
   first,last=group[0],group[-1]
   x,y=''.join(old[first[1]:last[2]]),''.join(new[first[3]:last[4]])
   changes.append(dict(before=x,after=y,count=1))
  value=a;okay=True
  for row in changes:
   if not row['before'] or value.count(row['before'])!=1:okay=False;break
   value=value.replace(row['before'],row['after'])
  if not okay or value!=b:continue
  for row in reversed(changes):
   if not row['after'] or value.count(row['after'])!=1:okay=False;break
   value=value.replace(row['after'],row['before'])
  if okay and value==a:break
 else:raise ValueError('no unique complete bidirectional source inverse')
 return dict(before_path=before_path,after_path=after_path,original=pin(before),derived=pin(after),changes=changes,complete_original_file_inverse=True,method='unique exact whole line groups with full forward/reverse byte equality')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('basis','reference','draft','fixtures','actual','output'):p.add_argument('--'+name,required=True,type=Path)
 args=p.parse_args();os.umask(0o022)
 original=closed(args.basis,'source-manifest.json',dict(bytes=19054,sha256='8322e1f5b08a3c1526ca9e2bc827891346f4ee3ae0477113372835c4b030beb5'),123)
 reference=closed(args.reference,'source-index.json',dict(bytes=4785,sha256='984130351ca10b5955e7ccbd0485402182be05d074355bdea6dba0e9f5a88148'),33)
 request_raw=read(args.actual/'source-request.json');assert pin(request_raw)==dict(bytes=1557,sha256='d33e4af4a2692ab1c391a45e249738df2b2d5fbc45342c7bd664b66b60028dbb')
 request=json.loads(request_raw);outer_raw=read(args.actual/'outer.json');assert pin(outer_raw)==dict(bytes=13955,sha256='8d8c30cdf1389a082ad8bf1826768207ce466759953097df9e5decc74cc6cf2a')
 outer=json.loads(outer_raw);assert outer['source']==SOURCE and outer['native']==NATIVE and outer['functions']==3708 and outer['units']==32 and outer['whole_3708_runtime_built']
 config=json.loads(original['binding.json']);config.update(schema='heptatorch.adam-f64-common3708.public16-production-binding.v1',source=SOURCE,native=NATIVE,production_root=PRODUCTION,build_root=BUILD,source_arguments=dict(zip(request['argv'][5::2],request['argv'][6::2])),actual_cold_source_request=pin(request_raw))
 config['production'].update(functions=3708,source_manifest=dict(bytes=2425,sha256='992ce2533e57a0239b704139d7a825f04e0440d891dcbc17b4b5c5cfadfbfeb3'),source_proof=dict(bytes=2770271,sha256='a2cd5e620d05ee7d2cf6b9a57cdc4d7f8bf416aa8a84148f11aecf9f9e21bc5f'),physical_source_proof=dict(bytes=923787,sha256='b2aab80a716370421b50d22b0a845dcee07a234aa880b0fbad4eba9924dc00e1'),resource_report=pin(outer_raw),paired_report=outer['paired_report'])
 config.update(initial_hyperparameter_scope='exact dyadic F32 option carriers widened to F64; original powuf bias domain retained',new_F64_reference_resampled=False,source_only_qualification_transferred=False)
 shared_names=('source_binding.py','basis_source_binding.py','build_admission.py','complete_source_rebinding.py','basis_complete_source_rebinding.py','physical_source_rebinding.py','rebinding_controls.py','complete-source-proof-fixture.json.gz.b64')
 shared={n:read(args.draft/'shared'/n) for n in shared_names}
 shared['check_actual_schema.py']=read(HERE/'check_actual_schema.py')
 shared['complete-physical-fixture.json.gz.b64']=read(args.fixtures/'physical.json.gz.b64')
 shared['complete-verifier-fixture.json.gz.b64']=read(args.fixtures/'verifier.json.gz.b64')
 shared['rebinding-control-report.json']=read(args.draft.parent/'consumer-actual-schema-v1/rebinding-controls72.json')
 old_native=original['native/native.py'].decode();native=old_native.replace("SOURCE={'bytes':11900931,'sha256':'3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc'}",'SOURCE='+repr(SOURCE)).replace("NATIVE={'bytes':13471744,'sha256':'aaef031057e1660626c829c3396ee02d53455e0e196f8c207b3f52e02bd896b2'}",'NATIVE='+repr(NATIVE)).encode()
 assert native!=original['native/native.py']
 prepared={}
 for variant in ('f32','f64'):
  files={'basis-original16/'+n:raw for n,raw in original.items()}
  own_reference={n[len('reference/'):]:raw for n,raw in original.items() if n.startswith('reference/')} if variant=='f32' else reference
  files.update({'reference/'+n:raw for n,raw in own_reference.items()})
  for name in ('compare.py','cases.json','reader_checks.py'):files[name]=read(args.draft/variant/name)
  files['actual-cold-source-request.json']=request_raw;files['binding.json']=encoded(config)
  files['README.md']=('Complete independent '+variant+' public16 consumer for actual3708. The entire original123 source closure remains unchanged under basis-original16 and its original source gate is executed. Original F32 cases/reference and independently frozen F64 parameter cases/reference remain fixed. Exact words, signed zero, all public fields, all original process/resource limits, physical admission and independent fresh source reproduction remain mandatory. Source/packet checks alone grant no native numerical qualification. Full precision options and nonexact bias domains remain open.\n').encode()
  natives=dict(shared)
  for name in ('run_native.py','public_wire.py','basis-process.py','basis-resource.py'):natives[name]=original['native/'+name]
  natives.update({'native.py':native,'cases.json':files['cases.json'],'production-binding.json':files['binding.json']})
  assert len(natives)==19
  natives['native-source-manifest.json']=encoded(dict(schema='heptatorch.adam-f64-3708.public16-native-sources.v1',source=SOURCE,native=NATIVE,variant=variant,cases=16,cycles=128,snapshots=3104,files={n:pin(raw) for n,raw in sorted(natives.items())},numerical_qualification_granted=False,full_pytorch_rewrite_complete=False))
  files.update({'native/'+n:raw for n,raw in natives.items()})
  rows=[]
  for target in ('compare.py','native/native.py','native/build_admission.py','native/source_binding.py','native/complete_source_rebinding.py','native/rebinding_controls.py'):
   basis='basis-original16/'+target;rows.append(inverse(files[basis],files[target],basis,target))
  files['derivations.json']=encoded(dict(schema='heptatorch.adam-f64-3708.complete-consumer-inverses.v1',files=rows,original_transient_draft_inverse_records_reconstructed_from_durable_whole_files=True,original_math_and_control_sources_unchanged=True))
  files['check_source.py']=read(HERE/'check_source.py')
  prepared[variant]=files
 counts={name:len(files)+1 for name,files in prepared.items()};assert counts=={'f32':172,'f64':185},counts
 assert not args.output.exists();args.output.mkdir(parents=True,exist_ok=False);report=[]
 for variant,files in prepared.items():
  code=files['check_source.py'];assert code.count(b'EXPECTED_POPULATIONS=None')==1
  files['check_source.py']=code.replace(b'EXPECTED_POPULATIONS=None',('EXPECTED_POPULATIONS='+repr(counts)).encode())
  manifest=dict(schema='heptatorch.adam-f64-3708.complete-public16-consumer.v1',variant=variant,source=SOURCE,native=NATIVE,paired_build_report=outer['paired_report'],resource_build_report=pin(outer_raw),files={n:pin(raw) for n,raw in sorted(files.items())},native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
  files['source-manifest.json']=encoded(manifest);root=args.output/variant
  for name,raw in files.items():
   target=root/name;target.parent.mkdir(parents=True,exist_ok=True)
   with target.open('xb') as stream:stream.write(raw)
   target.chmod(0o644);assert read(target)==raw
   if name.endswith('.py'):ast.parse(raw,filename=name)
  report.append(dict(variant=variant,files=len(files),native_files=20,source_manifest=pin(files['source-manifest.json']),native_manifest=pin(files['native/native-source-manifest.json']),complete_whole_inverses=len(rows),all_source_modes_0644=True))
 (args.output/'preparation-report.json').write_bytes(encoded(dict(status='PREPARED_COMPLETE_TWO_CONSUMERS_NOT_EXECUTED',variants=report,source=SOURCE,native=NATIVE,native_executed=False,Torch_executed=False)))
 print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
