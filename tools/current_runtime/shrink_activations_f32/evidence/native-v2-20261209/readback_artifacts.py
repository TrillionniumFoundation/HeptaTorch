#!/usr/bin/env python3
"""Verify and restore exact source/report bytes; no native or Torch execution."""
import argparse,base64,hashlib,json,lzma,re
from pathlib import Path

def need(value,message):
    if not value:raise ValueError(message)
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def original_status(value):
    return value.get('status') if isinstance(value,dict) else None
def read(directory,expected,output=None):
    raw=(directory/'artifact-capsule.json').read_bytes()
    need(sha(raw)==expected,'explicit trusted report-manifest SHA256')
    manifest=json.loads(raw)
    need(manifest['schema']=='heptatorch.lossless-build-source-capsule.v1'
        and manifest['qualification_performed_by_capsule_reader'] is False
        and manifest['full_native_raw_included'] is False,'report-only capsule scope')
    if output is not None:
        output.mkdir(parents=True,exist_ok=False)
    checked=[]
    for row in manifest['reports']:
        name=row['name'];need(re.fullmatch(r'[a-z0-9-]+\.(?:json|hepta)',name) is not None,'ordinary report name')
        chunks=[]
        need(1<=len(row['parts'])<=256 and 0<row['raw_bytes']<=64<<20,'bounded complete report')
        for number,part in enumerate(row['parts']):
            need(part['path']=='payloads/'+name+'.part-%03d.b64'%number,'canonical sequential part name')
            encoded=(directory/part['path']).read_bytes()
            need(len(encoded)==part['bytes'] and sha(encoded)==part['sha256'],'complete encoded part')
            chunks.append(encoded)
        encoded=b''.join(chunks)
        need(len(encoded)==row['base64_bytes'] and sha(encoded)==row['base64_sha256'],'complete encoded stream')
        compressed=base64.b64decode(encoded,validate=True)
        need(base64.b64encode(compressed)==encoded and len(compressed)==row['xz_bytes']
            and sha(compressed)==row['xz_sha256'],'canonical complete compression bytes')
        decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=64<<20)
        restored=decoder.decompress(compressed,max_length=row['raw_bytes']+1)
        need(decoder.eof and not decoder.unused_data and len(restored)==row['raw_bytes']
            and sha(restored)==row['raw_sha256'],'single complete XZ EOF and exact original report bytes')
        need(row['media_type'] in ('application/json','text/x-hepta-hia'),'declared artifact media type')
        value=json.loads(restored) if row['media_type']=='application/json' else {}
        need(original_status(value)==row['original_status'],'original PASS/FAIL status is preserved')
        if output is not None:
            with (output/name).open('xb') as stream:stream.write(restored)
        checked.append(dict(name=name,bytes=len(restored),sha256=sha(restored),original_status=original_status(value)))
    return dict(status='PASS_EXACT_BUILD_SOURCE_BYTES_ONLY',reports=checked,native_execution_performed=False,
        Torch_execution_performed=False,numerical_qualification_granted=False,full_native_raw_included=False)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory',type=Path,required=True)
    parser.add_argument('--expected-manifest-sha256',required=True)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    print(json.dumps(read(args.directory.resolve(strict=True),args.expected_manifest_sha256,args.output),sort_keys=True))
if __name__=='__main__':main()
