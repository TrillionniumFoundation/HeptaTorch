#!/usr/bin/env python3
"""Materialize only four complete official artifact files returned by the GitHub connector."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import urllib.parse
import urllib.request

EXPECTED = {
    16999585935: (7728400, '6144f9c2698dea6fb1a72da29fd08a8ee6122130f2eb25d9ddc9941f62c8fd57'),
    16999675490: (125836066, '7eea1113782e816f001db6f2ebe1be6645a0b8a02654a8785eeaa7798d0d7ea3'),
    16999780419: (125836066, '79dd1e638cd0f40d0048b98067b4346280013dce088d4edc24a180aa872ef894'),
    16998044129: (125836066, 'edc4c400cdaa5a6994ae4c44a4b424c9a92a34bc20ecc06460d1ac03363ac38a'),
}
def need(value, message):
    if not value:
        raise AssertionError(message)
def identity(path):
    first = path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink == 1, 'ordinary single-link exact input')
    h = hashlib.sha256()
    size = 0
    with path.open('rb') as source:
        while block := source.read(1 << 20):
            h.update(block)
            size += len(block)
    last = path.lstat()
    fields = ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')
    need(all(getattr(first,k)==getattr(last,k) for k in fields), 'whole stable input')
    return dict(path=str(path),bytes=size,sha256=h.hexdigest(),mode=stat.S_IMODE(last.st_mode),
                identity=[getattr(last,k) for k in fields])
def save(path,value):
    with path.open('x') as stream:
        json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False)
        stream.write('\n')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument('--config',type=Path,required=True)
    p.add_argument('--config-sha256',required=True)
    p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         'actual isolated downloader with assertions')
    out=a.output.absolute()
    out.mkdir(parents=True,exist_ok=False)
    config_path=a.config.resolve(strict=True)
    raw=config_path.read_bytes()
    need(hashlib.sha256(raw).hexdigest()==a.config_sha256,'entire caller-pinned private connector configuration')
    config=json.loads(raw)
    need(config['schema']=='heptatorch.fixed215.complete-connector-downloads.v3'
         and config['repository']=='TrillionniumFoundation/HeptaTorch','explicit authorized repository and exact source')
    rows=config['artifacts']
    need(len(rows)==4 and {r['artifact']['id'] for r in rows}==set(EXPECTED),'all and only four official artifacts')
    inputs={str(config_path):identity(config_path),str(Path(__file__).resolve()):identity(Path(__file__).resolve())}
    authority_pins=[]
    for row in rows:
        wanted=row['complete_authority']
        path=config_path.parent/wanted['path']
        observed=identity(path)
        need((observed['bytes'],observed['sha256'])==(wanted['bytes'],wanted['sha256']),'whole original connector download authority')
        authority=json.loads(path.read_bytes())
        value=authority['structuredContent']
        need(value['artifact_id']==row['artifact']['id']
             and value['file_uri']['download_url']==row['download_url']
             and value['file_uri']['file_id']==row['download_file_id'],'exact unchanged original connector-returned file reference')
        inputs[str(path)]=observed
        authority_pins.append(dict(artifact_id=row['artifact']['id'],file_id=row['download_file_id'],**observed))
    report=dict(status='RUNNING',actual_process=dict(pid=os.getpid(),argv=list(sys.orig_argv),executable=sys.executable),
        private_config_sha256=a.config_sha256,complete_private_download_authorities=authority_pins,
        downloaded_artifacts=[],Torch_executed=False,native_executed=False,private_signed_URLs_published=False)
    def collect(row):
        pin=row['artifact']; artifact_id=pin['id']
        need((pin['bytes'],pin['sha256'])==EXPECTED[artifact_id],'independent fixed official artifact pin')
        parsed=urllib.parse.urlsplit(row['download_url'])
        need(parsed.scheme=='https' and parsed.hostname,'actual HTTPS connector file URL')
        path=out/(str(artifact_id)+'.zip')
        h=hashlib.sha256(); size=0
        with urllib.request.urlopen(urllib.request.Request(row['download_url']),timeout=60) as response,path.open('xb') as target:
            while block:=response.read(1<<20):
                size+=len(block)
                need(size<=pin['bytes'],'complete fixed artifact size bound')
                h.update(block);target.write(block)
        need((size,h.hexdigest())==EXPECTED[artifact_id],'entire official artifact size SHA256 and EOF')
        observed=identity(path)
        need((observed['bytes'],observed['sha256'])==EXPECTED[artifact_id],'entire materialized artifact reread')
        return dict(artifact_id=artifact_id,source_file_id=row['download_file_id'],transport='GitHub-connector-returned-HTTPS-file-reference',**observed)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures=[(row['artifact']['id'],pool.submit(collect,row)) for row in rows]
        for artifact_id,future in futures:
            try:
                row=future.result()
                report['downloaded_artifacts'].append(row)
                print(json.dumps(dict(event='COMPLETE_OFFICIAL_ARTIFACT',artifact_id=artifact_id,bytes=row['bytes'],sha256=row['sha256'])),flush=True)
            except BaseException as error:
                report.setdefault('errors',[]).append(dict(artifact_id=artifact_id,type=type(error).__name__,message=str(error)))
    for path,before in inputs.items():
        need(identity(Path(path))==before,'all source and complete private connector authority inputs unchanged')
    report['input_pins']=inputs
    report['status']='PASS_ALL_FOUR_COMPLETE_ORIGINAL_OFFICIAL_ARTIFACT_ZIPS' if not report.get('errors') and len(report['downloaded_artifacts'])==4 else 'FAIL_OFFICIAL_ARTIFACT_TRANSFER'
    save(out/'report.json',report)
    print(json.dumps(dict(status=report['status'],artifacts=len(report['downloaded_artifacts']),errors=report.get('errors'))),flush=True)
    return 0 if report['status'].startswith('PASS_') else 1
if __name__=='__main__':
    raise SystemExit(main())
