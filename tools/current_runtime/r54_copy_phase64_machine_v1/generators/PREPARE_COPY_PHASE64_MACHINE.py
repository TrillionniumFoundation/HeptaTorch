"""Bind the unchanged original full64 machine algorithms to genuine copy/phase64 cold65.

This local preparation writes only its fresh output directory. No H process,
compiler, native, model, network or original input mutation is performed.
"""
import argparse,ast,copy,hashlib,json,types
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
B=W/'machine-original/prepared'
C=Path('/tmp/heptatorch-copy-phase64-supervised65-prepared-v1')
A=W/'supervised65-actual-v1'
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
CONTROL=H+'/r54-smallint-copy-phase64-machine-readback-controls-v1'
OUTPUT=H+'/r54-smallint-copy-phase64-machine-readback-actual-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def source_module(raw,path):
 m=types.ModuleType('_original_machine_binding_helpers');m.__file__=str(path);exec(compile(raw,str(path),'exec'),m.__dict__);return m

def prepare(output):
 output=Path(output);need(not output.exists(),'fresh local preparation output')
 helper_raw=(B/'prepared-final/MACHINE_BINDING_FACTORY.py').read_bytes()
 need(pin(helper_raw)==dict(bytes=19499,sha256='f19588d1384eef9e3cfa4265aa85faacbd428237d05d611ccc8904da2ed3be81'),'whole original factory bytes')
 F=source_module(helper_raw,B/'prepared-final/MACHINE_BINDING_FACTORY.py')
 before=(B/'bound-final/CURRENT_MACHINE_READBACK.py').read_bytes();original=(B/'inputs/ORIGINAL_MACHINE_READBACK.py').read_bytes()
 old_adaptation=json.loads((B/'bound-final/MACHINE_ADAPTATION.json').read_bytes())
 F.replay_adaptation(original,before,old_adaptation)
 cold_raw=(C/'REQUEST.ready.json').read_bytes();cold=json.loads(cold_raw);cold_launch_raw=(C/'LAUNCH.ready.json').read_bytes();cold_launch=json.loads(cold_launch_raw)
 need(cold_launch['stdin'].encode()==cold_raw,'entire actual cold request and launch')
 report_raw=(A/'REPORT.json').read_bytes();report=json.loads(report_raw);build=json.loads((A/'build.json').read_bytes());product=json.loads((A/'ORIGINAL65_PRODUCT_READBACK.json').read_bytes())
 need(pin(report_raw)==dict(bytes=161152,sha256='e78af05e157b951fcc19ca4f19bf2ba2b4927772a3f36f6d061be1fa7a278b0b'),'complete actual cold report')
 need(report['source_index']==cold['source_index'] and report['source_counts']==cold['expected_source_counts'],'actual complete current source counts')
 need(report['native']['bytes']==16773120 and report['native']['sha256']=='a124e74ce721726eecc800a92857529f5876d44f2dccd92e1b7634392947734b','actual new native identity')
 need(report['build']==dict(path=cold['output']+'/cold/build.json',**pin((A/'build.json').read_bytes())) and report['product_readback']==dict(path=cold['output']+'/ORIGINAL65_PRODUCT_READBACK.json',**pin((A/'ORIGINAL65_PRODUCT_READBACK.json').read_bytes())),'whole actual build and products')
 need(len(build['processes'])==65 and len(build['units'])==64 and len(build['inputs'])==70 and build['limits']==cold['limits'],'all original65/64/70/14')
 current=before;edits=[]
 def change(a,b,label):
  nonlocal current
  if type(a)is str:a=a.encode()
  if type(b)is str:b=b.encode()
  current,e=F.replacement(current,a,b,label);edits.append(e)
 def line(prefix,replacement,label):
  found=[x for x in current.splitlines(keepends=True)if x.startswith(prefix.encode())];need(len(found)==1,'one fixed source line '+prefix);change(found[0],replacement,label)
 line('CURRENT_NATIVE = ',('CURRENT_NATIVE = '+repr(report['native'])+'\n').encode(),'actual a124 native row')
 line('SMALLINT_COLD_REQUEST = ',('SMALLINT_COLD_REQUEST = parse('+repr(json.dumps(cold,separators=(',',':')))+')\n').encode(),'entire genuine current cold request')
 line('SMALLINT_COLD_REQUEST_PIN = ',('SMALLINT_COLD_REQUEST_PIN = '+repr(pin(cold_raw))+'\n').encode(),'whole current cold request pin')
 change('CR["schema"] == "r54.smallint-classify.supervised-original65-build.v1"','CR["schema"] == "r54.copy-entry-phase64.supervised-original65-build.v1"','actual cold report schema')
 change('"all4_source_changes_and106_unchanged_checked"','"all6_source_changes_and104_unchanged_checked"','all six complete source changes')
 change('CR["changed_client_files"] == 0 and CR["unchanged_client_files"] == 28','CR["changed_client_files"] == 2 and CR["unchanged_client_files"] == 26','two changed and26 unchanged complete clients')
 change('CR["all64_imported_call_occurrences"] == 26480','CR["all64_imported_call_occurrences"] == 26477','independent actual complete imported-call population')
 old_controller={'bytes':10891,'sha256':'a0c506dd13a3768def5c3b7eef7a5be7b200d6b2bdde293d9ce9f728843b3c82'}
 change(repr(old_controller),repr({k:cold['controller'][k]for k in('bytes','sha256')}),'actual supervised65 controller full pin')
 change("'r54-smallint-classify-supervised-original65-v1'",repr(cold_launch['idempotency_key']),'actual unique cold job key')
 change('request["schema"] == "r54.smallint-classify.complete110.supervised-original65-request.v1"','request["schema"] == "r54.copy-entry-phase64.complete110.supervised-original65-request.v1"','entire actual cold request scope')
 change('len(adaptation["edits"]) == 9, "entire original supervised65 and nine exact adaptations"','len(adaptation["edits"]) == 20, "entire original supervised65 and twenty exact adaptations"','all original9 plus11 actual cold source edits')
 change('adaptation["schema"] == "r54.smallint-classify.original65.whole-controller-inverse.v1"','adaptation["schema"] == "r54.copy-entry-phase64.original65.whole-controller-inverse.v1"','actual full cold inverse schema')
 change('{"bytes": 10170, "sha256": "127a295ffd378da3fb7cd2e304432ee68592102e6d9ae48a0a30db06c4338939"}',json.dumps({k:cold['source_binding'][k]for k in('bytes','sha256')}),'complete current source verifier full pin')
 change('schema="r54.smallint-classify.supervised65.complete-input-binding.v1"','schema="r54.copy-entry-phase64.supervised65.complete-input-binding.v1"','actual whole source readback schema')
 change('"all238 whole inputs and589 ordered binding reads equal original65 actual bytes"','"all239 whole inputs and592 ordered binding reads equal original65 actual bytes"','actual source read population label')
 change('len(prepared["watched_inputs"]) == 238 and len(prepared["ordered_readback"]) == 589','len(prepared["watched_inputs"]) == 239 and len(prepared["ordered_readback"]) == 592','all actual current source binding inputs and reads')
 change('"all2_changed_functions_and4_changed_files_recomputed": True, "all106_unchanged_files_checked": True,','"original_classifier_and_copy_phase64_complete_edits_recomputed": True, "all6_changed_and104_unchanged_files_checked": True,','complete six-file relation scope')
 change('"all28_unchanged_clients_checked": True, "all113_original_preparation_inputs_rechecked": True,','"all2_changed_and26_unchanged_clients_checked": True, "all114_original_preparation_inputs_rechecked": True,','complete client and preparation input populations')
 change('"all339_original_preparation_reads_checked": True','"all342_original_preparation_reads_checked": True','all actual original preparation reads')
 change('"changed_files": 4, "unchanged_files": 106, "changed_client_files": 0,\n            "unchanged_client_files": 28,','"changed_files": 6, "unchanged_files": 104, "changed_client_files": 2,\n            "unchanged_client_files": 26,','exact current whole source and client outcome')
 for old,new in [
  ('r54.smallint-classify.h-original65-all64-diagnostic-machine-readback.v1','r54.copy-phase64.h-original65-all64-diagnostic-machine-readback.v1'),
  ('r54.smallint-classify.h-original65-all64-diagnostic-machine-request.v1','r54.copy-phase64.h-original65-all64-diagnostic-machine-request.v1'),
  ('r54.smallint-classify.h-original65-complete64-decoded-machine-stack.v1','r54.copy-phase64.h-original65-complete64-decoded-machine-stack.v1')]:change(old,new,'explicit new '+new)
 ast.parse(current)
 direct=F.source_inverse(before,current,edits,'r54.copy-phase64.machine.complete-current-target-inverse.v1')
 adaptation=copy.deepcopy(old_adaptation);adaptation['after']=pin(current);adaptation['replacements'] += [{k:e[k]for k in('before_utf8','after_utf8')}for e in edits]
 F.replay_adaptation(original,current,adaptation)
 files={}
 def add(name,raw):
  need(name not in files,'one complete output');files[name]=raw;return dict(path=CONTROL+'/'+name,**pin(raw))
 controller_row=add('CURRENT_MACHINE_READBACK.py',current)
 original_row=add('ORIGINAL_MACHINE_READBACK.py',original)
 adaptation_row=add('MACHINE_ADAPTATION.json',enc(adaptation))
 add('WHOLE_TARGET_INVERSE.json',enc(direct))
 receipt_rows={}
 for name in('start','status','streams'):receipt_rows[name]=add('SUPERVISED65_'+name.upper()+'.raw.json',(A/('SUPERVISED65_'+name.upper()+'.raw.json')).read_bytes())
 qbefore=(B/'bound-final/REQUEST.ready.json').read_bytes();q=json.loads(qbefore)
 q.update(schema='r54.copy-phase64.h-original65-all64-diagnostic-machine-request.v1',source_index=cold['source_index'],composition=cold['composition_index'],expected_source_counts=cold['expected_source_counts'],native=report['native'],build=report['build'],cold_report=dict(path=cold['output']+'/REPORT.json',**pin(report_raw)),cold_request=dict(path=str(Path(cold['controller']['path']).parent/'REQUEST.ready.json'),**pin(cold_raw)),product_readback=report['product_readback'],original_readback_controller=original_row,readback_controller=controller_row,controller_adaptation=adaptation_row,output=OUTPUT,cold_execution=dict(controller=cold['controller'],launch=dict(path=str(Path(cold['controller']['path']).parent/'LAUNCH.ready.json'),**pin(cold_launch_raw)),job_id='1a2c6dec577-49c7-21ea4',**receipt_rows))
 need(q['limits']==cold['limits'] and q['execution']==dict(cwd=H,environment=dict(LC_ALL='C',PATH=''),wall_limit_seconds=600),'unchanged14 limits and original machine execution profile')
 add('REQUEST.ready.json',enc(q));add('REQUEST_WHOLE_INVERSE.json',enc(F.metadata_inverse(qbefore,enc(q),'r54.copy-phase64.machine-request.whole-inverse.v1')))
 launch_before=(B/'bound-final/LAUNCH.ready.json').read_bytes();launch=json.loads(launch_before)
 need(launch['timeout_seconds']==600 and launch['memory_max_bytes']==4294967296 and launch['nice']==19 and launch['args'][:4]==['-I','-S','-B','-c'] and launch['env']=={},'entire original machine external resource profile')
 launch['args'][-1]=current.decode();launch['stdin']=enc(q).decode();launch['idempotency_key']='r54-smallint-copy-phase64-original64-machine-readback-v1'
 add('LAUNCH.ready.json',enc(launch));add('LAUNCH_WHOLE_INVERSE.json',enc(F.metadata_inverse(launch_before,enc(launch),'r54.copy-phase64.machine-launch.whole-inverse.v1')))
 output.mkdir()
 for name,raw in files.items():
  with (output/name).open('xb')as stream:stream.write(raw)
  need((output/name).read_bytes()==raw,'complete local output readback')
 summary=dict(schema='r54.copy-phase64.machine.prepared.v1',status='PREPARED_GENUINE_COLD_BOUND_MACHINE_NOT_EXECUTED',original_machine=pin(original),previous_machine=pin(before),current_machine=pin(current),actual_cold_report=pin(report_raw),current_target_edits=len(edits),cumulative_original_machine_edits=len(adaptation['replacements']),four_original_computational_blocks_unchanged=True,whole_cold_record_replay_pending=True,all14_limits=cold['limits'],native=report['native'],source_index=cold['source_index'],outputs={n:dict(path=CONTROL+'/'+n,**pin(v))for n,v in files.items()},machine_execution=None,native_execution=None,full_SOURCE=None)
 (output/'PREPARATION.json').write_bytes(enc(summary));return summary

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();print(json.dumps(prepare(a.output),sort_keys=True))
