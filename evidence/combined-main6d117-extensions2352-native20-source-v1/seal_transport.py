#!/usr/bin/env python3
"""Losslessly encode already-retained Git SDKs using their fully retained body objects."""
import argparse,hashlib,json,stat
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def read(p):
    s=p.lstat();assert stat.S_ISREG(s.st_mode) and not p.is_symlink();b=p.read_bytes();t=p.lstat()
    assert (s.st_dev,s.st_ino,s.st_size,s.st_mode,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mode,t.st_mtime_ns,t.st_ctime_ns)
    assert len(b)==s.st_size;return b
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();root=a.root.resolve(strict=True)
    objects=json.loads(read(root/'delivery-v1/publication-plan.json'));assert len(objects)==44
    records=[]
    for i,item in enumerate(objects):
        prefix='main2352NativeDeliveryBody%02d'%i
        body=read(root/item['path']);expected={k:item[k] for k in ('bytes','sha256','git_blob_sha1')};assert pin(body)==expected
        source_text=body.decode('utf-8');literal=json.dumps(source_text,ensure_ascii=False,separators=(',',':')).encode('utf-8')
        d=root/'durable-tool-sdks';created=read(d/(prefix+'.create.json'));fetched=read(d/(prefix+'.read.json'));receipt=read(d/(prefix+'.pin.json'))
        create_obj=json.loads(created);fetch_obj=json.loads(fetched)
        assert not create_obj.get('isError') and create_obj['structuredContent']['sha']==expected['git_blob_sha1']
        assert not fetch_obj.get('isError') and fetch_obj['structuredContent']['content']==source_text and json.loads(receipt)==expected
        assert fetched.count(literal)==1,('unique complete response body literal',prefix)
        before,after=fetched.split(literal);assert before+literal+after==fetched
        records.append(dict(path=item['path'],body=expected,create_sdk=dict(pin=pin(created),text=created.decode()),
            read_sdk=dict(pin=pin(fetched),prefix_utf8=before.decode(),suffix_utf8=after.decode(),
                          full_payload_json_string_from_body=True),pin_sdk=dict(pin=pin(receipt),text=receipt.decode())))
    obj=dict(schema='heptatorch.main2352.native20.original-git-sdk-lossless-codec.v1',
        no_response_fields_removed=True,no_body_bytes_omitted=True,records=records,
        body_encoding='JSON string literal UTF-8, ensure_ascii=False; whole original serialized SDK is prefix + literal + suffix.',
        original_primary28_sdk_volumes='All84 original create/fetch/pin SDK bodies are separately retained inside the268-body source package.')
    raw=(json.dumps(obj,sort_keys=True,indent=2,ensure_ascii=False)+'\n').encode()
    with a.output.open('xb') as f:f.write(raw)
    print(json.dumps(dict(records=len(records),original_sdk_count=3*len(records),codec=pin(raw),all_original_created_and_whole_fetched=True),sort_keys=True))
if __name__=='__main__':main()
