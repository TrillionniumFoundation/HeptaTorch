#!/usr/bin/env python3
"""Bind the complete 240d source, unified client16 and exact native image for offline delivery."""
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
ROOT = Path(__file__).resolve().parent
OLD = B / 'precision/currente157_public_optimizers_release_v1'
PACKAGE = Path('/tmp/heptatorch-owner-mean-broadcast-b7-v1/constructed-v1/package')
CLIENT_ROOT = B / 'owner/optimizer-scheduler-v1/constant-lr-v1/d5-composition-v1/client16-v1'
NATIVE = Path('/tmp/heptatorch-root-integrated-runtime-v7/native65')
MACHINE = B / 'root-integrated-runtime-v7/durable-machine/controls/result'
BINDING = B / 'root-integrated-runtime-v7/native-binding-v1/NATIVE_IMAGE_BINDING.json'
PROFILE = dict(bytes=86249, sha256='c22febfb63f43bd021b8f3d3d921a0c61bc217c029eabe3b31492ced3d2a6314')
RUNTIME = dict(bytes=16237479, sha256='240d43410815cfb9c57d0c18c70e176330b4a2b5bcec9bf3c1fc62978e9d74b7')
IMAGE = dict(bytes=16384000, sha256='dc7da3f55fe58a7ce9512760f89ce2d5bc2e5426822659d5fe13f6cb2f94e9c4')
ENTRY = dict(bytes=11421, sha256='5bafa21593eff55e4cf4b765853748ed2c8e706604e8065296c469a2825be68f')
CLIENT_MANIFEST = dict(bytes=3088, sha256='b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d')
COUNTS = dict(functions=4671, blocks=45335, instructions=215204, units_planned=64)
ORIGINAL14 = dict(blocks=2560, blocks_per_function=256, functions=256, image_bytes=16777216,
                  instructions=8192, link_bytes=33554432, object_bytes=1048576, objects=64,
                  parameters=16, results=3, source_bytes=1048576, stack_bytes=8388608,
                  stack_path_bytes=8384512, stack_reserve_bytes=4096)
FIXED = {
    'BUILD_RELEASE.py': (11279, '5a8028431b5c97b370fe0cadbcdab67414166e5fef1238539266588abec7d96d'),
    'INSTALL_TEMPLATE.py': (7946, '728b86fe8ecda286dab5441ae4752a70313d931e1578570240383a7d28156c98'),
    'RUN_NATIVE_API_ONCE.py': (3705, '8b2a92d11de429df63faf359256c0017f068dbda54d533a81af21d734bcc7f3f'),
    'RUN_BOUNDED.py': (3914, '20d35dfb27f469c468512c0fdbd0479da9f86a771221fd6863ca221682d756f8'),
    'validation-controls/CHECK_INSTALL.py': (8446, '1630e3b51eee5a6393c75bff54a2bce5071d2dda4abc93398ef353107b2367cb'),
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
    return tuple(str(getattr(s, 'st_'+k)) for k in ('dev','ino','mode','nlink','size','mtime_ns','ctime_ns'))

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

def derive(raw, replacements):
    text = raw.decode()
    edits = []
    for before, after, count in replacements:
        need(before != after and text.count(before) == count, 'exact source substitution: '+before[:100])
        text = text.replace(before, after)
        edits.append(dict(before=before, after=after, occurrences=count))
    reverse = text
    for edit in reversed(edits):
        need(reverse.count(edit['after']) == edit['occurrences'], 'exact inverse substitution: '+edit['after'][:100])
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
    profile_raw = read(PACKAGE/'PROFILE.json', PROFILE, watched)
    profile = json.loads(profile_raw)
    need(profile['source_counts'] == COUNTS and profile['original14_limits'] == ORIGINAL14
         and profile['runtime_qualified'] is False and profile['full_pytorch_rewrite_complete'] is False,
         'complete source population, original limits and scope')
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
    entry_raw = read(PACKAGE.parent/'ENTRY.py', ENTRY, watched)
    read(NATIVE/'cold/heptatorch', IMAGE, watched)
    native_raw = read(NATIVE/'REPORT.json', (201866,'3984d1df8a7362122ccb61abf5670ccd1e345e09a4185d089c81500173909526'), watched)
    machine_raw = read(MACHINE/'REPORT.json', (141349,'b4df4ccc88b1d903ffcab3fe387223d6c3772f372f190154541aaa4c358e9fee'), watched)
    binding_raw = read(BINDING, (255914,'85a0d44f61bdd8d82f564c9f2eaf685d1d2102640940f2cfe3bb74239f52a337'), watched)
    native, machine = json.loads(native_raw), json.loads(machine_raw)
    need(native['status'] == 'PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY' and native['exit_code'] == 0
         and native['stdout_EOF'] is True and native['stderr_EOF'] is True
         and native['whole_inputs_after_equal'] is True and native['original14_limits'] == ORIGINAL14,
         'complete actual native65 evidence')
    need(machine['status'] == 'PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'
         and machine['units_decoded'] == 64 and machine['imported_call_occurrences'] == 27476
         and {k:machine['native'][k] for k in ('bytes','sha256')} == IMAGE
         and machine['all14_limits_unchanged'] is True and machine['all_inputs_unchanged'] is True,
         'complete actual same-image MACHINE64 evidence')
    cm_raw = read(CLIENT_ROOT/'MANIFEST.json', CLIENT_MANIFEST, watched)
    cm = json.loads(cm_raw)
    client = CLIENT_ROOT/'client/heptatorch'
    need(len(cm) == 16 and {p.relative_to(client).as_posix() for p in client.rglob('*') if p.is_file()} == set(cm),
         'complete recursive client16 membership')
    client_rows = []
    for name, want in sorted(cm.items()):
        raw = read(client/name,want,watched)
        need(pin(raw) == want, 'whole three-hash client manifest')
        put(ROOT/'basis/client/heptatorch'/name, raw)
        client_rows.append(dict(path='basis/client/heptatorch/'+name, **pin(raw)))
    put(ROOT/'basis/CLIENT16_MANIFEST.json',cm_raw)
    index = dict(schema='heptatorch.240d.release.client16.capture-index.v1', files=client_rows,
                 client_manifest=pin(cm_raw), native_image=IMAGE, source_runtime=RUNTIME,
                 new_native_execution_in_this_binding=False, application_qualification_separate=True)
    index_raw = enc(index)
    put(ROOT/'basis/CLIENT16_CAPTURE_INDEX.json', index_raw)
    for name in ('RUN_BOUNDED.py','RUN_NATIVE_API_ONCE.py','basis/LICENSE','basis/NOTICE'):
        put(ROOT/name,original[name])
    put(ROOT/'basis/ENTRY.py',entry_raw)
    put(ROOT/'original/BUILD_RELEASE.py',original['BUILD_RELEASE.py'])
    put(ROOT/'original/INSTALL_TEMPLATE.py',original['INSTALL_TEMPLATE.py'])
    put(ROOT/'original/CHECK_INSTALL.py',original['validation-controls/CHECK_INSTALL.py'])
    template, template_relation = derive(original['INSTALL_TEMPLATE.py'], [
        ('== 130','== 132',3), ('"payload_files": 130','"payload_files": 132',1),
        ('manifest["client_file_count"] == 14','manifest["client_file_count"] == 16',1),
        ('"client_files": 14','"client_files": 16',1),
    ])
    put(ROOT/'INSTALL_TEMPLATE.py',template)
    put(ROOT/'INSTALL_TEMPLATE_COMPLETE_INVERSE.json',enc(template_relation))
    old_constants = {n.targets[0].id:ast.literal_eval(n.value) for n in ast.parse(original['BUILD_RELEASE.py']).body
                     if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
    edits = []
    for name,value in (('PROFILE',PROFILE),('RUNTIME',RUNTIME),('IMAGE',IMAGE),('ENTRY',ENTRY),('CAPTURE_INDEX',content(index_raw))):
        edits.append((name+' = '+json.dumps(old_constants[name]),name+' = '+json.dumps(value),1))
    old_client = '''    need(len(client_rows) == 14 and {p.name for p in args.client.glob("*.py")} == {Path(r["path"]).name for r in client_rows},
         "complete actually validated client14")
    for row in client_rows:
        name = Path(row["path"]).name
        sources["client/heptatorch/" + name] = (args.client / name, row, 0o644)
'''
    new_client = '''    need(len(client_rows) == 16 and {p.relative_to(args.client).as_posix() for p in args.client.rglob("*") if p.is_file()}
         == {r["path"].removeprefix("basis/client/heptatorch/") for r in client_rows},
         "complete recursive client16")
    need(all(not p.is_symlink() for p in args.client.rglob("*")), "no client symlinks")
    for row in client_rows:
        name = row["path"].removeprefix("basis/client/heptatorch/")
        need(name and not Path(name).is_absolute() and all(p not in (".", "..") for p in Path(name).parts), "canonical client path")
        sources["client/heptatorch/" + name] = (args.client / name, row, 0o644)
'''
    old_entry_start = original['BUILD_RELEASE.py'].decode().index('    old = \'EXPECTED_PROFILE')
    old_entry_end = original['BUILD_RELEASE.py'].decode().index('    entry_row = put(', old_entry_start)
    old_entry = original['BUILD_RELEASE.py'].decode()[old_entry_start:old_entry_end]
    new_entry = '''    old = new = "EXPECTED_PROFILE = " + json.dumps(PROFILE, separators=(",", ":"))
    need(entry_raw.decode().count(new) == 1, "exact source ENTRY profile binding")
    entry = entry_raw
'''
    edits.extend([
        ('"""Package all113 verified source files, validated client14 and exact native image."""','"""Package all113 verified source files, validated client16 and exact native image."""',1),
        ('{"functions": 4634, "blocks": 45030, "instructions": 213070, "units_planned": 64}',json.dumps(COUNTS),1),
        (old_client,new_client,1),
        ('len(sources) == 130','len(sources) == 132',1),
        ('len(archive.infolist()) == 130','len(archive.infolist()) == 132',1),
        ('currente157_public_optimizers_release_v1','current240d4341_unified_runtime_release_v1',2),
        ('"client_file_count": 14, "file_count": 130','"client_file_count": 16, "file_count": 132',1),
        ('complete e157 113-file package','complete 240d 113-file package',1),
        ('{"bytes": 234933, "sha256": "fe9ac2fad5153f5edb1dc6cbd8c8f94d7cfc3f85344d7e74ff7845efce1a577d"}',json.dumps(content(native_raw)),1),
        ('"client_from_complete_e157_optimizers_and_highrank_lowprecision_Adam_binding"','"client_from_complete_240d_unified16_binding"',1),
        ('"compiler_bootstrap_commit": "4310ce67f0f5d4b2e80e3161e37452e92800f6fe"',
         '"compiler_bootstrap_commit": None, "compiler_toolchain": profile["toolchain"]',1),
        (old_entry,new_entry,1),
        ('PASS_COMPLETE_SELF_CONTAINED130','PASS_COMPLETE_SELF_CONTAINED132',1),
        ('"client_files": 14, "payload_files": 130','"client_files": 16, "payload_files": 132',1),
    ])
    builder, builder_relation = derive(original['BUILD_RELEASE.py'], edits)
    put(ROOT/'BUILD_RELEASE.py',builder)
    put(ROOT/'BUILD_RELEASE_COMPLETE_INVERSE.json',enc(builder_relation))
    identity = dict(schema='heptatorch.240d.offline-release.identity.v1', name='current240d4341_unified_runtime_release_v1',
                    source_package=str(PACKAGE), source_profile=PROFILE, runtime=RUNTIME, source_counts=COUNTS,
                    native_image=str(NATIVE/'cold/heptatorch'), image=IMAGE, toolchain=profile['toolchain'],
                    original14_limits=ORIGINAL14, native_report=pin(native_raw), machine_report=pin(machine_raw),
                    source_native_binding=pin(binding_raw), client_manifest=pin(cm_raw), client_capture_index=pin(index_raw),
                    source_entry=ENTRY, source_package_and_image_unchanged=True, default_or_main_changed=False,
                    application_and_formal_CI_qualification_separate=True, planned_install_smoke_cases=2,
                    compiler_or_native_executed_in_preparation=False)
    put(ROOT/'RELEASE_IDENTITY.json',enc(identity))
    for name,row in watched.items():
        path=Path(name)
        need(physical(path)==row['physical_decimal'] and pin(path.read_bytes())==row['content']
             and physical(path)==row['physical_decimal'], 'all complete inputs unchanged')
    report = dict(schema='heptatorch.240d.release.preparation.v1', status='PASS_COMPLETE_SOURCE_IMAGE_CLIENT_AND_CONTROL_RELATIONS',
                  complete_source_files=113, complete_client_files=16, source_package_unchanged=True, image_unchanged=True,
                  builder_complete_inverse=True, installer_complete_inverse=True, source_entry_byte_identical=True,
                  all_complete_inputs_unchanged=True, inputs=watched, CPU_seconds=time.process_time()-cpu,
                  wall_seconds=time.monotonic()-started, limits=dict(CPU_seconds=10, wall_seconds=15, AS_bytes=256<<20, nice=19))
    row=put(ROOT/'PREPARATION_REPORT.json',enc(report))
    print(json.dumps(dict(status=report['status'], report=row, source_files=113, client_files=16,
                         CPU_seconds=report['CPU_seconds'], wall_seconds=report['wall_seconds']),sort_keys=True),flush=True)
    signal.alarm(0)

if __name__ == '__main__':
    main()
