"""Read-only source/cold/machine admission, before the unchanged API112 loop."""
import struct,types,zlib

CI_CONTROLLER_PINS={'cold': {'bytes': 21946, 'sha256': '4a03517c20194dbd30c8f477612d9694a2ec2b0fe8ec8b57023465731d5e239e'}, 'machine': {'bytes': 42267, 'sha256': '4607e6e45b014c73756851477aee455f70f779551f3cdd1bd28ded7c400146e4'}}
CI_PROFILE_PIN={'bytes': 21730, 'sha256': '40d0d5457f756fedeae1348da60aaf5a3ad358efbe83f51657c5e11eef5a743e'}


CAPACITY_HELPER_PIN={'bytes': 12004, 'sha256': '721af7eb9eb7165f8ff432ea53dba763ebde27b13258935dcad15b0ff4364dcf'}
CAPACITY_DRIVER_PIN={'bytes':94549,'sha256':'a2f5975440cd3aee0353f402c3135cd8ecdd9dd0ec616d8a4b551e5e3645cf51'}
def api_capacity_declaration(observe,package,run,head,outer):
    row=outer['input_files'][0];path=Path(row['path']);repository=path.parents[2]
    need(path==repository/'tools/current_runtime/current110_capacity_ci.py'
         and api_ident({k:row[k]for k in('path','bytes','sha256')})==CAPACITY_DRIVER_PIN
         and row['commit_path']=='tools/current_runtime/current110_capacity_ci.py'
         and row['whole_commit_blob_equal']is True,'fixed actual capacity controller and checkout')
    need(Path(package)==run/'capacity-prepare/result/package','explicit private candidate package')
    helper,raw=observe(repository/'tools/current_runtime/current110_capacity_apps/TRANSITION.py')
    need(api_ident(helper)==pin(raw)==CAPACITY_HELPER_PIN,'whole fixed capacity transition helper')
    manifest,mraw=observe(repository/'tests/current110_capacity/ASSETS.json')
    need(api_ident(manifest)==pin(mraw)=={'bytes':12397,'sha256':'16b4e130f26d8da7bb073e2396da103edfefbd4ec3c3abfab0c1813ee181d6ca'},'complete original57 manifest')
    return dict(schema='heptatorch.current110.capacity-application-transition.v2',repository=str(repository),ci_root=str(run),head=head,
                helper=helper,driver={k:row[k]for k in('path','bytes','sha256')},asset_manifest=manifest)

def api_capacity_source(read,lock,actual):
    t=lock.get('capacity_transition');need(type(t)is dict and set(t)=={'schema','repository','ci_root','head','helper','driver','asset_manifest'},'complete explicit source transformation required')
    need(t['helper']==dict(path=str(Path(t['repository'])/'tools/current_runtime/current110_capacity_apps/TRANSITION.py'),**CAPACITY_HELPER_PIN),'fixed helper role')
    raw=read(t['helper']);need(pin(raw)==CAPACITY_HELPER_PIN,'complete source transition code')
    H=types.ModuleType('_capacity_exact_application_source_relation');H.__file__=t['helper']['path']
    exec(compile(raw,H.__file__,'exec',dont_inherit=True,optimize=0),H.__dict__)
    fact=H.verify(read,lock,actual)
    need(fact['status']=='PASS_COMPLETE_SOURCE_TRANSFORMATION_AND_ACTUAL_ENDPOINT'and fact['candidate_native']==actual['native']
         and fact['all110_source_bytes_recomputed']is True and fact['changed_files']==3 and fact['unchanged_files']==107
         and fact['all4470_ABI_exports_DAG_callee_sets_preserved']is True and fact['protected_functions']==10,'whole original to candidate relationship')
    import gc
    gc.collect()
    return fact

def api_ident(row):
    need(type(row)is dict and set(row)=={'path','bytes','sha256'} and type(row['bytes'])is int and row['bytes']>=0,'exact physical evidence row')
    need(type(row['path'])is str and Path(row['path']).is_absolute()and '..'not in Path(row['path']).parts,'ordinary absolute evidence path')
    need(type(row['sha256'])is str and len(row['sha256'])==64 and all(c in '0123456789abcdef'for c in row['sha256']),'full lowercase SHA256')
    return {k:row[k]for k in ('bytes','sha256')}

CI_FIXED_COMMON={'counts': {'functions': 4470, 'blocks': 44443, 'instructions': 210257, 'external_calls': 26562, 'unit_count': 64}, 'limits': {'blocks': 2560, 'blocks_per_function': 256, 'functions': 256, 'image_bytes': 16777216, 'instructions': 8192, 'link_bytes': 33554432, 'object_bytes': 1048576, 'objects': 64, 'parameters': 16, 'results': 3, 'source_bytes': 1048576, 'stack_bytes': 8388608, 'stack_path_bytes': 8384512, 'stack_reserve_bytes': 4096}, 'required_functions': {'gradient_get_public': {'bytes': 9749, 'sha256': 'b914dc529b59f5136609c2be27e534ac6b9928cbd472c5840eabad9db768e368'}, 'normalization_cast_capture_r46_v1': {'bytes': 16149, 'sha256': '5ec910daf06a56ea67dce47bd178d3c81cac6af582a0160f13df014491aa77c8'}, 'r45_leaf_view_route': {'bytes': 7316, 'sha256': 'e1bee2b8bc490fe6d487c6eb1fd68be15371089caccdd73402d6e01e1517ce3e'}, 'rankn_cast_ad_view_backward_r46_v1': {'bytes': 4907, 'sha256': 'c0bc7adce6a4f8dbe4dea03d79d43f754a4a230b755bd86dc136cd2e2c51c80f'}, 'rankn_logical_not_common_tensor': {'bytes': 7106, 'sha256': '46fa4c1ba045bb5f69fb269854b00254e0a48799a80047bd95923e3fbda7ca4e'}, 'rankn_logical_not_fill': {'bytes': 3234, 'sha256': '96cca2fd7ebac8406e2d65bdd89f6615e1ec474b4123685d7bc7d287de8d926b'}, 'rankn_logical_not_value': {'bytes': 1855, 'sha256': 'faf4749d2a368a17ad8265835b13e6e0c4057d802294a4d600ce61ccaaa473e7'}, 'retained_enable': {'bytes': 15243, 'sha256': '6dab5053513c629ad63cd2a9f957cae47a2702ce7db9d5cc04bd74aa93c0a4c5'}, 'retainedlayout_leaf_valid': {'bytes': 4082, 'sha256': 'fae8a734ae5a76039e89b446400ef94833216472e0a403a3a6f67bfca801183e'}, 'scanad3845_basic': {'bytes': 28259, 'sha256': '55e0aaeaa5148f536dfa30d3dbf5ca469db8e4af19bc3ccda3d6297e992e0501'}}}

def api_tool_json(raw):
    value=parse(raw)
    if 'content'in value:
        need(not value.get('isError',False),'successful original MCP result')
        text=[x['text']for x in value['content']if x['type']=='text']
        need(len(text)==1,'one original structured result');value=parse(text[0])
    return value

def api_stream(row):
    raw=bytes.fromhex(row['bytes_hex'])
    need(row['offset']==0 and row['eof']is True and row['next_offset']==row['size']==len(raw)and row['text'].encode()==raw,'entire original stream with EOF')
    return raw

def api_actual_declaration(actual):
    need(type(actual)is dict and set(actual)=={'source_index','source_report','cold_report','build','products','native','machine_report','machine_proof','cold','machine'},'complete genuine CI admission declaration')
    for name in ('source_index','source_report','cold_report','build','products','native','machine_report'):
        api_ident(actual[name])
    proof=actual['machine_proof']
    need(type(proof)is dict and set(proof)=={'compressed','decoded'},'both complete machine proof identities')
    api_ident(proof['compressed'])
    need(type(proof['decoded'])is dict and set(proof['decoded'])=={'bytes','sha256'},'whole decoded machine proof identity')
    api_ident(dict(path=proof['compressed']['path'],**proof['decoded']))
    need(0<proof['decoded']['bytes']<=(64<<20),'original machine proof remains bounded')
    for kind in ('cold','machine'):
        evidence=actual[kind]
        need(type(evidence)is dict and set(evidence)=={'head','outer_report','observed_limits','child','start','controller','request','stdout','stderr'},'complete actual CI '+kind+' execution')
        need(type(evidence['head'])is str and len(evidence['head'])==40 and all(c in '0123456789abcdef'for c in evidence['head']),'exact CI checkout commit')
        for name in ('outer_report','observed_limits','child','start','controller','request','stdout','stderr'):api_ident(evidence[name])

def api_execution(take,evidence,kind,repository):
    outer=parse(take(evidence['outer_report']));limits=parse(take(evidence['observed_limits']));child=parse(take(evidence['child']));start=parse(take(evidence['start']))
    controller=take(evidence['controller']);request=parse(take(evidence['request']))
    out=take(evidence['stdout']);err=take(evidence['stderr'])
    stage='capacity-native'if kind=='cold'else'capacity-machine';root=Path(evidence['outer_report']['path']).parent
    need(root.name==stage and evidence['outer_report']['path']==str(root/'REPORT.json'),'one explicit CI stage root')
    for key,name in [('observed_limits','OBSERVED_LIMITS.json'),('child','CHILD.json'),('start','START.json'),('stdout','child.stdout'),('stderr','child.stderr')]:
        need(evidence[key]['path']==str(root/name),'exact CI evidence location '+key)
    need(evidence['request']['path']==str(root/'result/REQUEST.json'),'actual stage request location')
    expected_status='PASS_FRESH_CAPACITY_NATIVE65_BUILD_ONLY'if kind=='cold'else'PASS_COMPLETE_CAPACITY_MACHINE64_ONLY'
    need(outer['schema']==start['schema']=='heptatorch.current110.capacity-ci-stage.v2'and outer['stage']==start['stage']==stage and outer['head']==start['head']==evidence['head'],'same explicit CI invocation')
    need(start['status']=='FAIL'and start['input_files']==[] and outer['status']==expected_status and outer['all_watched_inputs_unchanged']is True,'complete successful newly observed CI stage')
    for document in (start,outer):
        need(document['H_original_job_completed']is False and document['runtime_qualified']is False and document['full_pytorch_rewrite_complete']is False,'no historical H or complete rewrite claim')
    need(outer['limits']==limits and outer['process']==child,'entire actual limits and terminal child record')
    nice=0 if kind=='cold'else 19
    need(limits['aggregate_memory_max_bytes']==4294967296 and limits['runtime_max_seconds']==600 and limits['nice']==nice and limits['service_CPU_quota']is None,'unchanged original600s/4GiB stage limits')
    props=limits['properties'];need(props['MemoryMax']=='4294967296'and props['Nice']==str(nice)and props['KillMode']=='control-group'and props['CPUQuotaPerSecUSec']=='infinity'and props['ControlGroup']==limits['cgroup'],'whole actual cgroup properties')
    need(limits['systemctl_stderr']==''and dict(line.split('=',1)for line in limits['systemctl_stdout'].splitlines())==props,'actual systemctl properties retained without substitutions')
    need(props['RuntimeMaxUSec']in('10min','10min 0s','600s')and limits['cgroup_membership']=='0::'+limits['cgroup']+'\n','actual original wall budget and cgroup membership')
    need(limits['ancestor_CPU_limits']and limits['ancestor_CPU_limits'][0]['quota']=='max','no per-stage CPU quota')
    need(child['exit_code']==0 and type(child['exit_code'])is int and child['child_reaped']is True and child['stdout_EOF']is True and child['stderr_EOF']is True and child['all_child_processes_terminated']is True and child['child_cgroups']==[] and not err,'whole successful terminal and EOF')
    need(child['cgroup_members_after_child_exit'].split()==[props['ExecMainPID']],'no surviving child process')
    for key,raw in [('stdout',out),('stderr',err)]:
        need({k:child[key][k]for k in ('path','bytes','sha256')}==evidence[key]and pin(raw)==api_ident(evidence[key]),'complete actual raw stream '+key)
    expected_controller=CI_CONTROLLER_PINS[kind]
    need(api_ident(evidence['controller'])==expected_controller and pin(controller)==expected_controller,'whole fixed actual CI controller')
    need(request['controller']==evidence['controller']and request['output']==str(root/'result'),'exact executed controller and fresh result root')
    need(child['argv']==[outer['python']['executable'],'-I','-S','-B',*request['argv']]and child['environment']=={'PATH':'/usr/bin:/bin','LC_ALL':'C','PYTHONDONTWRITEBYTECODE':'1'},'complete actual CI argv and environment')
    need(request['execution_origin']=='new-independent-CI-execution'and request['historical_H_job_completion_claimed']is False,'actual independent CI request')
    need(child['cwd']==repository and outer['ci_root']==str(root.parent)and outer['job']=='capacity'
         and outer['execution_origin']=='new-independent-CI-capacity-execution','actual checkout working directory and independent candidate invocation')
    need(take(dict(path=str(root/'result/CONTROLLER.py'),**expected_controller))==controller,'whole actual executed controller snapshot')
    for row in outer['input_files']:
        take({k:row[k]for k in ('path','bytes','sha256')})
    result=outer['stage_result']
    lines=out.splitlines();need(len(lines)==(2 if kind=='cold'else 1),'all original CI stdout records')
    return request,[parse(line)for line in lines],dict(schema='heptatorch.current110.api112.ci-execution.v1',stage=stage,head=evidence['head'],outer=evidence['outer_report'],limits=evidence['observed_limits'],child=evidence['child'],stdout=pin(out),stderr=pin(err),controller=pin(controller),request=evidence['request'],result=result,historical_H_job_completion_claimed=False)

def api_validate_documents(index,cold,build,product,machine,proof,evidence,counts,limits):
    source=evidence['source_index'];native=evidence['native']
    need(cold['status']=='PASS_CI_FRESH_ORIGINAL65_BUILD'and cold['error']is None,'actual successful original65')
    need(cold['source_binding']==evidence['source_report']and machine['source_index']==proof['source_index']==source,'same complete current physical source')
    need(cold['native']==machine['native']==proof['native']==product['native']==native,'same current actual image in all gates')
    need(cold['build']==machine['original65']==proof['original_build']==evidence['build'],'same actual complete65 build')
    need(api_ident(native)==dict(bytes=build['native_bytes'],sha256=build['native_sha256'])and 0<native['bytes']<=limits['image_bytes'],'same image and original16MiB bound')
    for k in ('all110_source_pins_verified','all14_limits_unchanged','all28_clients_bound','all64_original_source_checks','all65_children_completed','all65_products_fully_read','original65_child_argv_cwd_env_runtime_observed','new_native_identity_observed'):
        need(cold[k]is True,'complete actual cold predicate '+k)
    need(cold['source_counts']==dict(functions=counts['functions'],blocks=counts['blocks'],instructions=counts['instructions'],units_planned=counts['unit_count']) and cold['all64_imported_call_occurrences']==counts['external_calls'],'all current cold counts')
    need(build['status']=='PASS_NATIVE_BUILD_ONLY'and build['all_inputs_unchanged']is True and build['objects_reused']is False and type(build['link_exit'])is int and build['link_exit']==0,'genuine fresh original65 output')
    need(build['limits']==proof['original_limits']==machine['original_limits']==index['original_limits']==limits and len(limits)==14,'all original14 limits identical')
    need(build['units_planned']==64 and len(build['units'])==len(proof['units'])==len(product['units'])==64 and len(build['processes'])==len(proof['original_processes'])==len(product['children'])==65,'all original64/65 populations')
    need(product['all65_original_records']==proof['original_processes']==build['processes']and product['children']==cold['children'],'entire65 records and real child argv/cwd/env')
    need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and type(machine['units_decoded'])is int and machine['units_decoded']==64,'complete actual machine success')
    for k in ('all110_files_fully_read','all14_limits_unchanged','all64_call_matrices_recomputed','all64_machine_frames_decoded','all65_products_fully_read','all_inputs_unchanged','original65_child_argv_cwd_env_runtime_observed','original65_process_records_fully_verified','whole_stack_longest_path_recomputed'):
        need(machine[k]is True,'complete actual machine predicate '+k)
    physical_counts={k:sum(u[k]for u in build['units'])for k in ('functions','blocks','instructions')}
    need(machine['expected_source_counts']==counts and machine['whole_machine_counts']==physical_counts and machine['imported_call_occurrences']==counts['external_calls'],'complete aggregate source and all64 physical machine populations')
    need(proof['all64_call_matrices_recomputed']is True and proof['all64_machine_frames_decoded']is True and proof['original65_child_argv_cwd_env_runtime_observed']is True,'full original decoded proof')
    stack=proof['complete_stack'];short={k:v for k,v in stack.items()if k!='per_function_path_bytes'}
    need(short==build['stack']==machine['stack']and stack['reserved_helper_and_startup_bytes']==4096,'whole original stack relationship')
    need(stack['required_stack_bytes']==stack['maximum_path_bytes']+4096 and stack['required_stack_bytes']<=limits['stack_bytes']and stack['maximum_path_bytes']<=limits['stack_path_bytes'],'original maximum stack and reserve')
    need(set(stack['per_function_path_bytes'])=={str(i)+':'+str(j)for i,u in enumerate(proof['units'])for j in range(len(u['decoded']['records']))},'every original local and import path record retained')
    for i,(unit,decoded,process,produced,child)in enumerate(zip(build['units'],proof['units'],build['processes'][:64],product['units'],product['children'][:64])):
        name=unit['name'];need(name==decoded['name']==process['name']==produced['name'],'complete original unit order')
        need(process['started']is True and type(process['exit_code'])is int and process['exit_code']==0 and process['stdout_EOF']is True and process['stderr_EOF']is True and not process.get('timed_out',False),'every complete compiler terminal')
        expected_object=dict(bytes=unit['object_bytes'],sha256=unit['object_sha256'])
        need(expected_object==api_ident(decoded['object'])==produced['object']==dict(bytes=process['stdout_bytes'],sha256=process['stdout_sha256'])and expected_object['bytes']<=limits['object_bytes'],'whole original compiler objects')
        need(produced['source']==dict(bytes=process['input_bytes'],sha256=process['input_sha256'])==api_ident(decoded['cold_source'])==api_ident(decoded['original_source']),'complete physical source input equality')
        need(decoded['original_source']==index['source82']['tools/current_runtime/source/units/'+name+'.hepta'],'whole indexed source identity')
        need(decoded['counts']=={k:unit[k]for k in ('functions','blocks','instructions')},'whole original unit counts')
        need(process['stderr_bytes']==0 and produced['stderr']==api_ident(decoded['stderr'])==pin(b''),'all empty compiler stderr records')
        need(child==dict(executable=child['executable'],argv=[child['executable']],cwd=str(Path(evidence['build']['path']).parent),env={'PATH':''})and child['executable'].endswith('/toolchain/stack-module-compiler'),'actual full compiler launch')
    lp=build['processes'][-1];need(lp['name']=='link'and lp['started']is True and type(lp['exit_code'])is int and lp['exit_code']==0 and lp['stdout_EOF']is True and lp['stderr_EOF']is True and not lp.get('timed_out',False),'actual successful original linker')
    need(dict(bytes=lp['stdout_bytes'],sha256=lp['stdout_sha256'])==api_ident(native)and lp['stderr_bytes']==0,'whole linker result')
    need(proof['complete_link_payload']==product['link_payload']==dict(bytes=lp['input_bytes'],sha256=lp['input_sha256'])and lp['input_bytes']<=limits['link_bytes'],'entire original link payload')

def api_ci65_handoff(take,cold,evidence,stdout_records):
    need(type(stdout_records)is list and len(stdout_records)==2,'complete original CI65 stdout records')
    row=stdout_records[1].get('handoff');api_ident(row)
    need(row['path']==str(Path(evidence['cold_report']['path']).with_name('HANDOFF.json')),'actual CI65 handoff location')
    raw=take(row);need(pin(raw)==api_ident(row),'whole actual CI65 handoff bytes')
    value=parse(raw)
    expected=dict(schema='heptatorch.current110.ci-original65-handoff.v1',status=cold['status'],report=evidence['cold_report'],native=evidence['native'],build=evidence['build'],product_readback=evidence['products'],error=None,execution_origin='new-independent-CI-execution',historical_H_job_completion_claimed=False,native_execution=False,qualification=None)
    need(value==expected,'complete same CI65 handoff and all open qualifications')
    need(stdout_records[1]==dict(elapsed_seconds=cold['elapsed_seconds'],error=None,handoff=row,native=evidence['native'],report=evidence['cold_report'],status=cold['status']),'entire actual CI65 success summary')
    return row

def ci_locks(observe,package,native_report,machine_report,head):
    need(callable(observe),'whole stable CI metadata observer required')
    package=Path(package);native_report=Path(native_report);machine_report=Path(machine_report)
    for p in (package,native_report,machine_report):
        need(p.is_absolute()and '..'not in p.parts,'canonical absolute CI input path')
    need(native_report.name==machine_report.name=='REPORT.json'and native_report.parent.name==machine_report.parent.name=='result','complete original stage result filenames')
    nr=native_report.parent.parent;mr=machine_report.parent.parent
    need(nr.name=='capacity-native'and mr.name=='capacity-machine'and nr.parent==mr.parent,'same CI run input roots')
    need(type(head)is str and len(head)==40 and all(c in '0123456789abcdef'for c in head),'explicit checkout commit')
    def get(path,expected=None):
        row,raw=observe(Path(path));need(type(raw)is bytes and row['path']==str(path)and pin(raw)==api_ident(row),'whole observed CI input')
        if expected is not None:need(row==expected,'exact previously declared CI input')
        return row,raw
    sr,sraw=get(native_report);rr,rraw=get(machine_report);s=parse(sraw);m=parse(rraw)
    need(s['status']=='PASS_CI_FRESH_ORIGINAL65_BUILD'and m['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and s['error']is None and m['error']is None,'actual completed current65 and all64 machine required')
    need(m['actual_ci65_report']==sr and m['native']==s['native']and m['original65']==s['build'],'same real CI source/build/image')
    ix,iraw=get(Path(m['source_index']['path']),m['source_index']);index=parse(iraw)
    pr,praw=get(package/'PROFILE.json');need(pin(praw)==CI_PROFILE_PIN and index['canonical_profile']==pr,'whole fixed canonical PROFILE')
    profile=parse(praw)
    br,braw=get(Path(s['source_binding']['path']),s['source_binding']);binding=parse(braw)
    need(binding['profile']==pr and binding['rows']=={k:index[k]for k in ('source82','client14','canonical_client14')},'same complete110 observed source binding')
    actual=dict(source_index=ix,source_report=br,cold_report=sr,build=s['build'],products=s['product_readback'],native=s['native'],machine_report=rr,machine_proof=m['complete_machine_proof'])
    for kind,root in [('cold',nr),('machine',mr)]:
        evidence=dict(head=head)
        for key,name in [('outer_report','REPORT.json'),('observed_limits','OBSERVED_LIMITS.json'),('child','CHILD.json'),('start','START.json'),('request','result/REQUEST.json'),('stdout','child.stdout'),('stderr','child.stderr')]:
            row,raw=get(root/name);evidence[key]=row
        request=parse(get(root/'result/REQUEST.json',evidence['request'])[1])
        row,raw=get(Path(request['controller']['path']),request['controller'])
        need(pin(raw)==CI_CONTROLLER_PINS[kind],'whole approved original CI controller')
        evidence['controller']=row
        outer=parse(get(root/'REPORT.json',evidence['outer_report'])[1])
        need(outer['head']==head and outer['all_watched_inputs_unchanged']is True,'same completed CI checkout')
        actual[kind]=evidence
    lock=dict(package=str(package),source_index=ix,source_report=br,canonical_profile=pr,
              source_origin_index=profile['source_origin_index'],counts=CI_FIXED_COMMON['counts'],
              limits=CI_FIXED_COMMON['limits'],required_functions=CI_FIXED_COMMON['required_functions'],
              base_clients={n:api_ident(r)for n,r in index['client14'].items()},
              builder=api_ident(index['source82']['tools/current_runtime/build.py']),
              inspector=api_ident(index['source82']['tools/stack_budget/inspect_stack.py']))
    need(index['counts']==lock['counts']and index['original_limits']==lock['limits']and profile['original14_limits']==lock['limits'],'complete current source counts and original limits')
    api_actual_declaration(actual)
    native_outer=parse(get(nr/'REPORT.json',actual['cold']['outer_report'])[1])
    lock['capacity_transition']=api_capacity_declaration(observe,package,nr.parent,head,native_outer)
    return lock,actual

def api_admit(read,q,source_lock,actual_lock):
    need(type(actual_lock)is dict and q.get('ready')is True and q.get('admission')==actual_lock,'genuine current65 and all64 machine evidence required before IO')
    need(q['source_index']==actual_lock['source_index']==source_lock['source_index']and q['build_report']==actual_lock['cold_report']and q['native']==actual_lock['native'],'exact target physical endpoint before reads')
    need(pin(enc(q['cases']))==source_lock['original_cases']and pin(enc(q['patches']))==source_lock['original_patches']and q['expected_clients']==source_lock['expected_clients'],'entire original112 and three original interface edits')
    need(q['resources']==dict(cpu_seconds=90,alarm_seconds=120,timeout_seconds=130,memory_max_bytes=536870912,nice=19),'unchanged API112 execution resources')
    need(q['base_clients']=={n:dict(path=str(Path(source_lock['package'])/'client14'/n),**r)for n,r in source_lock['base_clients'].items()},'all14 exact API preimages')
    return api_verify_ci_endpoint(read,source_lock,actual_lock)

def api_verify_ci_endpoint(read,source_lock,actual_lock):
    api_actual_declaration(actual_lock)
    need(all(source_lock[k]==v for k,v in CI_FIXED_COMMON.items()),'fixed complete current source counts, original14 limits and ten semantic bodies')
    need(actual_lock['source_index']==source_lock['source_index']and actual_lock['source_report']==source_lock['source_report'],'exact common CI source authority')
    transition=api_capacity_source(read,source_lock,actual_lock)
    seen={}
    def take(row):
        expected=api_ident(row);need(row['path']not in seen or seen[row['path']]==row,'one exact physical identity per path')
        raw=read(row);need(type(raw)is bytes and pin(raw)==expected,'whole admission input');seen[row['path']]=dict(row);return raw
    index=parse(take(actual_lock['source_index']));source_report=parse(take(actual_lock['source_report']))
    need(index['schema']=='heptatorch.current110.ci-machine64.canonical-source-projection.v1'and index['execution_origin']=='new-independent-CI-execution'and index['historical_H_source_index_fabricated']is False,'genuine CI canonical source projection')
    need(index['original_limits']==source_lock['limits']and index['counts']==source_lock['counts']and index['canonical_profile']==source_lock['canonical_profile']and index['source_origin_index']==source_lock['source_origin_index'],'complete canonical source and original limits')
    need(pin(take(source_lock['canonical_profile']))==CI_PROFILE_PIN,'whole canonical PROFILE')
    profile=parse(take(source_lock['canonical_profile']))
    need(profile['source_counts']=={'functions':4470,'blocks':44443,'instructions':210257,'units_planned':64}and profile['source_origin_index']==source_lock['source_origin_index']and profile['expected_native_sha256']is None,'current fixed source without inherited image')
    need(source_report['schema']=='heptatorch.current110.ci-original65.complete110-binding.v1'and source_report['profile']==source_lock['canonical_profile']and source_report['source_origin_index']==source_lock['source_origin_index'],'actual complete110 CI input binding')
    need(source_report['rows']=={k:index[k]for k in ('source82','client14','canonical_client14')}and source_report['original14_limits']==source_lock['limits']and source_report['all64_imported_call_occurrences']==source_lock['counts']['external_calls']and source_report['runtime_qualified']is False and source_report['qualification']is None,'all110 original physical inputs retained without semantic transfer')
    for group,prefix,count in [('source82','source82',82),('client14','client14',14),('canonical_client14','canonical-client14',14)]:
        expected={n[len(prefix)+1:]:dict(path=str(Path(source_lock['package'])/n),**identity)for n,identity in profile['files'].items()if n.startswith(prefix+'/')}
        need(len(expected)==count and index[group]==expected,'all110 exact canonical paths and bytes')
    members={}
    for group,count in [('source82',82),('client14',14),('canonical_client14',14)]:
        need(len(index[group])==count,'all indexed source members')
        members[group]={n:take(r)for n,r in index[group].items()}
    need({n:pin(b)for n,b in members['client14'].items()}==source_lock['base_clients'],'all original14 client preimages')
    runtime=members['source82']['tools/current_runtime/source/runtime.hepta']
    need(pin(members['source82']['tools/current_runtime/build.py'])==source_lock['builder']and pin(members['source82']['tools/stack_budget/inspect_stack.py'])==source_lock['inspector'],'unchanged original source/ELF gate implementations')
    cold=parse(take(actual_lock['cold_report']));build=parse(take(actual_lock['build']));product=parse(take(actual_lock['products']));machine=parse(take(actual_lock['machine_report']))
    need(cold['source_binding']==actual_lock['source_report']and take(cold['source_binding'])==take(actual_lock['source_report']),'complete actual CI source record retained by new65')
    need(cold['product_readback']==actual_lock['products'],'actual original65 product readback')
    proof_rows=actual_lock['machine_proof'];need(set(proof_rows)=={'compressed','decoded'}and machine['complete_machine_proof']==proof_rows,'complete actual machine proof identity')
    compressed=take(proof_rows['compressed']);d=zlib.decompressobj();decoded=d.decompress(compressed,64<<20)
    need(not d.unconsumed_tail,'bounded complete machine proof');decoded+=d.flush()
    need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==proof_rows['decoded']and decoded.decode().encode()==decoded,'one exact complete zlib stream and full UTF8 proof')
    proof=parse(decoded);api_validate_documents(index,cold,build,product,machine,proof,actual_lock,source_lock['counts'],source_lock['limits'])
    cq,cs,ce=api_execution(take,actual_lock['cold'],'cold',source_lock['capacity_transition']['repository']);mq,ms,me=api_execution(take,actual_lock['machine'],'machine',source_lock['capacity_transition']['repository'])
    need(ce['head']==me['head']and Path(actual_lock['cold']['outer_report']['path']).parent.parent==Path(actual_lock['machine']['outer_report']['path']).parent.parent,'same new CI run and checkout')
    need(ce['result']==cold and me['result']==machine and cq['package']==mq['package']==source_lock['package'],'entire real outer/inner reports and canonical package')
    need(cq['schema']=='heptatorch.current110.ci-original65-request.v1'and mq['schema']=='heptatorch.current110.ci-machine64-request.v1'and mq['actual_ci65_report']==actual_lock['cold_report']['path'],'actual same-run requests')
    need(cq['outer_resource_policy']==cold['outer_resource_policy']=={'authority':'external-systemd-driver','memory_max_bytes':4294967296,'timeout_seconds':600,'nice':0,'cpu_quota':None}and mq['required_memory_max_bytes']==4294967296 and mq['required_timeout_seconds']==600 and mq['original14_limits']==source_lock['limits']and mq['cpu_quota_added']is False,'original genuine CI resource policies')
    need(machine['actual_ci65_report']==actual_lock['cold_report']and machine['complete_ci65_binding']==proof['complete_ci65_binding'],'exact fresh complete65 binding')
    binding=parse(take(machine['complete_ci65_binding']))
    need(binding['schema']=='heptatorch.current110.ci-machine64.actual65-binding.v1'and binding['report']==actual_lock['cold_report']and binding['request']==actual_lock['cold']['request']and binding['source_binding']==actual_lock['source_report']and binding['product_readback']==actual_lock['products'],'complete original CI65 metadata')
    need(binding['original_process_records']==build['processes']and binding['runtime_observed_children']==cold['children']==proof['runtime_observed_children']and binding['all70_original_build_inputs']==build['inputs']and binding['all120_original_watched_inputs']==cold['watched_inputs'],'all original70/120/65 identities')
    need(binding['all_canonical_input_versions']==source_report['versions_before']and binding['historical_H_job_completion_claimed']is False and binding['qualification']is None,'entire source version relation')
    need(cs[0]['status']=='PASS_NATIVE_BUILD_ONLY'and cs[0]['source_sha256']==build['source_sha256']and cs[0]['functions']==4470 and cs[0]['units_planned']==64 and cs[0]['native_sha256']==actual_lock['native']['sha256'],'whole actual original builder stdout')
    ci65_handoff=api_ci65_handoff(take,cold,actual_lock,cs)
    need(ms[0]['error']is None and ms[0]['report']==actual_lock['machine_report']and ms[0]['status']==machine['status']and ms[0]['units_decoded']==64 and ms[0]['stack']==machine['stack'],'actual full machine terminal summary')
    need(cold['execution_origin']==machine['execution_origin']==proof['execution_origin']=='new-independent-CI-execution'and cold['historical_H_job_completion_claimed']is machine['historical_H_job_completion_claimed']is proof['historical_H_job_completion_claimed']is False,'no historical H success substitution')
    need(machine['schema']=='heptatorch.current110.ci-machine64.v1'and proof['schema']=='heptatorch.current110.ci-machine64.complete-proof.v1'and cold['schema']=='heptatorch.current110.ci-original65-build.v1','complete genuine CI schema family')
    need(cold['previous_native_identity_inherited']is False and cold['native_execution']is machine['native_execution']is proof['native_executed']is False and cold['full_SOURCE_admission']is machine['full_SOURCE_admission']is proof['full_SOURCE_admission']is None,'finite current evidence without inherited execution')
    need(take(machine['complete_current_image_startup_stack'])==take(cold['complete_current_image_startup_stack']),'complete same current startup proof')
    complete_readback=parse(take(cold['complete_input_readback']))
    need(complete_readback['all_watched_rechecks_completed']is True and complete_readback['readback_error']is None and complete_readback['watched_inputs']==cold['watched_inputs']and complete_readback['canonical_versions_before']==source_report['versions_before'],'entire original final input readback')
    for row in cold['watched_inputs'].values():take(row)
    for path,identity in build['inputs'].items():take(dict(path=path,**identity))
    M=types.ModuleType('_api112_original_source_gate');M.__file__=index['source82']['tools/current_runtime/build.py']['path']
    exec(compile(members['source82']['tools/current_runtime/build.py'],M.__file__,'exec',dont_inherit=True,optimize=0),M.__dict__)
    source_root=Path(index['source82']['tools/current_runtime/source/manifest.json']['path']).parent
    physical={row['path']:row for row in index['source82'].values()}
    def bound(path,expected=None):
        need(str(path)in physical,'indexed source only');r=physical[str(path)]
        if expected is not None:need(r['sha256']==expected,'whole manifest source pin')
        return take(r)
    manifest_raw=members['source82']['tools/current_runtime/source/manifest.json'];manifest=parse(manifest_raw)
    rt,units,summary=M.check_sources(manifest,source_root,bound)
    need(rt==runtime and summary==machine['source_summary']and all(build[k]==v for k,v in summary.items()),'all original64 source/ABI/DAG checks match actual build and machine')
    definitions=M.parse_source(runtime)['definitions']
    for name,expected in source_lock['required_functions'].items():
        need(name in definitions and pin(definitions[name])==expected,'complete complex/copy semantic body retained: '+name)
    del definitions
    inspector=types.ModuleType('_api112_original_machine_inspector');inspector.__file__=index['source82']['tools/stack_budget/inspect_stack.py']['path']
    exec(compile(members['source82']['tools/stack_budget/inspect_stack.py'],inspector.__file__,'exec',dont_inherit=True,optimize=0),inspector.__dict__)
    views=[];objects=[];external=0
    for (entry,source,parsed),u in zip(units,proof['units']):
        need(entry['name']==u['name']and source==take(u['cold_source'])==take(u['original_source']),'whole original machine/source pairing')
        obj=take(u['object']);need(take(u['stderr'])==b'','complete compiler stderr')
        v=inspector.inspect(source,obj);need(v==u['decoded'],'entire fresh decoded object, frames and call matrix equals actual proof');views.append(v);objects.append(obj)
        count=sum(t.decode()in set(parsed['imports'])for t in M.CALL.findall(source));need(count==u['imported_call_occurrences'],'entire per-unit external call count');external+=count
    need(external==source_lock['counts']['external_calls']and inspector.longest(views)==proof['complete_stack'],'all64 imported calls and complete longest-stack paths recomputed')
    link=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(b))+b for b in objects)
    need(pin(link)==proof['complete_link_payload']and take(dict(path=str(Path(actual_lock['build']['path']).parent/'link.request.bin'),**pin(link)))==link,'entire current link request reconstructed')
    image=take(actual_lock['native']);need(image[:6]==b'\x7fELF\x02\x01'and struct.unpack_from('<HH',image,16)==(2,62),'actual executable ELF')
    for row in list(seen.values()):take(row)
    return dict(schema='heptatorch.current110.api112.actual-ci65-machine-admission.v1',source_index=actual_lock['source_index'],native=actual_lock['native'],cold=ce,machine=me,units_decoded=64,processes=65,all_original14_limits=True,all_source_and_object_bytes_read=True,all64_views_and_whole_stack_recomputed=True,whole_link_request_equal=True,watched_inputs=seen,capacity_transition=transition,native_execution=False,numerical_qualification=None)
