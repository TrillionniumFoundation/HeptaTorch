"""Compare the unchanged fixed reference and replay all ordinary public traffic."""
import argparse,gzip,hashlib,importlib.util,json,stat,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent/'basis-source'
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def save(p,v):
    b=(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    with p.open('xb') as f:f.write(b)
    need(p.read_bytes()==b,'whole create-only pure report');return pin(b)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--config',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated pure public worker')
    a.output.mkdir(parents=True,exist_ok=False)
    ledger={};modes={};identities={}
    def bind(path,wanted=None,mode=None):
        path=Path(path);need(path.is_absolute() and '..' not in path.parts,'absolute pure input')
        st=path.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not path.is_symlink(),'ordinary complete pure input')
        raw=path.read_bytes();end=path.lstat();keys=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
        need(len(raw)==st.st_size and all(getattr(st,k)==getattr(end,k) for k in keys),'stable whole pure input')
        actual=pin(raw);actualmode=stat.S_IMODE(end.st_mode);identity=tuple(getattr(end,k) for k in keys);name=str(path)
        if wanted is not None:need(actual=={k:wanted[k] for k in ('bytes','sha256')},'every expected pure input byte '+name)
        if mode is not None:need(actualmode==mode,'complete original input mode '+name)
        need(ledger.setdefault(name,actual)==actual and modes.setdefault(name,actualmode)==actualmode and identities.setdefault(name,identity)==identity,'same complete physical input '+name)
        return raw
    guard=module(HERE/'audit_guard.py','public96_complete_original_pure_audit')
    report=dict(schema='heptatorch.class-index-spatial.public192-pure-explicit-reference-environment.v1',status='FAIL_RETAINED',
        public_numerical_qualification_granted=False,original_fourteen_field_qualification=False,
        Torch_executed=False,native_executed=False,process_memory_accessed=False,reference_recollected=False,
        full_PyTorch_rewrite_complete=False)
    try:
        config_raw=bind(a.config);C=json.loads(config_raw)
        check=module(HERE.parent/'source_check.py','public96_pure_complete_source_check')
        checked=check.verify(HERE.parent,a.output/'complete-execution-source-gate.public48.json')
        report['complete_pure_source_gate']=save(a.output/'source-admission.json',checked)
        need(C['schema']=='heptatorch.class-index-spatial.public192-pure-config.v1' and C['cases']==192 and C['cycles']==384 and C['snapshots']==2850 and C['compared_fields']==34200 and C['original_fourteen_field_qualification'] is False,'explicit exact public qualification population')
        for path in sorted(HERE.parent.rglob('*')):
            if path.is_file():bind(path,mode=0o644)
        N=module(HERE/'native_admission.py','public96_complete_actual_native_admission')
        native,native_proof=N.admit(C,bind,pin,need,a.output/'complete-current-producer-source.public48.json')
        report['complete_actual_native_admission']=save(a.output/'complete-native-admission.json',native_proof)
        producer=Path(C['native_root'])/'source'
        F=module(HERE.parent/'reference-successor/reference_admission.py','public96_entire_original_reference_custody_reader')
        reference,reference_proof=F.admit(C,bind,pin,need)
        report['complete_original_fixed_reference_admission']=save(a.output/'complete-fixed-reference-admission.json',reference_proof)
        plan_raw=bind(producer/'cases.json');plan=json.loads(plan_raw)
        compare=module(producer/'compare.py','public96_exact_original_field_comparison')
        actual=compare.compare(reference,native,plan)
        actual_pin=save(a.output/'actual-public-field-comparison.json',actual)
        D=module(producer/'driver.py','public96_entire_original_public_driver_replay')
        R=module(HERE/'traffic_replay.py','public96_complete_ordinary_traffic_replay')
        binary=Path(C['build_output'])/'build/native-first/heptatorch';bind(binary,C['native'])
        rows=[];proofs=[];actual_root=Path(C['native_root'])/'observed/native'
        for i,spec in enumerate(plan['cases']):
            row,proof=R.replay(D,binary,actual_root/('case-%03d'%i),a.output/('case-%03d'%i),spec,plan['fixtures'][spec['fixture']],bind,C['native'])
            rows.append(row);proofs.append(proof)
            print(json.dumps(dict(case=i,name=spec['name'],status=proof['status'],frames=proof['frames']),sort_keys=True),flush=True)
        replayed=dict(native);replayed['rows']=rows
        again=compare.compare(reference,replayed,plan)
        again_pin=save(a.output/'replayed-public-field-comparison.json',again)
        need(actual==again and actual_pin==again_pin,'entire exact twelve-field comparison identical after complete traffic replay')
        need(actual['status']=='PASS_ALL_PUBLIC_SPATIAL192_FIELDS' and actual['compared_snapshots']==2850 and actual['compared_fields']==34200 and
             actual['cases']==192 and actual['reference_cycles']==384 and not actual['differences'] and not actual['failed_native_cases'] and not actual['failed_native_rejections'],
             'every original spatial192 public field exactly equals the complete fixed reference')
        need(len(proofs)==192 and sum(p['frames'] for p in proofs)==native['frames'],'whole normal public frame population replayed')
        replay_proof=save(a.output/'complete-public-traffic-replay.json',dict(status='PASS_ALL_ORIGINAL_NORMAL_PUBLIC_FRAMES_REPLAYED',cases=192,
            frames=native['frames'],cases_proofs=proofs,original_fourteen_field_qualification=False))
        I=module(producer/'image_admission.py','public96_pure_final_complete_image_reread')
        need(I.admit(Path(C['build_output']))==native_proof['image_admission'],'all original source/build products and full resources reread after pure comparison')
        for path,want in list(ledger.items()):bind(Path(path),want,modes[path])
        need(guard.COUNTS==dict(process_attempts=0,Torch_import_attempts=0),'no process creation or Torch import attempted by pure worker')
        report.update(status='PASS_ALL_PUBLIC_SPATIAL192_EXACT_FIELDS_AND_COMPLETE_TRAFFIC',source=C['source'],native=C['native'],pair=C['pair'],
            cases=192,backward_cycles=384,snapshots=2850,compared_fields=34200,public_tensor_fields=list(compare.FIELDS),frames=native['frames'],
            actual_public_field_comparison=actual_pin,replayed_public_field_comparison=again_pin,complete_public_traffic_replay=replay_proof,
            original_plan=pin(plan_raw),config=pin(config_raw),all_inputs=ledger,input_modes=modes,audit=dict(guard.COUNTS),
            all_original_mathematical_cases_preserved=True,all_fixed_reference_fields_retained=True,
            numerical_tolerance_used=False,NaN_payloads_normalized=False,signed_zero_normalized=False,
            host_expected_numeric_values_computed=False,every_public_frame_replayed=True,all_original_resources_admitted=True,
            public_numerical_qualification_granted=True,original_fourteen_field_qualification=False,
            reference_environment_rebound=True,old_current_custody_restored=False,historical_fixed_reference_unchanged=True,
            reference_environment=reference_proof['explicit_reference_environment_successor']['new_environment'],
            reference_environment_rebinding=reference_proof['explicit_reference_environment_successor'])
    except BaseException:
        report['error']=traceback.format_exc();report['audit']=dict(guard.COUNTS)
    raw_pin=save(a.output/'report.json',report);raw=(a.output/'report.json').read_bytes();packed=gzip.compress(raw,compresslevel=9,mtime=0)
    need(gzip.decompress(packed)==raw,'complete final pure report compressed without loss')
    with (a.output/'report.json.gz').open('xb') as f:f.write(packed)
    summary={k:report.get(k) for k in ('schema','status','source','native','pair','cases','backward_cycles','snapshots','compared_fields','frames','public_numerical_qualification_granted','original_fourteen_field_qualification','error')}
    summary.update(report=raw_pin,gzip=pin(packed));save(a.output/'summary.json',summary)
    print(json.dumps(summary,sort_keys=True),flush=True)
    return int(report['status']!='PASS_ALL_PUBLIC_SPATIAL192_EXACT_FIELDS_AND_COMPLETE_TRAFFIC')
if __name__=='__main__':raise SystemExit(main())
