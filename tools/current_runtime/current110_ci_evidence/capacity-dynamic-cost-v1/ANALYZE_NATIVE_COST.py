#!/usr/bin/env python3
"""Validate every raw paired-native observation and describe timing dispersion."""
import argparse, hashlib, json, re, statistics, zipfile, zlib
from collections import Counter
from pathlib import Path

ZIP = (73749709, "aa983c58398ea032710c6a401c5f42209aa1ff1ee4ff4644e41dd6b3d67725cd")
CONTROL = (6442, "58b5d753495949bb8d5a506eb1cf38fdeba705c25a001bb051cb24ba91381d4a")

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()

def read(path):
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    keys = ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before,k) == getattr(after,k) for k in keys), "stable local input")
    return raw

def put(path, raw):
    with path.open("xb") as f:
        f.write(raw)
    need(read(path) == raw, "create-only exact output")

def stats(values):
    median = statistics.median(values)
    return dict(n=len(values), minimum=min(values), maximum=max(values), mean=statistics.mean(values),
                median=median, median_absolute_deviation=statistics.median(abs(x-median) for x in values))

def assignments(raw):
    return {x.split("(",1)[0]:len(re.findall(r"(?m)^  [A-Za-z_][A-Za-z_0-9]*:[^\n=]+ = ",x))
            for x in re.split(r"(?m)^block ",raw.decode())[1:]}

def main():
    p=argparse.ArgumentParser()
    for k in ("root","zip","output"):
        p.add_argument("--"+k,required=True,type=Path)
    a=p.parse_args()
    need(not a.output.exists() and not a.output.is_symlink(),"fresh analysis output")
    need(tuple(pin(read(a.zip)).values()) == ZIP,"fixed whole actual artifact")
    need(tuple(pin(read(a.root/'BENCHMARK_WIRE.v2.py')).values()) == CONTROL,"executed control")
    process=json.loads(read(a.root/'complete112-process-v2/PROCESS.json'))
    stdout=read(a.root/'complete112-process-v2/stdout.log')
    need(process['exit_code']==0 and process['elapsed_seconds']<420 and
         read(a.root/'complete112-process-v2/stderr.log')==b'' and
         pin(stdout)=={k:process['stdout'][k] for k in ('bytes','sha256')},"actual outer process")
    report=json.loads(read(a.root/'complete112-v2/REPORT.json'))
    need(json.loads(stdout)==report and report['samples']==448 and report['cases']==112 and
         report['rounds']==2 and report['elapsed_seconds']<330 and not report['qualification'],"complete diagnostic")
    raw_samples=read(a.root/'complete112-v2/COMPLETE_SAMPLES.json')
    samples=json.loads(raw_samples)
    inputs=json.loads(read(a.root/'complete112-v2/INPUTS.json'))
    need(len(samples)==448 and len(inputs)==112,"entire population")
    observations={};raw_rows=[]
    with zipfile.ZipFile(a.zip) as z:
        expected={}
        for i,row in enumerate(inputs):
            need(int(row['case'].split('-')[0])==i,"case order")
            prefix=row['original_path'];transport=json.loads(z.read(prefix+'/transport.json'))
            req=z.read(prefix+'/requests.frames.bin');res=z.read(prefix+'/responses.frames.bin')
            need(pin(req)==row['request']==transport['requests.frames.bin'] and
                 pin(res)==row['response']==transport['responses.frames.bin'] and
                 row['frames']==transport['completed_frames']==transport['attempted_frames'],"whole original capture")
            need(read(a.root/'complete112-v2/inputs'/(row['case']+'.requests.bin'))==req,"actual request bytes")
            expected[row['case']]=(row,res)
        for x in samples:
            key=(x['round'],x['case'],x['endpoint'])
            need(key not in observations and key[0] in (0,1) and key[2] in ('baseline','candidate'),"unique sample")
            row,response=expected[x['case']];tag='%02d-%s-%s'%key
            prefix=a.root/'complete112-v2/samples'/tag
            raw_json=read(Path(str(prefix)+'.json'));out=read(Path(str(prefix)+'.stdout'));err=read(Path(str(prefix)+'.stderr'))
            need(json.loads(raw_json)==x and out==response and err==b'' and
                 pin(out)==x['stdout'] and pin(err)==x['stderr'] and x['exit_code']==0 and
                 x['whole_original_response_equal'] and x['request']==row['request'] and x['frames']==row['frames'],
                 'entire actual sample bytes and original output')
            observations[key]=x
            for suffix,raw in [('.json',raw_json),('.stdout',out),('.stderr',err)]:
                raw_rows.append(dict(path='samples/'+tag+suffix,**pin(raw)))
        pairs=[]
        for rnd in range(2):
            for row in inputs:
                old=observations[rnd,row['case'],'baseline'];new=observations[rnd,row['case'],'candidate']
                oc=old['user_cpu_seconds']+old['system_cpu_seconds'];nc=new['user_cpu_seconds']+new['system_cpu_seconds']
                pairs.append(dict(round=rnd,case=row['case'],frames_each=row['frames'],baseline_cpu_seconds=oc,candidate_cpu_seconds=nc,
                                  baseline_wall_ns=old['wall_ns'],candidate_wall_ns=new['wall_ns'],cpu_ratio=nc/oc,
                                  wall_ratio=new['wall_ns']/old['wall_ns'],baseline_wait4_maxrss_KiB=old['maxrss_KiB'],
                                  candidate_wait4_maxrss_KiB=new['maxrss_KiB']))
        cases=[]
        for row in inputs:
            ps=[x for x in pairs if x['case']==row['case']]
            cases.append(dict(case=row['case'],rounds=2,
                              cpu_ratio=sum(x['candidate_cpu_seconds'] for x in ps)/sum(x['baseline_cpu_seconds'] for x in ps),
                              wall_ratio=sum(x['candidate_wall_ns'] for x in ps)/sum(x['baseline_wall_ns'] for x in ps),
                              both_rounds_cpu_over_1_10=all(x['cpu_ratio']>1.1 for x in ps)))
        case_raw=zlib.decompress(z.read('capacity-semantics/result/checked-v2/COMPLETE_CASE_RESULTS.json.zlib'))
        semantic_cases=json.loads(case_raw)
        need(len(semantic_cases)==4271 and all(x['whole_public_observation_equal'] for x in semantic_cases),'complete4271 semantic observations')
        groups=Counter((x['old_assignments_executed'],x['new_assignments_executed']) for x in semantic_cases)
        before=z.read('capacity-semantics/result/source/FUNCTION.before.hepta')
        after=z.read('capacity-semantics/result/source/FUNCTION.after.hepta')
        bc=assignments(before);ac=assignments(after)
        dynamic_before=bc['no_history'];dynamic_after=ac['no_history']+40*ac['metadata_loop']+ac['metadata_done']
        need((dynamic_before,dynamic_after)==(246,528),'exact assignment count')
        machines={}
        for role,prefix in [('baseline','machine'),('candidate','capacity-machine')]:
            packed=z.read(prefix+'/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib');raw=zlib.decompress(packed);proof=json.loads(raw)
            unit=next(x for x in proof['units'] if x['name']=='scan3920v1_00')
            function=next(x for x in unit['decoded']['records'] if x['name']=='u1524_rankn_leaf_state_valid')
            machines[role]=dict(proof_compressed=pin(packed),proof_decoded=pin(raw),function=function,unit_counts=unit['counts'],
                                object=unit['object'],native=proof['native'],
                                complete_stack={k:v for k,v in proof['complete_stack'].items() if k!='per_function_path_bytes'})
        need(machines['baseline']['function']['calls_from_source']==machines['candidate']['function']['calls_from_source'],'same direct call list')
    total={}
    for role in ('baseline','candidate'):
        ss=[x for x in samples if x['endpoint']==role]
        total[role]=dict(samples=len(ss),frames=sum(x['frames'] for x in ss),
                         cpu_seconds=sum(x['user_cpu_seconds']+x['system_cpu_seconds'] for x in ss),
                         wall_ns=sum(x['wall_ns'] for x in ss),wait4_maxrss_KiB_values=sorted(set(x['maxrss_KiB'] for x in ss)))
    result=dict(schema='heptatorch.capacity.dynamic-cost.complete-analysis.v1',status='PASS_ALL448_EXACT_WIRE_OBSERVATIONS_ANALYZED',
                original_artifact=dict(bytes=ZIP[0],sha256=ZIP[1]),executed_control=dict(bytes=CONTROL[0],sha256=CONTROL[1]),
                actual_process=process,original_report=report,complete_samples=pin(raw_samples),raw_sample_files=len(raw_rows),
                totals=total,aggregate_cpu_ratio=total['candidate']['cpu_seconds']/total['baseline']['cpu_seconds'],
                aggregate_wall_ratio=total['candidate']['wall_ns']/total['baseline']['wall_ns'],
                paired_cpu_ratio=stats([x['cpu_ratio'] for x in pairs]),paired_wall_ratio=stats([x['wall_ratio'] for x in pairs]),
                case_two_round_cpu_ratio=stats([x['cpu_ratio'] for x in cases]),
                cases_both_rounds_cpu_over_1_10=[x['case'] for x in cases if x['both_rounds_cpu_over_1_10']],
                semantic4271=dict(complete_results=pin(case_raw),all_public_observations_equal=True,full_helper_bodies_executed=False,
                                  assignment_groups=[dict(before=x,after=y,cases=n) for (x,y),n in sorted(groups.items())]),
                metadata_path=dict(function_before=pin(before),function_after=pin(after),block_assignments_before=bc,block_assignments_after=ac,
                                   loop_iterations=40,before_assignments=dynamic_before,after_assignments=dynamic_after,
                                   getw_reads_each=61,getw_logical_bytes_each=488),machine_evidence=machines,
                interpretation=dict(aggregate_regression_observed=False,speedup_claimed=False,local_regression_excluded=False,
                                    timing='Two sequential AB/BA rounds show substantial per-pair dispersion. Aggregate CPU is lower, but this does not establish a causal speedup or exclude local regressions.',
                                    RSS='All wait4 maxrss values equal one high-water floor. Retain these accounting values, but do not infer an independently measured native peak or function allocation bound.',
                                    memory='Full machine proofs supply the exact decoded frame change and unchanged global worst path. No extra heap allocation or getw operation is introduced.',
                                    workload='Regular-file replay of all original112 requests with exact full responses; Python tensor and Owner capture overhead excluded.'),
                native_qualification=None,full_SOURCE_admission=None,canonical_PROFILE_modified=False)
    a.output.mkdir()
    for name,value in [('REPORT.json',result),('COMPLETE_PAIRS.json',pairs),('COMPLETE_CASE_COSTS.json',cases),('COMPLETE_RAW_SAMPLE_INDEX.json',raw_rows)]:
        put(a.output/name,enc(value))
    print(json.dumps(dict(status=result['status'],cpu_ratio=result['aggregate_cpu_ratio'],wall_ratio=result['aggregate_wall_ratio'],
                          samples=len(samples),cpu_pair_range=[result['paired_cpu_ratio']['minimum'],result['paired_cpu_ratio']['maximum']],
                          both_rounds_over_10_percent=len(result['cases_both_rounds_cpu_over_1_10']),report=pin(read(a.output/'REPORT.json'))),sort_keys=True))

if __name__=='__main__':
    main()
