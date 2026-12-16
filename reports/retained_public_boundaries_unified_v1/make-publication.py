#!/usr/bin/env python3
"""Freeze complete original unified2611 boundary reports without projecting fields."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--execution',type=Path,required=True)
    parser.add_argument('--qualification',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError('isolated publication producer')
    args.output.mkdir(parents=True,exist_ok=False)
    u=args.execution.resolve(strict=True);q=args.qualification.resolve(strict=True)
    paths={
      'native/report.json':u/'native-v1/report.json',
      'pure/report.json':u/'pure-v1/report.json',
      'execution/report.json':u/'report.json',
      'execution/complete-source-inverse.json':u/'complete-source-inverse.json',
      'execution/source-manifest.json':u/'source-manifest.json',
      'execution/native-process.json':u/'native-process.json',
      'execution/native.stdout':u/'native.stdout',
      'execution/native.stderr':u/'native.stderr',
      'execution/pure-process.json':u/'pure-process.json',
      'execution/pure.stdout':u/'pure.stdout',
      'execution/pure.stderr':u/'pure.stderr',
      'qualification/qualification.json':q/'qualification/qualification.json',
      'qualification/qualify.py':q/'qualify.py',
      'qualification/qualifier-inverse.json':q/'qualifier-inverse.json',
      'qualification/process.json':q/'process.json',
      'qualification/run.stdout':q/'stdout.bin',
      'qualification/run.stderr':q/'stderr.bin',
      'qualification/final-build/proof.json':q/'qualification/final-build/proof.json',
      'qualification/final-build/process.json':q/'qualification/final-build/process.json',
      'qualification/final-build/run.stdout':q/'qualification/final-build/stdout',
      'qualification/final-build/run.stderr':q/'qualification/final-build/stderr',
    }
    gate=u/'source/tests/retained_public_boundaries_unified_v1'
    for path in sorted(gate.iterdir()):
        if path.is_file():
            paths['producer/gate/'+path.name]=path
    prior=Path('/data/heptatorch-26f138-native-retained-public-boundaries2611-publication-v1')
    for name in ('reader-process.json','reader.stdout','reader.stderr'):
        paths['history/publication-v1/'+name]=prior/'publication'/name
    for name in ('make-publication.py','read-originals.py'):
        paths['history/publication-v1/'+name]=prior/'source/reports/retained_public_boundaries_unified_v1'/name
    source=Path(__file__).resolve().parent
    paths['producer/publication/reader-correction.json']=source/'reader-correction.json'
    paths['producer/publication/make-publication.py']=Path(__file__).resolve()
    paths['producer/publication/read-originals.py']=source/'read-originals.py'
    inputs={};items=[]
    for name,path in sorted(paths.items()):
        if path.is_symlink():raise ValueError('no symlink originals')
        raw=path.read_bytes();pin=identity(raw);inputs[str(path)]=pin
        items.append(dict(name=name,source=str(path),identity=pin,
                          gzip_base64=base64.b64encode(gzip.compress(raw,compresslevel=9,mtime=0)).decode()))
    bundle=dict(schema='heptatorch.unified2611-boundaries16.complete-original-reports.v1',
                complete_reports_without_field_projection=True,raw_owner_archive_included=False,
                files=len(items),original_bytes=sum(x['identity']['bytes'] for x in items),
                inputs=inputs,originals=items)
    path=args.output/'complete-originals.json'
    path.write_text(json.dumps(bundle,sort_keys=True,indent=2)+'\n')
    argv=[sys.executable,'-I','-S','-B',str(source/'read-originals.py'),'--bundle',str(path),'--output',str(args.output/'restored')]
    proc=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    (args.output/'reader.stdout').write_bytes(proc.stdout);(args.output/'reader.stderr').write_bytes(proc.stderr)
    process=dict(argv=argv,exit_code=proc.returncode,stdout_EOF=True,stderr_EOF=True,
                 stdout=identity(proc.stdout),stderr=identity(proc.stderr),cleanup_required=False)
    (args.output/'reader-process.json').write_text(json.dumps(process,sort_keys=True,indent=2)+'\n')
    if proc.returncode or proc.stderr:raise ValueError('independent complete original report restoration must pass')
    restored=json.loads((args.output/'restored/restoration.json').read_bytes())
    for name,path in paths.items():
        if identity(path.read_bytes())!=inputs[str(path)]:raise ValueError('all original source/report bytes unchanged')
        if (args.output/'restored'/name).read_bytes()!=path.read_bytes():raise ValueError('independent restored bytes equal each original')
    report=dict(status='PASS_COMPLETE_UNIFIED2611_BOUNDARIES_REPORT_PUBLICATION',
                files=len(items),original_bytes=bundle['original_bytes'],inputs=inputs,
                complete_original_reports=bundle['complete_reports_without_field_projection'],
                raw_owner_archive_included=False,bundle=identity((args.output/'complete-originals.json').read_bytes()),
                reader_process=process,restoration=restored,
                original_qualification=identity((q/'qualification/qualification.json').read_bytes()))
    (args.output/'publication-verification.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
    print(json.dumps({key:report[key] for key in ('status','files','original_bytes','bundle')},sort_keys=True))

if __name__=='__main__':main()
