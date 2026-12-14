#!/usr/bin/env python3
"""External, staged actual-evidence binding; no installed code acquires mutable authority."""
from pathlib import Path, PurePosixPath
import hashlib, json, stat

B=Path('/home/qq/heptatorch-work/20261210-96be4b2d')
Q=B/'HeptaTorch/tools/current_runtime/overlap_view_vjp167_native48_v1'
NATIVE_OUTPUT=B/'overlap-view-vjp167-native48-qualification-v1'
AUTHORITY=B/'continuation-inputs/scope-overlap-view-vjp167-native-activation-v1.json'
CANDIDATE_SHA256='7fcb99d05c0a9349a0208e5c8b83741a1347e23d0f39644b8e138cf55bf76d2d'
CANDIDATE_BYTES=5119652
CANDIDATE_FUNCTIONS=1565
STAGES=('candidate_SOURCE','own_cold','reference','producer_SOURCE')
# All stage reports, original H, full physical ledgers, tool results, actual unit
# count and ELF identity are still UNBOUND. A separately reviewed activation
# must supply every one of them. Its SHA is the exact native request argument.

def need(value,message):
    if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def unique(pairs):
    result={}
    for key,value in pairs:
        need(key not in result,'duplicate JSON key')
        result[key]=value
    return result
def parse(raw):return json.loads(raw,object_pairs_hook=unique)
def physical(row):return {key:row[key] for key in ('path','bytes','sha256','mode')}
def at(value,path):
    need(type(path) is list and all(type(k) in (str,int) for k in path),'explicit lossless JSON pointer')
    for key in path:value=value[key]
    return value

def complete_authority(authority,expected_request):
    need(set(authority)=={'schema','job_id','request','launch_raw','terminal_raw','output_pages_raw'}
         and authority['schema']=='heptatorch.original-H-authority.v1',
         'complete original six-field actual H, not a summary')
    request=authority['request']
    need(request==expected_request,'complete frozen original request')
    def structured(raw):
        value=parse(raw)
        return value['structuredContent'] if 'structuredContent' in value else value
    launch=structured(authority['launch_raw']);terminal=structured(authority['terminal_raw'])
    job=authority['job_id']
    need(launch['job']['id']==terminal['job_id']==job and launch['reused'] is False,
         'one unique original launch and actual terminal')
    for name in ('host','executable','args','cwd','idempotency_key'):
        need(launch['job'][name]==request[name],('original request/launch',name))
    need(sorted(launch['job']['env_keys'])==sorted(request['env']),'exact original environment keys')
    need(terminal['state']=='succeeded' and terminal['exit_code']==0 and
         terminal['output_complete'] is True and terminal['output_durable'] is True and
         terminal['timed_out'] is False and terminal['cancelled'] is False and
         terminal['automatic_retry'] is False and terminal['terminal_publication_confirmed'] is True,
         'original success with complete durable logs, without retry or cancellation')
    pages=authority['output_pages_raw']
    need(type(pages) is list and pages,'all original output pages')
    outputs={}
    for channel in ('stdout','stderr'):
        offset=0;pieces=[];total=terminal['log_bytes'][channel]['stored']
        need(type(total) is int and total==terminal['log_bytes'][channel]['seen'] and
             terminal['log_synced'][channel] is True and terminal['log_truncated'][channel] is False and
             terminal['log_errors'][channel] is None,'whole original untruncated durable stream')
        for encoded in pages:
            page=structured(encoded);need(page['job_id']==job,'same original output job')
            row=page[channel];piece=bytes.fromhex(row['bytes_hex'])
            need(piece==row['text'].encode() and row['offset']==offset and
                 row['next_offset']==offset+len(piece) and row['size']==total,
                 'all original text/hex bytes and exact continuous total-size offsets')
            offset+=len(piece)
            need(row['eof'] is (offset==total),'exact original EOF boundary')
            pieces.append(piece)
        need(offset==total,'all original stream bytes')
        outputs[channel]=b''.join(pieces)
    need(outputs['stderr']==b'','empty original stderr')
    return outputs['stdout']

def predicate_groups(documents,rows,units):
    required={'SOURCE_success','source_functions','source_units','own_cold_success',
        'build_objects','build_processes','candidate_identity','producer_SOURCE_success',
        'reference_capture_success','reference_cases','custody_checks','custody_members'}
    need(type(rows) is list and len(rows)==len(required) and
         {r['kind'] for r in rows}==required,'one explicit predicate for every required actual claim')
    fixed={'source_functions':CANDIDATE_FUNCTIONS,'source_units':units,
        'build_objects':units,'build_processes':units+1,'candidate_identity':CANDIDATE_SHA256,
        'reference_cases':48,'custody_checks':11,'custody_members':12567}
    stage_documents={'SOURCE_success':'candidate_SOURCE','source_functions':'candidate_SOURCE',
        'source_units':'candidate_SOURCE','own_cold_success':'own_cold','build_objects':'build',
        'build_processes':'own_cold','candidate_identity':'build',
        'producer_SOURCE_success':'producer_SOURCE','reference_capture_success':'reference',
        'reference_cases':'reference','custody_checks':'reference','custody_members':'reference'}
    for row in rows:
        need(set(row)=={'kind','document','path','equals'} and
             row['document']==stage_documents[row['kind']],'exact actual claim document')
        value=at(documents[row['document']],row['path'])
        need(type(value) is type(row['equals']) and value==row['equals'],
             ('whole actual predicate',row['kind']))
        if row['kind'] in fixed:
            need(type(value) is type(fixed[row['kind']]) and value==fixed[row['kind']],
                 'actual predicate agrees with this image and fixed denominators')
        else:need(type(value) is str and value.startswith('PASS'),'actual stage success label')

def bind(expected_sha256,whole_file,contract_files,candidate):
    need(type(expected_sha256) is str and len(expected_sha256)==64 and
         all(c in '0123456789abcdef' for c in expected_sha256),'one exact reviewed activation SHA')
    need(Path(__file__).resolve().parent==Q,'one frozen producer installation')
    info=AUTHORITY.lstat()
    need(stat.S_ISREG(info.st_mode) and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o600
         and 0<info.st_size<=32*(1<<20),'complete external actual binding, outside record directory')
    authority_pin=dict(path=str(AUTHORITY),bytes=info.st_size,sha256=expected_sha256,mode=0o600)
    raw=whole_file(authority_pin,body=True);a=parse(raw)
    required={'schema','status','candidate','producer_contract','stages','source','binary','build',
        'objects','complete_input_union','union_origins','json_predicates','reference_directory',
        'reference_files','native_request_template','actual_native'}
    need(set(a)==required and a['schema']=='overlap-vjp167-actual-native-activation-v1' and
         a['status']=='BOUND_ROOT_REVIEWED_FOR_ONE_EXACT_REQUEST' and a['actual_native'] is None,
         'all actual inputs are separately reviewed; no existing or invented numeric result')
    need(a['candidate']==candidate and candidate==dict(bytes=CANDIDATE_BYTES,
         sha256=CANDIDATE_SHA256,functions=CANDIDATE_FUNCTIONS),'exact frozen1565 image')
    contract_raw=whole_file(a['producer_contract'],body=True);contract=parse(contract_raw)
    need(a['producer_contract']['path']==str(Q/'source-contract.json'),'same complete producer contract')
    contract_files(contract)
    need(set(a['stages'])==set(STAGES),'all four independent actual stages')
    documents={};auxiliary=[authority_pin,a['producer_contract']]
    stage_bodies={}
    for name in STAGES:
        stage=a['stages'][name]
        need(set(stage)=={'original_H','request','report','root_review','outputs'} and
             type(stage['outputs']) is dict and stage['outputs'],'complete stage authority/report/root/full outputs')
        hraw=whole_file(stage['original_H'],body=True)
        stdout=complete_authority(parse(hraw),stage['request'])
        report_raw=whole_file(stage['report'],body=True);report=parse(report_raw)
        lines=stdout.splitlines()
        need(lines and parse(lines[-1])==report,'complete physical report equals the final original H JSON line')
        rootraw=whole_file(stage['root_review'],body=True)
        need(rootraw and stage['root_review']['sha256']!=stage['report']['sha256'],
             'separate immutable root-review document, never a renamed runtime report')
        outputs={n:whole_file(p,body=True) for n,p in stage['outputs'].items()}
        documents[name]=report;stage_bodies[name]=outputs
        auxiliary.extend([stage['original_H'],stage['report'],stage['root_review'],*stage['outputs'].values()])
    source=whole_file(a['source'])
    need(source['bytes']==CANDIDATE_BYTES and source['sha256']==CANDIDATE_SHA256,
         'actual aggregate is the complete frozen1565 source')
    build_raw=whole_file(a['build'],body=True);build=parse(build_raw);documents['build']=build
    need(build['source_sha256']==CANDIDATE_SHA256 and type(build['units']) is list and build['units'],
         'whole own build on this exact source')
    units=len(build['units'])
    need(type(build['units_planned']) is int and build['units_planned']==units and
         len(a['objects'])==units and len({p['path'] for p in a['objects']})==units,
         'actual independently observed unit population, never copied from a parent')
    objects=[]
    for unit,pin in zip(build['units'],a['objects']):
        need(pin['path'].endswith('/'+unit['name']+'.o') and pin['bytes']==unit['object_bytes']
             and pin['sha256']==unit['object_sha256'],'every own object in exact build order')
        objects.append(whole_file(pin))
    binary_raw=whole_file(a['binary'],body=True);binary=whole_file(a['binary'])
    need(binary_raw[:7]==b'\x7fELF\x02\x01\x01' and a['binary']['mode']==0o500,
         'one complete executable ELF64 image with exact physical mode')
    need(binary['sha256']==build['native_sha256'] and binary['bytes']==build['native_bytes'] and
         Path(binary['path']).name==build['native_basename'],'whole exact executable bound to build')
    predicate_groups(documents,a['json_predicates'],units)
    need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['all_inputs_unchanged'] is True and
         build['objects_reused']==0 and build['link_exit']==0 and
         build['result_executable_executed'] is False and build['runtime_qualified'] is False and
         build['torch_executed'] is False and build['functions']==CANDIDATE_FUNCTIONS,
         'fresh own source-only compile/link, not inherited or previously executed numerical qualification')
    processes=build['processes']
    need(len(processes)==units+1 and [p['name'] for p in processes[:-1]]==
         [unit['name'] for unit in build['units']] and processes[-1]['name']=='link',
         'all actual compiler processes plus one actual linker in exact order')
    for unit,process in zip(build['units'],processes[:-1]):
        need(unit['compiler_exit']==0 and unit['compiler_stderr_bytes']==0 and
             process['input_sha256']==unit['source_sha256'] and
             process['stdout_sha256']==unit['object_sha256'] and
             process['stdout_bytes']==unit['object_bytes'],'whole compiler input/object process correspondence')
    for process in processes:
        need(process['started'] is True and process['exit_code']==0 and
             process['stderr_bytes']==0 and process['stdout_EOF'] is True and
             process['stderr_EOF'] is True,'every actual build process completed with full streams')
    need(processes[-1]['stdout_sha256']==binary['sha256'] and
         processes[-1]['stdout_bytes']==binary['bytes'],'actual linker bytes are this entire ELF')
    stack=build['stack'];limits=build['limits']
    need(stack['maximum_path_bytes']+stack['reserved_helper_and_startup_bytes']==
         stack['required_stack_bytes']<=limits['stack_bytes'] and
         stack['maximum_path_bytes']<=limits['stack_path_bytes'] and
         stack['reserved_helper_and_startup_bytes']==limits['stack_reserve_bytes'],
         'complete existing stack-inspector result within the fixed own build limits')
    # Each entire original ledger is projected without filtering. Every original
    # row must have an exact pin in the union; extra current source/object/evidence
    # paths are added explicitly below. Actual field pointers are frozen only in
    # the root-reviewed activation after the original reports exist.
    union_raw=whole_file(a['complete_input_union'],body=True);union=parse(union_raw)
    need(type(union) is dict and union,'complete original source/cold/producer input union')
    expected={}
    def add(pin):
        need(set(pin)=={'path','bytes','sha256','mode'},'complete physical union pin')
        need(pin['path'] not in expected or expected[pin['path']]==pin,'one identity per shared path')
        expected[pin['path']]=pin
    need(type(a['union_origins']) is list and
         {x['stage'] for x in a['union_origins']}==set(STAGES),'all original stage ledgers are covered')
    for origin in a['union_origins']:
        need(set(origin)=={'stage','output','path','layout'} and origin['layout'] in ('mapping','rows'),
             'explicit whole ledger projection, with no row selector')
        original=at(parse(stage_bodies[origin['stage']][origin['output']]),origin['path'])
        rows=original.items() if origin['layout']=='mapping' else [(x['path'],x) for x in original]
        count=0
        for path,row in rows:
            need(type(path) is str and path.startswith('/') and type(row) is dict,
                 'entire original ledger path and record')
            if 'path' in row:need(row['path']==path,'same original ledger path')
            add(dict(path=path,bytes=row['bytes'],sha256=row['sha256'],mode=row['mode']));count+=1
        need(count>0,'nonempty complete original ledger')
    for name,pin in contract['files'].items():add(dict(path=str(Q/name),**pin))
    for pin in [a['producer_contract'],a['source'],a['binary'],a['build'],*a['objects'],*auxiliary[1:]]:
        add(pin)
    need(set(union)==set(expected),'complete independently recomputed original input union')
    need(type(build['inputs']) is dict and build['inputs'],'whole original builder input population')
    for path,pin in build['inputs'].items():
        need(path in expected and set(pin)=={'bytes','sha256'} and
             {k:expected[path][k] for k in pin}==pin,'every full original compiler/linker/source input stays in the ledger')
    current={}
    identity_keys={'path','bytes','sha256','mode','dev','ino','nlink','mtime_ns','ctime_ns'}
    for path,row in union.items():
        need(set(row)==identity_keys and row['path']==path and row['nlink']==1 and
             all(type(row[k]) is int for k in ('bytes','mode','dev','ino','nlink','mtime_ns','ctime_ns')) and
             physical(row)==expected[path],'exact original physical pin and integer identity')
        current[path]=whole_file(expected[path])
        need(current[path]==row,'every current whole input identity equals the independently frozen actual union')
    need(set(a['reference_files'])=={'observations.jsonl','report.json','reference-root-review.json','custody-root-review.json'},
         'both semantic and installed-custody root records accompany full observations')
    reference={}
    for name,pin in a['reference_files'].items():
        need(pin['path']==str(Path(a['reference_directory'])/name),'exact reference binding namespace')
        whole_file(pin);reference[name]=pin
        need(pin['path'] in expected and expected[pin['path']]==pin,'every reference source belongs to the full union')
    need(a['reference_files']['observations.jsonl']['sha256']==documents['reference']['observations']['sha256'],
         'native reference is exactly the captured original whole stream')
    auxiliary.extend([a['complete_input_union'],a['build']])
    return dict(binary=binary['path'],binary_identity=binary,source=source,objects=objects,
        source_contract=contract,reference_directory=a['reference_directory'],reference_files=reference,
        current_input_pins=[expected[p] for p in sorted(expected)],
        external_inputs=[current[p] for p in sorted(current)],
        auxiliary_pins=auxiliary,auxiliary_identities={p['path']:whole_file(p) for p in auxiliary},
        native_request_template=a['native_request_template'],actual_evidence=dict(activation=authority_pin,
            stages=a['stages'],input_union=a['complete_input_union'],predicates=a['json_predicates'],
            original_HIA_SOURCE_and_owncold_are_this1565_only=True,
            installed_code_changed_after_SOURCE=False))
