#!/usr/bin/env python3
"""Run the frozen complete clone720 pure reader on one fully copied, changed corpus."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import time

POPULATION = '4d25bc8923c72222551e17e350133247acf0a0609724b8aefa26b186b431c8c0'

def need(value, rule):
    if not value:
        raise ValueError(rule)

def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), 'ordinary complete file')
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    need(all(getattr(before,k) == getattr(after,k) for k in
             ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')), 'complete stable file read')
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def census(root):
    values = {}
    for path in sorted(root.rglob('*')):
        need(not path.is_symlink(), 'no original evidence symlinks')
        if path.is_file():
            values[path.relative_to(root).as_posix()] = identity(path)
        else:
            need(path.is_dir(), 'only complete ordinary evidence entries')
    return values

def save(path, value):
    with path.open('x') as stream:
        stream.write(json.dumps(value,sort_keys=True,indent=2)+'\n')

def main():
    parser = argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--native',type=Path,required=True)
    parser.add_argument('--replay',type=Path,required=True)
    parser.add_argument('--kind',choices=('changed-count','changed-owner'),required=True)
    parser.add_argument('--output',type=Path,required=True)
    a=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'isolated unchanged full-reader negative control')
    root=a.native.resolve(strict=True);reader=a.replay.resolve(strict=True)
    original=json.loads((root/'report.json').read_bytes())
    need(original['status']=='PASS_COMPLETE_NATIVE_CLONE720_RETAINED_DIFFERENTIAL'
         and original['runtime_numerical_qualified'] is True and original['failures']==[]
         and original['population_sha256']==POPULATION
         and original['counts']['cases_attempted']==original['counts']['cases_completed']==720
         and original['counts']['full_agreements']==720
         and original['counts']['actual_mismatches']==original['counts']['capture_failures']==0
         and original['counts']['backward_success']==original['counts']['retention_success']==2880,
         'complete actually qualified clone720 original required')
    sources=original['sources']
    need(str(reader) in sources and identity(reader)==sources[str(reader)]
         and all(identity(p)==pin for p,pin in sources.items()), 'all original complete producer bytes before control')
    before=census(root)
    a.output.mkdir(parents=True,exist_ok=False)
    copy=a.output/'private-native'
    shutil.copytree(root,copy,copy_function=shutil.copy2)
    need(census(copy)==before, 'entire corpus copied without omissions or changed bytes')
    if a.kind=='changed-count':
        relative='report.json';path=copy/relative
        value=json.loads(path.read_bytes());old=value['counts']['backward_success']
        need(old==2880,'original complete backward denominator')
        value['counts']['backward_success']=old-1
        path.write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
        semantic_delta=dict(field='counts.backward_success',before=old,after=old-1)
        reason='all original counters independently reconstructed from every complete frame'
    else:
        files=sorted((copy/'case-0000/owner-cas/blocks').glob('*.gz'))
        need(files,'original first case full Owner blocks')
        path=files[0];relative=path.relative_to(copy).as_posix()
        raw=gzip.decompress(path.read_bytes())
        need(raw and hashlib.sha256(raw).hexdigest()==path.stem,'original content-addressed complete block')
        changed=bytes([raw[0]^1])+raw[1:]
        need(len(changed)==len(raw) and sum(x!=y for x,y in zip(raw,changed))==1,'exactly one original raw Owner byte changed')
        path.write_bytes(gzip.compress(changed,compresslevel=6,mtime=0))
        semantic_delta=dict(raw_offset=0,before_byte=raw[0],after_byte=changed[0],raw_bytes=len(raw),
                            original_raw_sha256=hashlib.sha256(raw).hexdigest(),
                            changed_raw_sha256=hashlib.sha256(changed).hexdigest())
        reason='exact raw Owner block digest and extent'
    changed_inventory=census(copy)
    changed=[name for name in sorted(set(before)|set(changed_inventory)) if before.get(name)!=changed_inventory.get(name)]
    need(changed==[relative] and set(before)==set(changed_inventory),'exactly one file changed in the complete private corpus')
    before_sources={path:identity(path) for path in sources}
    argv=[sys.executable,'-I','-S','-B',str(reader),'--native',str(copy),'--output',str(a.output/'replay')]
    started=time.monotonic()
    proc=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    elapsed=time.monotonic()-started
    (a.output/'stdout.bin').write_bytes(proc.stdout);(a.output/'stderr.bin').write_bytes(proc.stderr)
    process=dict(argv=argv,exit_code=proc.returncode,stdout_EOF=True,stderr_EOF=True,
                 stdout=identity(a.output/'stdout.bin'),stderr=identity(a.output/'stderr.bin'),
                 elapsed_seconds=elapsed,cleanup_required=False)
    save(a.output/'process.json',process)
    need(proc.returncode==1 and reason.encode() in proc.stderr and not (a.output/'replay/report.json').exists(),
         'complete frozen reader rejects the intended changed evidence with its original predicate')
    need(census(copy)==changed_inventory and census(root)==before
         and all(identity(p)==pin for p,pin in sources.items()), 'whole private corpus, original corpus and all producers unchanged by reader')
    report=dict(schema='heptatorch.clone720.complete-corpus-reader-negative.v1',
                status='PASS_CHANGED_CLONE720_EVIDENCE_REJECTED',kind=a.kind,
                native_root=str(root),original_report=identity(root/'report.json'),
                original_native_status=original['status'],population_sha256=POPULATION,
                image=original['image'],build=original['build'],reference=original['reference'],
                original_sources=sources,whole_sources_before=before_sources,
                original_files=before,private_files=changed_inventory,
                complete_original_files=len(before),complete_original_bytes=sum(x['bytes'] for x in before.values()),
                changed_file=relative,exact_changed_files=changed,semantic_delta=semantic_delta,
                unchanged_files=len(before)-1,expected_original_rejection=reason,process=process,
                frozen_reader_source=identity(reader),original_corpus_unchanged=True,
                private_corpus_only=True,native_executed=False,actual_torch_executed=False,
                numerical_population_changed=False,comparison_predicates_changed=False,
                runtime_internal_corruption_coverage=False)
    save(a.output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','kind','complete_original_files','changed_file','unchanged_files')},sort_keys=True))

if __name__=='__main__':main()
