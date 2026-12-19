"""Read the complete spatial3613 source, both fresh builds and unchanged resource records."""
import hashlib,importlib.util,json,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
COMMON={"bytes":11825347,"sha256":"35f957734d1597250b3a448ad442916084d1e016c1b947364cd230138793ab06"}
SOURCE={"bytes":11877133,"sha256":"24e1539a478c9a4c5409392c2e0bd775bb5532cb352d20193488f7ff9d4d3de3"}
ND_PARENT={"bytes":11667462,"sha256":"1a4f15c7c51bbdafbb85e34513c2f68e99bf1b2f2cc927543079d4ec36f6f682"}
NATIVE={"bytes":13447168,"sha256":"57d0ac5576d3826a56d928a10256dffa767d20473d5e534531c4663c04532ac5"}
PAIR={"bytes":119595,"sha256":"911768b2174f03498a0f67b51f268e89ff859d91f806ba263ac8ca70f6ccb4e1"}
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
    need(type(value) is dict,'complete original SDK object')
    if 'status' in value:
        need(set(value)=={'status','value'} and value['status']=='fulfilled' and type(value['value']) is dict,'one complete fulfilled transport envelope')
        value=value['value']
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
    authority=sdk(obj(HERE/'image-authority-sdk.json'));streams=sdk(obj(HERE/'image-complete-streams-sdk.json'));tail=sdk(obj(HERE/'image-stream-tail-sdk.json'))
    need(authority['job_id']==streams['job_id']==tail['job_id']=='1a28bba9a50-774e-69d7' and authority['state']=='succeeded' and authority['exit_code']==0 and
         all(authority[k] is True for k in ('output_complete','output_durable','terminal_publication_confirmed')) and not authority['timed_out'] and not authority['cancelled'],'actual new current-image authority')
    for channel,count,whole_sha in (('stdout',16796,'9ae4386247f48e070b55cb8dd549981a662423c026c0d85019dce8f844587446'),('stderr',0,'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855')):
        r=streams[channel];t=tail[channel];first=bytes.fromhex(r['bytes_hex']);last=bytes.fromhex(t['bytes_hex'])
        need(r['offset']==0 and r['next_offset']==r['size']==len(first) and r['eof'] is True and first==r['text'].encode(),'complete first original stream snapshot')
        need(t['offset']==r['next_offset'] and t['next_offset']==t['size']==count and t['eof'] is True and len(last)==count-t['offset'] and last==t['text'].encode(),'contiguous final original stream EOF')
        need(pin(first+last)==dict(bytes=count,sha256=whole_sha),'entire two-read original stream bytes')
        need(authority['log_bytes'][channel]==dict(seen=count,stored=count) and authority['log_synced'][channel] is True and authority['log_truncated'][channel] is False and authority['log_errors'][channel] is None,'complete durable original streams')
    old_source=Path(lock['standalone_source'])
    old_manifest_raw=get(old_source/'source-manifest.json',lock['original_source_manifest'])
    need(old_manifest_raw==get(HERE/'basis-logmath3618/source-manifest.json'),'entire original standalone source manifest')
    old_manifest=json.loads(old_manifest_raw);need(len(old_manifest['files'])==267,'all original standalone sources')
    for name,want in old_manifest['files'].items():get(old_source/name,want,0o644)
    need(get(old_source/'image_admission.py')==get(HERE/'basis-logmath3618/image_admission.py') and
         get(old_source/'public_image_prefix.py')==get(HERE/'basis-logmath3618/public_image_prefix.py'),'complete original reader bodies')
    prior=load(old_source/'image_admission.py','common3675_entire_standalone3618_image_reader')
    prior_admission=prior.admit(Path(lock['standalone_build']))
    need(prior_admission['status']=='PASS_COMPLETE_CURRENT_IMAGE_SOURCE_BUILD_AND_RESOURCE_ADMISSION' and
         prior_admission['functions']==3618 and not prior_admission['numerical_qualification_granted'],
         'all original source/build/resource gates reexecuted without numerical qualification transfer')
    prefix=load(HERE/'public_image_prefix.py','weighted96_complete_current_public_image_prefix')
    outer,pair,proof,product_maps,current_proof,current_admission=prefix.admit(root,get)
    need(outer['source']==pair['source']==SOURCE and outer['native']==pair['native']==NATIVE and pin(get(root/'build/report.json'))==PAIR,'exact new combined image')
    package=Path(lock['package']);local=HERE/'common-core3675';build=root/'build'
    current_manifest_raw=get(package/'native-source-manifest.json',{'bytes':73023,'sha256':'52c2653f9a0b229ffa70a743cb84e9cd812085bd5c0c6b2ba1c3852761bd5a10'})
    need(current_manifest_raw==get(HERE/'current-cold-source-manifest.json'),'entire frozen current364 production manifest')
    current_manifest=json.loads(current_manifest_raw)
    need(current_manifest['source']==SOURCE and current_manifest['functions']==3692 and len(current_manifest['files'])==363,'all364 current complete production inputs')
    expected_base={str(package/'native-source-manifest.json'):pin(current_manifest_raw)}
    actual_names={p.relative_to(package).as_posix() for p in package.rglob('*') if p.is_file()}
    need(actual_names==set(current_manifest['files'])|{'native-source-manifest.json'},'entire current production membership')
    for name,wanted in current_manifest['files'].items():
        relative=Path(name);need(not relative.is_absolute() and '..' not in relative.parts,'complete ordinary current production path')
        get(package/relative,wanted,0o644);expected_base[str(package/relative)]=wanted
    legacy_package=package/'source-package/basis-core3692/basis-core3675'
    manifest=obj(legacy_package/'native-source-manifest.json')
    need(get(legacy_package/'native-source-manifest.json')==get(local/'native-source-manifest.json') and len(manifest['files'])==86,'entire original87-file common production manifest')
    for name,wanted in manifest['files'].items():
        need(get(legacy_package/name,wanted,0o644)==get(local/name,wanted),'every whole original common production source')
    argv=outer['process']['argv'];need(argv[:5]==[sys.executable,'-I','-S','-B',str(package/'build.py')],'whole actual outer build command')
    need(len(argv[5:])==12 and len(set(argv[5::2]))==6,'all actual common outer options')
    args=dict(zip(argv[5::2],argv[6::2],strict=True))
    need(set(args)=={'--parent','--builder','--compiler','--linker','--supervisor','--output'} and args['--output']==str(build),'complete actual outer argument population')
    G=load(legacy_package/'compose.py','common3692_entire_original3675_composer');producer=G.source_inputs()
    need({k:pin(v) for k,v in producer.items()}==proof['inputs'] and len(producer)==78,'all78 complete original common source inputs')
    parent_path=Path(args['--parent']);get(parent_path,G.PARENT)
    source,reproof=G.compose(parent_path)
    need(pin(source)==COMMON and get(build/'source/previous-core3692/common3675/aggregate.hepta',COMMON)==source and reproof==proof,'whole original common source and complete proof reexecuted')
    source_helper=load(HERE/'common_source_admission.py','common3692_complete_fresh_source_reader')
    need(source_helper.validate(current_proof)==proof and source_helper.SOURCE==SOURCE and source_helper.COMMON==COMMON,'whole new691935 proof and all inherited common conditions')
    need(obj(build/'complete-source-admission.json',{'bytes':67539,'sha256':'4faf67ffa7af2cc05417ca2a09f8d682f8d72b23ccb1776d8614f8c7583a4272'})==current_admission,'entire actual fresh source admission report')
    need(len(reproof['all_ten_whole_source_inverses'])==10 and all(r['complete_byte_inverse'] for r in reproof['all_ten_whole_source_inverses']),'all ten complete source inverses')
    controls=reproof['negative_controls'];parent_controls=reproof['complete_original_core_source_proof']['negative_controls']
    spatial_controls=reproof['complete_corrected_ND_source_proof']['complete_original_ND_negative_controls']
    corrected_controls=reproof['complete_corrected_ND_negative_controls']
    need(len(controls)==3 and len(parent_controls)==5 and len(spatial_controls)==19 and len(corrected_controls)==16 and
         all(r['status']=='REJECTED' for r in controls+parent_controls+spatial_controls+corrected_controls),'all complete original and current source controls')
    expected_base[str(parent_path)]=G.PARENT
    del source,producer
    tools=obj(package/'native-builder-lock.json');need(len(tools['builder_pins'])==8 and set(tools['tool_pins'])=={'compiler','linker'},'all original native builders and tools')
    get(Path(args['--supervisor']),SUPERVISOR);expected_base[args['--supervisor']]=SUPERVISOR
    for name,wanted in tools['tool_pins'].items():get(Path(args['--'+name]),wanted);expected_base[args['--'+name]]=wanted
    builder_source=Path(args['--builder']);builder=build/'builder'
    for name,wanted in tools['builder_pins'].items():
        need(get(builder_source/name,wanted)==get(builder/name,wanted,0o644),'whole independent builder copy')
        expected_base[str(builder_source/name)]=wanted
    expected_pair=dict(expected_base)
    for name,wanted in tools['builder_pins'].items():expected_pair[str(builder/name)]=wanted
    source_outputs={
        'aggregate.hepta':SOURCE,'source-admission.json':source_helper.PROOF,
        'previous-core3692/aggregate.hepta':source_helper.PREVIOUS,
        'previous-core3692/source-admission.json':source_helper.PREVIOUS_PROOF,
        'previous-core3692/common3675/aggregate.hepta':COMMON,
        'previous-core3692/common3675/source-admission.json':source_helper.COMMON_PROOF,
        'previous-core3692/mse3619/aggregate.hepta':source_helper.ANCESTORS['mse3619']['source'],
        'previous-core3692/mse3619/source-admission.json':source_helper.MSE_OLD_PROOF,
        'previous-core3692/l1_3602/aggregate.hepta':source_helper.ANCESTORS['l1']['source'],
        'previous-core3692/l1_3602/source-admission.json':pin(source_helper.encode(current_proof['complete_previous_core_source_proof']['complete_L1_source_proof'])),
        'mse3619-v5/aggregate.hepta':source_helper.MSE,
        'mse3619-v5/source-admission.json':source_helper.MSE_PROOF}
    need(len(source_outputs)==12,'all actual fresh source and five parent source/proof pairs')
    for relative,wanted in source_outputs.items():
        path=build/'source'/relative;get(path,wanted);expected_pair[str(path)]=wanted
    need(pair['inputs']==expected_pair and len(expected_pair)==387,'all387 independently reconstructed current paired inputs')
    for p,wanted in expected_pair.items():get(Path(p),wanted)
    # Full products, original processes and sampled resource predicates follow below.
    part=builder/'tools/current_runtime/integrated_is_set_to1317_v1';partition_dir=build/'partition'
    partition=obj(partition_dir/'partition.json')
    need(partition['schema']=='heptatorch.complete-runtime-partition.v1' and partition['status']=='SOURCE_CHECKED_NATIVE_NOT_RUN' and partition['source_sha256']==SOURCE['sha256'] and
         partition['functions']==partition['complete_core_bodies_matched']==3692 and partition['units_planned']==32 and not partition['compiler_executed'] and not partition['runtime_executed'],'whole current source partition')
    part_inputs={str(build/'source/aggregate.hepta'):SOURCE['sha256']}
    for name in ('rng03.hepta','owners.hepta'):part_inputs[str(part/name)]=pin(get(part/name))['sha256']
    original_part=legacy_package/'basis-core3670/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1'
    for name in ('build_portable.py','partition_portable.py'):part_inputs[str(original_part/name)]=pin(get(original_part/name))['sha256']
    for name in ('partition.py','partition-inverse.json'):part_inputs[str(legacy_package/'basis-core3670'/name)]=pin(get(legacy_package/'basis-core3670'/name))['sha256']
    need(partition['inputs']==part_inputs,'all and only complete current partition inputs')
    capacity=partition['partition_capacity'];C=load(legacy_package/'basis-core3670/partition.py','common3675_complete_partition_inverse')
    derived_partition,partition_inverse=C.derive(get(original_part/'partition_portable.py'))
    need(partition_inverse==obj(legacy_package/'basis-core3670/partition-inverse.json')==capacity['partition_derivation'] and
         partition_inverse['complete_original_file_inverse'] and partition_inverse['all_original_limits_preserved'] and
         partition_inverse['original_outer_source_manifest_body_ABI_DAG_and_unit_checks_preserved'] and
         partition_inverse['linker_patch_capacity_unchanged']==32768,'whole original partition-file inverse')
    need(capacity['status']=='PASS_SOURCE_ONLY' and capacity['source']==SOURCE and capacity['functions']==3692 and capacity['units']==32 and
         capacity['global_patch_capacity']==32768 and capacity['external_call_sites']==32326 and
         all(capacity[k] for k in ('complete_original_partition_source_inverse','all_original_unit_limits_preserved','whole_aggregate_bytes_unchanged',
                                  'all_complete_function_bodies_unchanged','original_topological_order_unchanged','unchanged_support_sources')) and
         all(capacity[k] is False for k in ('compiler_executed','linker_executed','native_executed','numerical_qualification_granted')),
         'unchanged full source and original global patch capacity')
    dense=load(original_part/'build_portable.py','common3675_complete_original_dense_reader')
    parsed=dense.parse_source(get(build/'source/aggregate.hepta',SOURCE));support=dense.parse_source(get(part/'rng03.hepta'),unit=True)
    manifest_units=obj(partition_dir/'manifest.json')['units'];need(len(manifest_units)==32,'entire physical partition unit population')
    seen=set();active=set();ordered=[];external=set(support['exports'])
    def visit(name):
        if name in external:return
        need(name in parsed['definitions'] and name not in active,'whole original acyclic source order')
        if name in seen:return
        active.add(name)
        for target in sorted(parsed['calls'][name]):visit(target)
        active.remove(name);seen.add(name);ordered.append(name)
    for name in parsed['definitions']:visit(name)
    covered=[];external_calls=0;unit_census=[]
    for index,unit in enumerate(manifest_units):
        path=Path(unit['path']);need(not path.is_absolute() and '..' not in path.parts,'ordinary exact partition unit path')
        raw=get(partition_dir/path);need(pin(raw)['sha256']==unit['sha256'],'complete unit manifest identity')
        value=dense.parse_source(raw,unit=True)
        calls=sum(target.decode() in value['imports'] for target in dense.CALL.findall(raw));external_calls+=calls
        if index in (0,len(manifest_units)-1):
            wanted='rng03' if index==0 else 'owners';need(unit['name']==wanted and raw==get(part/(wanted+'.hepta')),'complete original support source unchanged')
        else:
            for name,body in value['definitions'].items():
                need(body==parsed['definitions'][name],'entire current physical function body');covered.append(name)
        unit_census.append(dict(name=unit['name'],bytes=len(raw),sha256=pin(raw)['sha256'],functions=value['functions'],signatures=len(value['signatures']),blocks=value['blocks'],instructions=value['instructions'],external_calls=calls))
    need(covered==ordered and len(covered)==len(set(covered))==3692 and external_calls==capacity['external_call_sites'] and
         unit_census==capacity['source_units'] and capacity['original_unit_limits']==dense.LIMITS,
         'all original unit limits, topological order and every external call independently recounted')
    del parsed,support
    manifest_pin=pin(get(partition_dir/'manifest.json'));need(manifest_pin['sha256']==partition['manifest_sha256'],'whole partition manifest')
    get(partition_dir/'runtime.hepta',SOURCE);partition_inventory=inventory(partition_dir)
    phases=[('source',package/'source-package/compose.py',['--parent',args['--parent'],'--output',build/'source']),
        ('partition',legacy_package/'basis-core3670/partition.py',['--runtime',build/'source/aggregate.hepta','--rng',part/'rng03.hepta','--owners',part/'owners.hepta','--name','combined-core-public3692-rank','--prefix','combinedcore3692rank','--output',partition_dir])]
    for label in ('native-first','native-second'):phases.append((label,builder/'tools/current_runtime/linker_image16_v1/portable.py',['--manifest',partition_dir/'manifest.json','--source-root',partition_dir,'--compiler',args['--compiler'],'--linker',args['--linker'],'--output',build/label]))
    need([p['phase'] for p in pair['processes']]==[p[0] for p in phases],'all four complete actual common source/partition/build stages')
    phase_records={}
    for recorded,(label,script,words) in zip(pair['processes'],phases,strict=True):
        command=[sys.executable,'-I','-S','-B',str(script),*map(str,words)];logs=build/'processes'/label
        need(obj(logs/'request.json')==dict(argv=command,cwd=str(build),timeout_seconds=1200),'entire actual source/build phase request')
        process(recorded['terminal'],logs,1200,command);phase_records[label]=pin(get(logs/'terminal.json'))
    inventories={}
    for label,products in zip(('native-first','native-second'),product_maps,strict=True):
        directory=build/label;record=pair['builds'][label];report=obj(directory/'build.json',record['report'])
        need(report['schema']=='heptatorch.complete-runtime-build.v1' and report['profile']=='combined-core-public3692-rank' and report['complete_core_bodies_matched']==3692 and report['native_bytes']==NATIVE['bytes'] and report['link_exit']==0,'complete current native build schema/profile')
        need(report['limits']==NATIVE_LIMITS and report['units_planned']==len(report['units'])==32 and len(report['processes'])==33,'all original native limits and actual32 compile units')
        need(all(report[k] is False for k in ('full_pytorch_rewrite_complete','historical_runtime_executed','result_executable_executed','runtime_qualified','torch_executed')),'build-only scope is not numerical qualification')
        derivation=report['linker_image16_derivation']
        need(derivation['complete_original_source_inverse'] and derivation['all_original_compiler_object_module_stack_abi_and_process_predicates_preserved'] and derivation['new_image_size_check_tightens_old_outer_input_size_check'] and
             derivation['original_sha256']=='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e' and derivation['derived_sha256']=='f0511f74fb857c0485cd30de6a97bc0218629177191c5ea4cce324f864f5281e' and
             derivation['selected_image_bytes']==NATIVE_LIMITS['image_bytes'] and derivation['unchanged_input_bytes']==NATIVE_LIMITS['link_bytes'] and derivation['unchanged_stack_bytes']==NATIVE_LIMITS['stack_bytes'],'entire original image-size source inverse')
        need(report['compiler_sha256']==tools['tool_pins']['compiler']['sha256'] and report['linker_sha256']==tools['tool_pins']['linker']['sha256']==derivation['selected_linker_sha256'] and report['manifest_sha256']==manifest_pin['sha256'] and
             report['stack_inspector_sha256']==tools['builder_pins']['tools/stack_budget/inspect_stack.py']['sha256'] and report['module_dependencies']==partition['module_dependencies'],'whole compiler/linker/manifest/stack/dependency identities')
        stack=report['stack'];need(stack['reserved_helper_and_startup_bytes']==4096 and stack['required_stack_bytes']==stack['maximum_path_bytes']+4096 and 0<=stack['maximum_path_bytes']<=NATIVE_LIMITS['stack_path_bytes'] and stack['required_stack_bytes']<=NATIVE_LIMITS['stack_bytes'],'all complete original stack gates')
        names=[u['name'] for u in report['units']]
        need(names==['rng03']+['combinedcore3692rank_'+str(i).zfill(2) for i in range(30)]+['owners'],'exact original dense unit order')
        required={'heptatorch','runtime.hepta','manifest.json','link.request.bin','link.stderr','toolchain/stack-module-compiler','toolchain/stack-linker-session'}
        for name in names:required.update(name+suffix for suffix in ('.hepta','.o','.stderr'))
        actual=inventory(directory,True)
        need(len(actual)==len(products)==103 and set(actual)==required and actual==products,'all103 complete actual bytes and original modes')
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
    need(obj(root/'complete-inputs.json')==expected_outer and len(expected_outer)==outer['complete_input_count']==369,'all369 independently reconstructed current resource inputs')
    need(obj(root/'native-request.json')==dict(argv=argv,cwd=str(sampler),timeout_seconds=3600),'whole original3600 outer request')
    process(outer['process'],root/'control',3600,argv)
    start=obj(root/'resource-start.json');sampled=obj(root/'control/resource-report.json',outer['resource_report'])
    need(start['profile']==sampled['profile']==LIMITS and R.violation(start['actual'],LIMITS,startup=True) is None and
         all(R.violation(v,LIMITS) is None for v in (sampled['initial'],sampled['final'],outer['final_resource'])) and
         sampled['final_resource_violation'] is None and sampled['actual_process_resource_violation'] is None and sampled['numerical_qualification_granted'] is False and
         sampled['sample_count']==outer['sample_count']==125,'all actual current observations and original budgets')
    need(sampled['minima']['disk_free_bytes']>=LIMITS['disk_reserve_bytes'] and sampled['minima']['memory_available_bytes']>=LIMITS['memory_reserve_bytes'] and max(sampled['peaks']['group_logical_bytes'],sampled['peaks']['group_allocated_bytes'])<LIMITS['stop_before_group_bytes'],'all original sampled minima/maxima')
    derived,inverse=R.derived_process();need(get(root/'control/complete-process-derived.py')==derived and obj(root/'control/complete-process-inverse.json')==inverse==sampled['complete_original_process_inverse'] and
         inverse['complete_original_file_inverse'] and inverse['original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged'],'whole original process resource insertion inverse')
    for label,expected in inventories.items():need(inventory(build/label,True)==expected,'complete final native product reread')
    need(inventory(partition_dir)==partition_inventory,'complete final partition reread')
    for path,want in list(ledger.items()):get(Path(path),want,modes[path])
    return dict(schema='heptatorch.class-index-spatial.public192-complete-image-admission.v1',status='PASS_COMPLETE_CURRENT_IMAGE_SOURCE_BUILD_AND_RESOURCE_ADMISSION',
        source=SOURCE,native=NATIVE,pair=PAIR,functions=3692,units_per_build=32,products_per_build=103,resource_samples=125,
        paired_inputs=expected_pair,resource_inputs=expected_outer,inputs=ledger,input_modes=modes,complete_source_proof=current_proof,complete_original_common3675_source_proof=proof,complete_fresh_source_admission=current_admission,
        complete_parent_replay=True,complete_standalone3618_baseline_admission=prior_admission,all_corrected_ND_negative_controls=corrected_controls,all_source_negative_controls=controls,all_original_parent_negative_controls=parent_controls,all_four_phase_terminals=phase_records,all_original_spatial_negative_controls=spatial_controls,whole_original_process_inverse=inverse,
        every_product_reread=True,original_resource_limits=LIMITS,original_native_limits=NATIVE_LIMITS,
        native_executed=False,Torch_executed=False,process_memory_accessed=False,numerical_qualification_granted=False,
        original_fourteen_field_Owner_qualification=False,full_PyTorch_rewrite_complete=False)
