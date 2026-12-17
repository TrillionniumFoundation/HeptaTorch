#!/usr/bin/env python3
"""Reconstruct every selected capture file from fully pinned Git transport files."""
import sys
ATTEMPTS=[]
FORBIDDEN=(
 '/data/heptatorch-half47-lowrank8-common2662-v5',
 '/data/heptatorch-half47-lowrank8-common2662-v6-recovery-v1',
 '/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2',
 '/data/heptatorch-half47-lowrank8-v5-v6-complete-capture-v1',
)
def audit(event,args):
    if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp') or event.startswith(('os.exec','os.spawn')):
        ATTEMPTS.append(event);raise RuntimeError('Git-only reconstruction forbids processes')
    if event=='import' and args and (args[0]=='torch' or str(args[0]).startswith('torch.')):
        ATTEMPTS.append(event);raise RuntimeError('Git-only reconstruction forbids Torch')
    if event=='open' and args and isinstance(args[0],(str,bytes)):
        name=args[0].decode() if isinstance(args[0],bytes) else args[0]
        if 'os' in globals():name=os.path.abspath(name)
        if any(name==root or name.startswith(root+'/') for root in FORBIDDEN):
            ATTEMPTS.append(event);raise RuntimeError('Git-only reconstruction cannot read an original tree')
sys.addaudithook(audit)
import argparse
import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path

HERE=Path(__file__).resolve().parent
if hashlib.sha256((HERE/'common.py').read_bytes()).hexdigest()!='a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471':
    raise AssertionError('whole original complete common source')
spec=importlib.util.spec_from_file_location('capture_git_reconstruction_common',HERE/'common.py')
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)

def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--bundle',type=Path,required=True)
    p.add_argument('--manifest-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    C.need(__debug__ and sys.flags.isolated==sys.flags.no_site==sys.flags.dont_write_bytecode==1,
           'actual isolated unoptimized Git-only reconstruction')
    bundle=a.bundle.resolve(strict=True)
    raw=C.read(bundle/'physical-selection.json')
    C.need(C.bytes_pin(raw)['sha256']==a.manifest_sha256,'whole caller-fixed physical capture selection')
    manifest=json.loads(raw)
    C.need(manifest['schema']=='heptatorch.Half47.complete559-capture-Git-transport.v1'
           and len(manifest['files'])==manifest['selected_files'],'complete physical selection population')
    names=[r['relative_path'] for r in manifest['files']]
    C.need(names==sorted(set(names)),'every selected original relative name exactly once')
    expected={piece['repository_relative'] for row in manifest['files'] for piece in row['representations']}
    current={root+'/'+name for root in ('files','segments')
             if (bundle/root).exists() for name in C.physical_files(bundle/root)}
    C.need(current==expected,'all and only transport files required by the complete original capture')
    output=a.output.absolute();output.mkdir(parents=True,exist_ok=False)
    inputs={};checked=[]
    for row in manifest['files']:
        path=output/C.safe(row['relative_path']);path.parent.mkdir(parents=True,exist_ok=True)
        digest=hashlib.sha256();total=0
        with path.open('xb') as target:
            for piece in row['representations']:
                source=bundle/C.safe(piece['repository_relative'])
                identity=C.identity(source);data=C.read(source,C.simple(piece))
                C.need(hashlib.sha1(('blob '+str(len(data))+'\0').encode()+data).hexdigest()==piece['blob'],
                       'whole immutable Git SHA1 of every exact transport object')
                inputs[str(source)]=identity
                if piece['encoding']=='base64-ascii':
                    C.need(data.endswith(b'\n') and b'\n' not in data[:-1],
                           'canonical one-line base64 transport with one final newline')
                    decoded=base64.b64decode(data[:-1],validate=True)
                    C.need(base64.b64encode(decoded)+b'\n'==data,'canonical complete base64 bytes')
                else:
                    C.need(piece['encoding']=='utf-8','only explicit lossless transport encodings')
                    C.need(data.decode('utf-8').encode('utf-8')==data,'whole exact UTF8 transport')
                    decoded=data
                C.need(piece['raw_offset']==total and C.bytes_pin(decoded)==piece['raw_pin'],
                       'every contiguous complete original segment exactly once')
                target.write(decoded);digest.update(decoded);total+=len(decoded)
        C.need(dict(bytes=total,sha256=digest.hexdigest())==C.simple(row),'all original captured file bytes')
        path.chmod(row['mode']);found=C.identity(path)
        C.need(C.simple(found)==C.simple(row) and found['mode']==row['mode'],
               'whole reconstructed original bytes and original mode reread')
        checked.append(dict(path=row['relative_path'],mode=found['mode'],**C.simple(found)))
    C.unchanged(inputs)
    C.need(not ATTEMPTS and len(checked)==len(names),'no original path or process attempts')
    result=dict(status='PASS_COMPLETE_CAPTURE_PHYSICAL_FILES_FROM_IMMUTABLE_GIT_TRANSPORT',
        files=len(checked),members=checked,complete_transport_inputs=inputs,
        all_original_modes_restored=True,original_paths_read=False,attempts=ATTEMPTS,
        native_executed=False,Torch_executed=False,qualification_replayed=False,
        original559_archive_unpacked_here=False)
    C.save(output.parent/(output.name+'-transport-reconstruction.json'),result)
    print(json.dumps(dict(status=result['status'],files=len(checked))),flush=True)
    return 0
if __name__=='__main__':raise SystemExit(main())
