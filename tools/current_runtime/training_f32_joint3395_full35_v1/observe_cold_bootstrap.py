#!/usr/bin/env python3
"""Restore fixed original sources and actually read the complete3395 cold pair."""
import ast
import hashlib
import json
import os
from pathlib import Path
import runpy
import stat
import sys
import time
import urllib.parse
import urllib.request

OUT = Path('/tmp/HeptaTorch-joint3395-full35-cold-bridge-v1')
REPORT = Path('/tmp/HeptaTorch-joint3395-full35-actual-inputs-v1/report.json')
REPORT_PIN = (351893, 'c3f03e1b1d0930fa1a8d59e8ed74250e005dc5113fb1548859de48e739e1dd47')
PACKAGE = 'tools/current_runtime/training_f32_joint3395_full35_v1'


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()


def physical(path):
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
         'canonical single-link complete source')
    raw = path.read_bytes()
    after = path.lstat()
    keys = ('st_dev','st_ino','st_size','st_mode','st_nlink','st_mtime_ns','st_ctime_ns')
    need(all(getattr(before,k) == getattr(after,k) for k in keys), 'source unchanged during complete read')
    identity = dict(device=before.st_dev,inode=before.st_ino,bytes=before.st_size,
        mode=stat.S_IMODE(before.st_mode),mtime_ns=before.st_mtime_ns,ctime_ns=before.st_ctime_ns)
    return raw, dict(path=str(path),physical=identity,content=pin(raw))


def resources():
    fs = os.statvfs(OUT.parent)
    rows = [row.split() for row in Path('/proc/meminfo').read_text().splitlines() if row.startswith('MemAvailable:')]
    need(len(rows)==1 and rows[0][2]=='kB', 'actual memory units')
    return dict(memory_available_bytes=int(rows[0][1])*1024,disk_free_bytes=fs.f_bavail*fs.f_frsize)


def write(path, raw, mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as stream:
        stream.write(raw);stream.flush();os.fsync(stream.fileno())
    path.chmod(mode)
    copied, record = physical(path)
    need(copied == raw and record['physical']['mode'] == mode, 'whole independent byte and mode copy')
    return record


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'enabled isolated original source reader')
    payload = json.loads(sys.stdin.buffer.read())
    need(payload['schema']=='heptatorch.full35.actual3395.cold-reader-source-request.v1', 'fixed source request')
    start = time.monotonic();before = resources()
    need(before['memory_available_bytes'] >= 2 << 30 and before['disk_free_bytes'] >= 2 << 30,
         'new readonly cold-admission startup reserves')
    report_raw, inspection_identity = physical(REPORT)
    need((len(report_raw),pin(report_raw)['sha256'])==REPORT_PIN, 'entire actual source-only input inventory')
    prior = json.loads(report_raw)
    need(prior['status']=='PASS_COMPLETE_ACTUAL3395_TO800_AND_FROZEN_SOURCE_INVENTORY_ONLY'
         and prior['original_inputs_before']==prior['original_inputs_after']
         and len(prior['original_inputs_after'])==311, 'all actual frozen original sources')
    OUT.mkdir(exist_ok=False);repo=OUT/'repository';repo.mkdir()
    originals, copies, fetched = {}, {}, {}
    for name, expected in prior['original_inputs_after'].items():
        relative=Path(name)
        need(not relative.is_absolute() and '..' not in relative.parts, 'safe fixed source path')
        raw, current=physical(Path(expected['path']))
        need(current==expected, 'every original physical source remains exactly as observed')
        copies[name]=write(repo/relative,raw,current['physical']['mode'])
        originals[name]=expected
    for name, item in payload['files'].items():
        relative=Path(name)
        need(not relative.is_absolute() and '..' not in relative.parts and name not in copies,
             'unique complete new source path')
        need(len(item['ref'])==40 and item['mode']==0o644, 'immutable Git source and declared regular-file mode')
        url='https://raw.githubusercontent.com/TrillionniumFoundation/HeptaTorch/'+item['ref']+'/'+urllib.parse.quote(name,safe='/')
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'HeptaTorch-full35-actual3395-source'}),timeout=120) as response:
            need(response.status==200, 'whole immutable Git response')
            raw=response.read(item['bytes']+1)
            need(response.read(1)==b'', 'complete bounded Git EOF')
        need(pin(raw)=={k:item[k] for k in ('bytes','sha256')}, 'whole fixed new source: '+name)
        if name.endswith('.py'):ast.parse(raw,filename=name)
        fetched[name]=dict(ref=item['ref'],source=url,physical_copy=write(repo/relative,raw,item['mode']))
    need(len(fetched)==25, 'all ten full35 adapter and fifteen shared reader files')
    for name, expected in originals.items():
        need(physical(Path(expected['path']))[1]==expected, 'all original source identities unchanged after copy')
    need(physical(REPORT)==(report_raw,inspection_identity), 'original observed inventory unchanged')
    restoration=dict(schema='heptatorch.full35.actual3395.source-restoration.v1',status='PASS_SOURCE_COPY_ONLY',
        original_inventory=inspection_identity,originals=originals,copies=copies,new_files=fetched,
        original_files=311,new_source_files=25,native_executed=False,Torch_executed=False,
        numerical_qualification_transferred=False,resource_before=before)
    write(OUT/'source-restoration.json',encoded(restoration))
    print(json.dumps(dict(status=restoration['status'],original_files=311,new_source_files=25)),flush=True)
    def audit(event,args):
        need(not event.startswith(('subprocess.','socket.')) and event not in
             ('os.system','os.fork','os.posix_spawn','ctypes.dlopen'), 'read-only cold admission prohibits producer execution')
    sys.addaudithook(audit)
    profile=repo/PACKAGE/'profile.py'
    sys.argv=[str(profile),*payload['profile_arguments']]
    runpy.run_path(str(profile),run_name='__main__')
    for name, record in copies.items():need(physical(repo/name)[1]==record,'whole original source copies unchanged')
    for name, record in fetched.items():need(physical(repo/name)[1]==record['physical_copy'],'whole new source copies unchanged')
    after=resources();need(after['memory_available_bytes']>=1<<30 and after['disk_free_bytes']>=1<<30,
                          'readonly cold-admission final reserves')
    print(json.dumps(dict(status='PASS_COMPLETE_ORIGINAL_AND_ACTUAL3395_COLD_READERS',
        elapsed_seconds=time.monotonic()-start,resource_after=after,native_executed=False,Torch_executed=False)),flush=True)


if __name__=='__main__':
    main()
