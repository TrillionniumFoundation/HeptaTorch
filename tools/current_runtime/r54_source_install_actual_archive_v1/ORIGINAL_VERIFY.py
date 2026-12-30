"""Verify the complete original SOURCE27 installation, without executing SOURCE."""
import hashlib
import json

PINS={
 'packet':dict(bytes=864916,sha256='4b69618c14b1109eeda63e9e012d8f7b01916f53662c1af4d8454cf92f317425'),
 'local_check':dict(bytes=798528,sha256='633574ef70a7e9d52b72bb028ddc68e651ea9d3605646a4bb7a87f2f69bdb321'),
 'recovery_report':dict(bytes=4343015,sha256='4e8b0fa7529ccc2eb5c8c2056a64b7be8345a6104b1b5488abb1b1abd0babd49'),
}

def need(value,message):
 if not value:raise ValueError(message)

def pin(raw):
 need(type(raw)is bytes,'whole raw bytes')
 return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def unique(pairs):
 result={}
 for k,v in pairs:
  need(k not in result,'duplicate JSON key');result[k]=v
 return result

def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def encoded(o):return(json.dumps(o,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
def ident(r):return dict(bytes=r['bytes'],sha256=r['sha256'])

def expected_proof(packet_raw,local_check_raw):
 need(pin(packet_raw)==PINS['packet']and pin(local_check_raw)==PINS['local_check'],'complete original immutable installer authorities')
 q=parse(packet_raw)['request'];local=parse(local_check_raw)
 need(local['status']=='PASS_EXACT_EXECUTABLE_BUNDLE_AND_ALL_METADATA_CHECKS'and local['H_executed']is False and local['full_physical_input_read_loop_locally_executed']is False,'prepared metadata authority is not actual installation')
 c=local['complete_controls'];s=c['stage'];fixed=q['fixed_inputs']
 need(len(fixed)==q['fixed_input_count']==1833 and sum(r['bytes']for r in fixed)==q['fixed_input_bytes']==503882159,'all original physical inputs')
 need([r['path']for r in fixed]==sorted({r['path']for r in fixed})and len(q['bundle_parts'])==5,'original complete input order')
 proof=dict(schema='r54.unified.complete-source27.install-proof.v1',status='PASS_COMPLETE_SOURCE_CONTROLS_MATERIALIZED_ONLY',complete_files=27,original_execution_roles=23,additional_shared_roles=3,
  whole_inverse_checks=s['direct'],complete_producer_inverse_checks=s['producer'],AST=s['AST'],all_current_consumers_exact=s['all_current_consumers_exact'],
  predecessor_actuals=c['actual'],actual_preloads=c['preloads'],complete_original_and_current_alias_closure=c['aliases'],whole_input_rows=fixed,predecode_bundle_input_rows=q['bundle_parts'],
  ordered_whole_input_reads=q['bundle_parts']+fixed,whole_reads=len(fixed)+5,SOURCE_resource=q['SOURCE_resource'],outer_resource=q['outer_resource'],materialization_resource=q['resource'],
  current_endpoint=q['current_endpoint'],current_SOURCE_input_count=1191,current_SOURCE_input_bytes=365517152,full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None,
  SOURCE_executed=False,model_executed=False,native_executed=False)
 return q,proof

def verify(packet_raw,local_check_raw,recovery_raw,report_raw,handoff_raw,source_outer_raw):
 q,expected=expected_proof(packet_raw,local_check_raw)
 need(pin(recovery_raw)==PINS['recovery_report'],'entire real exact1833 recovery report')
 recovered=parse(recovery_raw);need(recovered['status']=='PASS_EXACT_THREE_HISTORICAL_RUNTIMES_RECOVERED_AND_MARKERS_ARCHIVED_ONLY','genuine complete recovery')
 report=parse(report_raw);handoff=parse(handoff_raw)
 extra={'runtime_input_readback','all_outputs_whole_readback','all_inverse_checks_before_creation','output_rows','stage_atomic_publish_completed','audit_output'}
 need(set(report)==set(expected)|extra,'complete actual proof schema without omissions or unreviewed fields')
 need({k:report[k]for k in expected}==expected,'every complete deterministic original proof field equals the reviewed source-owned metadata result')
 for k in('all_outputs_whole_readback','all_inverse_checks_before_creation','stage_atomic_publish_completed'):need(report[k]is True,'complete actual installation '+k)
 need(report['audit_output']==q['audit'],'exact original audit directory')
 need(report['output_rows']=={n:dict(path=q['stage']+'/'+n,**p)for n,p in q['output_pins'].items()}and len(report['output_rows'])==27,'all27 full output rows')
 reads=q['bundle_parts']+q['fixed_inputs']+q['fixed_inputs'];actual=report['runtime_input_readback']
 need(len(reads)==len(actual)==3671,'all five predecode plus1833 before and1833 after reads')
 keys={'st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns'};versions={}
 for row,rec in zip(reads,actual):
  need(set(rec)=={'input','result','version'}and rec['input']==row and rec['result']==ident(row),'complete exact actual ordered input row')
  v=rec['version'];need(set(v)==keys and all(type(x)is int for x in v.values())and v['st_size']==row['bytes'],'all five lossless actual integer versions')
  p=row['path'];need(p not in versions or versions[p]==v,'all actual repeated before/after versions equal');versions[p]=v
 need(len(versions)==1833,'all unique original inputs present')
 prior=recovered['complete_after_verification']['whole_after_readback'];need([x['input']for x in prior[:1833]]==q['fixed_inputs'],'recovery and installation use the identical full fixed population')
 for rec in prior[:1833]:need(versions[rec['input']['path']]==rec['version'],'every original input version unchanged after exact recovery')
 need(recovered['complete_after_verification']['complete_closed_directories']=={k:sorted(v)for k,v in q['closed_directories'].items()}and len(q['closed_directories'])==26,'identical complete original26 directory authorities')
 expected_handoff=dict(schema='r54.matching-inspection.source-stage-install-handoff.v2',status=expected['status'],report=dict(path=q['audit']+'/REPORT.json',**pin(report_raw)),stage=q['stage'],manifest=dict(path=q['stage']+'/CONTROL_MANIFEST.json',**q['output_pins']['CONTROL_MANIFEST.json']),outer_launch=q['outer_launch'],current_endpoint=q['current_endpoint'],full_SOURCE_admission=None,cold_qualification=None,original32_qualification=None,full3043_qualification=None)
 need(handoff==expected_handoff,'complete actual handoff matches every exact original declaration')
 need(pin(source_outer_raw)==ident(q['outer_launch'])and source_outer_raw==encoded(q['outer_args'])and len(source_outer_raw)==639,'entire original639-byte SOURCE launch unchanged')
 return dict(schema='r54.unified.original-source27-installation.actual-whole-review.v1',status='PASS_COMPLETE_ORIGINAL1833_INSTALLATION_REPORT_AND27_OUTPUTS_ONLY',actual_report=pin(report_raw),actual_handoff=pin(handoff_raw),source_outer=pin(source_outer_raw),deterministic_proof=pin(encoded(expected)),complete_fixed_inputs=1833,complete_fixed_input_bytes=503882159,actual_read_records=3671,complete_closed_directories=26,complete_output_files=27,all_original_versions_equal_to_actual_recovery=True,all_source_owned_proof_fields_equal=True,original_installer_resource=q['resource'],original_SOURCE_resource=q['SOURCE_resource'],original_outer_resource=q['outer_resource'],SOURCE_executed=False,full_SOURCE_admission=None)
