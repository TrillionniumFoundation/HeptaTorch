#!/usr/bin/env python3
"""Bind the complete actual ScalarType CI bytes to the existing admission engine."""
import argparse, ast, copy, hashlib, importlib.util, json, os, shutil, sys, zipfile
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / 'heptatorch-current110-scalartype-v1' / 'prepared'
ACTUAL_PIN = {'bytes': 34318526, 'sha256': '377897e1cf03ef3c526b24e27a3a95558a8a198893057547788d1e9082708318'}
HEAD = '678cc0012729111dfd42278304b4b1a4f1b8e88c'
NAMES = ('can_cast(ScalarType from_, ScalarType to) -> bool', 'promote_types(ScalarType type1, ScalarType type2) -> ScalarType')
FILES = {'native_image': 'native.heptatorch', 'build': 'build.zip', 'build_second': 'build-second.zip', 'execution': 'execution.json', 'reference': 'reference.zip', 'readback': 'readback.zip'}
def need(value, message):
    if not value: raise ValueError(message)
def pin(raw): return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}
def encode(value): return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False, allow_nan=False) + '\n').encode()
def put(path, raw):
    need(not path.exists() and not path.is_symlink(), 'create-only complete prepared member')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'whole prepared write'); stream.flush(); os.fsync(stream.fileno())
    path.chmod(0o644)
    need(path.read_bytes() == raw, 'whole prepared readback')
    return {'path': str(path), **pin(raw)}
def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    return module
def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--observation', type=Path, required=True)
    parser.add_argument('--first', type=Path, required=True)
    parser.add_argument('--second', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize, 'Python -I -S -B')
    out = args.output.resolve(); need(not out.exists(), 'fresh isolated complete profile')
    raw = args.observation.read_bytes(); need(pin(raw) == ACTUAL_PIN, 'entire observed successful CI artifact')
    archive = zipfile.ZipFile(args.observation)
    infos = archive.infolist(); need(len(infos) == 336 and len({i.filename for i in infos}) == 336, 'actual336 member population')
    census = []
    for info in infos:
        path = PurePosixPath(info.filename)
        need(not path.is_absolute() and str(path) == info.filename and '..' not in path.parts and not info.is_dir(), 'canonical captured original member')
        member = archive.read(info)
        census.append({'name': info.filename, **pin(member), 'crc32': '%08x' % info.CRC, 'mode': info.external_attr >> 16})
    need(sum(i.file_size for i in infos) == 85898644 and archive.testzip() is None, 'full original artifact decompression and CRC')
    root = 'heptatorch-current110-scalartype-52939468252-1'
    def member(name): return archive.read(root + '/' + name)
    def doc(name): return json.loads(member(name))
    outer, launch = doc('REPORT.json'), doc('LAUNCH_REQUEST.json')
    stage, request = doc('stage/REPORT.json'), doc('prepared/NATIVE_REQUEST.json')
    need(outer['status'] == 'PASS_COMPLETE_CURRENT110_SCALARTYPE_CI' and outer['exit_code'] == 0 and outer['failure'] is None, 'successful complete actual CI terminal')
    need(outer['head'] == launch['head'] == HEAD and outer['run_id'] == launch['run_id'] == '52939468252' and outer['attempt'] == launch['attempt'] == '1', 'entire immutable actual run origin')
    need(stage['status'] == outer['stage_status'] == 'PASS_COMPLETE_CURRENT110_SCALARTYPE_NATIVE_ORACLE_OWNER' and stage['error'] is None, 'original successful complete native stage')
    need((stage['functions'], stage['matrix_observations'], stage['frames'], stage['Owner_endpoints'], stage['reference_records']) == (4470,4608,4961,9922,16554), 'all original unabridged populations')
    physical = str(PurePosixPath(outer['actual_stage']['path']).parent.parent)
    need(PurePosixPath(physical).name == root and request['output'] == physical + '/prepared/native-observation', 'exact original physical capture root')
    command = launch['argv']; split = command.index('--')
    properties = dict(x.removeprefix('--property=').split('=', 1) for x in command[:split] if x.startswith('--property='))
    repository = properties['WorkingDirectory']
    source = doc('SOURCE_INPUTS.json')
    need(len(source['files']) == 72 and source['head'] == HEAD, 'all72 actual committed source controls')
    for row in source['files']:
        prefix = 'tools/current_runtime/current110_scalartype_v1/'
        need(row['commit_path'].startswith(prefix) and row['path'] == repository + '/' + row['commit_path'], 'actual control path binding')
        control = member('committed-controls/' + row['commit_path'][len(prefix):])
        need(pin(control) == {k: row[k] for k in ('bytes','sha256')}, 'each complete actual committed source input')
    execution = member('prepared/native-observation/actual/report.json')
    native = member('prepared/paired/native-first/heptatorch')
    reference = member('prepared/reference.zip')
    need(pin(execution) == stage['original_native_summary']['report'] and pin(native) == stage['native'], 'whole actual execution and native roles')
    C = load(ORIGINAL / 'CURRENT110_COLD_PAIR.py', '_prepare_actual_cold_constants')
    V = load(ORIGINAL / 'ORIGINAL_R53_VERIFIER.py', '_prepare_actual_r53_constants')
    first_raw, second_raw = args.first.read_bytes(), args.second.read_bytes()
    need(pin(first_raw) == C.ident(C.ARCHIVES[0]) and pin(second_raw) == C.ident(C.ARCHIVES[1]), 'both exact independent original cold artifacts')
    need(pin(reference) == V.LOCKS['reference'], 'unchanged original reference bytes')
    with zipfile.ZipFile(args.first) as first:
        source_prefix = 'restored/source82/tools/current_runtime/source/'
        before = first.read(source_prefix + 'manifest.json'); manifest = V.strict_json(before)
        need(V.json_bytes(manifest) == before and 'expected_native_sha256' not in manifest and len(manifest['units']) == 64, 'whole original canonical64 manifest')
        build = V.strict_json(first.read('native/result/cold/build.json'))
        need(build['native_sha256'] == C.NATIVE['sha256'] and first.read('native/result/cold/heptatorch') == native, 'full original first native image')
        actual_objects = {row['name']: row for row in build['units']}
        manifest['expected_native_sha256'] = C.NATIVE['sha256']
        sources = {}
        for row in manifest['units']:
            need('expected_object_sha256' not in row, 'no inherited object product claim')
            obj = first.read('native/result/cold/' + row['name'] + '.o')
            need(pin(obj)['sha256'] == actual_objects[row['name']]['object_sha256'], 'entire actual original object bytes')
            row['expected_object_sha256'] = pin(obj)['sha256']
        for row in [manifest['runtime']] + manifest['units']:
            member_raw = first.read(source_prefix + row['path'])
            need(pin(member_raw)['sha256'] == row['sha256'], 'all65 complete canonical HIA source members')
            sources['tools/current_runtime/source/' + row['path']] = member_raw
        after = V.json_bytes(manifest); sources[V.MANIFEST] = after
    reversed_manifest = V.strict_json(after); del reversed_manifest['expected_native_sha256']
    for row in reversed_manifest['units']: del row['expected_object_sha256']
    need(V.json_bytes(reversed_manifest) == before, 'whole canonical manifest product metadata inverse')
    fixed = {'archive': ACTUAL_PIN, 'artifact_id': 18319448807, 'run_id': outer['run_id'], 'attempt': outer['attempt'], 'head': HEAD,
             'job_id': 163901753800, 'members': len(infos), 'logical_bytes': sum(i.file_size for i in infos),
             'capture_prefix': root, 'output_root': physical, 'repository_root': repository,
             'python': command[split+1], 'execution_owner': properties['User'], 'execution_group': properties['Group'],
             'control_count': len(source['files']), 'source_inputs': pin(member('SOURCE_INPUTS.json')),
             'request': pin(member('prepared/NATIVE_REQUEST.json')), 'execution': pin(execution),
             'outer_report': pin(member('REPORT.json')), 'qualification_manifest': pin(after)}
    foundation = (HERE/'verifier-foundation-01/CURRENT110_VERIFIER_BASE.source').read_bytes()
    need(pin(foundation) == {'bytes':148192,'sha256':'f1a6adc29aea0b8972695f204461cde6d272f78c472be8869ceed167de129d6f'}, 'entire whole-inverse verifier foundation')
    callback = (HERE/'CURRENT110_CALLBACK.source').read_bytes()
    driver = (ORIGINAL/'ORIGINAL_CI_DRIVER.py').read_bytes()
    duration_node = next(n for n in ast.parse(driver).body if isinstance(n, ast.FunctionDef) and n.name == 'duration_seconds')
    duration = b''.join(driver.splitlines(keepends=True)[duration_node.lineno-1:duration_node.end_lineno])
    bind = b'\nCURRENT110_ACTUAL = ' + encode(fixed).rstrip() + b'\n'
    bind += b'Q_LOCK = dict(Q_LOCK, native_root=' + repr(request['output']).encode() + b', native_report=CURRENT110_ACTUAL["execution"], native_source=' + repr(request['observer']).encode() + b', native_config=' + repr(request['config']).encode() + b')\n'
    bind += b'LOCKS = dict(LOCKS, source=' + repr(stage['source']).encode() + b', native=NATIVE, execution=CURRENT110_ACTUAL["execution"])\n'
    module_source = foundation + b'\n' + duration + bind + b'\n' + callback
    ast.parse(module_source)
    need(not [n for n in ast.walk(ast.parse(module_source)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in ('exec','eval','compile','open','__import__')], 'static source-owned immutable callback without evidence execution')
    out.mkdir(); written=[]
    selected_source = out/'tools/acceptance_verifiers/puretype48_current110_v1.py'
    written.append(put(selected_source,module_source))
    written.append(put(out/'tools/acceptance_verifiers/puretype48_r53_v1.py',(ORIGINAL/'ORIGINAL_R53_VERIFIER.py').read_bytes()))
    written.append(put(out/'tools/acceptance_contracts.py',(HERE/'original-r53/acceptance_contracts.py').read_bytes()))
    written.append(put(out/'tools/check_acceptance.py',(HERE/'selector-01/tools/check_acceptance.py').read_bytes()))
    current=load(selected_source,'_prepare_current110_observed_source')
    need(current.LOCKS['reference'] == V.LOCKS['reference'] and set(k for k in V.Q_LOCK if current.Q_LOCK[k] != V.Q_LOCK[k]) == {'native_root','native_report','native_source','native_config'}, 'only actual native root/report/source/config rebound')
    need(set(k for k in V.LOCKS if current.LOCKS[k] != V.LOCKS[k]) == {'source','native','execution'}, 'only actual source/native/execution roles rebound')
    roles={'native_image':native,'build':first_raw,'build_second':second_raw,'execution':execution,'reference':reference,'readback':raw}
    role_total=sum(map(len,roles.values())); source_total=sum(map(len,sources.values()))
    need(role_total+source_total < 256*1024*1024, 'same original total immutable admission ceiling')
    for role,name in FILES.items():written.append(put(out/'evidence'/name,roles[role]))
    for name,source_raw in sources.items():written.append(put(out/name,source_raw))
    evidence={role:{'path':'evidence/'+name,**pin(roles[role])} for role,name in FILES.items()}
    engine=pin((out/'tools/acceptance_contracts.py').read_bytes())
    claims={}
    for number,name in enumerate(NAMES):
        envelope={'schema':'heptatorch.full-contract-evidence.v1','upstream_commit':'31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457','contract':{'kind':'native','name':name},'verifier_id':'heptatorch.puretype48-complete-native-current110.v1','verifier_source_sha256':pin(module_source)['sha256'],'admission_engine_sha256':engine['sha256'],'runtime_manifest_sha256':pin(after)['sha256'],'files':evidence}
        claim_raw=encode(envelope);claim_name='qualification/claim-%d.json'%number
        written.append(put(out/claim_name,claim_raw));claims[name]={'path':claim_name,**pin(claim_raw)}
    scope_raw=(HERE/'original-r53/SCOPE_INPUTS.json').read_bytes()
    need(pin(scope_raw)=={'bytes':842873,'sha256':'05f4b2a6752922cb5405a10f6ae49c09d3373cf258e0851a834d45a815c9ac9b'},'entire original six-member accounting scope')
    scope=json.loads(scope_raw); scope_before={};scope_after={}
    for name,row in scope['files'].items():
        member_raw=row['utf8'].encode();need(pin(member_raw)=={k:row[k] for k in ('bytes','sha256')},'original complete scope member');scope_before[name]=member_raw
    scope_after=dict(scope_before)
    inventory=json.loads(scope_before['compatibility/upstream-schemas.json']); changed=copy.deepcopy(inventory);matched=[]
    for row in changed['schemas']:
        if row['schema'] in claims:
            need(row['status']=='unimplemented' and 'qualification' not in row,'exact original unqualified row')
            row['status']='qualified';row['qualification']=claims[row['schema']];matched.append(row['schema'])
    need(len(matched)==2 and set(matched)==set(NAMES),'exact original two declarations')
    reverse=copy.deepcopy(changed)
    for row in reverse['schemas']:
        if row['schema'] in claims:row['status']='unimplemented';del row['qualification']
    need(reverse==inventory,'whole original declaration metadata inverse')
    scope_after['compatibility/upstream-schemas.json']=(json.dumps(changed,indent=2,ensure_ascii=False,allow_nan=False)+'\n').encode()
    old=b'"full_upstream_schema_parity_count": 0';new=b'"full_upstream_schema_parity_count": 2'
    cap=scope_before['compatibility/capabilities.json'];need(cap.count(old)==1,'unique original zero parity count')
    scope_after['compatibility/capabilities.json']=cap.replace(old,new)
    need(scope_after['compatibility/capabilities.json'].replace(new,old)==cap,'whole parity count inverse')
    for name,member_raw in scope_after.items():written.append(put(out/name,member_raw))
    inverse={'schema':'heptatorch.current110.scalartype.complete-profile-source-inverses.v1','source_foundation':pin(foundation),'duration':{'original_driver':pin(driver),**pin(duration),'utf8':duration.decode()},'binding_source':{'utf8':bind.decode(),**pin(bind)},'callback':pin(callback),'current110_actual':fixed,'Q_LOCK':{'before':V.Q_LOCK,'after':current.Q_LOCK},'LOCKS':{'before':V.LOCKS,'after':current.LOCKS},'manifest':{'before':{**pin(before),'utf8':before.decode()},'after':{**pin(after),'utf8':after.decode()}},'scope':[{'path':name,'before':{**pin(scope_before[name]),'utf8':scope_before[name].decode()},'after':{**pin(scope_after[name]),'utf8':scope_after[name].decode()}} for name in sorted(scope_before)],'default_engine_whole_bytes_unchanged':True,'default_R53_verifier_whole_bytes_unchanged':True,'HIA_source_bytes_changed':False,'main_default_accounting_changed':False}
    written.append(put(out/'PREPARATION_WHOLE_INVERSES.json',encode(inverse)))
    written.append(put(out/'COMPLETE_ACTUAL_CENSUS.json',encode({'archive':ACTUAL_PIN,'members':census})))
    report={'schema':'heptatorch.current110.scalartype.observed-profile-preparation.v1','status':'PASS_COMPLETE_OBSERVED_PROFILE_PREPARED_NOT_ADMITTED','actual':fixed,'source_files':len(sources),'source_bytes':source_total,'evidence_bytes':role_total,'immutable_total_bytes':role_total+source_total,'written':written,'registration_or_qualification_executed':False,'new_native_execution':False,'new_reference_execution':False,'whole_pytorch_rewrite_complete':False}
    put(out/'PREPARATION_REPORT.json',encode(report));archive.close()
    print(json.dumps({'status':report['status'],'output':str(out),'files':len(written),'immutable_total_bytes':report['immutable_total_bytes'],'verifier':pin(module_source),'manifest':pin(after)},sort_keys=True))
    return 0
if __name__=='__main__':raise SystemExit(main())
