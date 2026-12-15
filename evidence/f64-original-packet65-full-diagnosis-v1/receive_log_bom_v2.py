#!/usr/bin/env python3
"""Recover only a successful diagnostic's exact lossless carrier from original logs."""
import argparse
import base64
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re

PREFIX = 'HT_F64_ORIGINAL_DIAGNOSTIC_V1 '
def need(value, text):
    if not value: raise ValueError(text)
def unique(items):
    result = {}
    for k,v in items:
        need(k not in result, 'unique complete JSON field')
        result[k] = v
    return result
def parse(raw):
    return json.loads(raw, object_pairs_hook=unique,
        parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON')))
def pin(raw):
    return {'bytes':len(raw), 'sha256':hashlib.sha256(raw).hexdigest()}
def canonical(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, indent=2, allow_nan=False)+'\n').encode()
def receive(raw, run, jobs, head, config, config_raw, out, codec):
    need(len(raw) <= 33554432, 'bounded original complete log')
    need(run['event']=='push' and run['head_sha']==head
        and run['head_branch']=='codex/hia-native-20261210-closure'
        and run['path']=='.github/workflows/f64-view2077-original-diagnostics.yml'
        and run['status']=='completed' and run['conclusion']=='success'
        and run['run_attempt']==1, 'exact new successful GET-only diagnostic run')
    need(len(jobs['jobs'])==1 and jobs['jobs'][0]['run_id']==run['id']
        and jobs['jobs'][0]['status']=='completed' and jobs['jobs'][0]['conclusion']=='success',
        'exact new successful diagnostic job')
    frames=[]
    text=raw.decode('utf-8-sig')
    for line in text.splitlines():
        m=re.fullmatch(r'\ufeff?(?:[0-9T:.Z+-]+ )?'+re.escape(PREFIX)+r'(.*)',line)
        if m: frames.append(parse(m.group(1)))
    need(frames and frames[0]['kind']=='start', 'complete diagnostic first frame')
    first=frames[0]
    need(first['schema']==config['schema'] and first['config']==pin(config_raw)
        and first['original']==config['original'] and first['artifact']==config['artifact'],
        'complete exact diagnostic original identity')
    need(first['context']['GITHUB_SHA']==head and first['context']['GITHUB_REPOSITORY']==config['repository']
        and first['context']['GITHUB_RUN_ID']==str(run['id'])
        and first['context']['GITHUB_RUN_ATTEMPT']=='1', 'actual new CI context binding')
    for key in ('SOURCE','cold','native','Torch','product_rerun'):
        need(first[key] is False, 'read-only diagnostic boundary')
    need(len(frames)>=3 and frames[1]['kind']=='manifest' and frames[-1]['kind']=='complete',
        'whole carrier must be in original log; artifact-only requires the separate carrier file')
    manifest=frames[1]
    role='original-selected.stream.xz'
    need(set(manifest['roles'])=={role}, 'single lossless carrier role')
    expected=manifest['roles'][role]
    need(set(expected)=={'bytes','sha256','parts'} and 0<expected['bytes']<=8388608
        and expected['parts']==(expected['bytes']+8191)//8192, 'bounded exact carrier declaration')
    out.mkdir(mode=0o700)
    file=out/role
    total=0;h=hashlib.sha256();count=0
    with codec.exclusive(file) as target:
        for f in frames[2:-1]:
            need(set(f)=={'kind','role','index','offset','bytes','sha256','base64'}
                and f['kind']=='part' and f['role']==role and f['index']==count
                and f['offset']==total, 'contiguous complete carrier parts')
            body=base64.b64decode(f['base64'],validate=True)
            need(base64.b64encode(body).decode()==f['base64'] and len(body)==f['bytes']
                and 0<len(body)<=8192 and hashlib.sha256(body).hexdigest()==f['sha256']
                and total+len(body)<=expected['bytes'], 'full original part identity before write')
            target.write(body);h.update(body);total+=len(body);count+=1
        os.fsync(target.fileno())
    need(total==expected['bytes'] and h.hexdigest()==expected['sha256'] and count==expected['parts'],
        'whole original carrier bytes SHA and exact part count')
    last=frames[-1]
    need(last['status']=='PASS_ORIGINAL_ARTIFACT_DIAGNOSTIC_TRANSPORT'
        and last['roles']==manifest['roles'] and last['parts']=={role:count}
        and last['original_roles']==manifest['original_roles']
        and last['original_run_id']==49486911778 and last['artifact_id']==16856214237,
        'complete final frame and original identity')
    for key in ('SOURCE','cold','native','Torch','product_rerun'):
        need(last[key] is False, 'unchanged diagnostic execution boundary')
    decoded=codec.decode_roles(file,{'bytes':total,'sha256':h.hexdigest()},out/'original-roles')
    need([{k:r[k] for k in ('role','bytes','sha256')} for r in decoded['roles']]
        ==manifest['original_roles'] and decoded['uncompressed_bytes']==manifest['uncompressed_bytes'],
        'every complete original role independently decoded')
    by_name={x['role']:x for x in decoded['roles']}
    need('original-manifest.json' in by_name and
        {k:by_name['original-manifest.json'][k] for k in ('bytes','sha256')}==manifest['original_manifest'],
        'full original archive manifest recovered')
    result={'schema':'heptatorch.f64.original-diagnostic-log-replay.v1',
        'status':'PASS_COMPLETE_ORIGINAL_CARRIER', 'diagnostic_run':run['id'],
        'diagnostic_job':jobs['jobs'][0]['id'], 'diagnostic_head':head,
        'original_run':config['original'], 'original_artifact':config['artifact'],
        'original_log':pin(raw), 'frames':len(frames), 'carrier':decoded,
        'full_tar':manifest['full_tar'], 'product_execution':False}
    with codec.exclusive(out/'result.json') as target:
        target.write(canonical(result));os.fsync(target.fileno())
    return result
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('log','run','jobs','config','carrier','output'):ap.add_argument('--'+name,type=Path,required=True)
    ap.add_argument('--head',required=True)
    a=ap.parse_args();craw=a.config.read_bytes();config=parse(craw)
    need(pin(a.carrier.read_bytes())==config['carrier'], 'frozen complete carrier decoder')
    spec=importlib.util.spec_from_file_location('f64_original_carrier',a.carrier)
    codec=importlib.util.module_from_spec(spec);spec.loader.exec_module(codec)
    result=receive(a.log.read_bytes(),parse(a.run.read_bytes()),parse(a.jobs.read_bytes()),
        a.head,config,craw,a.output,codec)
    print(canonical(result).decode(),end='')
if __name__=='__main__':main()
