#!/usr/bin/env python3
"""Strict lossless audit payload decoding and create-only fixed-control recovery."""
import argparse, base64, hashlib, os, stat, zlib
from pathlib import Path, PurePosixPath
from REPLAY975 import need, pin, parse, enc


def load_payload(path):
    path=Path(path);manifest=parse(path.read_bytes())
    need(manifest['schema']=='heptatorch.native975.audit-lossless-payload.v1'
         and manifest['compression']=='gzip' and 0<manifest['decoded']['bytes']<=8<<20,
         'closed bounded whole payload manifest')
    parts=[];offset=0;names=set()
    need(0<len(manifest['parts'])<=32,'bounded exact part count')
    for expected in manifest['parts']:
        name=expected['name'];need(name not in names and Path(name).name==name and name not in ('.','..'),
                                  'one unique local part filename')
        names.add(name);p=path.parent/name
        need(not p.is_symlink() and stat.S_ISREG(p.stat().st_mode) and p.stat().st_nlink==1,'ordinary exact part')
        raw=p.read_bytes();need(pin(raw)=={k:expected[k] for k in ('bytes','sha256')},'entire encoded part identity')
        need(hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==expected['git_sha1'],'entire Git part identity')
        row=parse(raw);need(row['schema']=='heptatorch.native975.audit-lossless-part.v1'
             and row['payload']==manifest['payload'] and row['offset']==offset,'ordered closed whole payload parts')
        data=base64.b64decode(row['data_base64'],validate=True)
        need(pin(data)==row['part'] and 0<len(data)<=131072,'entire decoded bounded part')
        offset+=len(data);parts.append(data)
    packed=b''.join(parts);need(pin(packed)==manifest['compressed'],'entire compressed stream identity')
    d=zlib.decompressobj(31);raw=d.decompress(packed,manifest['decoded']['bytes']+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail and not d.flush()
         and pin(raw)==manifest['decoded'],'single complete gzip stream, CRC, exact extent and SHA256')
    raw.decode('utf-8','strict');return raw,manifest


def restore_controls(manifest_path,output):
    raw,manifest=load_payload(manifest_path);value=parse(raw)
    need(value['schema']=='heptatorch.native975.fixed-audit-controls.v1'
         and value['count']==len(value['files'])==49,'complete fixed49 controls')
    prepared=[];names=set()
    for row in value['files']:
        name=row['name'];p=PurePosixPath(name)
        need(name and str(p)==name and not p.is_absolute() and '\\'not in name
             and all(x not in ('','.','..') for x in name.split('/')) and name not in names,
             'unique complete safe relative control name')
        names.add(name);b=row['whole_utf8'].encode('utf-8')
        need(pin(b)=={k:row[k]for k in ('bytes','sha256')}
             and hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==row['git_sha1'],
             'whole exact fixed control bytes and Git identity')
        prepared.append((p,b))
    for p,b in prepared:
        need(all(str(a)not in names for a in p.parents if str(a)!='.'),'no file-ancestor collision')
    need(sum(len(b)for _,b in prepared)==value['bytes']==1067986,'complete aggregate control bytes')
    output=Path(os.path.abspath(output))
    need(output.parent.resolve(strict=True)==output.parent and not output.exists() and not output.is_symlink(),
         'fresh independently located recovery root')
    output.mkdir(mode=0o700)
    for p,b in prepared:
        target=output.joinpath(*p.parts);target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb') as f:f.write(b)
        need(target.read_bytes()==b and target.stat().st_nlink==1,'complete create-only control readback')
    return dict(status='PASS_COMPLETE49_FIXED_AUDIT_CONTROLS_RESTORED',files=49,bytes=value['bytes'],
                input_manifest=pin(Path(manifest_path).read_bytes()),decoded=pin(raw),native_execution=False)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('manifest');ap.add_argument('--restore-controls');ap.add_argument('--decode-to')
    a=ap.parse_args();need(bool(a.restore_controls)!=bool(a.decode_to),'exactly one explicit new destination')
    if a.restore_controls:r=restore_controls(a.manifest,a.restore_controls)
    else:
        raw,manifest=load_payload(a.manifest)
        with Path(a.decode_to).open('xb') as f:f.write(raw)
        need(Path(a.decode_to).read_bytes()==raw,'entire decoded output readback');r=dict(status='PASS_EXACT_WHOLE_PAYLOAD_DECODE',decoded=pin(raw))
    print(enc(r).decode(),end='')
if __name__=='__main__':main()
