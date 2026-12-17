#!/usr/bin/env python3
"""Execute the actual packet-construction statements on all743 fixed originals."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import resource
import shutil
import sys
import time

HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError(message)
def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual isolated full packet test')
    import argparse
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--basis',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args();root=a.output.absolute();root.mkdir(parents=True,exist_ok=False)
    module=load_module('actual_preserver',HERE/'preserve.py')
    restore=load_module('actual_restore',HERE/'restore.py')
    basis=a.basis.resolve(strict=True)
    raw=(basis/'manifest.json').read_bytes();manifest=json.loads(raw)
    need(module.pin(raw)==dict(bytes=291144,sha256='3238b9e5ca094a782c9c58724877d5ce7c1e1a51412c29cb21bf4121c6b0c6ce'),
         'complete fixed original743 manifest')
    need(manifest['files']==743 and manifest['logical_bytes']==210120581,'complete original743 population')
    start=time.monotonic()
    restored=restore.restore(basis,root/'basis-restored')
    need(restored['files']==743 and restored['logical_bytes']==210120581,'all original physical members')
    package=root/'package';package.mkdir();cas=root/'cas';cas.mkdir()
    members,objects=manifest['members'],manifest['cas']
    seen=set()
    for row in members:
        source=root/'basis-restored'/row['path']
        need(module.file_pin(source)=={k:row[k] for k in ('bytes','sha256')},'whole original input')
        if row['sha256'] not in seen:
            with source.open('rb') as src,(cas/row['sha256']).open('xb') as dst:
                shutil.copyfileobj(src,dst,65536)
            seen.add(row['sha256'])
    need(seen==set(objects),'all original complete objects')
    original=(HERE/'preserve.py').read_bytes()
    text=original.decode()
    first=text.index('    manifest_raw=encoded(manifest);')
    end=text.index("    prefix='evidence/github-ci-complete/'",first)
    import textwrap
    actual=textwrap.dedent(text[first:end])
    need(module.pin(original)==dict(bytes=32010,sha256='9ef62102ac258de91faa61c88cbf1b91062c2cc083059e09335f8c3cbeb83aa5') and actual.count("restore(package,root/'complete-local-readback')")==1,
         'entire actual production packet and physical restore block')
    compile(actual,'<actual unchanged production packet block>','exec')
    attempts=[]
    def audit(event,args):
        if event in ('subprocess.Popen','os.system','os.exec') or event.startswith(
                ('os.fork','os.spawn','os.posix_spawn','socket.')):
            attempts.append(event);raise RuntimeError('no packet child or network execution')
    sys.addaudithook(audit)
    namespace=dict(vars(module));namespace.update(root=root,package=package,cas=cas,
        manifest=manifest,members=members,objects=objects)
    exec(compile(actual,'<actual unchanged production packet block>','exec'),namespace)
    new_index=json.loads((package/'payload-index.json').read_bytes())
    old_index=json.loads((basis/'payload-index.json').read_bytes())
    need(new_index['compressed']==old_index['compressed'] and new_index['tar']==old_index['tar'],
         'complete streamed TAR and XZ equal original unbounded producer')
    need((package/'manifest.json').read_bytes()==raw and not attempts,'whole manifest and zero child/network')
    report=dict(status='PASS_ACTUAL_COMPLETE743_PRODUCTION_STREAM_PACKET_AND_RESTORE',
        files=743,logical_bytes=210120581,original_manifest=module.pin(raw),
        same_complete_original_tar_and_compressed_packet=True,
        actual_preserver=module.pin(original),executed_unchanged_production_block=module.pin(actual.encode()),
        complete_restore_report=module.file_pin(root/'complete-local-readback-restore-report.json'),
        actual_pid=os.getpid(),seconds=time.monotonic()-start,
        peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
        forbidden_child_or_network_attempts=attempts,original_official_ZIP_downloaded=False,
        original_numerical_jobs_rerun=False,Git_refs_modified=False)
    (root/'report.json').write_bytes(module.encoded(report))
    print(json.dumps(report,sort_keys=True),flush=True)
if __name__=='__main__':main()
