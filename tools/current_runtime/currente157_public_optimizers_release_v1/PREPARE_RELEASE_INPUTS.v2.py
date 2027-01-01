#!/usr/bin/env python3
"""Bind the complete e157 source/image and unify the actually exercised client14."""
import ast
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import time

B = Path('/workspace/library-files/heptatorch-execution-cp175')
OLD = B / 'precision/current8b83_mov32_f64_rank64_sgd_duplicates_release_v1'
ROOT = Path(__file__).resolve().parent
PACKAGE = B / 'owner/adam-lowprecision-rankn-v1/metadata-rebind-second-refusal-v1/actual-source-v1/result/package'
NATIVE = B / 'source/adam-lowp-rankn-e157e693-native65-machine64-v1/nativee157e693-lowp-adam-rankn-local-v1'
MACHINE = B / 'source/adam-lowp-rankn-e157e693-native65-machine64-v1/machine-v1/controls/result'
CLIENT_ROOT = B / 'owner/adam-lowprecision-rankn-v1/client-v1'
PARENT_CLIENT = B / 'precision/final-metadata-image-regressions-v1/basis-v1/basis/client/heptatorch'
LAYOUT = B / 'root-lowp-highrank-native-v1/controls-e157-v3'
PROFILE = dict(bytes=38681, sha256='7cfec40d8195a44bb20b4e6ce79153356b0dfc19cbc7ca2415f43fd4e1973ae8')
RUNTIME = dict(bytes=16107085, sha256='e157e6931a62bd284e3902aa0fb024cc03f646a029c8f77367382f8f442c1719')
IMAGE = dict(bytes=16666624, sha256='186407062da0988707d881e886854680d524a4cd43e00c314d009e1636392ca6')
COUNTS = dict(functions=4634, blocks=45030, instructions=213070, units_planned=64)
ORIGINAL14 = dict(blocks=2560, blocks_per_function=256, functions=256, image_bytes=16777216,
                  instructions=8192, link_bytes=33554432, object_bytes=1048576, objects=64,
                  parameters=16, results=3, source_bytes=1048576, stack_bytes=8388608,
                  stack_path_bytes=8384512, stack_reserve_bytes=4096)
FIXED = {
 'BUILD_RELEASE.py': (11302, 'e3ea1a82da59aa4e85a67fbccb2433b843c3fead79a91ced0648c9f0904fd3ff'),
 'INSTALL_TEMPLATE.py': (7946, '728b86fe8ecda286dab5441ae4752a70313d931e1578570240383a7d28156c98'),
 'CHECK_INSTALL.py': (8446, '10ddf7a01c9e1dff6bb2abc9e94577007551e47b392a4f460f329623654d828b'),
 'RUN_NATIVE_API_ONCE.py': (3705, '8b2a92d11de429df63faf359256c0017f068dbda54d533a81af21d734bcc7f3f'),
 'basis/ENTRY.py': (11421, 'a18fd45520cd432482180d9236bff82214a6dd0e1058d89ceeed8338ad681a20'),
 'basis/LICENSE': (3624, '56949dad217187f33c66bd498606b9408143c23f3f4066ea17a3fd86cc0ba8de'),
 'basis/NOTICE': (414, 'f4f96374ea60ea4722994cf2abab0ed9d7b02945492906785297c952bb6f302f'),
}

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def content(raw):
    return {k: pin(raw)[k] for k in ('bytes', 'sha256')}

def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False)+'\n').encode()

def physical(path):
    need(not any(p.is_symlink() for p in (path, *path.parents)), 'ordinary input path')
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode), 'regular input file')
    return tuple(str(getattr(s, 'st_'+k)) for k in ('dev','ino','mode','size','mtime_ns','ctime_ns'))

def read(path, expected, watched):
    before = physical(path)
    raw = path.read_bytes()
    want = expected if isinstance(expected, dict) else dict(zip(('bytes','sha256'), expected))
    need(content(raw) == {k:want[k] for k in ('bytes','sha256')} and physical(path) == before,
         'whole fixed input '+str(path))
    watched[str(path)] = dict(content=pin(raw), physical_decimal=before)
    return raw

def put(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        need(stream.write(raw) == len(raw), 'complete create-only write')
        stream.flush()
    need(path.read_bytes() == raw, 'whole output readback')
    return dict(path=str(path), **pin(raw))

def methods(raw):
    result = {}
    lines = raw.decode().splitlines(keepends=True)
    tree = ast.parse(raw)
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            for fn in node.body:
                if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    first = min([fn.lineno]+[d.lineno for d in fn.decorator_list])-1
                    result[node.name+'.'+fn.name] = ''.join(lines[first:fn.end_lineno]).encode()
    return result

def derive(raw, replacements):
    text = raw.decode()
    edits = []
    for before, after in replacements:
        need(before != after and text.count(before) == 1, 'unique full source substitution')
        text = text.replace(before, after)
        edits.append(dict(before=before, after=after))
    reverse = text
    for edit in reversed(edits):
        need(reverse.count(edit['after']) == 1, 'unique inverse substitution')
        reverse = reverse.replace(edit['after'], edit['before'])
    need(reverse.encode() == raw, 'whole original controller restored')
    ast.parse(text)
    return text.encode(), dict(before=pin(raw), after=pin(text.encode()), before_utf8=raw.decode(),
                               after_utf8=text, edits=edits, whole_forward_and_reverse=True)

def main():
    resource.setrlimit(resource.RLIMIT_CPU, (10,10))
    resource.setrlimit(resource.RLIMIT_AS, (256<<20,256<<20))
    signal.alarm(15)
    os.nice(max(0,19-os.nice(0)))
    started, cpu = time.monotonic(), time.process_time()
    watched = {}
    original = {name:read(OLD/name,want,watched) for name,want in FIXED.items()}
    profile = json.loads(read(PACKAGE/'PROFILE.json', PROFILE, watched))
    need(profile['source_counts'] == COUNTS and profile['original14_limits'] == ORIGINAL14
         and profile['runtime_qualified'] is False and profile['full_pytorch_rewrite_complete'] is False,
         'complete unchanged source population, limits, and scope')
    expected = dict(profile['files'])
    for role in ('builder','stack_inspector'):
        row = profile[role]
        need(row['path'] not in expected, 'unique package helper')
        expected[row['path']] = row
    expected['PROFILE.json'] = PROFILE
    need(len(expected) == 113 and {p.relative_to(PACKAGE).as_posix() for p in PACKAGE.rglob('*') if p.is_file()} == set(expected),
         'all113 exact source membership')
    for name, want in sorted(expected.items()):
        read(PACKAGE/name, want, watched)
    need(expected['source82/tools/current_runtime/source/runtime.hepta'] == RUNTIME, 'whole runtime pin')
    read(NATIVE/'cold/heptatorch', IMAGE, watched)
    native_raw = read(NATIVE/'REPORT.json', (234933,'fe9ac2fad5153f5edb1dc6cbd8c8f94d7cfc3f85344d7e74ff7845efce1a577d'), watched)
    native = json.loads(native_raw)
    need(native['status'] == 'PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY' and native['exit_code'] == 0
         and native['stdout_EOF'] is True and native['stderr_EOF'] is True and native['whole_inputs_after_equal'] is True
         and native['original14_limits'] == ORIGINAL14, 'actual full65 evidence, no inherited application')
    machine_raw = read(MACHINE/'REPORT.json',(199415,'6492ddf061640db9cbbe44cb54736c661899b0f48cb62b5e4abd60489d1ab706'),watched)
    machine = json.loads(machine_raw)
    need(machine['status'] == 'PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'
         and machine['units_decoded'] == 64 and machine['imported_call_occurrences'] == 27263
         and {k:machine['native'][k] for k in ('bytes','sha256')} == IMAGE
         and machine['all14_limits_unchanged'] is True and machine['all_inputs_unchanged'] is True,
         'complete actual same-image MACHINE64 evidence')
    cm_raw = read(CLIENT_ROOT/'CLIENT14_MANIFEST.json', (2683,'37962526aa012d4825a3bcd8ff1391f83b5543221b0d96bdb60ca39039eb9987'),watched)
    cm = json.loads(cm_raw)
    need(len(cm) == 14 and {p.name for p in (CLIENT_ROOT/'client/heptatorch').glob('*.py')} == set(cm)
         and {p.name for p in PARENT_CLIENT.glob('*.py')} == set(cm), 'both complete14 client populations')
    client_rows, comparison = [], []
    old_optim = read(PARENT_CLIENT/'optim.py',(77788,'821a8bbe14f31c730d0312972ca4844ebe7356ed5ee9bb68209f664414aaa3c8'),watched)
    new_optim = read(CLIENT_ROOT/'client/heptatorch/optim.py',cm['optim.py'],watched)
    removed = ('        if metadata.dtype in (float16, bfloat16) and len(metadata.shape) > 4:\n'
               '            raise NotImplementedError("native Half/BFloat16 Adam currently exposes rank-0..4 parameters")\n').encode()
    old_doc = b'F32/F64 rank-0..64 and Half/BFloat16 rank-0..4 parameters'
    new_doc = b'Half/BFloat16/F32/F64 rank-0..64 parameters'
    need(old_optim.count(removed) == 1 and old_optim.count(old_doc) == 1
         and old_optim.replace(removed,b'').replace(old_doc,new_doc) == new_optim,
         'exact rank admission removal and matching class documentation')
    before_methods, after_methods = methods(old_optim), methods(new_optim)
    need(before_methods.keys() == after_methods.keys(), 'unchanged complete method population')
    changed = [n for n in before_methods if before_methods[n] != after_methods[n]]
    need(changed == ['Adam._parameter'], 'all optimizer algorithms except explicit rank admission byte identical')
    for name,want in sorted(cm.items()):
        raw = read(CLIENT_ROOT/'client/heptatorch'/name,want,watched)
        need(pin(raw) == want, 'complete three-hash client manifest')
        if name != 'optim.py':
            need(read(PARENT_CLIENT/name,want,watched) == raw, 'all13 other modules byte identical')
        put(ROOT/'basis/client/heptatorch'/name, raw)
        client_rows.append(dict(path='basis/client/heptatorch/'+name, **pin(raw)))
        comparison.append(dict(path=name, before=pin(old_optim) if name=='optim.py' else pin(raw), after=pin(raw), equal=name!='optim.py'))
    relation = dict(schema='heptatorch.e157.release.unified-client14.complete-relation.v1',
                    client_files=comparison, old_optim_utf8=old_optim.decode(), new_optim_utf8=new_optim.decode(),
                    before=pin(old_optim), after=pin(new_optim), removed_utf8=removed.decode(),
                    documentation_before_utf8=old_doc.decode(), documentation_after_utf8=new_doc.decode(),
                    complete_text_edits=2, functional_method_edits=1,
                    changed_methods=changed, complete_method_population=len(before_methods),
                    old_method_utf8=before_methods['Adam._parameter'].decode(),
                    new_method_utf8=after_methods['Adam._parameter'].decode(),
                    all_other_methods_whole_bytes_identical=True, all13_modules_identical=True,
                    whole_forward_and_reverse=True, no_numeric_algorithm_change=True)
    relation_row = put(ROOT/'CLIENT14_COMPLETE_INVERSE.json',enc(relation))
    put(ROOT/'basis/CLIENT14_MANIFEST.json',cm_raw)
    layout_raw = read(LAYOUT/'actual-native-layout12-v1/result/REPORT.json',
                      (3193313,'18cbbc751d143b8544c8286b337a882bffc1cb0a2086f30cbcc1bfe646cff261'),watched)
    layout = json.loads(layout_raw)
    terminal_raw = read(LAYOUT/'actual-native-layout12-v1/process/TERMINAL.json',
                        (9147,'42d5f8e996272c720351825d43d125e137a0bba3d4f8f1751cf76be093bb7c4f'),watched)
    terminal = json.loads(terminal_raw)
    need(layout['status'] == 'PASS_ACTUAL_NATIVE_ADAM_LOWP_RANKN_LAYOUT12_ALL108_FIXED_TORCH_STAGES'
         and layout['completed_cases'] == layout['passed_cases'] == 12 and layout['completed_stages'] == 108
         and terminal['status'] == 'PASS_COMPLETE_REQUESTED_COHORT_AND_ORIGINAL_TERMINAL', 'actual unified-client prior108 evidence')
    for name,want in cm.items():
        matches = [x for x in layout['whole_inputs_before'] if x['path'] == str(CLIENT_ROOT/'client/heptatorch'/name)]
        need(len(matches) == 1 and matches[0]['content'] == want, 'actual prior full14 client binding')
    index = dict(schema='heptatorch.e157.release.unified-client14.capture-index.v1',files=client_rows,
                 client_manifest=pin(cm_raw),source_relation={k:relation_row[k] for k in ('bytes','sha256','git_blob_sha')},
                 actual_prior_layout12=pin(layout_raw), actual_prior_terminal=pin(terminal_raw),
                 prior_evidence_not_claimed_as_new_installation=True,new_native_execution_in_this_binding=False)
    index_raw = enc(index)
    put(ROOT/'basis/CLIENT14_CAPTURE_INDEX.json', index_raw)
    for name in ('INSTALL_TEMPLATE.py','RUN_NATIVE_API_ONCE.py','basis/ENTRY.py','basis/LICENSE','basis/NOTICE'):
        put(ROOT/name,original[name])
    put(ROOT/'original/BUILD_RELEASE.py',original['BUILD_RELEASE.py'])
    put(ROOT/'original/CHECK_INSTALL.py',original['CHECK_INSTALL.py'])
    entry_old = 'EXPECTED_PROFILE = {"bytes":49864,"sha256":"3871b4cd0a56a82adc0a3cb28b6b18b34f9f1b5a6ad27976c026cd1efa09d46d"}'
    entry_new = 'EXPECTED_PROFILE = '+json.dumps(PROFILE,separators=(',',':'))
    need(original['basis/ENTRY.py'].decode().count(entry_old) == 1, 'original fixed source ENTRY literal')
    future_entry = original['basis/ENTRY.py'].decode().replace(entry_old,entry_new).encode()
    old_constants = {n.targets[0].id:ast.literal_eval(n.value) for n in ast.parse(original['BUILD_RELEASE.py']).body
                     if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
    edits = []
    for name,value in (('PROFILE',PROFILE),('RUNTIME',RUNTIME),('IMAGE',IMAGE),('CAPTURE_INDEX',content(index_raw))):
        edits.append((name+' = '+json.dumps(old_constants[name]),name+' = '+json.dumps(value)))
    edits.extend([
        ('{"functions": 4540, "blocks": 44506, "instructions": 210363, "units_planned": 64}',
         '{"functions": 4634, "blocks": 45030, "instructions": 213070, "units_planned": 64}'),
        ('HeptaTorch_current8b83_mov32_f64_rank64_sgd_duplicates_release_v1.zip','HeptaTorch_currente157_public_optimizers_release_v1.zip'),
        ('"name": "current8b83_mov32_f64_rank64_sgd_duplicates_release_v1"','"name": "currente157_public_optimizers_release_v1"'),
        ('complete root v2 113-file package and exact runtime/profile hashes; publication handled separately',
         'complete e157 113-file package and exact runtime/profile hashes; publication handled separately'),
        ('{"bytes": 215980, "sha256": "55c7c8e5924e6e7836a3d1d873413c078f9d6c164f6fb522ea13740c833958b8"}',json.dumps(content(native_raw))),
        ('"client_from_complete_F64_rank64_native20_and_duplicate_SGD_binding"','"client_from_complete_e157_optimizers_and_highrank_lowprecision_Adam_binding"'),
        ('{"bytes": 11422, "sha256": "7bde45e9834b5dfba4cdaf34fdfbce0383b3508cfea07fb20ef0ef9d98490c9e"}',json.dumps(content(future_entry))),
    ])
    builder, builder_relation = derive(original['BUILD_RELEASE.py'], edits)
    put(ROOT/'BUILD_RELEASE.py', builder)
    put(ROOT/'BUILD_RELEASE_COMPLETE_INVERSE.json',enc(builder_relation))
    identity = dict(schema='heptatorch.e157.offline-release.identity.v1',name='currente157_public_optimizers_release_v1',
                    source_package=str(PACKAGE),source_profile=PROFILE,runtime=RUNTIME,source_counts=COUNTS,
                    native_image=str(NATIVE/'cold/heptatorch'),image=IMAGE,toolchain=profile['toolchain'],
                    original14_limits=ORIGINAL14,native_report=pin(native_raw),machine_report=pin(machine_raw),
                    client_manifest=pin(cm_raw),client_capture_index=pin(index_raw),source_entry=content(future_entry),
                    source_package_and_image_unchanged=True,default_or_main_changed=False,
                    new_compiler_or_new_source_requires_new_exact_identity_and_new_verification=True,
                    planned_new_install_smoke_cases=2,planned_unified_client_reference_indices=[0],
                    full_reference_or_prior_cohort_reexecution=False)
    put(ROOT/'RELEASE_IDENTITY.json',enc(identity))
    for name,row in watched.items():
        path=Path(name)
        need(physical(path)==row['physical_decimal'] and pin(path.read_bytes())==row['content']
             and physical(path)==row['physical_decimal'], 'all inputs completely unchanged')
    report = dict(schema='heptatorch.e157.release.preparation.v1',status='PASS_COMPLETE_SOURCE_IMAGE_CLIENT_AND_CONTROL_RELATIONS',
                  complete_source_files=113,complete_client_files=14,changed_client_methods=changed,
                  builder_complete_inverse=True,source_package_unchanged=True,image_unchanged=True,
                  native_executed=False,Torch_executed=False,VM_executed=False,compiler_executed=False,
                  inputs=watched,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,
                  limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=256<<20,nice=19))
    put(ROOT/'PREPARATION_REPORT.json',enc(report))
    print(json.dumps({k:report[k] for k in ('status','complete_source_files','complete_client_files','changed_client_methods','CPU_seconds','wall_seconds')},sort_keys=True),flush=True)
    signal.alarm(0)

if __name__ == '__main__':
    main()
