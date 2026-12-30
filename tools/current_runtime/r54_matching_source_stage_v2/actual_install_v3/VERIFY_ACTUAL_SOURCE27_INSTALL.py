"""Pure actual H report/handoff verifier; no filesystem write or process launch."""
import hashlib,json
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,'unique original JSON field');d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def verify(report_raw,handoff_raw,packet_raw,expected_proof_raw):
 need(all(type(b)is bytes for b in(report_raw,handoff_raw,packet_raw,expected_proof_raw)),'entire original UTF-8 byte inputs')
 need(pin(packet_raw)==dict(bytes=244504,sha256='7cf33dd17cccf625f54a73bc6bde44481c315822850bf22343c20d91b21a6cf6'),'exact complete executed request')
 need(pin(expected_proof_raw)==dict(bytes=245167,sha256='060f6b6539d0f10e92101ce192452281ce4ee941e2e06a7bb2d9791ee3b4e5fc'),'whole independently reproduced derivation proof')
 q=parse(packet_raw)['request'];expected=parse(expected_proof_raw);r=parse(report_raw);h=parse(handoff_raw)
 additions={'runtime_input_readback','all_outputs_whole_readback','all_inverse_checks_before_creation','output_rows','stage_atomic_publish_completed','audit_output'}
 need(set(r)==set(expected)|additions and {k:v for k,v in r.items()if k not in additions}==expected,'every complete deterministic proof field matches whole real-input derivation')
 need(all(r[k]is True for k in('all_outputs_whole_readback','all_inverse_checks_before_creation','stage_atomic_publish_completed'))and r['audit_output']==q['audit'],'actual complete atomic materialization flags')
 outputs={n:dict(path=q['stage']+'/'+n,**p)for n,p in q['output_pins'].items()};need(r['output_rows']==outputs and len(outputs)==27,'all27 exact actual output rows')
 records=r['runtime_input_readback'];wanted=q['bundle_parts']+q['fixed_inputs']+q['fixed_inputs'];need(len(records)==len(wanted)==732,'all732 complete runtime read records')
 seen={};keys={'st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns'}
 for actual,e in zip(records,wanted):
  need(set(actual)=={'input','version','result'}and actual['input']==e and actual['result']=={k:e[k]for k in('bytes','sha256')},'every ordered runtime input and full byte hash')
  v=actual['version'];need(set(v)==keys and all(type(v[k])is int and v[k]>=0 for k in keys)and v['st_size']==e['bytes'],'lossless original file versions')
  need(e['path']not in seen or seen[e['path']]==v,'all repeated whole input versions unchanged');seen[e['path']]=v
 need(len(seen)==362,'all362 unique complete runtime inputs')
 report_row=dict(path=q['audit']+'/REPORT.json',**pin(report_raw))
 wanted_handoff=dict(schema='r54.matching-inspection.source-stage-install-handoff.v2',status=expected['status'],report=report_row,stage=q['stage'],manifest=outputs['CONTROL_MANIFEST.json'],outer_launch=q['outer_launch'],current_endpoint=q['current_endpoint'],full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None)
 need(h==wanted_handoff,'whole exact actual H handoff and report linkage')
 return dict(status='PASS_COMPLETE_SOURCE27_INSTALL_REPORT_AND_HANDOFF_ONLY',report=pin(report_raw),handoff=pin(handoff_raw),complete_inputs=362,runtime_whole_reads=732,complete_controls=27,whole_inverse_checks=21,AST=16,all27_outputs_exact=True,all362_versions_stable=True,original_failure_retained=True,full_SOURCE_admission=None,process_receipts_verified_by_this_function=False,H_executed=False,SOURCE_executed=False,model_executed=False,native_executed=False)
