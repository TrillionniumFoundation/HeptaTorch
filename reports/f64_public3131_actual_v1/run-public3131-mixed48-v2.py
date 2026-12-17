#!/usr/bin/env python3
"""Rebind the unchanged mixed48 observer to the actual live-backward3131 image."""
from pathlib import Path
import hashlib,json,difflib,os,sys
OLD=Path('/data/heptatorch-native-mixed3130-r121-v1')
ROOT=Path('/data/heptatorch-native-mixed3131-public-r121-v2')
BUILD=Path('/data/heptatorch-f64-computed-clone3131-public-r121-v3/paired/native-first')
SOURCE_SHA='4885d3225ad799a300c9ae4480e7877c884cfd159909be60f8081c08090b5004'
IMAGE_SHA='3c79b6dbd7d9470d361f46076374e5e82acf43d4b75915af7c521a9f5bfdaca0'
def need(v,m):
 if not v:raise ValueError(m)
def pin(p):
 b=Path(p).read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
need(not ROOT.exists(),'new actual public3131 mixed48 scope')
source=pin(BUILD/'runtime.hepta');image=pin(BUILD/'heptatorch');build=pin(BUILD/'build.json')
need(source==dict(bytes=10233316,sha256=SOURCE_SHA) and image['sha256']==IMAGE_SHA,'complete exact actual3131 image')
paired=json.loads((BUILD.parent/'report.json').read_bytes())
need(paired['functions']==3131 and paired['source']==source and paired['native_sha256']==IMAGE_SHA and paired['status']=='PASS_F64_COMPUTED_CLONE3131_PAIRED_COLD_BUILD_ONLY' and paired['paired_artifacts']==184 and paired['complete_products_identical'] and paired['all_inputs_unchanged'],'complete actual3131 paired identity')
need(pin(OLD/'run.py')==dict(bytes=4364,sha256='5a41bb9965d299ecd82eb9e31fb6e93a34bfa7faff4740eb95a3fb21a4287891'),'entire previous actual48 controller')
basis=(OLD/'run.py').read_text();derived=basis
edits=[('SOURCE=HERE/"source"','SOURCE=Path("'+str(OLD/'source')+'")'),('OBSERVER=HERE/"observer"','OBSERVER=Path("'+str(OLD/'observer')+'")'),('PROJECT=HERE/"project"','PROJECT=Path("'+str(OLD/'project')+'")'),('REFPINS=HERE/"reference-pins.json"','REFPINS=Path("'+str(OLD/'reference-pins.json')+'")'),('BUILD=Path("/data/heptatorch-f64-computed-clone3130-r120-v1/paired/native-first")','BUILD=Path("'+str(BUILD)+'")'),('10224532','10233316'),('11706368',str(image['bytes'])),('5529ce5ab07985929b78107e43d0bd2d149fe345a357e62aea0de6286ed2733e',SOURCE_SHA),('87fb98063d078a6ac459fc78890df2307c143ada0fa955a6c8469abc4447a202',IMAGE_SHA),('96890',str(build['bytes'])),('60ff259661b6561d666630931c4724d7449323485267ec48bb8e2260a5f8771c',build['sha256']),('"--functions","3130"','"--functions","3131"'),('current3130.actual-controller.v1','public3131.actual-controller.v1'),('shared3130','public3131'),('HeptaTorch_F64_Mixed48_ComputedClone3130_r121_v1.zip','HeptaTorch_F64_Mixed48_PublicComputed3131_r121_v1.zip')]
for name in ['basis-run3128.py','input-manifest.json','restore-project.py','restore-project-report.json','pure-v2-source-map.json']:
 edits.append(('HERE/"'+name+'"','Path("'+str(OLD/name)+'")'))
edits.append(('HERE/"run-inverse.json"','HERE/"run-inverse.json",HERE/"basis-run3130.py",HERE/"prepare.py",HERE/"image-identity.json"'))
records=[]
for old,new in edits:
 n=derived.count(old);need(n>0,'exact original driver token '+old)
 derived=derived.replace(old,new);records.append(dict(before=old,after=new,count=n))
spans=[]
for tag,a,b,c,d in difflib.SequenceMatcher(None,basis,derived,autojunk=False).get_opcodes():
 if tag!='equal':spans.append(dict(before_start=a,before_end=b,after_start=c,after_end=d,before=basis[a:b],after=derived[c:d]))
undo=derived
for e in reversed(spans):
 need(undo[e['after_start']:e['after_end']]==e['after'],'complete exact-position inverse span');undo=undo[:e['after_start']]+e['before']+undo[e['after_end']:]
need(undo==basis,'whole actual3130 driver inverse')
ROOT.mkdir();(ROOT/'basis-run3130.py').write_text(basis);(ROOT/'run.py').write_text(derived)
proof=dict(schema='heptatorch.public3131.mixed48-driver-inverse.v1',basis=pin(OLD/'run.py'),derived=pin(ROOT/'run.py'),edits=records,exact_position_inverse=spans,complete_inverse=True,prior_preflight_failed_job="1a2858f313c-774e-2de0",prior_preflight_native_executed=False,observer_project_cases_actual_reference_unchanged=True,source=source,native=image,build=build,functions=3131,no_previous_numerical_qualification_transferred=True)
(ROOT/'run-inverse.json').write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n')
(ROOT/'image-identity.json').write_text(json.dumps(dict(source=source,native=image,build=build,pair=pin(BUILD.parent/'report.json'),functions=3131),sort_keys=True,indent=2)+'\n')
(ROOT/'prepare.py').write_bytes(Path(__file__).read_bytes())
print(json.dumps(dict(status='PASS_EXACT3131_MIXED48_INPUT_BINDING',source=source,native=image,build=build,whole_driver_inverse=True),sort_keys=True),flush=True)
os.execv('/usr/bin/python3',['/usr/bin/python3','-I','-S','-B',str(ROOT/'run.py')])
