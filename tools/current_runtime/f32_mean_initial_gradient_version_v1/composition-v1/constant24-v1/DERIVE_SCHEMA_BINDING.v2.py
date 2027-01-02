#!/usr/bin/env python3
"""Exact new D7 schema identity binding; original pre-native rejection retained."""
import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;OLD=HERE/'controls';OUT=HERE/'controls-v2';ACTUAL=HERE/'actual-native-v2'
B=Path('/workspace/library-files/heptatorch-execution-cp175')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 with p.open('xb')as f:need(f.write(b)==len(b),'whole new write')
 need(p.read_bytes()==b,'whole readback')
def main():
 need(not OUT.exists()and not ACTUAL.exists(),'new immutable v2 identities')
 before=(OLD/'CHECK_NATIVE_CONSTANT24.v1.py').read_bytes();need(pin(before)['sha256']=='0595a05fac10012e8329e91f82977bb17d230428016e76e8fce64dbb8f9295d6','whole prior failed worker')
 old="br['schema']=='heptatorch.steplr.native65-image-binding.v1'";new="br['schema']=='heptatorch.integrated240d4341.native65-image-binding.v1'"
 need(before.decode().count(old)==1,'one exact schema test');after=before.decode().replace(old,new)
 need(after.count(new)==1 and after.replace(new,old).encode()==before,'complete one-string worker inverse');ast.parse(after)
 producer=B/'root-integrated-runtime-v7/native-binding-controls-v1/READ_COMPLETE_NATIVE_BINDING.v1.py';producer_raw=producer.read_bytes();need(pin(producer_raw)['sha256']=='eb3cac51d3a6076fce2aaaacbc8cea7f2713f8662eb1e08ec8de4f201f7c4bf9','whole exact new binding producer')
 binding=B/'root-integrated-runtime-v7/native-binding-v1/NATIVE_IMAGE_BINDING.json';br=binding.read_bytes();j=json.loads(br)
 need(pin(br)['sha256']=='85a0d44f61bdd8d82f564c9f2eaf685d1d2102640940f2cfe3bb74239f52a337'and j['schema']=='heptatorch.integrated240d4341.native65-image-binding.v1'and j['status']=='PASS_READONLY_COMPLETE_NEW_SOURCE_NATIVE65_BINDING','exact original new producer binding')
 fn=lambda s:{x.name:ast.get_source_segment(s,x)for x in ast.parse(s).body if isinstance(x,ast.FunctionDef)}
 a,b=fn(before.decode()),fn(after);need(a.keys()==b.keys()and all(a[n]==b[n]for n in a if n!='main'),'all observation/numerical/lifetime functions unchanged')
 OUT.mkdir();put(OUT/'CHECK_NATIVE_CONSTANT24.v1.py',after.encode())
 for n in('RUN_NATIVE_CONSTANT24_ONCE.v1.py','PROC_EXIT_PIPE_SUPERVISOR.v3.py','PROC_EXIT_NATIVE_HELPERS.v2.py'):put(OUT/n,(OLD/n).read_bytes())
 oq=json.loads((OLD/'REQUEST.v1.json').read_bytes());q=dict(oq);q['worker']=dict(path=str(OUT/'CHECK_NATIVE_CONSTANT24.v1.py'),content=pin(after.encode()))
 args=dict(zip(oq['arguments'][::2],oq['arguments'][1::2]));need(args['--output']==str(HERE/'actual-native-v1/result'),'exact old output identity');args['--output']=str(ACTUAL/'result');q['arguments']=[v for k,x in args.items()for v in(k,x)];q['worker_report_path']=str(ACTUAL/'result/REPORT.json')
 controls=[]
 for row in oq['control_inputs']:
  p=Path(row['path']);p=OUT/p.name if p.parent==OLD else p;raw=p.read_bytes();need(pin(raw)==row['content'],'all original controls unchanged');controls.append(dict(path=str(p),content=pin(raw)))
 q['control_inputs']=controls;put(OUT/'REQUEST.v1.json',enc(q))
 rel=dict(schema='heptatorch.D7-constant24.schema-identity-repair.v2',complete_before=before.decode(),complete_after=after,edit=dict(before=old,after=new,occurrences=1),before=pin(before),after=pin(after.encode()),binding=pin(br),complete_binding_producer=producer_raw.decode(),binding_producer=pin(producer_raw),original_request=oq,new_request=q,all_nonmain_functions_unchanged=sorted(n for n in a if n!='main'),all_original_limits_observers_and_helpers_unchanged=True,old_pre_native_failure_preserved=True,old_native_process_started=False,new_execution_not_started=True)
 put(OUT/'COMPLETE_SCHEMA_REPAIR_RELATION.json',enc(rel));print(json.dumps(dict(status='PASS_PREPARED_ONLY',worker=pin(after.encode()),request=pin(enc(q)),relation=pin(enc(rel)))),flush=True)
if __name__=='__main__':main()
