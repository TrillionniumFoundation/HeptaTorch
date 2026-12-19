"""Admit the complete current public producer and its original process/resource evidence."""
import base64,gzip,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def admit(C,bind,pin,need,source_output):
    root=Path(C['native_root']);package=root/'source';observed=root/'observed';actual=observed/'native'
    frozen=HERE/'execution-source'
    expected={p.relative_to(frozen).as_posix():bind(p) for p in sorted(frozen.rglob('*')) if p.is_file()}
    need(len(expected)==374,'whole frozen public producer population')
    need({p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}==set(expected),'entire actual public producer membership')
    for name,raw in expected.items():need(bind(package/name,pin(raw),0o644)==raw,'every actual producer byte equals frozen public source')
    config_raw=bind(root/'exact-config.json');cfg=json.loads(config_raw)
    dispatch=json.loads(bind(HERE/'producer-config-derivation.json'))
    need(dispatch['schema']=='heptatorch.spatial192.file-backed-native-config-derivation.v1' and
         dispatch['complete_original_planned_native_config_recovered'] is True and
         dispatch['all_source_math_resource_fields_unchanged'] is True,'explicit whole file-backed configuration derivation')
    bootstrap=bind(Path('/tmp/HeptaTorch-common3692-nd192-source-H-v1/bootstrap.py'),
        dict(bytes=11110,sha256='690c31aa1a2d0716d58f9fa6c6cef166f90043d089becb35c1c2ffcf4e827a35'),0o600)
    need(bootstrap==bind(HERE/'producer-bootstrap.py'),'entire physically staged original controller')
    need(dispatch['seed_path']=='/tmp/HeptaTorch-common3692-nd192-admission-H-v1/exact-config.json' and
         dispatch['seed']==dict(bytes=445647,sha256='815d8eb2e3f21ceb83611c0bee2b2900f088cceab3278a2e82e63cb566ae3022') and
         dispatch['derived']==dict(bytes=445387,sha256='3e05b4159e5cdd8784edde0e1a699cf0d02d5b8bbf5841463854e4413636f190'),
         'entire frozen admission seed and predeclared native configuration')
    seed_raw=bind(Path(dispatch['seed_path']),dispatch['seed'],0o644);seed=json.loads(seed_raw)
    need(dispatch['edits']==[dict(key='admission_only',before=True,after=False),
         dict(key='root',before='/tmp/HeptaTorch-common3692-nd192-admission-H-v1',
              after='/tmp/HeptaTorch-common3692-nd192-native-H-v1')],
         'only the two declared admission-to-native intent fields')
    for edit in dispatch['edits']:
        need(seed[edit['key']]==edit['before'] and type(seed[edit['key']]) is type(edit['before']),
             'whole original dispatch field and type')
        seed[edit['key']]=edit['after']
    reconstructed=(json.dumps(seed,sort_keys=True,allow_nan=False)+'\n').encode()
    need(pin(reconstructed)==dispatch['derived'] and reconstructed==config_raw,
         'every actual native configuration byte equals the original planned request')
    need(dispatch['planned_path']=='/tmp/HeptaTorch-common3692-nd192-source-H-v1/native-config.json' and
         dispatch['planned']==dict(bytes=445386,sha256='295b093172e4dead7ef84df4bca9e50afc59d58c1ccebfbea9d72cb3468ea530') and
         dispatch['admission_report_path']=='/tmp/HeptaTorch-common3692-nd192-admission-H-v1/report.json' and
         dispatch['admission_report']==dict(bytes=1475,sha256='6cfae95ba5c905a53c789b6adb2f62372c75acd1c0ab2c412ff707df6416d1ec'),'whole current planned config and actual admission identities')
    planned=bind(Path(dispatch['planned_path']),dispatch['planned'],0o644)
    need(reconstructed[:-1]==planned and reconstructed[-1:]==b'\n','only original terminal newline added to entire declared config')
    admitted=json.loads(bind(Path(dispatch['admission_report_path']),dispatch['admission_report'],0o644))
    need(admitted['status']=='PASS_COMPLETE_SPATIAL192_ADMISSION_ONLY' and admitted['admission_only'] is True and
         admitted['HIA_native_executed'] is False and admitted['original_process_and_resource_gates_preserved'] is True and
         all(admitted[k]==C[k] for k in ('source','native','pair')),'full independent current image admission preceded native')
    need(cfg['root']==str(root) and cfg['admission_only'] is False and cfg['source']==C['source'] and cfg['native']==C['native'] and cfg['pair']==C['pair'] and cfg['build_output']==C['build_output'],'whole actual current-image producer intent')
    need(cfg['source_capsule']==dict(bytes=980377,sha256='5e5d7ca10e83454e35cb2a0068f3d86ecaf190f8ba159108073d9ebd4e182737') and cfg['source_capsule_plain']==dict(bytes=5141439,sha256='1d44f303b8032319bf5e6cca8fbb36ca78d9c46dbdbbef7da04a54b4c875d3bc'),'complete original360 source component remains frozen')
    packed=bind(root/'complete-source-capsule.json.gz',cfg['successor_source_capsule']);need(cfg['successor_source_capsule']==dict(bytes=1172869,sha256='f92a71f944c79081cda90018decabdbec7c7614160ad439e47d95b3a75e6aaeb') and cfg['successor_source_capsule_plain']==dict(bytes=6260071,sha256='b34caf87e12d86b58abc8419936133dd9b1c181934820df37eaf1e894e9e6d05'),'whole actual374 current source capsule')
    plain=gzip.decompress(packed);need(pin(plain)==cfg['successor_source_capsule_plain'] and json.loads(plain)=={n:b.decode() for n,b in expected.items()},'all producer source capsule bytes and membership')
    need(cfg['source_manifest']==pin(expected['source-manifest.json']) and cfg['native_manifest']==pin(expected['native-source-manifest.json']),'exact full producer source manifests')
    report_raw=bind(root/'report.json');report=json.loads(report_raw)
    need(report['status']=='PASS_COMPLETE_SPATIAL192_NATIVE_CONTROLLER' and report['admission_only'] is False and report['HIA_native_executed'] is True and
         report['Torch_executed'] is False and report['only_public_protocol_used'] is True and report['process_memory_accessed'] is False and
         report['original_fourteen_field_qualification'] is False and report['numerical_qualification_granted'] is False and
         report['original_process_and_resource_gates_preserved'] is True,'entire public controller scope')
    def process(directory,argv,budget):
        value=json.loads(bind(directory/'terminal.json'));need(json.loads(bind(directory/'runner.json'))==value,'whole original terminal/runner equality')
        need(value['started'] is True and value['exit_code']==0 and value['stdout_EOF'] is True and value['stderr_EOF'] is True and
             value['stderr_bytes']==0 and value['timeout_seconds']==budget and value['argv']==argv and not any(value.get(k) for k in BAD),'all unchanged original process gates')
        for channel in ('stdout','stderr'):bind(directory/('runner.'+channel),dict(bytes=value[channel+'_bytes'],sha256=value[channel+'_sha256']))
        return value
    source_argv=[sys.executable,'-I','-S','-B',str(package/'source_check.py'),'--report',str(root/'source-admission.json')]
    observation_argv=[sys.executable,'-I','-S','-B',str(package/'run_native.py'),'--build-output',C['build_output'],
        '--supervisor',str(package/'current_runtime_process.py'),'--repository',cfg['repository'],'--output',str(observed),
        '--manifest-sha256',cfg['native_manifest']['sha256']]
    for label,argv,budget in (('source-process',source_argv,300),('observation-process',observation_argv,3600)):
        need(json.loads(bind(root/(label+'-request.json')))==dict(argv=argv,timeout_seconds=budget,cwd=str(package)),'whole actual original controller request')
        value=process(root/label,argv,budget)
        need(report[label]==dict(terminal=pin(bind(root/label/'terminal.json')),exit_code=0),'original controller process report join')
    source=module(package/'source_check.py','public96_pure_complete_actual_source_gate')
    fresh_source=source.verify(package,source_output)
    old_source=json.loads(bind(root/'source-admission.json',report['source_admission']))
    need(old_source==fresh_source==json.loads(bind(actual/'source-preflight.json')),'entire public producer source gate reexecuted')
    R=module(package/'basis-resource.py','public96_pure_basis_resource');Rsource=bind(package/'basis-resource.py')
    wrapper=module(package/'run_native.py','public96_pure_original_resource_wrapper')
    sampler=observed/'sampler-repository';rpath=sampler/'tools/ci/common2699_original_groups_v1/resource.py';spath=sampler/'tests/current_runtime_process.py'
    need(bind(rpath,wrapper.RESOURCE,0o644)==Rsource and bind(spath,wrapper.SUPERVISOR,0o644)==bind(package/'current_runtime_process.py',wrapper.SUPERVISOR),'whole original sampler and supervisor copies')
    R=module(rpath,'public96_pure_actual_original_sampler');need(R.ROOT==sampler and R.ORIGINAL==spath,'same actual original resource relocation')
    outer_raw=bind(observed/'report.json',report['observation']);outer=json.loads(outer_raw)
    need(outer['status']=='PASS_RESOURCE_OBSERVED_PUBLIC_SPATIAL192_NATIVE_ONLY' and outer['admission_only'] is False and
         outer['original_resource_limits_unchanged'] is True and outer['whole_original_supervisor_preserved'] is True and
         outer['HIA_native_executed'] is True and outer['process_memory_accessed'] is False and
         outer['original_fourteen_field_qualification'] is False and outer['numerical_qualification_granted'] is False and
         outer['original_spatial192_timeout_seconds']==3600,'entire original resource gate and independent public scope')
    child=[sys.executable,'-I','-S','-B',str(package/'native.py'),'--build-output',C['build_output'],
        '--cases',str(package/'cases.json'),'--cases-sha256',pin(expected['cases.json'])['sha256'],'--output',str(actual)]
    need(json.loads(bind(observed/'request.json'))==dict(argv=child,timeout_seconds=3600,cwd=str(sampler)),'whole original normal96 execution intent')
    terminal=process(observed/'control',child,3600);need(outer['process']==terminal,'same entire original resource-observed process')
    start=json.loads(bind(observed/'resource-start.json'));resource=json.loads(bind(observed/'control/resource-report.json',outer['resource_report']))
    limits=wrapper.LIMITS
    need(start['profile']==resource['profile']==limits and R.violation(start['actual'],limits,startup=True) is None and
         all(R.violation(v,limits) is None for v in (resource['initial'],resource['final'])) and
         resource['sample_count']==outer['sample_count'] and type(resource['sample_count']) is int and resource['sample_count']>0 and
         resource['actual_process_resource_violation'] is None and resource['final_resource_violation'] is None and
         resource['numerical_qualification_granted'] is False,'all unchanged original recorded resource predicates')
    need(resource['minima']['disk_free_bytes']>=limits['disk_reserve_bytes'] and resource['minima']['memory_available_bytes']>=limits['memory_reserve_bytes'] and
         max(resource['peaks']['group_logical_bytes'],resource['peaks']['group_allocated_bytes'])<limits['stop_before_group_bytes'],'all recorded original minima and maxima')
    derived,inverse=R.derived_process()
    need(bind(observed/'control/complete-process-derived.py')==derived and json.loads(bind(observed/'control/complete-process-inverse.json'))==inverse==resource['complete_original_process_inverse'] and
         inverse['complete_original_file_inverse'] is True and inverse['original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged'] is True,'whole original process/resource insertion inverse')
    native_manifest=json.loads(expected['native-source-manifest.json'])
    declared={str(package/name):want for name,want in native_manifest['files'].items()}
    declared[str(package/'native-source-manifest.json')]=pin(expected['native-source-manifest.json'])
    declared[str(rpath)]=wrapper.RESOURCE;declared[str(spath)]=wrapper.SUPERVISOR
    declared[str(actual/'report.json')]=outer['native_report']
    declared[str(observed/'control/resource-report.json')]=outer['resource_report']
    need(outer['inputs']==declared and outer['native_manifest']==pin(expected['native-source-manifest.json']),'entire independent actual observer input population')
    for path,want in declared.items():bind(Path(path),want)
    native_raw=bind(actual/'report.json',outer['native_report']);native=json.loads(native_raw)
    need(native['status']=='PASS_ALL_PUBLIC_SPATIAL192_NATIVE_OBSERVATIONS' and native['cases']==192 and native['cycles']==native['backward_cycles']==384 and native['snapshots']==2850 and
         len(native['rows'])==192 and native['rejection_cases']==0 and not native['rejections'] and not native['failed_cases'] and not native['failed_rejections'] and
         native['HIA_native_executed'] is True and native['Torch_executed'] is False and native['only_public_protocol_used'] is True and native['process_memory_accessed'] is False and
         native['original_fourteen_field_qualification'] is False and native['numerical_qualification_granted'] is False,'every original successful normal public observation and scope')
    need(native['complete_source_inputs']=={str(package/n):pin(b) for n,b in expected.items()} and native['cases_file']==pin(expected['cases.json']) and
         native['source_preflight']==pin(bind(actual/'source-preflight.json')),'all actual complete source files and original literal plan')
    for r in (report,outer,native):
        need(all(r[k]==C[k] for k in ('source','native','pair')) and (r['cases'],r['cycles'],r['snapshots'],r['frames'])==(192,384,2850,native['frames']),'same exact whole current image and numerical population')
    need(sum(r['frames'] for r in native['rows'])==native['frames'],'all actual public frame population')
    prior=json.loads(bind(actual/'paired-before.json',native['paired_before']));post=json.loads(bind(actual/'paired-after.json',native['paired_after']))
    I=module(package/'image_admission.py','public96_pure_complete_actual_current_image_reader')
    fresh=I.admit(Path(C['build_output']))
    need(prior==post==fresh and fresh['status']=='PASS_COMPLETE_CURRENT_IMAGE_SOURCE_BUILD_AND_RESOURCE_ADMISSION','entire current source, both builds, all products, processes and resource admission independently repeated')
    packed_report=bind(actual/'report.json.gz');need(gzip.decompress(packed_report)==native_raw,'complete native summary transport matches original raw report')
    summary=json.loads(bind(actual/'summary.json'));need(summary['report']==pin(native_raw) and summary['gzip']==pin(packed_report) and all(summary[k]==native[k] for k in ('status','cases','cycles','snapshots','frames','source','native','pair')),'complete native summary identity')
    expected_names={'complete-public48-source.json','source-preflight.json','paired-before.json','paired-after.json','report.json','report.json.gz','summary.json'}|{'case-%03d'%i for i in range(192)}
    need({p.name for p in actual.iterdir()}==expected_names,'entire completed native output population')
    for i,row in enumerate(native['rows']):
        case=actual/('case-%03d'%i)
        need({p.name for p in case.iterdir()}=={'report.json','transport.json','frames.json','requests.frames.bin','responses.frames.bin','stderr.bin','stdout-after-eof.bin'},'all and only complete public case artifacts')
        need(json.loads(bind(case/'report.json'))==row,'every complete original case joined to its aggregate')
    return native,dict(status='PASS_COMPLETE_SPATIAL192_PRODUCER_AND_CURRENT_IMAGE_ADMISSION',controller=pin(report_raw),resource_outer=pin(outer_raw),
        native_report=pin(native_raw),source_gate=pin(bind(root/'source-admission.json')),image_admission=fresh,
        original_spatial192_budget_seconds=3600,original_resource_limits=limits,actual_resource_samples=resource['sample_count'],
        all_complete_source_inputs=declared,entire_process_inverse=inverse,original_fourteen_field_qualification=False,
        native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification_granted=False)
