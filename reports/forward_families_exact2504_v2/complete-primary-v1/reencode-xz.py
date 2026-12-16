#!/usr/bin/env python3
"""Reencode a complete verified original record bundle without changing decoded bytes."""
import base64,hashlib,json,lzma,stat,zlib
from pathlib import Path
ROOT=Path('/data/heptatorch-26f138-forward-families2504-complete-primary-v2')
OUT=Path('/data/heptatorch-26f138-forward-families2504-complete-primary-xz-v1')
def need(v,m):
    if not v:raise ValueError(m)
def identity(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def whole(p):
    a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'ordinary original transport')
    b=p.read_bytes();z=p.lstat();fields=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
    need(fields(a)==fields(z) and len(b)==a.st_size,'whole stable original transport');return b
def main():
    ip=ROOT/'qualification-index.json';ap=ROOT/'complete-originals.json.gz.base64'
    index_raw,transport=whole(ip),whole(ap)
    need(identity(index_raw)==dict(bytes=116251,sha256='187ff30d73aefd624099ad36a6cff936a82187671df9011d7f7883ae2973f9b2'),'whole fixed original index')
    need(identity(transport)==dict(bytes=25296169,sha256='83043c9dda36085e56b6fa96112a03e1187e372a767b00d9391647c989c93832'),'whole fixed original gzip transport')
    original=json.loads(index_raw);need(identity(transport)==original['transport'] and transport.count(b'\n')==1 and transport.endswith(b'\n'),'canonical whole original encoding')
    gz=base64.b64decode(transport[:-1],validate=True);need(identity(gz)==original['compressed'],'whole original gzip bytes')
    decoder=zlib.decompressobj(31);data=decoder.decompress(gz,original['decoded']['bytes']+1)
    need(identity(data)==original['decoded'] and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and decoder.flush()==b'',
         'one complete original gzip member, CRC and EOF')
    packed=lzma.compress(data,format=lzma.FORMAT_XZ,preset=9)
    decoder=lzma.LZMADecompressor(format=lzma.FORMAT_XZ);restored=decoder.decompress(packed,max_length=len(data)+1)
    need(restored==data and decoder.eof and not decoder.unused_data,'whole original decoded bytes and complete new XZ CRC/EOF')
    output=base64.b64encode(packed)+b'\n';index=dict(original,transport=identity(output),compressed=identity(packed))
    need({k:v for k,v in index.items() if k not in ('transport','compressed')}=={k:v for k,v in original.items() if k not in ('transport','compressed')},
         'all original qualification and file metadata remain identical')
    need(whole(ip)==index_raw and whole(ap)==transport,'both complete original gzip files unchanged')
    OUT.mkdir(parents=True,exist_ok=False)
    (OUT/'complete-originals.json.xz.base64').write_bytes(output)
    (OUT/'qualification-index.json').write_text(json.dumps(index,sort_keys=True,indent=2,allow_nan=False)+'\n')
    (OUT/'original-gzip-index.json').write_bytes(index_raw)
    receipt=dict(status='PASS_LOSSLESS_FIVE_FAMILY_ORIGINAL_TRANSPORT_REENCODING',original_index=identity(index_raw),
        original_transport=identity(transport),original_compressed=identity(gz),new_transport=identity(output),
        new_compressed=identity(packed),decoded=identity(data),original_files=original['original_files'],
        original_bytes=original['original_bytes'],entire_original_qualification_and_metadata_unchanged=True,
        native_executed=False,Torch_executed=False,original_files_modified=False)
    (OUT/'transcode-receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
    print(json.dumps(receipt,sort_keys=True),flush=True)
if __name__=='__main__':main()
