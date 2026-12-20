"""Decode and verify all complete original reports without running native code."""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath

def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(ok,why):
    if not ok:raise ValueError(why)
def relative(root,name):
    p=PurePosixPath(name)
    need(not p.is_absolute()and str(p)==name and all(x not in ('','..','.')for x in p.parts),'canonical package member')
    return root.joinpath(*p.parts)
def restore(package,output):
    need(not output.exists(),'fresh report restoration directory');output.mkdir(parents=True)
    manifest=json.loads((package/'publication-manifest.json').read_bytes())
    for row in manifest['files']:
        raw=relative(package,row['path']).read_bytes();need(identity(raw)=={k:row[k]for k in ('bytes','sha256')},'entire published member '+row['path'])
    mapping=json.loads((package/'report-map.json').read_bytes());restored=[]
    for row in mapping['reports']:
        parts=[];offset=0
        for part in row['parts']:
            raw=base64.b64decode(relative(package,part['path']).read_bytes().strip(),validate=True)
            need(part['offset']==offset and identity(raw)=={k:part[k]for k in ('bytes','sha256')},'whole compressed report part')
            parts.append(raw);offset+=len(raw)
        compressed=b''.join(parts);need(identity(compressed)==dict(bytes=row['compressed_bytes'],sha256=row['compressed_sha256']),'whole compressed original report')
        raw=gzip.decompress(compressed);need(identity(raw)=={k:row[k]for k in ('bytes','sha256')},'every original report byte retained')
        target=relative(output,row['path']);target.write_bytes(raw);target.chmod(0o600)
        need(target.read_bytes()==raw,'whole restored output');restored.append(dict(path=row['path'],**identity(raw)))
    return dict(status='PASS_COMPLETE_THREE_ORIGINAL_REPORTS_RESTORED',reports=restored,
        native_or_Torch_executed=False,classification_pending=True,whole35_qualified=False,full_pytorch_rewrite_complete=False)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    print(json.dumps(restore(Path(__file__).resolve().parent,args.output),sort_keys=True))
