#!/usr/bin/env python3
"""Bind newly restored source/client/image entities to complete immutable original bytes."""
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import time

B=Path('/workspace/library-files/heptatorch-execution-cp175/root-integrated-runtime-v7')
R=Path('/workspace/library-files/heptatorch-execution-cp175/root-240d-recovery-v3')
OUT=R/'controls'
OLD_SOURCE='/tmp/heptatorch-owner-mean-broadcast-b7-v1/constructed-v1/package/'
OLD_NATIVE='/tmp/heptatorch-root-integrated-runtime-v7/native65/'
SOURCE=R/'installed/package'
NATIVE=R/'native-restored/originals'
CLIENT=R/'installed/client/heptatorch'

def need(x,m):
    if not x:raise AssertionError(m)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest())

def physical(p):
    need(not any(q.is_symlink() for q in (p,*p.parents)),'ordinary path')
    s=p.stat();need(stat.S_ISREG(s.st_mode),'regular input')
    return [s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns]

WATCH={}
def read(p,expected=None):
    p=Path(p);before=physical(p);raw=p.read_bytes();actual=pin(raw)
    need(physical(p)==before,'unchanged input while reading')
    if expected is not None:
        need(all(actual[k]==v for k,v in expected.items() if k in actual),'whole frozen content '+str(p))
    if str(p) in WATCH:
        need(WATCH[str(p)]['physical']==before and WATCH[str(p)]['content']==actual,'unchanged repeated complete input')
    WATCH[str(p)]=dict(path=str(p),content=actual,physical=before)
    return raw

def descriptor(p,expected=None):
    read(p,expected);return WATCH[str(p)]

def relocate(old):
    if old.startswith(OLD_SOURCE):return SOURCE/old[len(OLD_SOURCE):]
    if old.startswith(OLD_NATIVE):return NATIVE/old[len(OLD_NATIVE):]
    allowed={
        '/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/compact-native-v3/toolchain/stack-linker-session',
        '/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/compact-native-v3/toolchain/stack-module-compiler'}
    need(old in allowed,'explicit complete relocation domain');return Path(old)

def main():
    resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))
    signal.alarm(15);os.nice(max(0,19-os.nice(0)));start,cpu=time.monotonic(),time.process_time()
    original_path=B/'native-binding-v1/NATIVE_IMAGE_BINDING.json'
    original_raw=read(original_path,dict(bytes=255914,sha256='85a0d44f61bdd8d82f564c9f2eaf685d1d2102640940f2cfe3bb74239f52a337'))
    original=json.loads(original_raw)
    need(original['schema']=='heptatorch.integrated240d4341.native65-image-binding.v1'
         and original['completed_native_processes']==65 and original['objects_reused'] is False,
         'exact historical native producer')
    need(len(original['checked_inputs'])==316 and len(original['whole64_objects'])==64,'complete historical binding population')
    for row in original['checked_inputs']:descriptor(relocate(row['path']),row['content'])
    source_raw=read(OUT/'source-process-v1/stdout');source=json.loads(source_raw)
    source_terminal=json.loads(read(OUT/'source-process-v1/TERMINAL.json'))
    need(source['status']=='PASS_COMPLETE110_SOURCE_ONLY' and source['all_inputs_unchanged'] is True
         and source['native_tools_executed'] is False and source['source']['source_sha256']==original['runtime']['content']['sha256'],
         'actual new source gate')
    counts={k:source['source'][k] for k in ('functions','blocks','instructions','units_planned')}
    need(counts==original['source_counts'] and source['source']['complete_core_bodies_matched']==4671
         and source['original14_limits']==original['original14_limits'],'all complete source bodies and original limits')
    need(source_terminal['status']=='PASS' and source_terminal['exit_code']==0
         and source_terminal['stdout_EOF'] and source_terminal['stderr_EOF'],'complete new source terminal')
    restored=json.loads(read(R/'native-restored/RESTORE_REPORT.json'))
    need(restored['status']=='PASS_ALL_ORIGINAL_BYTES_RESTORED' and restored['files']==204 and restored['bytes']==92050140
         and restored['ZIP']['bytes']==16502752 and restored['ZIP']['sha256']=='c2024434921075389ae55bf46bcdd2d929412b7df595bd497f36214194303c55',
         'complete immutable original native archive restoration')
    manifest_raw=read(R/'native-carrier/COMPLETE_ORIGINALS.MANIFEST.json',dict(bytes=108876,sha256='1623a4251c8efd220dd6f7e7b80d9c772365bb27b58fbc5958dd709d425cbdd7'))
    manifest=json.loads(manifest_raw)
    need(len(manifest['files'])==204,'all native original members')
    for row in manifest['files']:descriptor(NATIVE/row['path'],row['content'])
    install_raw=read(R/'installed/INSTALLATION.json');installation=json.loads(install_raw)
    need(installation['status']=='PASS_COMPLETE_OFFLINE_INSTALL' and installation['payload_files']==132
         and installation['source_files']==113 and installation['client_files']==16
         and installation['complete_crc_hash_eof_and_written_file_checks'] is True,'complete new installed package')
    release=json.loads(read(R/'installed/RELEASE.json',dict(bytes=61688,sha256='09d78b1aa238da321bd1842a52ce8ae69a6e5c52ce87916082128d60a5243022')))
    need(release['image']=={k:original['image']['content'][k] for k in ('bytes','sha256')},'same released image bytes')
    for row in release['files']:
        p=R/'installed'/row['path'];descriptor(p,{k:row[k] for k in ('bytes','sha256','git_blob_sha')})
        need(stat.S_IMODE(p.stat().st_mode)==row['mode'],'exact installed mode')
    cm_path=Path('/workspace/library-files/heptatorch-execution-cp175/owner/optimizer-scheduler-v1/constant-lr-v1/d5-composition-v1/client16-v1/MANIFEST.json')
    cm_raw=read(cm_path,dict(bytes=3088,sha256='b96b273417603709a098e1c5b2f79f7b0f46b71d07c874fe6c2d59d33db7628d'));cm=json.loads(cm_raw)
    need(len(cm)==16 and {p.relative_to(CLIENT).as_posix() for p in CLIENT.rglob('*') if p.is_file()}==set(cm),'whole client16 membership')
    for name,expected in cm.items():descriptor(CLIENT/name,expected)
    objects=[]
    for row in original['whole64_objects']:
        objects.append(dict(source=descriptor(relocate(row['source']['path']),row['source']['content']),
                            object=descriptor(relocate(row['object']['path']),row['object']['content']),
                            historical_compile_process=row['process']))
    image=descriptor(R/'installed/bin/heptatorch',original['image']['content'])
    native_image=descriptor(NATIVE/'cold/heptatorch',original['image']['content'])
    need(read(R/'installed/bin/heptatorch')==read(NATIVE/'cold/heptatorch'),'whole installed and original image bytes equal')
    entry=descriptor(R/'release-carrier/ENTRY.py',dict(bytes=11421,sha256='5bafa21593eff55e4cf4b765853748ed2c8e706604e8065296c469a2825be68f'))
    machine_path=B/'durable-machine/controls/result/REPORT.json'
    machine_raw=read(machine_path,dict(bytes=141349,sha256='b4df4ccc88b1d903ffcab3fe387223d6c3772f372f190154541aaa4c358e9fee'))
    machine=json.loads(machine_raw)
    need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY' and machine['units_decoded']==64
         and machine['imported_call_occurrences']==27476
         and {k:machine['native'][k] for k in ('bytes','sha256')}==release['image'],'exact historical complete MACHINE report')
    for name,row in WATCH.items():
        p=Path(name);need(physical(p)==row['physical'] and pin(p.read_bytes())==row['content']
                         and physical(p)==row['physical'],'all complete current inputs unchanged')
    result=dict(schema='heptatorch.integrated240d4341.restored-native-image-binding.v1',
                status='PASS_COMPLETE_NEW_SOURCE_RELEASE_AND_ORIGINAL_NATIVE_ARCHIVE_READBACK',
                runtime=WATCH[str(SOURCE/'source82/tools/current_runtime/source/runtime.hepta')],
                profile=WATCH[str(SOURCE/'PROFILE.json')],image=image,restored_original_image=native_image,
                client_root=str(CLIENT),client_manifest=WATCH[str(cm_path)],entry=entry,
                source_counts=counts,source_units=64,original14_limits=original['original14_limits'],
                whole64_objects=objects,checked_inputs=list(WATCH.values()),
                current_source_gate=dict(report=WATCH[str(OUT/'source-process-v1/stdout')],
                                         terminal=WATCH[str(OUT/'source-process-v1/TERMINAL.json')]),
                source_gate_execution=57918,source_and_native_bytes_from_published_deliveries=True,
                historical_native_build=dict(completed_native_processes=65,objects_reused=False,
                    original_binding=WATCH[str(original_path)],
                    original_build_report=WATCH[str(NATIVE/'cold/build.json')],
                    original_outer_report=WATCH[str(NATIVE/'REPORT.json')]),
                historical_machine_report=WATCH[str(machine_path)],
                restored_original_native_members=204,installed_source_members=113,installed_client_members=16,
                completed_native_processes_this_recovery=0,machine_execution_this_recovery=False,
                native_application_execution_inherited=False,original_physical_identity_inherited=False,
                aggregate_cgroup_qualification=False,full_PyTorch=False,
                qualification_scope='New physical inputs and exact immutable content correspondence; original build/MACHINE execution remains historical.',
                CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start)
    raw=(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();out=OUT/'RECOVERED_NATIVE_IMAGE_BINDING.json'
    with out.open('xb') as f:need(f.write(raw)==len(raw),'complete create-only binding')
    need(out.read_bytes()==raw,'complete binding readback')
    print(json.dumps(dict(status=result['status'],binding=pin(raw),checked_inputs=len(WATCH),objects=64,
                         CPU_seconds=result['CPU_seconds'],wall_seconds=result['wall_seconds'])),flush=True)
    signal.alarm(0)

if __name__=='__main__':main()
