#!/usr/bin/env python3
"""Derive an exact ordinary-API prefix capture for the observed mode5 bind refusal."""
import ast,hashlib,json,resource,signal,time
from pathlib import Path
H=Path('/workspace/library-files/heptatorch-execution-cp175/owner/adam-lowprecision-rankn-v1')
P=H/'metadata-transpose-first-refusal-v1/controls-v1';O=H/'metadata-rebind-second-refusal-v1/controls-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);cpu=time.process_time();wall=time.monotonic()
 worker=(P/'CAPTURE_LEGAL_PREFIX.v1.py').read_bytes();outer=(P/'RUN_LEGAL_PREFIX_ONCE.v1.py').read_bytes()
 assert pin(worker)==dict(bytes=10503,sha256='394e4dd248ca9072ff36776e95d8aa717101ea8e60b8301c13cb3b525c7e7195')and pin(outer)==dict(bytes=2958,sha256='a246cfb23a3eb02a1584f9894d3c0b84357d40a97ed9f4e772bef96cfd3d00fa')
 relations=[]
 def derive(name,b,edits):
  before=b.decode();s=before;rows=[]
  for a,z,want in edits:
   assert s.count(a)==want,(a,s.count(a),want);s=s.replace(a,z);rows.append(dict(before=a,after=z,occurrences=want))
  after=s
  for e in reversed(rows):assert s.count(e['after'])==e['occurrences'];s=s.replace(e['after'],e['before'])
  assert s==before;ast.parse(after);relations.append(dict(path=name,before=before,after=after,edits=rows,whole_inverse=True));return after.encode()
 edits=[
 ('metadata-transpose-first-refusal-v1','metadata-rebind-second-refusal-v1',1),
 ('source/adam-lowp-rankn-fb49ad9f-native65-machine64-v1/nativefb49ad9f-lowp-adam-rankn-local-v1','source/adam-lowp-rankn-d42bfcd2-native65-machine64-v1/natived42bfcd2-lowp-adam-rankn-local-v1',1),
 ("16654336,'992e129465962384731726e0115fcdc585540f5a457e0f79ba4c7368717e77fb'","16662528,'8c1c32e6c3cd3a398d3b55a96ef0212a8b37c1c0892548e30b7fb230c84db134'",1),
 ('adam-lowprecision-rankn-v1/actual-source-planner-v1/result/package','adam-lowprecision-rankn-v1/metadata-transpose-first-refusal-v1/actual-source-v4/result/package',1),
 ("16095469,'fb49ad9f63ffeb5a35e047e003044fc8d0c695bca2dee4d1e5910cda1c4d4e80'","16105630,'d42bfcd25314250130d1dbdcd85b2dc8c2303a06a9dd2684e1439c3664355395'",1),
 ('root-lowp-highrank-native-v1/controls-v1/actual-native-layout12-v1','root-lowp-highrank-native-v1/controls-d42-v2/actual-native-layout12-v1',5),
 ("2264415,'fdc900734169a9825cb1389b999833cc87e4397092480b7fa6ec44b52ef21e6e'","2353905,'239ed79aff9de3c67e703ef1fe0c4de1b48d0f9fb2b603e176de90816a5f768d'",1),
 ("13869,'0876d2ad8736ef1c72eaee2c7db386f4e65530d8eb070c1c3c868f73a5f3997a'","19307,'75e1b361a2b97c2f1f8fed7c442c19d9ee059c4d5cf26a0afe0c3c7b675c270b'",1),
 ("29696,'8a55956a70e12ce39fc263db7ae10f633de676a0d2a0a9f723268a8f0d3fac7b'","60461,'79ee8fcbff54ffb57f01df56f2963d73a050db8ad4eeacf4d18ee784306c1db5'",1),
 ("14544,'58dec81dd987927663a5e4b7664344cd2b5120971b560d7ae736ebf0ad88d971'","29600,'833954847911b26e2d13e3d5e908d30b14af193b5760693c473809d9684ada48'",1),
 ("15116,'20a31297c4f7a562d4ba963df49efeee8c146fd2a39eee1fce360962f77a70d9'","31600,'2c2187427f3a3fc92367ec6ff7ba0f8f367026d450e10b40837c8d36783600db'",1),
 ('len(rows)==125','len(rows)==254',1),('[117]','[249]',6),('==118','==250',1),
 ('b"HTINSP01"and struct.unpack_from("<8Q",reqs[249],48)==(96,8606711814,6,0,0,0,0,0)','b"HTOPT067"and struct.unpack_from("<8Q",reqs[249],48)==(77,13019119617,0,0,5,96,0,0)',1),
 ('actual failing original public typed metadata command','actual failing original public Adam mode5 state-bind command',1),
 ('range(118)','range(250)',1),('j==117','j==249',1),('j>=114','j>=246',1),('PINS["image"][2],118)','PINS["image"][2],250)',1),
 ('frames115..118','frames247..250',1),('TRANSPOSED_MOMENT_METADATA_PREFIX','TRANSPOSED_MOMENT_REBIND_PREFIX',2)]
 new=derive('CAPTURE_LEGAL_PREFIX.v1.py',worker,edits)
 newouter=derive('RUN_LEGAL_PREFIX_ONCE.v1.py',outer,[('metadata-transpose-first-refusal-v1','metadata-rebind-second-refusal-v1',3),("(10503,'394e4dd248ca9072ff36776e95d8aa717101ea8e60b8301c13cb3b525c7e7195')",'('+str(len(new))+',\''+pin(new)['sha256']+'\')',1),('TRANSPOSED_MOMENT_METADATA','TRANSPOSED_MOMENT_REBIND',3),('==118','==250',1)])
 O.mkdir(parents=True,exist_ok=False);put(O/'CAPTURE_LEGAL_PREFIX.v1.py',new);put(O/'RUN_LEGAL_PREFIX_ONCE.v1.py',newouter)
 put(O/'COMPLETE_CONTROL_INVERSES.json',enc(dict(schema='heptatorch.exact-lawful-prefix-controls.v1',original_prefix_frame_count=118,new_prefix_frame_count=250,whole_original_streams=254,original_budget_unchanged=True,all_request_response_bytes_unmodified=True,original_capture_and_cleanup_algorithm_unchanged=True,source_VM_not_executed=True,native_not_executed=True,relations=relations)))
 assert(P/'CAPTURE_LEGAL_PREFIX.v1.py').read_bytes()==worker and(P/'RUN_LEGAL_PREFIX_ONCE.v1.py').read_bytes()==outer
 report=dict(status='PREPARED_EXACT_EXISTING_LAWFUL_PREFIX_NOT_EXECUTED',worker=pin(new),outer=pin(newouter),CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall);assert report['CPU_seconds']<=10 and report['wall_seconds']<=15;put(O/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
