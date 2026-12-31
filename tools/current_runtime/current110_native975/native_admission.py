"""Read-only source/cold/machine admission, before the unchanged API112 loop."""
import struct,types,zlib

def api_ident(row):
    need(type(row)is dict and set(row)=={'path','bytes','sha256'} and type(row['bytes'])is int and row['bytes']>=0,'exact physical evidence row')
    need(type(row['path'])is str and Path(row['path']).is_absolute()and '..'not in Path(row['path']).parts,'ordinary absolute evidence path')
    need(type(row['sha256'])is str and len(row['sha256'])==64 and all(c in '0123456789abcdef'for c in row['sha256']),'full lowercase SHA256')
    return {k:row[k]for k in ('bytes','sha256')}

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
        need(type(evidence)is dict and set(evidence)=={'job_id','launch','controller','request','start','status','streams'},'complete genuine '+kind+' execution declaration')
        need(type(evidence['job_id'])is str and evidence['job_id'],'actual job identity')
        for name in ('launch','controller','request','start','status','streams'):api_ident(evidence[name])

def api_execution(take,evidence,kind):
    need(set(evidence)=={'job_id','launch','controller','request','start','status','streams'},'closed original execution evidence')
    launch=parse(take(evidence['launch']));controller=take(evidence['controller']);request=take(evidence['request'])
    need(launch['host']=='ai395'and launch['executable']=='/usr/bin/python3'and launch['cwd']=='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'and launch['env']=={},'original execution host, interpreter, cwd and environment')
    need(launch['timeout_seconds']==600 and launch['memory_max_bytes']==4294967296 and launch['nice']==(0 if kind=='cold'else 19),'original cold/machine resources')
    need('cpu_quota'not in launch and 'cpu_quota_percent'not in launch,'no introduced quota')
    argv=['-I','-S','-B',evidence['controller']['path']]if kind=='cold'else ['-I','-S','-B','-c',controller.decode()]
    need(launch['args']==argv and launch['stdin'].encode()==request,'whole actual controller and request invocation')
    start=api_tool_json(take(evidence['start']));status=api_tool_json(take(evidence['status']));streams=api_tool_json(take(evidence['streams']));job=start['job']
    need(start['reused']is False and start['audit_recorded']is True and start['launch']['ok']is True,'one genuine fresh execution')
    need(job['id']==status['job_id']==streams['job_id']==evidence['job_id'] and job['launch_state']=='launched'and job['launch_error']is None and job['execution_mode']=='operator','one real launched job')
    for k in ('host','executable','args','cwd','idempotency_key'):need(job[k]==launch[k],'exact original launch '+k)
    need(job['env_keys']==[],'exact empty original environment')
    need(status['state']=='succeeded'and type(status['exit_code'])is int and status['exit_code']==0 and status['timed_out']is False and status['cancelled']is False and status['automatic_retry']is False,'successful authoritative terminal')
    need(status['output_complete']is True and status['output_durable']is True and status['terminal_publication_confirmed']is True,'complete durable terminal')
    out=api_stream(streams['stdout']);err=api_stream(streams['stderr']);need(not err,'complete empty original stderr')
    for n,b in [('stdout',out),('stderr',err)]:
        need(status['log_bytes'][n]==dict(seen=len(b),stored=len(b))and status['log_synced'][n]is True and status['log_truncated'][n]is False and status['log_errors'][n]is None,'full original stream accounting')
    lines=out.splitlines();need(len(lines)==(2 if kind=='cold'else 1),'all original success stdout records')
    return parse(request),[parse(line)for line in lines],dict(job_id=job['id'],stdout=pin(out),stderr=pin(err),controller=pin(controller),request=pin(request))

def api_validate_documents(index,cold,build,product,machine,proof,evidence,counts,limits):
    source=evidence['source_index'];native=evidence['native']
    need(cold['status']=='PASS_FRESH_ORIGINAL65_DIAGNOSTIC_BUILD'and cold['error']is None,'actual successful original65')
    need(cold['source_index']==machine['source_index']==proof['source_index']==source,'same complete current physical source')
    need(cold['native']==machine['native']==proof['native']==product['native']==native,'same current actual image in all gates')
    need(cold['build']==machine['original65']==proof['original_build']==evidence['build'],'same actual complete65 build')
    need(api_ident(native)==dict(bytes=build['native_bytes'],sha256=build['native_sha256'])and 0<native['bytes']<=limits['image_bytes'],'same image and original16MiB bound')
    for k in ('all110_source_pins_verified','all14_limits_unchanged','all28_clients_bound','all64_original_source_checks','all65_children_completed','all65_products_fully_read','original65_child_argv_cwd_env_runtime_observed','new_native_identity_observed'):
        need(cold[k]is True,'complete actual cold predicate '+k)
    need(cold['source_counts']==counts and cold['all64_imported_call_occurrences']==counts['external_calls'],'all current cold counts')
    need(build['status']=='PASS_NATIVE_BUILD_ONLY'and build['all_inputs_unchanged']is True and build['objects_reused']is False and type(build['link_exit'])is int and build['link_exit']==0,'genuine fresh original65 output')
    need(build['limits']==proof['original_limits']==machine['original_limits']==index['limits']==limits and len(limits)==14,'all original14 limits identical')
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

def admit_numeric(read,q,source_lock,actual_lock,plan):
    need(type(actual_lock)is dict and q.get('ready')is True and q.get('admission')==actual_lock,'genuine current65 and all64 machine evidence required before IO')
    need(set(actual_lock)=={'source_index','source_report','cold_report','build','products','native','machine_report','machine_proof','cold','machine'},'complete fixed admission input set')
    need(q['source_index']==actual_lock['source_index']==source_lock['source_index']and q['build_report']==actual_lock['cold_report']and q['native']==actual_lock['native'],'exact target physical endpoint before reads')
    api_actual_declaration(actual_lock)
    need(pin(enc(plan))==source_lock['fixed_plan']and plan['legacy_cases']==plan['legacy_calls']==731 and plan['legacy_gradient_cases']==93 and plan['added_cases']==plan['added_calls']==244 and plan['total_cases']==plan['total_calls']==975,'entire original731 and fixed244 logical_not fixture plan')
    seen={}
    def take(row):
        expected=api_ident(row);need(row['path']not in seen or seen[row['path']]==row,'one exact physical identity per path')
        raw=read(row);need(type(raw)is bytes and pin(raw)==expected,'whole admission input');seen[row['path']]=dict(row);return raw
    index=parse(take(actual_lock['source_index']));source_report=parse(take(actual_lock['source_report']))
    need(len(index)==16 and index['limits']==source_lock['limits']and {k:index[k]for k in source_lock['counts']}==source_lock['counts'],'entire frozen current source and original limits')
    need(source_report['source_index']==actual_lock['source_index']and source_report['status']=='PASS_COMPLETE110_SOURCE_PREPARATION_ONLY'and source_report['source_members']==110 and source_report['original64_gate_executed']is True and source_report['all_outputs_whole_readback']is True,'actual source preparation is complete')
    members={}
    for group,count in [('source82',82),('client14',14),('canonical_client14',14)]:
        need(len(index[group])==count,'all indexed source members')
        members[group]={n:take(r)for n,r in index[group].items()}
    need(index['client14']==q['base_clients']and {n:pin(b)for n,b in members['client14'].items()}==source_lock['base_clients'],'all original14 client preimages')
    runtime=members['source82']['tools/current_runtime/source/runtime.hepta']
    need(pin(members['source82']['tools/current_runtime/build.py'])==source_lock['builder']and pin(members['source82']['tools/stack_budget/inspect_stack.py'])==source_lock['inspector'],'unchanged original source/ELF gate implementations')
    cold=parse(take(actual_lock['cold_report']));build=parse(take(actual_lock['build']));product=parse(take(actual_lock['products']));machine=parse(take(actual_lock['machine_report']))
    need(take(cold['actual_source_preparation'])==take(actual_lock['source_report']),'complete actual source record retained by new65')
    need(cold['product_readback']==actual_lock['products'],'actual original65 product readback')
    proof_rows=actual_lock['machine_proof'];need(set(proof_rows)=={'compressed','decoded'}and machine['complete_machine_proof']==proof_rows,'complete actual machine proof identity')
    compressed=take(proof_rows['compressed']);d=zlib.decompressobj();decoded=d.decompress(compressed,64<<20)
    need(not d.unconsumed_tail,'bounded complete machine proof');decoded+=d.flush()
    need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(decoded)==proof_rows['decoded']and decoded.decode().encode()==decoded,'one exact complete zlib stream and full UTF8 proof')
    proof=parse(decoded);api_validate_documents(index,cold,build,product,machine,proof,actual_lock,source_lock['counts'],source_lock['limits'])
    cq,cs,ce=api_execution(take,actual_lock['cold'],'cold');mq,ms,me=api_execution(take,actual_lock['machine'],'machine')
    need(cq['source_index']==mq['source_index']==actual_lock['source_index']and mq['native']==actual_lock['native']and mq['build']==actual_lock['build']and mq['cold_report']==actual_lock['cold_report']and cq['expected_source_counts']==mq['expected_source_counts']==source_lock['counts'],'whole actual requests name this source and image')
    need(cq['ready']is True and mq['ready']is True and cq['limits']==mq['limits']==source_lock['limits'],'genuine ready original requests and original limits')
    need(cs[0]['status']=='PASS_NATIVE_BUILD_ONLY'and cs[0]['source_sha256']==build['source_sha256']and cs[0]['functions']==4470 and cs[0]['units_planned']==64 and cs[0]['native_sha256']==actual_lock['native']['sha256'],'whole actual original builder stdout')
    need(cs[1]==dict(elapsed_seconds=cold['elapsed_seconds'],error=None,native=actual_lock['native'],report=actual_lock['cold_report'],status=cold['status']),'entire actual cold summary')
    need(ms[0]['error']is None and ms[0]['report']==actual_lock['machine_report']and ms[0]['status']==machine['status']and ms[0]['units_decoded']==64 and ms[0]['stack']==machine['stack'],'actual full machine terminal summary')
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
    return dict(schema='r54.logical-not.native975.actual-source65-machine-admission.v1',source_index=actual_lock['source_index'],native=actual_lock['native'],cold=ce,machine=me,units_decoded=64,processes=65,all_original14_limits=True,all_source_and_object_bytes_read=True,all64_views_and_whole_stack_recomputed=True,whole_link_request_equal=True,watched_inputs=seen,native_execution=False,numerical_qualification=None)
