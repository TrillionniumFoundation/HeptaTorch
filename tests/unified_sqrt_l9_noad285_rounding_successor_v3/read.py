#!/usr/bin/env python3
"""Independently encode every rank-N request and consume every full physical Owner without execution."""
import argparse
import json
from pathlib import Path
import sys
import traceback
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import binding
import engine
import evidence
import population
import native
import initial_owner

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--records',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();records=args.records.resolve(strict=True);out=args.output.absolute()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
        'isolated independent full reader')
    binding.need(not out.is_relative_to(records) and not records.is_relative_to(out),'fresh separate pure output')
    out.mkdir(parents=True,exist_ok=False);inputs=binding.Inputs();attempts=[]
    def audit(event,arguments):
        if event in {'subprocess.Popen','os.system','os.exec','os.posix_spawn','os.posix_spawnp','os.fork','os.forkpty'}:
            attempts.append(event);raise RuntimeError('no process during pure rank-N replay')
        if event=='import' and arguments and (arguments[0]=='torch' or arguments[0].startswith('torch.')):
            raise RuntimeError('no Torch during pure rank-N replay')
    sys.addaudithook(audit)
    result=dict(schema='heptatorch.rankn-f64-math-combined2504.complete-replay.v1',status='FAIL_INCOMPLETE',
        native_executed=False,Torch_executed=False,original_records_modified=False,comparison_contract=engine.CONTRACT,
        full_pytorch_rewrite_complete=False)
    try:
        inventory=binding.census(records,inputs);raw=inputs.bind(records/'report.json');report=json.loads(raw)
        binding.need(report['schema']=='heptatorch.rankn-f64-math-combined2504.native.v1'
            and report['status'] in ('PASS_COMPLETE_RANKN_F64_MATH285_ROUNDING_SUCCESSOR','FAIL')
            and report['cases']==len(report['results'])==285 and report['source_sha256']==binding.SOURCE
            and report['native_sha256']==binding.IMAGE and report['baseline_sha256']==native.BASELINE_IMAGE
            and report['comparison_contract']==engine.CONTRACT and report['all_inputs_unchanged'] is True
            and report['native_executed'] is True and report['Torch_executed'] is False
            and report['actual_Torch_reference_admitted'] is True,'entire original native285 report')
        evidence.recorded_inputs(report,inputs);repo=Path(report['repository'])
        build,proof=binding.admit(repo,Path(report['build_report']),Path(report['source_package']),inputs)
        binding.need(proof==json.loads(inputs.bind(records/'complete-build-before.json',report['complete_build_before']['sha256']))
            ==json.loads(inputs.bind(records/'complete-build-after.json',report['complete_build_after']['sha256'])),
            'same whole build before, after, and pure')
        inputs.bind(report['baseline_binary'],native.BASELINE_IMAGE)
        reference=evidence.read_reference(Path(report['reference_suite']),repo,inputs)
        binding.need(report['reference_report']==reference['report_identity'] and report['population']==reference['report']['population'],
            'same entire actual reference')
        s,observer,storage,wire,original,unary=binding.helpers(repo,inputs)
        original,initial_owners=initial_owner.adapt(original)
        cas=storage.Reader(records/'owner-cas');replayed=[];failures=[]
        def replay(saved,binary_sha,function):
            directory=records/saved['name']
            binding.need(saved==json.loads(inputs.bind(directory/'observation.json')),'whole original per-session observation')
            session=engine.Replay(directory,dict(native_sha256=binary_sha),cas,observer,saved,original)
            observed=dict(name=saved['name'],status='FAIL_INCOMPLETE')
            try:
                observed['result']=function(session);observed['status']=observed['result']['status']
            except BaseException as error:
                observed.update(status='FAIL_STRUCTURAL',error=dict(type=type(error).__name__,message=str(error)))
            observed['finish']=dict(session.finish(),name=directory.name);observed['frame_endpoints']=session.endpoints
            expected=dict(saved)
            if 'error' in expected:expected['error']={k:expected['error'][k] for k in ('type','message')}
            binding.need(observed==expected,'every original result, complete physical endpoint, release and termination reproduced')
            binding.need(len(observed['frame_endpoints'])==observed['finish']['frames'],'both endpoints of every complete frame')
            if observed['status'] not in ('PASS','PASS_ORIGINAL2448_REFUSAL_OBSERVED','OPEN_INHERITED_CONSTRUCTOR_BOUNDARY'):
                failures.append(directory.name)
            replayed.append(observed)
        selected=native.baseline_samples(reference)
        binding.need(len(report['baseline_results'])==len(selected)==65,'all original baseline ranks')
        for sample,saved in zip(selected,report['baseline_results']):
            replay(saved,native.BASELINE_IMAGE,lambda session:engine.baseline(session,s,sample))
        for row,saved in zip(reference['report']['rows'],report['results']):
            binding.need(saved['name']=='case-%04d'%row['index'],'every ordered original case')
            replay(saved,binding.IMAGE,lambda session:engine.execute(session,row,s,unary))
            if row['index']%32==0:print(json.dumps(dict(replayed=row['index']+1)),flush=True)
        replay(report['controls'],binding.IMAGE,lambda session:engine.controls(session,s,unary,selected[5]))
        counts={key:sum(row['finish'][key] for row in replayed)
            for key in ('frames','owner_observations','rollback_bytes','readonly_bytes')}
        binding.need(counts==report['counts'] and failures==report['failures'],'complete original outcome and physical census')
        stored_owners={p.stem for p in (records/'owner-cas/owners').iterdir()}
        blocks=list((records/'owner-cas/blocks').iterdir())
        binding.need(stored_owners==cas.used_owners and {p.stem for p in blocks}==cas.used_blocks,
            'all and only complete original Owner manifests and raw blocks consumed')
        store=report['owner_cas']
        binding.need(store['schema']=='heptatorch.whole-owner-cas.v1' and store['block_bytes']==65536
            and store['unique_owners']==len(stored_owners) and store['unique_blocks']==len(blocks)
            and store['actual_observations']==counts['owner_observations'] and store['full_raw_owner_bytes_retained'] is True
            and store['stored_compressed_block_bytes']==sum(p.stat().st_size for p in blocks),'entire original physical store census')
        cumulative=sum(row['length'] for session in replayed
            for row in (json.loads(line) for line in inputs.bind(records/session['name']/'owners.jsonl').decode().splitlines()))
        binding.need(cumulative==store['cumulative_raw_bytes'],'every original physical Owner byte')
        admitted=[x for x in report['results'] if x.get('result',{}).get('math_executed')]
        boundaries=[x['result']['id'] for x in report['results'] if x['status']=='OPEN_INHERITED_CONSTRUCTOR_BOUNDARY']
        binding.need(len(admitted)==report['admitted_cases']==285 and boundaries==report['constructor_boundaries']==list(population.BOUNDARIES)
            and report['operations']==2850 and report['new_math_calls']==1140 and report['legacy_calls']==855 and report['rounding_calls']==855
            and report['baseline_ranks']==65 and report['baseline_refusals']==455
            and report['original_math_baseline_refusals']==260 and report['rounding_baseline_refusals']==195,'complete mathematical and boundary census')
        binding.need(len(initial_owners)==351 and len({r['session'] for r in initial_owners})==351,
            'one exact preinitialization empty Owner for every complete original session')
        result['initialization_Owners']=dict(status='PASS_EXACT351_PREINITIALIZATION_EMPTY_OWNERS',
            observations=initial_owners,all_later_Owner_calls_use_whole_original_reader=True)
        accepted=not failures
        binding.need((report['status']=='PASS_COMPLETE_RANKN_F64_MATH285_ROUNDING_SUCCESSOR')==accepted,
            'original numerical failures never relabeled')
        _,after=binding.admit(repo,Path(report['build_report']),Path(report['source_package']),inputs)
        binding.need(after==proof and binding.census(records,inputs)==inventory,'all original source and physical evidence unchanged')
        inputs.recheck();binding.need(not attempts and 'torch' not in sys.modules,'no native or Torch execution')
        result.update(status='PASS_COMPLETE_RANKN_F64_MATH285_ROUNDING_SUCCESSOR_FULL_DOMAIN_PHYSICAL_REPLAY',original_native_status=report['status'],
            admitted_numerical_qualified=accepted,constructor_boundaries=boundaries,cases=285,admitted_cases=285,
            operations=2850,rounding_calls=855,baseline_ranks=65,baseline_refusals=455,original_math_baseline_refusals=260,rounding_baseline_refusals=195,counts=counts,failures=failures,
            complete_files_read=len(inventory),complete_file_bytes=sum(x['bytes'] for x in inventory.values()),
            unique_complete_Owners=len(stored_owners),unique_complete_raw_blocks=len(blocks),
            complete_Owner_observation_bytes=cumulative,complete_native_inventory=inventory,
            complete_actual_reference_inventory=reference['complete_reference_inventory'],
            original_report=binding.identity(raw),complete_build=proof,all_inputs_unchanged=True)
    except BaseException as error:
        result.update(status='FAIL',error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    result['inputs']=inputs.records;result['process_launch_attempts']=attempts;binding.save(out/'report.json',result)
    print(json.dumps({k:result.get(k) for k in ('status','cases','admitted_numerical_qualified','counts','complete_files_read','error')}),flush=True)
    return 0 if result['status']=='PASS_COMPLETE_RANKN_F64_MATH285_ROUNDING_SUCCESSOR_FULL_DOMAIN_PHYSICAL_REPLAY' else 1

if __name__=='__main__':raise SystemExit(main())
