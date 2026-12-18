"""Read the complete spatial3613 source, both fresh builds and unchanged resource records."""
import hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":11678901,"sha256":"a5a01d230cfdd751d5dcf5324f7258d7639216f7eb4dda6217939f3eff20902b"}
ND_PARENT={"bytes":11667462,"sha256":"1a4f15c7c51bbdafbb85e34513c2f68e99bf1b2f2cc927543079d4ec36f6f682"}
NATIVE={"bytes":13185024,"sha256":"dd3b5130f6110de48b2f0954cb5279f07b3a52bbf8c157f849c8e854f9384002"}
PAIR={"bytes":47907,"sha256":"7f9051e91cc4d7f684d2147c0e4717160f2404adf220d7f631c8a85990a393d4"}
RESOURCE=dict(bytes=7709,sha256='20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3')
SUPERVISOR=dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523')
LIMITS=dict(schema='heptatorch.f32-triple3410.paired-resource.v1',startup_disk_bytes=8<<30,disk_reserve_bytes=2<<30,
    startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=4<<30,
    stop_before_group_bytes=3584<<20,sample_interval_seconds=2,timeout_seconds=3600)
NATIVE_LIMITS=dict(blocks=2560,blocks_per_function=256,functions=256,image_bytes=16777216,instructions=8192,
    link_bytes=33554432,object_bytes=1048576,objects=64,parameters=16,results=3,source_bytes=1048576,
    stack_bytes=8388608,stack_path_bytes=8384512,stack_reserve_bytes=4096)
BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def sdk(value):
    need(not value.get('isError',False),'successful original SDK')
    return value.get('structuredContent') or json.loads(''.join(x['text'] for x in value['content'] if x['type']=='text'))
def admit(root):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated complete current-image reader')
    root=Path(root);ledger={};modes={};identities={}
    def get(path,wanted=None,mode=None):
        path=Path(path);need(path.is_absolute() and '..' not in path.parts,'absolute complete image input')
        a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(),'ordinary single-link complete image input')
        raw=path.read_bytes();z=path.lstat();keys=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')
        need(len(raw)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in keys),'stable whole image input')
        p=str(path);actual=pin(raw);physical=tuple(getattr(z,k) for k in keys);actualmode=stat.S_IMODE(z.st_mode)
        if wanted is not None:need(actual=={k:wanted[k] for k in ('bytes','sha256')},'entire expected image input '+p)
        if mode is not None:need(actualmode==mode,'complete original input mode '+p)
        need(ledger.setdefault(p,actual)==actual and modes.setdefault(p,actualmode)==actualmode and identities.setdefault(p,physical)==physical,'unchanged physical image input '+p)
        return raw
    def obj(path,want=None):return json.loads(get(path,want))
    def load(path,name):
        before=get(path);s=importlib.util.spec_from_file_location(name,path);v=importlib.util.module_from_spec(s);s.loader.exec_module(v)
        need(get(path)==before,'whole module unchanged after import');return v
    def inventory(directory,exclude_build=False):
        directory=Path(directory);need(directory.is_dir() and not directory.is_symlink(),'ordinary complete product root')
        rows={}
        for p in sorted(directory.rglob('*')):
            need(not p.is_symlink(),'no indirect inventory member')
            if p.is_dir():continue
            raw=get(p)
            if not(exclude_build and p==directory/'build.json'):rows[p.relative_to(directory).as_posix()]=dict(mode=modes[str(p)],**pin(raw))
        return rows
    def process(t,directory=None,timeout=None,argv=None):
        need(t['started'] is True and type(t['exit_code']) is int and t['exit_code']==0 and t['stdout_EOF'] is True and t['stderr_EOF'] is True and t['stderr_bytes']==0 and not any(t.get(k) for k in BAD),'whole actual process terminal')
        if timeout is not None:need(t['timeout_seconds']==timeout,'unchanged original process budget')
        if argv is not None:need(t['argv']==argv,'complete exact original process intent')
        if directory is not None:
            need(type(t['pid']) is int and t['pid']>0,'actual original positive process identity')
            need(obj(directory/'terminal.json')==obj(directory/'runner.json')==t,'whole original runner and terminal')
            for channel in ('stdout','stderr'):get(directory/('runner.'+channel),dict(bytes=t[channel+'_bytes'],sha256=t[channel+'_sha256']))
    lock=obj(HERE/'actual-image-report-lock.json')
    need(root==Path(lock['root']) and len(lock['reports'])==10,'exact complete current-image report population')
    for relative,wanted in lock['reports'].items():get(root/relative,wanted)
    authority=sdk(obj(HERE/'image-authority-sdk.json'));streams=sdk(obj(HERE/'image-complete-streams-sdk.json'))
    need(authority['job_id']==streams['job_id']=='1a28afb7507-774e-65b1' and authority['state']=='succeeded' and authority['exit_code']==0 and
         all(authority[k] is True for k in ('output_complete','output_durable','terminal_publication_confirmed')) and not authority['timed_out'] and not authority['cancelled'],'actual current-image authority')
    for channel,count in (('stdout',6870),('stderr',0)):
        r=streams[channel];need(r['offset']==0 and r['next_offset']==r['size']==count and r['eof'] is True and bytes.fromhex(r['bytes_hex'])==r['text'].encode(),'whole actual current-image stream')
        need(authority['log_bytes'][channel]==dict(seen=count,stored=count) and authority['log_synced'][channel] is True and authority['log_truncated'][channel] is False and authority['log_errors'][channel] is None,'complete durable original streams')
    prefix=load(HERE/'public_image_prefix.py','weighted96_complete_current_public_image_prefix')
    outer,pair,proof,product_maps=prefix.admit(root,get)
    need(outer['source']==pair['source']==SOURCE and outer['native']==pair['native']==NATIVE and pin(get(root/'build/report.json'))==PAIR,'exact new combined image')
    package=Path(lock['package']);local=HERE/'joint-source';build=root/'build'
    manifest=obj(package/'native-source-manifest.json')
    need(get(package/'native-source-manifest.json')==get(local/'native-source-manifest.json') and len(manifest['files'])==78,'entire production source manifest')
    expected_base={str(package/'native-source-manifest.json'):pin(get(package/'native-source-manifest.json'))}
    for name,wanted in manifest['files'].items():
        need(get(package/name,wanted,0o644)==get(local/name,wanted),'every whole production implementation file')
        expected_base[str(package/name)]=wanted
    G=load(package/'compose.py','spatial192_complete_current_source_composer')
    producer=G.source_inputs();need({k:pin(v) for k,v in producer.items()}==proof['source_inputs'] and len(producer)==22,'all twenty-two spatial arithmetic producer inputs')
    S=load(package/'basis-nd3613/compose.py','spatial192_complete_original_ND_composer')
    spatial=obj(build/'original-spatial-source/source-admission.json')
    M=load(package/'basis-nd3613/basis-nan3595/compose.py','spatial192_complete_nan_parent_composer')
    nan_proof=obj(build/'parent-source/source-admission.json',S.PARENT_PROOF)
    need(nan_proof==spatial['proof']['complete_original_parent_source_proof'] and get(build/'parent-source/source-admission.json')==get(package/'basis-nd3613/parent3595-source-admission.json'),'complete actual and frozen parent proof')
    nan_producer=M.source_inputs();need({k:pin(v) for k,v in nan_producer.items()}==nan_proof['source_inputs'] and len(nan_producer)==17,'all seventeen original NaN parent producer inputs')
    B=load(package/'basis-nd3613/basis-nan3595/basis-saved3595/compose.py','spatial192_entire_original_parent_composer')
    parent_proof=nan_proof['parent_source_admission']
    paths={name:Path(row['path']) for name,row in parent_proof['parents'].items()}
    parents={name:get(path,B.PARENTS[name]) for name,path in paths.items()}
    need(set(parents)==set(B.PARENTS),'all exact original composition parents')
    previous_path=Path(parent_proof['previous3595']['path']);previous=get(previous_path,B.PREVIOUS3595)
    nan_source,nan_reproof,context,reparent,reinputs=M.generate(parents,previous,paths,previous_path)
    need(reparent==parent_proof and reinputs==nan_producer,'entire original source proof and NaN inputs reexecuted')
    original=nan_source.decode()
    for name in reversed(M.CHANGED):original=original.replace(context[3][name],context[2][name],1)
    original=original.encode();need(pin(original)==M.PARENT,'every saved3595 source byte recovered')
    parent_controls=reparent['rejection_controls']+M.negative_controls(original,nan_source,context,reinputs)
    need(pin(nan_source)==S.PARENT and get(build/'parent-source/aggregate.hepta',S.PARENT)==nan_source and nan_reproof==nan_proof['proof'] and parent_controls==nan_proof['rejection_controls'] and len(parent_controls)==13 and all(r['status']=='REJECTED' for r in parent_controls),'entire original NaN parent and all thirteen original controls reexecuted')
    spatial_source,spatial_reproof,spatial_current=S.generate(nan_source)
    spatial_controls=S.negative_controls(nan_source,spatial_source,spatial_current)
    need(pin(spatial_source)==ND_PARENT and get(build/'original-spatial-source/aggregate.hepta',ND_PARENT)==spatial_source and
         spatial_reproof==spatial['proof'] and spatial_controls==spatial['negative_controls'] and len(spatial_controls)==19 and
         all(r['status']=='REJECTED' for r in spatial_controls),'whole original N-D source and all nineteen original controls reexecuted')
    need(spatial['parent_input']==dict(path=str(build/'parent-source/aggregate.hepta'),compressed=False,**S.PARENT),'complete actual original spatial parent input')
    source,reproof,current=G.generate(spatial_source)
    controls=G.negative_controls(spatial_source,source,current)
    need(pin(source)==SOURCE and get(build/'source/aggregate.hepta',SOURCE)==source and reproof==proof['proof'] and
         controls==proof['negative_controls'] and len(controls)==16 and all(r['status']=='REJECTED' for r in controls) and
         reproof['complete_original_ND_producer_replay']==spatial_reproof and reproof['complete_original_ND_negative_controls']==spatial_controls,
         'whole corrected source and all original plus sixteen successor controls reexecuted')
    need(proof['parent_input']==dict(path=str(build/'original-spatial-source/aggregate.hepta'),compressed=False,**G.PARENT),'complete actual corrected source parent input')
    frozen=dict(reproof['complete_original_parent_source_proof']);observed=dict(spatial)
    need(frozen.pop('parent_input')['sha256']==observed.pop('parent_input')['sha256']==S.PARENT['sha256'] and frozen==observed,
         'complete original physical proof recovered; only its explicit parent path relocation')
    del parents,previous,source,nan_source,context,original,reinputs,current,spatial_source,spatial_current
    for name,row in parent_proof['parents'].items():expected_base[row['path']]=B.PARENTS[name]
    expected_base[parent_proof['previous3595']['path']]=B.PREVIOUS3595
    argv=outer['process']['argv'];need(argv[:5]==[sys.executable,'-I','-S','-B',str(package/'build.py')],'entire actual outer build command')
    need(len(argv[5:])==18 and len(set(argv[5::2]))==9,'all and only original outer options')
    args=dict(zip(argv[5::2],argv[6::2],strict=True))
    need(set(args)=={'--parent','--joint3471','--weighted3483','--previous3595','--builder','--compiler','--linker','--supervisor','--output'} and args['--output']==str(build),'complete original outer argument population')
    for flag,name in (('--parent','rmsprop3583'),('--joint3471','joint3471'),('--weighted3483','weighted3483')):need(args[flag]==parent_proof['parents'][name]['path'],'same exact physical composition parent')
    need(args['--previous3595']==parent_proof['previous3595']['path'],'same complete previous image')
    tools=obj(package/'native-builder-lock.json');need(len(tools['builder_pins'])==8 and set(tools['tool_pins'])=={'compiler','linker'},'all original native builders and tools')
    get(Path(args['--supervisor']),SUPERVISOR);expected_base[args['--supervisor']]=SUPERVISOR
    for name,wanted in tools['tool_pins'].items():get(Path(args['--'+name]),wanted);expected_base[args['--'+name]]=wanted
    builder_source=Path(args['--builder']);builder=build/'builder'
    for name,wanted in tools['builder_pins'].items():
        need(get(builder_source/name,wanted)==get(builder/name,wanted,0o644),'whole independent builder copy')
        expected_base[str(builder_source/name)]=wanted
    expected_pair=dict(expected_base)
    for name,wanted in tools['builder_pins'].items():expected_pair[str(builder/name)]=wanted
    expected_pair[str(build/'parent-source/aggregate.hepta')]=S.PARENT
    expected_pair[str(build/'parent-source/source-admission.json')]=S.PARENT_PROOF
    expected_pair[str(build/'original-spatial-source/aggregate.hepta')]=ND_PARENT
    expected_pair[str(build/'original-spatial-source/source-admission.json')]=pin(get(build/'original-spatial-source/source-admission.json'))
    expected_pair[str(build/'source/aggregate.hepta')]=SOURCE
    expected_pair[str(build/'source/source-admission.json')]=pin(get(build/'source/source-admission.json'))
    need(pair['inputs']==expected_pair and len(expected_pair)==108,'all108 independently reconstructed current paired inputs')
    for p,wanted in expected_pair.items():get(Path(p),wanted)
    # Full products, original processes and sampled resource predicates follow below.
    part=builder/'tools/current_runtime/integrated_is_set_to1317_v1';partition_dir=build/'partition'
    partition=obj(partition_dir/'partition.json')
    need(partition['schema']=='heptatorch.complete-runtime-partition.v1' and partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and partition['source_sha256']==SOURCE['sha256'] and
         partition['functions']==partition['complete_core_bodies_matched']==3618 and partition['units_planned']==31 and not partition['compiler_executed'] and not partition['runtime_executed'],'whole current source partition')
    part_inputs={str(build/'source/aggregate.hepta'):SOURCE['sha256']}
    for name in ('build_portable.py','partition_portable.py','rng03.hepta','owners.hepta'):part_inputs[str(part/name)]=pin(get(part/name))['sha256']
    need(partition['inputs']==part_inputs,'all and only original partition inputs')
    manifest_pin=pin(get(partition_dir/'manifest.json'));need(manifest_pin['sha256']==partition['manifest_sha256'],'whole partition manifest')
    get(partition_dir/'runtime.hepta',SOURCE);partition_inventory=inventory(partition_dir)
    phases=[('parent-source',package/'basis-nd3613/basis-nan3595/compose.py',['--joint3471',args['--joint3471'],'--weighted3483',args['--weighted3483'],'--rmsprop3583',args['--parent'],'--previous3595',args['--previous3595'],'--output',build/'parent-source']),
        ('source',package/'basis-nd3613/compose.py',['--parent',build/'parent-source/aggregate.hepta','--output',build/'original-spatial-source']),
        ('logmath-source',package/'compose.py',['--parent',build/'original-spatial-source/aggregate.hepta','--output',build/'source']),
        ('partition',part/'partition_portable.py',['--runtime',build/'source/aggregate.hepta','--rng',part/'rng03.hepta','--owners',part/'owners.hepta','--name','class-index-nd3618','--prefix','class_index_nd3618','--output',partition_dir])]
    for label in ('native-first','native-second'):phases.append((label,builder/'tools/current_runtime/linker_image16_v1/portable.py',['--manifest',partition_dir/'manifest.json','--source-root',partition_dir,'--compiler',args['--compiler'],'--linker',args['--linker'],'--output',build/label]))
    need([p['phase'] for p in pair['processes']]==[p[0] for p in phases],'all six complete actual stages')
    phase_records={}
    for recorded,(label,script,words) in zip(pair['processes'],phases,strict=True):
        command=[sys.executable,'-I','-S','-B',str(script),*map(str,words)];logs=build/'processes'/label
        need(obj(logs/'request.json')==dict(argv=command,cwd=str(build),timeout_seconds=1200),'entire actual source/build phase request')
        process(recorded['terminal'],logs,1200,command);phase_records[label]=pin(get(logs/'terminal.json'))
    inventories={}
    for label,products in zip(('native-first','native-second'),product_maps,strict=True):
        directory=build/label;record=pair['builds'][label];report=obj(directory/'build.json',record['report'])
        need(report['schema']=='heptatorch.complete-runtime-build.v1' and report['profile']=='class-index-nd3618' and report['complete_core_bodies_matched']==3618 and report['native_bytes']==NATIVE['bytes'] and report['link_exit']==0,'complete current native build schema/profile')
        need(report['limits']==NATIVE_LIMITS and report['units_planned']==len(report['units'])==31 and len(report['processes'])==32,'all original native limits and actual31 compile units')
        need(all(report[k] is False for k in ('full_pytorch_rewrite_complete','historical_runtime_executed','result_executable_executed','runtime_qualified','torch_executed')),'build-only scope is not numerical qualification')
        derivation=report['linker_image16_derivation']
        need(derivation['complete_original_source_inverse'] and derivation['all_original_compiler_object_module_stack_abi_and_process_predicates_preserved'] and derivation['new_image_size_check_tightens_old_outer_input_size_check'] and
             derivation['original_sha256']=='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e' and derivation['derived_sha256']=='f0511f74fb857c0485cd30de6a97bc0218629177191c5ea4cce324f864f5281e' and
             derivation['selected_image_bytes']==NATIVE_LIMITS['image_bytes'] and derivation['unchanged_input_bytes']==NATIVE_LIMITS['link_bytes'] and derivation['unchanged_stack_bytes']==NATIVE_LIMITS['stack_bytes'],'entire original image-size source inverse')
        need(report['compiler_sha256']==tools['tool_pins']['compiler']['sha256'] and report['linker_sha256']==tools['tool_pins']['linker']['sha256']==derivation['selected_linker_sha256'] and report['manifest_sha256']==manifest_pin['sha256'] and
             report['stack_inspector_sha256']==tools['builder_pins']['tools/stack_budget/inspect_stack.py']['sha256'] and report['module_dependencies']==partition['module_dependencies'],'whole compiler/linker/manifest/stack/dependency identities')
        stack=report['stack'];need(stack['reserved_helper_and_startup_bytes']==4096 and stack['required_stack_bytes']==stack['maximum_path_bytes']+4096 and 0<=stack['maximum_path_bytes']<=NATIVE_LIMITS['stack_path_bytes'] and stack['required_stack_bytes']<=NATIVE_LIMITS['stack_bytes'],'all complete original stack gates')
        names=[u['name'] for u in report['units']]
        need(names==['rng03']+['class_index_nd3618_'+str(i).zfill(2) for i in range(29)]+['owners'],'exact original dense unit order')
        required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr','toolchain/stack-module-compiler','toolchain/stack-linker-session'}
        for name in names:required.update(name+suffix for suffix in ('.hepta','.o','.stderr'))
        actual=inventory(directory,True)
        need(len(actual)==len(products)==100 and set(actual)==required and actual==products,'all100 complete actual bytes and original modes')
        get(directory/'heptatorch',NATIVE);get(directory/'runtime.hepta',SOURCE);get(directory/'manifest.json',manifest_pin)
        for name,filename in (('compiler','stack-module-compiler'),('linker','stack-linker-session')):get(directory/'toolchain'/filename,tools['tool_pins'][name])
        expected_inputs={args['--'+name]:tools['tool_pins'][name] for name in ('compiler','linker')}
        for name in ('tools/current_runtime/linker_image16_v1/native-lock.json','tools/current_runtime/linker_image16_v1/portable.py','tools/current_runtime/linker_input32_v1/portable.py','tools/stack_budget/inspect_stack.py'):expected_inputs[str(builder/name)]=tools['builder_pins'][name]
        expected_inputs[str(partition_dir/'manifest.json')]=manifest_pin;expected_inputs[str(partition_dir/'runtime.hepta')]=SOURCE
        for unit,receipt in zip(report['units'],report['processes'][:-1],strict=True):
            name=unit['name'];need(unit['compiler_exit']==unit['compiler_stderr_bytes']==0 and receipt['name']==name,'every original compiler result')
            process(receipt);source_pin=pin(get(directory/(name+'.hepta')));object_pin=pin(get(directory/(name+'.o')))
            need(unit['source_sha256']==source_pin['sha256'] and dict(bytes=unit['object_bytes'],sha256=unit['object_sha256'])==object_pin,'whole compile input and output')
            for channel,want in (('input',source_pin),('stdout',object_pin),('stderr',pin(get(directory/(name+'.stderr'))))):need(dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256'])==want,'complete compiler streams')
            expected_inputs[str(partition_dir/'units'/(name+'.hepta'))]=pin(get(partition_dir/'units'/(name+'.hepta'),source_pin))
        link=report['processes'][-1];need(link['name']=='link','final original linker');process(link)
        for channel,name in (('input','link.request.bin'),('stdout','heptatorch'),('stderr','link.stderr')):get(directory/name,dict(bytes=link[channel+'_bytes'],sha256=link[channel+'_sha256']))
        need(report['inputs']==expected_inputs,'every independently reconstructed native input')
        for path,want in expected_inputs.items():get(Path(path),want)
        inventories[label]=actual
    need(inventories['native-first']==inventories['native-second'],'complete two fresh product inventories agree')
    sampler=root/'sampler-repository';rpath=sampler/'tools/ci/common2699_original_groups_v1/resource.py';spath=sampler/'tests/current_runtime_process.py'
    need(get(rpath,RESOURCE,0o644)==get(package/'native-basis-resource.py',RESOURCE) and get(spath,SUPERVISOR,0o644)==get(Path(args['--supervisor']),SUPERVISOR),'complete unchanged original sampler/supervisor copies')
    R=load(rpath,'weighted96_actual_original_resource_reader');need(R.ROOT==sampler and R.ORIGINAL==spath,'whole original sampler path relocation')
    expected_outer=dict(expected_base);expected_outer[str(rpath)]=RESOURCE;expected_outer[str(spath)]=SUPERVISOR
    need(obj(root/'complete-inputs.json')==expected_outer and len(expected_outer)==outer['complete_input_count']==96,'all96 independently reconstructed resource inputs')
    need(obj(root/'native-request.json')==dict(argv=argv,cwd=str(sampler),timeout_seconds=3600),'whole original3600 outer request')
    process(outer['process'],root/'control',3600,argv)
    start=obj(root/'resource-start.json');sampled=obj(root/'control/resource-report.json',outer['resource_report'])
    need(start['profile']==sampled['profile']==LIMITS and R.violation(start['actual'],LIMITS,startup=True) is None and
         all(R.violation(v,LIMITS) is None for v in (sampled['initial'],sampled['final'],outer['final_resource'])) and
         sampled['final_resource_violation'] is None and sampled['actual_process_resource_violation'] is None and sampled['numerical_qualification_granted'] is False and
         sampled['sample_count']==outer['sample_count']==59,'all actual current observations and original budgets')
    need(sampled['minima']['disk_free_bytes']>=LIMITS['disk_reserve_bytes'] and sampled['minima']['memory_available_bytes']>=LIMITS['memory_reserve_bytes'] and max(sampled['peaks']['group_logical_bytes'],sampled['peaks']['group_allocated_bytes'])<LIMITS['stop_before_group_bytes'],'all original sampled minima/maxima')
    derived,inverse=R.derived_process();need(get(root/'control/complete-process-derived.py')==derived and obj(root/'control/complete-process-inverse.json')==inverse==sampled['complete_original_process_inverse'] and
         inverse['complete_original_file_inverse'] and inverse['original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged'],'whole original process resource insertion inverse')
    for label,expected in inventories.items():need(inventory(build/label,True)==expected,'complete final native product reread')
    need(inventory(partition_dir)==partition_inventory,'complete final partition reread')
    for path,want in list(ledger.items()):get(Path(path),want,modes[path])
    return dict(schema='heptatorch.class-index-spatial.public192-complete-image-admission.v1',status='PASS_COMPLETE_CURRENT_IMAGE_SOURCE_BUILD_AND_RESOURCE_ADMISSION',
        source=SOURCE,native=NATIVE,pair=PAIR,functions=3618,units_per_build=31,products_per_build=100,resource_samples=59,
        paired_inputs=expected_pair,resource_inputs=expected_outer,inputs=ledger,input_modes=modes,complete_source_proof=proof,
        complete_parent_replay=True,all_source_negative_controls=controls,all_original_parent_negative_controls=parent_controls,all_six_phase_terminals=phase_records,all_original_spatial_negative_controls=spatial_controls,whole_original_process_inverse=inverse,
        every_product_reread=True,original_resource_limits=LIMITS,original_native_limits=NATIVE_LIMITS,
        native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification_granted=False,
        original_fourteen_field_Owner_qualification=False,full_PyTorch_rewrite_complete=False)
