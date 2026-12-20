"""Build the combined F64 clone-parent and dirty-view HIA candidate from the pinned completed 3924 basis."""
from pathlib import Path
import argparse, hashlib, importlib.util, json, os, stat, sys, traceback

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def identity(path):
    s=path.lstat()
    return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

def write(path,value):
    raw=value if isinstance(value,bytes)else(json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as output:output.write(raw)

def main():
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise RuntimeError('use Python -I -S -B with assertions enabled')
    here=Path(__file__).resolve().parent
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--repository',type=Path,default=here.parents[2])
    p.add_argument('--basis',type=Path,required=True)
    p.add_argument('--aggregate',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--workers',type=int,choices=(1,2,3,4),default=4)
    p.add_argument('--reproduce',action='store_true')
    a=p.parse_args()
    repo=a.repository.resolve(strict=True);basis=a.basis.resolve(strict=True)
    integration=repo/'tools/current_runtime/scan_view_integration_v1'
    aggregate=a.aggregate.resolve(strict=True);output=a.output.absolute()
    output.mkdir(parents=True,exist_ok=False)
    profile_path=here/'profile.json';profile_identity=identity(profile_path)
    profile_raw=profile_path.read_bytes();assert identity(profile_path)==profile_identity
    profile=json.loads(profile_raw)
    assert profile['schema']=='heptatorch.f64-clone-dirty-public-build.profile.v1'
    inputs={}
    assert len(profile['files'])==len({r['path']for r in profile['files']})==242
    for row in profile['files']:
        relative=Path(row['path'])
        assert not relative.is_absolute()and '..'not in relative.parts
        path=repo/relative
        before=identity(path);raw=path.read_bytes()
        assert stat.S_ISREG(before[2])and before[3]==1 and identity(path)==before
        assert pin(raw)=={k:row[k]for k in('bytes','sha256')}
        inputs[str(path)]=dict(**pin(raw),physical=before)
    assert str(here/'run.py')in inputs
    assert pin(aggregate.read_bytes())==profile['basis_full_source']
    assert pin((basis/'runtime.hepta').read_bytes())==profile['basis_projected_source']
    assert pin((basis/'heptatorch').read_bytes())==profile['basis_native']
    supervisor=integration/'supervisor.py'
    raw=supervisor.read_bytes()
    assert pin(raw)==dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
    spec=importlib.util.spec_from_file_location('original_phase_supervisor',supervisor)
    P=importlib.util.module_from_spec(spec);exec(compile(raw,str(supervisor),'exec'),P.__dict__)
    phases=[]
    def phase(name,arguments,timeout):
        control=output/(name+'-control');control.mkdir(exist_ok=False)
        argv=[sys.executable,'-I','-S','-B',*map(str,arguments)]
        write(control/'request.json',dict(argv=argv,cwd=str(output),timeout_seconds=timeout,supervisor=pin(raw)))
        receipt=P.execute(argv,control,timeout,cwd=output,mirror_stderr=False)
        phases.append(dict(name=name,receipt=receipt))
        write(output/('phases-through-'+name+'.json'),phases)
        assert receipt.get('exit_code')==0 and receipt.get('stdout_EOF')is True and receipt.get('stderr_EOF')is True
        assert not receipt.get('timed_out',False)and not receipt['forced_cleanup']
        assert not receipt['cleanup_errors']and not receipt['running_descendants_after_cleanup']
        assert receipt['stderr_bytes']==0
    scan=repo/'tools/current_runtime/f32_scan_generic_vjp_v1/source-package-v2'
    recovery=repo/'tools/current_runtime/f32_scan_generic_vjp_v1/recovered-lifecycle-source-v1'
    prepared=output/'source-integrated'
    write(output/'request.json',dict(argv=sys.argv,profile=pin(profile_raw),repository=str(repo),basis=str(basis),aggregate=str(aggregate),inputs=inputs,workers=a.workers,original_native_phase_timeout_seconds=1200,per_tool_timeout_seconds=120,outer_native_cleanup_budget_seconds=60))
    try:
        phase('source',[integration/'prepare.py','--basis',basis,'--full-source',aggregate,
              '--leaf-repository',repo,'--scan-package',scan,'--scan-source',scan/'candidate-source-v2',
              '--scan-report-sha256',profile['scan_source_report']['sha256'],
              '--lifecycle-recovery',recovery,
              '--successor-package',integration/'lifecycle-source','--successor-spec-sha256',profile['successor_source_spec']['sha256'],
              '--alias-repository',repo,'--sum-repository',repo,'--output',prepared],1200)
        source_report_raw=(prepared/'source-report.json').read_bytes();source_report=json.loads(source_report_raw)
        assert source_report['source']==profile['integrated_parent']['source']and source_report['full_source']==profile['integrated_parent']['full_source']
        assert source_report['full_functions']==profile['integrated_parent']['full_functions']
        for stage in profile['stages']:
            stage_name=stage['name'];stage_source=output/('source-'+stage_name)
            stage_root=repo/stage['package'];stage_delta=stage_root/stage['delta']
            phase('source-'+stage_name,[stage_root/'prepare.py','--basis',prepared,
                  '--delta',stage_delta,'--output',stage_source],1200)
            source_report_raw=(stage_source/'source-report.json').read_bytes();source_report=json.loads(source_report_raw)
            assert source_report['status']=='PASS_COMPLETE_SOURCE_INVERSES_AND_31_UNIT_ADMISSION'
            assert source_report['source']==stage['source']and source_report['full_source']==stage['full_source']
            assert source_report['full_functions']==stage['full_functions']and source_report['projected_functions']==stage['projected_functions']
            prepared=stage_source
        assert source_report['source']==profile['projected_source']and source_report['full_source']==profile['full_source']
        assert source_report['full_functions']==profile['full_functions']
        for name in ('native-first','native-second'):
            phase(name,[integration/'build.py','--source',prepared,'--source-report-sha256',pin(source_report_raw)['sha256'],
                  '--basis',basis,'--tool-repository',repo,'--workers',a.workers,'--output',output/name],1260)
        phase('pair-readback',[integration/'check_pair.py','--first',output/'native-first',
              '--second',output/'native-second','--output',output/'paired-readback.json'],1200)
        pair=json.loads((output/'paired-readback.json').read_bytes())
        assert pair['status']=='PASS_IDENTICAL_NATIVE_COLD_PAIR'
        assert pair['units_per_build']==31 and pair['tool_processes']==64
        assert pair['compared_native_products']==len(pair['products'])==34
        assert pair['complete_link_requests_reconstructed']==2
        assert pair['native']==profile['native']and pair['source']==profile['projected_source']and pair['full_source']==profile['full_source']
        numerical=[];case_total=0
        if a.reproduce:
            tests=repo/'tools/current_runtime/f64_strided_ad_v1'
            matrices=[('strided16','check_native.py',16,True),('permutation8','check_permutation.py',8,True),('binary9','check_binary.py',9,True),('regressions260','run-integrated-regressions.py',260,False),('f64-lifecycle52','run-f64-lifecycle-regressions.py',52,True),('matmul18','check_native.py',18,True),('clone36','check_native.py',36,True),('clone-matmul36','check_matmul.py',36,True),('dirty32','check_native.py',32,True),('lifecycle22','run_once.py',22,False),('f64-controls4','run_once.py',4,False),('interactions42','check_interactions.py',42,True)]
            for name,runner,count,with_source in matrices:
                actual=output/('numerical-'+name)
                if name in ('lifecycle22','f64-controls4'):
                    auxiliary=here/'frozen-auxiliary'
                    arguments=[auxiliary/'run_once.py','--runner',auxiliary/name/'run_native.py',
                               '--bindings',tests/'frozen-test-repository/bindings/python',
                               '--binary',output/'native-first/heptatorch','--sha256',profile['native']['sha256'],
                               '--cases',count,'--identity','fresh-clone-dirty-public-v1-frozen-'+name,'--output',actual]
                else:
                    if name in ('clone36','clone-matmul36'):
                        runner_path=repo/'tools/current_runtime/f64_clone_parent_view_v1'/runner
                    elif name=='dirty32':
                        runner_path=repo/'tools/current_runtime/f64_version_dirty_view_ad_v1'/runner
                    elif name=='interactions42':
                        runner_path=repo/'tools/current_runtime/f64_clone_dirty_view_ad_v1'/runner
                    else:
                        runner_path=repo/'tools/current_runtime/f64_matmul_view_ad_v1/check_native.py'if name=='matmul18'else tests/runner
                    arguments=[runner_path,'--repository',tests/'frozen-test-repository',
                               '--binary',output/'native-first/heptatorch','--sha256',profile['native']['sha256'],
                               '--output',actual]
                    if with_source:arguments+=['--runtime-source',prepared/'runtime.hepta']
                phase(name,arguments,1200)
                report_path=actual/('receipt.json'if name in ('lifecycle22','f64-controls4')else 'report.json')
                report_raw=report_path.read_bytes();result=json.loads(report_raw)
                assert result['status']=='PASS'
                if count in (16,8,9,18,36,32,42):assert result['passed']==result['total']==count and result['native']==profile['native']
                elif count in (22,4):
                    assert result['passed']==result['total']==count
                    terminal=result['terminal']
                    assert terminal['exit_code']==0 and not terminal['timed_out'] and terminal['all_sources_unchanged']
                    assert terminal['stderr']['bytes']==0
                    assert terminal['native_before']==terminal['native_after']==profile['native']
                    nested_raw=(actual/'actual/report.json').read_bytes();nested=json.loads(nested_raw)
                    assert pin(nested_raw)==result['report'] and nested['status']=='PASS'
                    assert nested['passed']==nested['total']==count and nested['sources_before']==nested['sources_after']
                    assert nested['native_before']==nested['native_after']==profile['native']
                else:
                    assert result['expected_cases']==count
                    if count==260:assert result['native_before']==result['native_after']==profile['native']
                    else:assert result['native']==profile['native']
                if name in ('dirty32','interactions42'):
                    expected=repo/('tools/current_runtime/f64_version_dirty_view_ad_v1/frozen-expected-matrix.json'if name=='dirty32'else 'tools/current_runtime/f64_clone_dirty_view_ad_v1/frozen-interactions42.json')
                    assert (actual/'frozen-expected-matrix.json').read_bytes()==expected.read_bytes()
                numerical.append(dict(name=name,cases=count,report=pin(report_raw),path=str(report_path)))
                case_total+=count
            assert case_total==535 and len(numerical)==12
        assert len(phases)==(22 if a.reproduce else 10)
        assert identity(profile_path)==profile_identity and profile_path.read_bytes()==profile_raw
        for path,row in inputs.items():
            assert identity(Path(path))==row['physical']
            assert pin(Path(path).read_bytes())=={k:row[k]for k in('bytes','sha256')}
        report=dict(schema='heptatorch.f64-clone-dirty-public-build.actual.v1',status='PASS_SOURCE_NATIVE_COLD_PAIR_AND_535_CASES'if a.reproduce else'PASS_SOURCE_AND_NATIVE_COLD_PAIR_ONLY',
                    source=pair['source'],full_source=pair['full_source'],native=pair['native'],
                    binary=str(output/'native-first/heptatorch'),units_per_build=31,tool_processes=64,
                    compared_native_products=pair['compared_native_products'],
                    original_limits=pair['limits'],source_report=pin(source_report_raw),
                    paired_report=pin((output/'paired-readback.json').read_bytes()),
                    profile=pin(profile_raw),phases=phases,inputs=inputs,all_inputs_unchanged=True,
                    numeric_tests_executed=bool(a.reproduce),numerical_cases=case_total,numerical_reports=numerical,old_physical_qualification_transferred=False,
                    full_pytorch_rewrite_complete=False,default_runtime_promoted=False)
        write(output/'report.json',report)
        print(json.dumps({k:v for k,v in report.items()if k not in('inputs','phases')},sort_keys=True),flush=True)
    except BaseException:
        write(output/'failure.json',dict(status='FAIL',phases=phases,traceback=traceback.format_exc(),
                                        numerical_qualification=False,default_runtime_promoted=False))
        raise

if __name__=='__main__':main()
