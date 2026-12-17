#!/usr/bin/env python3
"""Restore every byte of the five original combined-image qualification reports."""
import argparse,base64,gzip,hashlib,json
from pathlib import Path
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument('--input-directory',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();source=a.input_directory.resolve(strict=True)
    index=json.loads((source/'qualification-index.json').read_bytes());pin=index['bundle']
    assert pin['filename']=='complete-reports.json.gz.base64'
    raw=(source/pin['filename']).read_bytes();assert raw.endswith(b'\n') and identity(raw)==pin['transport']
    compressed=base64.b64decode(raw[:-1],validate=True);assert identity(compressed)==pin['compressed']
    original=gzip.decompress(compressed);assert identity(original)==pin['original']
    bundle=json.loads(original);assert bundle['status']=='PASS_FIVE_COMPLETE_ORIGINAL_REPORTS'
    assert len(bundle['reports'])==len(index['complete_reports'])==5
    restored=[]
    for row,expected in zip(bundle['reports'],index['complete_reports']):
        assert {k:v for k,v in row.items() if k!='content_utf8'}==expected
        name=row['name'];assert name in ('native','pure','pipeline','actual-reference','reference-suite')
        content=row['content_utf8'].encode();assert identity(content)==row['original']
        assert json.loads(content)['status']==row['original_status'];restored.append((name,content))
    assert len({n for n,_ in restored})==5
    a.output.mkdir(parents=True,exist_ok=False)
    for name,content in restored:
        path=a.output/(name+'.json');path.write_bytes(content);assert path.read_bytes()==content
    print(json.dumps(dict(status='PASS_ALL_FIVE_COMPLETE_ORIGINAL_REPORTS_RESTORED',files=5,original_bytes=sum(len(c) for _,c in restored)),sort_keys=True))
if __name__=='__main__':main()
