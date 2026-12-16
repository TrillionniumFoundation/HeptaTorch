#!/usr/bin/env python3
"""Restore all ten whole original qualification reports with all recorded byte identities."""
import argparse,base64,gzip,hashlib,json
from pathlib import Path
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--input-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();source=a.input_directory.resolve(strict=True);index=json.loads((source/'qualification-index.json').read_bytes())
    rows=index['complete_reports'];assert len(rows)==10 and len({row['name'] for row in rows})==10
    originals=[]
    for row in rows:
        assert row['filename']==row['name']+'.json.gz.base64' and Path(row['filename']).name==row['filename']
        raw=(source/row['filename']).read_bytes();assert identity(raw)==row['transport'] and raw.endswith(b'\n')
        compressed=base64.b64decode(raw[:-1],validate=True);assert identity(compressed)==row['compressed']
        original=gzip.decompress(compressed);assert identity(original)==row['original']
        value=json.loads(original);assert value['status']==row['original_status']
        originals.append((row['name'],original,value['status']))
    a.output.mkdir(parents=True,exist_ok=False);saved=[]
    for name,raw,status in originals:
        path=a.output/(name+'.json');path.write_bytes(raw);assert path.read_bytes()==raw
        saved.append(dict(path=str(path),original_status=status,**identity(raw)))
    print(json.dumps(dict(status='PASS_TEN_COMPLETE_ORIGINAL_JSON_REPORTS_RESTORED',files=saved),sort_keys=True))
if __name__=='__main__':main()
