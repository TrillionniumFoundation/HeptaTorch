"""Lossless fixed UTF8 parts for one fully captured stage."""
from pathlib import Path
import base64,hashlib,json,sys,zlib
ROOT=Path(__file__).resolve().parent
SNAP=Path('/dev/shm/heptatorch-view-sync-stage-snapshots-v1')
OUT=Path('/dev/shm/heptatorch-view-sync-stage-transport-v1')
PREFIX='tools/current_runtime/current110_view_sync_read_cache_v1'
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def main():
    need(len(sys.argv)==2 and sys.argv[1]in('source','build','model','model-failures','original','candidate'),'fixed captured stage');label=sys.argv[1]
    root=OUT/label;need(not root.exists(),'fresh stage transport');root.mkdir(parents=True)
    original_report=(SNAP/(label+'.SNAPSHOT_REPORT.json')).read_bytes();r=json.loads(original_report);need(r['status']=='PASS_WHOLE_BYTES_CAPTURE_ONLY'and r['all_original_files_roundtripped'],'complete prior original byte capture')
    original_manifest=(SNAP/(label+'.MANIFEST.json')).read_bytes();need(pin(original_manifest)==r['manifest'],'whole original capture manifest')
    raw=(SNAP/(label+'.tar.gz')).read_bytes();need(pin(raw)==r['compressed'],'whole captured gzip')
    d=zlib.decompressobj(16+zlib.MAX_WBITS);h=hashlib.sha256();size=0
    for at in range(0,len(raw),65536):
        b=d.decompress(raw[at:at+65536]);h.update(b);size+=len(b)
    b=d.flush();h.update(b);size+=len(b);need(d.eof and not d.unused_data and not d.unconsumed_tail and dict(bytes=size,sha256=h.hexdigest())==r['decoded_tar'],'complete single gzip CRC/EOF and decoded tar bytes')
    def put(name,b):
        p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb')as f:f.write(b)
        need(p.read_bytes()==b,'complete created transport bytes')
        return dict(name=label+'/'+name,path=str(p),install_target=PREFIX+'/'+label+'/'+name,**pin(b),git_blob_sha=gitsha(b))
    parts=[]
    for i,at in enumerate(range(0,len(raw),480000)):
        b=raw[at:at+480000];parts.append(put('parts/part-%03d.json'%i,enc(dict(schema='heptatorch.lossless-fixed-binary-part.v1',index=i,offset=at,raw=pin(b),encoding='base64',data_base64=base64.b64encode(b).decode()))))
    envelope=put('COMPLETE_STAGE.envelope.json',enc(dict(schema='heptatorch.view-sync-read-cache.complete-stage-envelope.v1',label=label,compressed=r['compressed'],decoded_tar=r['decoded_tar'],complete_manifest=r['manifest'],logical_files=r['files_count'],physical_bytes=r['physical_bytes'],parts=parts,all_original_files_roundtripped=True,qualification=None)))
    rows=[envelope,*parts,put('SNAPSHOT_REPORT.json',original_report),put('MANIFEST.json',original_manifest)]
    (root/'FILES.json').write_bytes(enc(rows));(ROOT/(label.upper()+'_TRANSPORT_FILES.json')).write_bytes(enc(rows))
    print(json.dumps(dict(status='PASS_COMPLETE_STAGE_TRANSPORT',label=label,files=len(rows),bytes=sum(x['bytes']for x in rows),envelope=envelope),sort_keys=True))
if __name__=='__main__':main()
