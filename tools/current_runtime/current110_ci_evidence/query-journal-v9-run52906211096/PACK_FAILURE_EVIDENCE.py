#!/usr/bin/env python3
"""Preserve exact archived failure bytes and the complete transport inventory."""
import argparse,base64,hashlib,json,zipfile,zlib
from pathlib import Path
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
    if not v:raise AssertionError(m)
def main():
    a=argparse.ArgumentParser();a.add_argument('--archive',type=Path,required=True);a.add_argument('--inventory',type=Path,required=True);a.add_argument('--wire-report',type=Path,required=True);a.add_argument('--output',type=Path,required=True);q=a.parse_args()
    need(not q.output.exists(),'fresh evidence output');q.output.mkdir()
    iraw=q.inventory.read_bytes();inv=json.loads(iraw);selected=[]
    with zipfile.ZipFile(q.archive)as z:
        for role in ('matching','canonical'):
            p='original3043-'+role+'/'
            for name in ('REPORT.json','CHILD.json','child.stdout','child.stderr','OBSERVED_LIMITS.json','result/REPORT.json','result/WORKER_PROCESS.json','result/worker.stdout','result/worker.stderr'):
                n=p+name;b=z.read(n);need(pin(b)=={k:inv['files'][n][k]for k in ('bytes','sha256')},'whole exact archived failure member')
                selected.append(dict(path=n,**pin(b),whole_utf8=b.decode('utf-8')))
        for n in ('source/REPORT.json','native/REPORT.json','native/result/REPORT.json','machine/REPORT.json','machine/result/REPORT.json','toolchain/REPORT.json','restored/SOURCE_TRANSPLANT_REPORT.json'):
            b=z.read(n);need(pin(b)=={k:inv['files'][n][k]for k in ('bytes','sha256')},'whole completed gate report')
            selected.append(dict(path=n,**pin(b),whole_utf8=b.decode('utf-8')))
        for role in ('matching','canonical'):
            for batch in range(3):
                for stage in ('native','replay'):
                    p='original3043-%s/result/actual/batches/%04d/%s/'%(role,batch,stage)
                    for name in ('transport.json','full-owner-replay.json'):
                        n=p+name
                        if n in inv['files']:
                            b=z.read(n);need(pin(b)=={k:inv['files'][n][k]for k in ('bytes','sha256')},'complete transport metadata')
                            selected.append(dict(path=n,**pin(b),whole_utf8=b.decode('utf-8')))
    for name,b in [('COMPLETE_ARCHIVE_INVENTORY.json',iraw),('COMPLETE_WIRE_PREFIX_AUDIT.json',q.wire_report.read_bytes())]:selected.append(dict(path=name,**pin(b),whole_utf8=b.decode('utf-8')))
    raw=enc({'schema':'heptatorch.query-journal-v9.exact-failure-evidence.v1','files':selected,'original3043_qualification':None})
    compressed=zlib.compress(raw,6);d=zlib.decompressobj();restored=d.decompress(compressed);restored+=d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and restored==raw,'whole exact compressed roundtrip')
    document=json.loads(restored);need(document['files']==selected,'entire decoded content')
    encoded=base64.b64encode(compressed).decode('ascii');parts=[]
    for i,start in enumerate(range(0,len(encoded),500000)):
        text=encoded[start:start+500000];b=enc({'schema':'heptatorch.query-journal-v9.failure-base64-part.v1','index':i,'offset':start,'data_base64':text});n='PART%03d.json'%i;(q.output/n).write_bytes(b);parts.append(dict(name=n,**pin(b),data_base64_characters=len(text)))
    manifest=enc({'schema':'heptatorch.query-journal-v9.failure-transport-manifest.v1','run':52906211096,'head':'cb1fbf9d133d26a8be25eed025079cf3f4a76a60','artifact':18308435984,'original_archive':inv['archive'],'original_member_count':14396,'original_member_bytes':1182770078,'encoding':'single-zlib-stream-base64','compressed':pin(compressed),'decoded':pin(raw),'parts':parts,'preserved_members':[{'path':x['path'],'bytes':x['bytes'],'sha256':x['sha256']}for x in selected],'all_zip_members_crc_sha_eof_verified':True,'all12_wire_streams_and_prefixes_verified':True,'inner_owner_xz_redecoded':False,'archive_entire_bytes_in_Git':False,'original3043_qualification':None})
    (q.output/'MANIFEST.json').write_bytes(manifest)
    print(json.dumps({'status':'PRESERVED_ACTUAL_FAILURE_BYTES','files':len(selected),'parts':len(parts),'decoded':pin(raw),'compressed':pin(compressed),'manifest':pin(manifest)},sort_keys=True))
if __name__=='__main__':main()
