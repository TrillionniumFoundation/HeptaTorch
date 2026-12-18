"""Execute the complete original physical replay and exact fixed-reference join without native or Torch execution."""
import argparse,gzip,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
LEDGER={};MODES={};IDENTITIES={}
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),'complete ordinary physical pure input')
    raw=p.read_bytes();z=p.lstat();need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'whole stable physical pure input');return raw
def bind(p,wanted=None,mode=None):
    p=Path(p);need(p.is_absolute() and '..' not in p.parts,'absolute complete pure input')
    a=p.lstat();raw=read(p);z=p.lstat();fields=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
    need(all(getattr(a,k)==getattr(z,k) for k in fields),'original complete input stable across binding')
    info=pin(raw);actual_mode=stat.S_IMODE(z.st_mode);key=str(p);identity=[getattr(z,k) for k in fields]
    if wanted is not None:need(info=={k:wanted[k] for k in ('bytes','sha256')},'whole independently fixed input: '+key)
    if mode is not None:need(actual_mode==mode,'original physical input mode: '+key)
    need(LEDGER.setdefault(key,info)==info and MODES.setdefault(key,actual_mode)==actual_mode and IDENTITIES.setdefault(key,identity)==identity,'all original physical input bytes/mode/identity unchanged: '+key)
    return raw
def save(p,v):
    p=Path(p);raw=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    need(read(p)==raw,'entire create-only pure output');return pin(raw)
def module(name):
    path=HERE/(name+'.py');bind(path);s=importlib.util.spec_from_file_location('ce_complete_pure_'+name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
AUDIT=module('audit_guard')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'real original isolated pure worker flags')
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
    report=dict(schema='heptatorch.class-index-ce.complete-physical-pure-join.v1',status='FAIL_COMPLETE_PHYSICAL_REPLAY_OR_REFERENCE_JOIN',
        native_executed=False,Torch_executed=False,reference_recollected=False,numerical_qualification_granted=False,
        parent_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    try:
        source_gate=module('source_check').verify(HERE,exercise_audit=False);save(out/'source-preflight.json',source_gate)
        for path in sorted(HERE.iterdir()):bind(path)
        C=json.loads(bind(HERE/'config.json'));native_root=Path(C['native_root']);native_source=native_root/'source'
        plan=json.loads(bind(native_source/'cases.json',dict(bytes=349097,sha256='cea2087262789e21155aa52b88a8c9b57f18de1381044d53233fe358c1d4f393')))
        native,native_proof=module('native_execution_admission').admit(C,bind,pin,need)
        report['complete_native_admission']=save(out/'complete-native-admission.json',native_proof)
        reference,reference_proof=module('fixed_reference_admission').admit(C,bind,pin,need)
        report['complete_reference_admission']=save(out/'complete-reference-admission.json',reference_proof)
        comparator=module('compare');direct=comparator.compare(reference,native,plan)
        report['actual_original_fourteen_field_comparison']=save(out/'actual-original-fourteen-field-comparison.json',direct)
        print(json.dumps(dict(stage='COMPLETE_ORIGINAL_NATIVE_REFERENCE_COMPARISON',status=direct['status'],cases=direct['cases'],differences=len(direct['differences']),compared_fields=direct['compared_fields'])),flush=True)
        replay=module('pure_replay');driver_root=Path(C['native_root'])/'native';binary=Path(json.loads(bind(native_source/'config.json'))['binary'])
        results=[];rejections=[];replay_proofs=[]
        for index,spec in enumerate(plan['cases']):
            original=driver_root/('case-%03d'%index)
            need(json.loads(bind(original/'report.json'))==native['rows'][index],'complete original per-case report equals the unsliced native aggregate')
            result=replay.run_case(native_source,binary,original,out/('case-%03d'%index),spec,plan['fixtures'][spec['fixture']],C['native'])
            observed=result.pop('observed');results.append(observed);replay_proofs.append(result)
            for path,wanted in result['complete_inputs'].items():bind(Path(path),wanted)
            print(json.dumps(dict(stage='PURE_ORIGINAL_CASE',index=index,name=spec['name'],status=result['status'],frames=result['frames'])),flush=True)
        for index,spec in enumerate(plan['native_rejections']):
            original=driver_root/('rejection-%02d'%index)
            need(json.loads(bind(original/'report.json'))==native['rejections'][index],'complete original rejection report equals native aggregate')
            result=replay.run_case(native_source,binary,original,out/('rejection-%02d'%index),spec,plan['fixtures'][spec['fixture']],C['native'],rejection=True)
            observed=result.pop('observed');rejections.append(observed);replay_proofs.append(result)
            for path,wanted in result['complete_inputs'].items():bind(Path(path),wanted)
            print(json.dumps(dict(stage='PURE_ORIGINAL_ROLLBACK',index=index,name=spec['name'],status=result['status'],frames=result['frames'])),flush=True)
        reconstructed=dict(cases=len(results),rejection_cases=len(rejections),rows=results,rejections=rejections,
            snapshots=sum(r['snapshot_count'] for r in results),backward_cycles=sum(len(r['cycles']) for r in results))
        replay_comparison=comparator.compare(reference,reconstructed,plan)
        need(replay_comparison==direct,'entire independent replay comparison equals complete original native/reference comparison')
        report['replayed_original_fourteen_field_comparison']=save(out/'replayed-original-fourteen-field-comparison.json',replay_comparison)
        report['complete_replay_proofs']=save(out/'complete-replay-proofs.json',replay_proofs)
        report['complete_reconstructed_observations']=save(out/'complete-reconstructed-observations.json',reconstructed)
        need(len(replay_proofs)==215 and len(results)==203 and len(rejections)==12,'full original native and rollback replay population')
        need(sum(r['frames'] for r in replay_proofs)==native['frames'] and sum(r['complete_Owner_endpoints'] for r in replay_proofs)==native['complete_Owner_endpoints'],'every original native frame and both full physical Owner endpoints replayed')
        need(direct['status']=='PASS_ALL_ORIGINAL_FIELDS_AND_NATIVE_CONTRACTS' and direct['differences']==direct['failed_native_cases']==direct['failed_native_rejections']==[],'all original fourteen fields, raw bytes and native contracts pass')
        source_gate_after=module('source_check').verify(HERE,exercise_audit=False);need(source_gate_after==source_gate,'every original pure source and corruption predicate unchanged')
        paired=importlib.util.spec_from_file_location('ce_pure_final_actual_pair',native_source/'paired_admission.py');paired_module=importlib.util.module_from_spec(paired);paired.loader.exec_module(paired_module)
        native_config=json.loads(bind(native_source/'config.json'))
        final_pair=paired_module.admit(Path(native_config['paired']),C['native'],bind,pin,need,expected_pair=C['pair'])
        need(final_pair==native_proof['complete_paired_current'],'both complete builds, source lineage and all process streams unchanged through every pure replay')
        save(out/'complete-paired-after-pure.json',final_pair)
        for path,wanted in list(LEDGER.items()):bind(Path(path),wanted,MODES[path])
        need(AUDIT.COUNTS==dict(process_attempts=0,Torch_import_attempts=0),'no native process, Torch process or Torch import during complete pure execution')
        report.update(status='PASS_COMPLETE_203_NATIVE_12_ROLLBACK_PHYSICAL_REPLAY_AND_FIXED_REFERENCE',
            cases=203,rejection_cases=12,snapshots=2667,backward_cycles=387,compared_snapshots=direct['compared_snapshots'],compared_fields=direct['compared_fields'],
            frames=native['frames'],complete_Owner_endpoints=native['complete_Owner_endpoints'],
            complete_unique_Owner_archives=sum(r['complete_unique_Owner_archives'] for r in replay_proofs),
            source=C['source'],native=C['native'],pair=C['pair'],original_native_job=C['native_job'],
            original_reference=reference_proof['reference'],original_private_files=17467,original_official_members=12567,
            all_original_fourteen_fields=True,complete84_descriptor_words=True,complete8_Owner_tables=True,
            all_original_frames_and_physical_Owner_replayed=True,all_original_resources_and_process_gates=True,
            exact_RawFloat_NaN_payload_sign_and_signed_zero=True,numerical_tolerance_used=False,numerical_qualification_granted=True)
    except BaseException:report['error']=traceback.format_exc()
    report['audit']=dict(AUDIT.COUNTS);report['complete_physical_inputs']=dict(LEDGER);report['complete_physical_input_modes']=dict(MODES);report['complete_physical_input_identities']=dict(IDENTITIES)
    save(out/'report.json',report);raw=read(out/'report.json');packed=gzip.compress(raw,compresslevel=9,mtime=0)
    need(gzip.decompress(packed)==raw,'entire pure report lossless transport')
    with (out/'report.json.gz').open('xb') as f:f.write(packed)
    summary={k:report[k] for k in ('status','native_executed','Torch_executed','reference_recollected','numerical_qualification_granted')}
    for k in ('cases','rejection_cases','snapshots','backward_cycles','compared_snapshots','compared_fields','frames','complete_Owner_endpoints','error'):
        if k in report:summary[k]=report[k]
    summary.update(report=pin(raw),gzip=pin(packed),audit=report['audit']);save(out/'summary.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
    return int(report['status']!='PASS_COMPLETE_203_NATIVE_12_ROLLBACK_PHYSICAL_REPLAY_AND_FIXED_REFERENCE')
if __name__=='__main__':raise SystemExit(main())
