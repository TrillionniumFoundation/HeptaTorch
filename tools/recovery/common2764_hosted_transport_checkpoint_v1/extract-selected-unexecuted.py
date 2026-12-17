#!/usr/bin/env python3
"""Complete second PAX read plus exact content-addressed original reports/wheel."""
from pathlib import Path
import contextlib,hashlib,importlib.util,json,os,stat,types,zipfile
ROOT=Path(__file__).resolve().parent
def module(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
profile=module(ROOT/'download-one.py','transport_extract_profile')
reader=module(ROOT/'reader/read.py','complete_original_common2764_transport')
def need(v,m):profile.need(v,m)
def identity(p):return profile.sha_file(p)
def dump(p,v):p.write_bytes(profile.encoded(v))
first=ROOT/'readback/full-v1/final.json'
need(json.loads(first.read_bytes())['status']=='PASS_ALL_ORIGINAL_ZIP_BYTES_PARTS_CRC_AND_EVERY_PAX_MEMBER','entire original PAX read precedes any selected payload extraction')
saved=json.loads((ROOT/'complete-PAX-Library-save.json').read_bytes())
need(len(saved['results'])==2 and all(x['status']=='succeeded' and x['local_metadata_applied'] for x in saved['results']),'complete original first-PAX proof was actually saved')
plan_path=ROOT/'selected-originals-plan-v1.json'
plan=json.loads(plan_path.read_bytes());selected=plan['members']
output=ROOT/'selected-originals-v1'
need(not output.exists(),'fresh selected original output')
before=profile.guard()
estimate=plan['expected_new_content_bytes']+plan['expected_full_index_bytes']+512*1024
need(before['transport_bytes']+estimate<=profile.CAP,'complete old and new roots plus all selected original bytes stay below original total cap')
need(before['disk_free']-estimate>=profile.FLOOR,'complete selected payload and index fit above unchanged disk floor')
need(before['MemAvailable']-estimate-160*1024*1024>=profile.FLOOR,'tmpfs payload and bounded original reader fit above unchanged memory floor')
output.mkdir();cas=output/'cas';cas.mkdir()
class Null:
 def write(self,x):return len(x)
class Capture:
 def __init__(self):self.seen=set();self.identities={}
 @contextlib.contextmanager
 def open(self,name):
  if name not in selected:
   yield Null();return
  row=selected[name];need(row['type']=='file','selected ordinary original file')
  key=row['sha256']+'-'+format(row['mode'],'04o')
  path=cas/key;self.seen.add(name)
  if path.exists():
   need(identity(path)==dict(bytes=row['bytes'],sha256=row['sha256']) and stat.S_IMODE(path.stat().st_mode)==row['mode'],'existing complete selected content and mode')
   yield Null()
  else:
   with path.open('xb') as stream:yield stream
   path.chmod(row['mode'])
   need(identity(path)==dict(bytes=row['bytes'],sha256=row['sha256']),'complete saved selected original bytes')
  self.identities[name]=dict(original=row,content_file=str(path.relative_to(output)))
capture=Capture()
original=(ROOT/'reader/original_transport.py').read_bytes()
need(hashlib.sha256(original).hexdigest()==reader.ORIGINAL_SHA,'whole original fixed stream reader')
edits=[
 (b'SMALL_OUTPUT_CAP = 8 * 1024 * 1024',b'SMALL_OUTPUT_CAP = 64 * 1024 * 1024'),
 (b'                                with source:',b'                                with source, CAPTURE.open(name) as selected_sink:'),
 (b'                                        digest.update(chunk)\n                                        size += len(chunk)',b'                                        digest.update(chunk)\n                                        selected_sink.write(chunk)\n                                        size += len(chunk)'),
 (b'original_payload_files_extracted=False,',b'original_payload_files_extracted=bool(CAPTURE.identities),'),
]
body=original
for a,b in edits:need(body.count(a)==1 and b not in body,'one exact output-only source addition');body=body.replace(a,b)
inverse=body
for a,b in reversed(edits):need(inverse.count(b)==1,'exact complete inverse cardinality');inverse=inverse.replace(b,a)
need(inverse==original,'every original PAX/ZIP/CRC/EOF/custody predicate byte restored')
transport=types.ModuleType('full_original_PAX_with_explicit_selected_outputs');transport.__file__=str(ROOT/'reader/original_transport.py');transport.CAPTURE=capture
exec(compile(body,transport.__file__+':selected-original-payloads','exec',dont_inherit=True),transport.__dict__)
inputs=reader.inspect_inputs(ROOT/'official-artifacts.json',ROOT/'receipt.zip',ROOT/'data',transport)
need(set(selected)<=set(inputs['original_manifest']) and all(inputs['original_manifest'][p]=={k:v for k,v in row.items() if k!='path'} for p,row in selected.items()),'all selected identities are complete original manifest rows')
pins=tuple(transport.identity(p) for p in [ROOT/'reader/original_transport.py',ROOT/'reader/read.py',Path(__file__),ROOT/'resource-plan.json',plan_path,first,ROOT/'official-artifacts.json',ROOT/'receipt.zip'])
dump(output/'reader-inverse.json',dict(original=identity(ROOT/'reader/original_transport.py'),effective=dict(bytes=len(body),sha256=hashlib.sha256(body).hexdigest()),whole_original_inverse=True,all_existing_predicates_unchanged=True,edits=[dict(before=a.decode(),after=b.decode()) for a,b in edits]))
result=transport.read_all(inputs['paths'],inputs['expected'],inputs['metadata'],inputs['original_manifest'],inputs['archive'],output/'complete-PAX-second-read',input_pins=pins)
need(capture.seen==set(selected),'every selected original file completely recovered')
dump(output/'selected-files.json',capture.identities)
wheel_name='execution/torch-2.15.0+cpu-cp312-cp312-manylinux_2_28_x86_64.whl'
wheel=output/capture.identities[wheel_name]['content_file']
need(identity(wheel)==dict(bytes=209530490,sha256='0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3'),'whole immutable original official wheel')
with zipfile.ZipFile(wheel) as z:
 members=z.infolist();need(len(members)==13337 and sum(not i.is_dir() for i in members)==12568 and sum(i.is_dir() for i in members)==769,'entire original official wheel member census')
 need(z.testzip() is None,'every complete original wheel member CRC and ZIP EOF')
final=dict(status='PASS_COMPLETE_PAX_SECOND_READ_AND_ALL_SELECTED_ORIGINALS_AND_WHOLE_OFFICIAL_WHEEL',selected_paths=len(selected),unique_content_mode_files=len(list(cas.iterdir())),bytes=sum(p.stat().st_size for p in cas.iterdir()),complete_PAX_readback=identity(output/'complete-PAX-second-read/report.json'),selected_file_index=identity(output/'selected-files.json'),wheel=dict(path=str(wheel),**identity(wheel),members=13337,files=12568,directories=769,all_original_members_CRC_checked=True),resource_before=before,resource_after=profile.guard(),native_executed=False,Torch_executed=False,complete37_stage_join_performed=False)
dump(output/'final.json',final);print(json.dumps(final))
