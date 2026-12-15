#!/usr/bin/env python3
"""Reconstruct every original Git SDK exactly; never run source/compiler/native/Torch."""
import argparse,hashlib,json,stat
from pathlib import Path,PurePosixPath
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def read(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),'ordinary body');b=p.read_bytes();c=p.lstat()
    keys=('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns','st_nlink')
    need(all(getattr(a,k)==getattr(c,k) for k in keys) and len(b)==a.st_size,'stable complete body');return b
def unique(pairs):
    o={}
    for k,v in pairs:need(k not in o,'duplicate original JSON key');o[k]=v
    return o
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--codec',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=a.root.resolve(strict=True)
    raw=read(a.codec);obj=json.loads(raw,object_pairs_hook=unique)
    need(obj['schema']=='heptatorch.main2352.native20.original-git-sdk-lossless-codec.v1' and obj['no_response_fields_removed'] is True
         and obj['no_body_bytes_omitted'] is True and len(obj['records'])==44,'complete original codec population')
    rows={};sdkbytes=0;bodybytes=0
    for item in obj['records']:
        rel=PurePosixPath(item['path']);need(not rel.is_absolute() and '..' not in rel.parts and str(rel)==item['path'],'safe exact source path')
        need(item['path'] not in rows,'unique complete original object');body=read(root/str(rel));need(pin(body)==item['body'],'whole fetched object')
        text=body.decode('utf-8');literal=json.dumps(text,ensure_ascii=False,separators=(',',':')).encode()
        r=item['read_sdk'];need(r['full_payload_json_string_from_body'] is True,'exact full content mapping')
        fetch=r['prefix_utf8'].encode()+literal+r['suffix_utf8'].encode();need(pin(fetch)==r['pin'],'original SDK complete serialized bytes')
        created=item['create_sdk']['text'].encode();receipt=item['pin_sdk']['text'].encode()
        need(pin(created)==item['create_sdk']['pin'] and pin(receipt)==item['pin_sdk']['pin'],'whole retained create and pin SDKs')
        c=json.loads(created,object_pairs_hook=unique);f=json.loads(fetch,object_pairs_hook=unique);q=json.loads(receipt,object_pairs_hook=unique)
        need(not c.get('isError') and c['structuredContent']['sha']==item['body']['git_blob_sha1'],'original positive create ACK')
        need(not f.get('isError') and f['structuredContent']['content']==text and q==item['body'],'original complete fetch and calculated pin')
        rows[item['path']]=dict(body=pin(body),original_create_sdk=pin(created),original_fetch_sdk=pin(fetch),original_pin_sdk=pin(receipt))
        sdkbytes+=len(created)+len(fetch)+len(receipt);bodybytes+=len(body)
    result=dict(schema='heptatorch.main2352.native20.delivery-transport-verified.v1',status='PASS_ALL44_OBJECTS_AND132_ORIGINAL_SDks',
        codec=pin(raw),objects=44,original_sdk_records=132,whole_original_sdk_bytes=sdkbytes,whole_object_bytes=bodybytes,
        all_records=rows,source_compiler_native_Torch_executed=False,all_original_response_fields_preserved=True)
    out=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
    with a.output.open('xb') as f:f.write(out)
    print(json.dumps(dict(status=result['status'],objects=44,SDKs=132,result=pin(out)),sort_keys=True))
if __name__=='__main__':main()
