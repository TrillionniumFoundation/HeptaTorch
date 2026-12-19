#!/usr/bin/env python3
"""Bind frozen observer factories to a completed fresh paired rank-corrected image."""
from pathlib import Path
import argparse,ast,hashlib,importlib.util,json,re,stat,sys
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11900763,"sha256":"e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03"}
JOINT_BINDING={"bytes":5314,"sha256":"1b14216571aef2236f277ce981f7cc0af13d76ea0b28835e13503bfb7afa4fc1"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),'ordinary complete input')
 b=p.read_bytes();z=p.lstat();need(len(b)==s.st_size and all(getattr(s,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')),'stable complete input');return b
def encoded(d):return (json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(read(p)==b,'complete output')
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--build-output',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--cold-job-id',required=True);a=p.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated binding')
 need(a.build_output.is_absolute() and a.output.is_absolute() and re.fullmatch('[a-zA-Z0-9-]+',a.cold_job_id),'explicit roots and job identity')
 lock=json.loads(read(HERE/'source-lock.json'))
 for name,want in lock['files'].items():need(pin(read(HERE/name))==want,'whole frozen factory source '+name)
 cmraw=read(a.build_output.parent/'package/native-source-manifest.json');cm=json.loads(cmraw)
 need(cm['source']==SOURCE and cm['functions']==3700 and len(cm['files'])==15,'complete rank cold census')
 for name,want in cm['files'].items():
  rel=Path(name);need(not rel.is_absolute() and '..' not in rel.parts,'complete relative cold path');need(pin(read(a.build_output.parent/'package'/rel))==want,'complete cold source '+name)
 resource=json.loads(read(a.build_output/'report.json'));pairraw=read(a.build_output/'build/report.json');pair=json.loads(pairraw)
 need(resource['status']=='PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY' and resource['source']==SOURCE and resource['all_inputs_unchanged'] and resource['paired_report']==pin(pairraw),'actual resource identity')
 need(pair['status']=='PASS_PAIRED_COMPLETE_PUBLIC_RUNTIME_BUILD_ONLY' and pair['source']==SOURCE and pair['functions']==3700 and pair['units']==32 and pair['complete_products_identical'] and pair['inputs_unchanged'],'actual paired identity')
 native=pair['native'];need(resource['native']==native and native['bytes']<=16777216 and re.fullmatch('[0-9a-f]{64}',native['sha256']),'actual native identity')
 for phase in ('native-first','native-second'):need(pin(read(a.build_output/'build'/phase/'heptatorch'))==native,'complete fresh native image '+phase)
 joint_spec=importlib.util.spec_from_file_location("mse192_whole_joint_cold_binding",HERE/'joint_source_binding.py')
 need(pin(read(HERE/'joint_source_binding.py'))==JOINT_BINDING,'whole fixed joint source binder')
 joint=importlib.util.module_from_spec(joint_spec);joint_spec.loader.exec_module(joint)
 source_inputs={}
 def capture(path,wanted=None):
  path=Path(path);raw=read(path)
  if wanted is not None:need(pin(raw)==wanted,'whole joint binding input '+str(path))
  source_inputs[str(path.resolve())]=pin(raw);return raw
 document,parent,physical,basis_native=joint.admit(a.build_output,capture)
 PROOF=pin(capture(a.build_output/'build/source/source-admission.json'))
 need(pin(encoded(document))==PROOF and physical['source_proof']==PROOF and document['source']==SOURCE,'whole actual admitted joint source proof')
 a.output.mkdir(parents=True,exist_ok=False);records=[]
 def derive(template,target,changes):
  before=read(HERE/template);s=before.decode();events=[]
  for old,new in changes:
   count=s.count(old);need(count==1 and old!=new,'single exact binding');s=s.replace(old,new);events.append(dict(before=old,after=new,count=count))
  reverse=s
  for e in reversed(events):
   need(reverse.count(e['after'])==e['count'],'exact binding inverse count');reverse=reverse.replace(e['after'],e['before'])
  need(reverse.encode()==before,'all unbound factory bytes restored');raw=s.encode();ast.parse(raw,filename=target);write(a.output/target,raw);records.append(dict(template=template,target=target,original=pin(before),derived=pin(raw),changes=events))
 image_change=('"__ACTUAL_RANK_IMAGE_SHA256__"',repr(native['sha256']))
 cold_change=('COLD_MANIFEST={"bytes":0,"sha256":"__ACTUAL_RANK_COLD_MANIFEST_SHA256__"}','COLD_MANIFEST='+repr(pin(cmraw)))
 proof_change=('SOURCE_PROOF={"bytes":0,"sha256":"__ACTUAL_JOINT_SOURCE_PROOF_SHA256__"}','SOURCE_PROOF='+repr(PROOF))
 derive('templates/native-factory.py','factory-v1/factory.py',[image_change,cold_change,proof_change])
 derive('templates/source-check.py','factory-v1/source_check.py',[image_change])
 derive('templates/pure-factory.py','pure-factory-v1/factory.py',[image_change])
 for before,after in [('native-controller.py','factory-v1/basis-controller-template.py'),('pure-controller.py','pure-factory-v1/basis-controller-template.py'),('basis-compare.py','pure-factory-v1/basis-compare.py'),('previous-compare.py','pure-factory-v1/previous-compare.py'),('previous-inverse.json','pure-factory-v1/previous-inverse.json')]:write(a.output/after,read(HERE/'basis'/before))
 for name in ('joint_source_binding.py','joint_source_admission.py','basis-adam-source-admission.py'):write(a.output/'factory-v1'/name,read(HERE/name))
 for sub in ('factory-v1','pure-factory-v1'):
  files={str(q.relative_to(a.output/sub)):pin(read(q)) for q in sorted((a.output/sub).rglob('*')) if q.is_file()}
  write(a.output/sub/'source-lock.json',encoded(dict(schema='heptatorch.common3700.mse-bound-factory.source.v1',files=files,source=SOURCE,native=native,cold_manifest=pin(cmraw),cold_job_id=a.cold_job_id,original_observation_and_numerical_rules_unchanged=True,full_cold_admission_still_required=True,native_executed=False,numerical_qualification=False)))
 write(a.output/'binding-inverses.json',encoded(dict(records=records,complete_previous_factory_inverse=True,whole_actual_images_read=True,source=SOURCE,native=native,cold_manifest=pin(cmraw),source_proof=PROOF,complete_physical_source_admission=physical,source_inputs=source_inputs)))
 print(json.dumps(dict(status='PASS_BOUND_COMMON3700_MSE_FACTORIES_ONLY',source=SOURCE,native=native,cold_manifest=pin(cmraw),source_proof=PROOF,native_executed=False,Torch_executed=False,numerical_qualification=False),sort_keys=True))
if __name__=='__main__':main()
