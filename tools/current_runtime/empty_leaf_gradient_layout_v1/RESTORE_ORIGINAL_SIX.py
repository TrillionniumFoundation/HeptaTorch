#!/usr/bin/env python3
import base64,hashlib,io,json,zlib,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'git_blob_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()}
def need(v,m):
    if not v:raise AssertionError(m)
reports=[]
for case in range(6):
    folder=ROOT/'original-cases'/('case-%02d'%case);c=json.loads((folder/'CENSUS.json').read_bytes());parts=[];offset=0
    for r in c['parts']:
        raw=(folder/r['path']).read_bytes();actual=pin(raw)
        need(all(actual[k]==r[k] for k in actual),'whole part')
        d=json.loads(raw);b=base64.b64decode(d['base64'],validate=True)
        need(base64.b64encode(b).decode()==d['base64'] and d['offset']==offset,'canonical ordered part')
        need(pin(b)==r['decoded'],'whole decoded part');parts.append(b);offset+=len(b)
    raw=b''.join(parts);need(pin(raw)==c['ZIP'],'complete original ZIP')
    (folder/'complete.zip').write_bytes(raw);z=zipfile.ZipFile(io.BytesIO(raw));infos=z.infolist()
    names=[x.filename for x in infos];wanted={r['path']:r for r in c['members']}
    need(len(names)==len(set(names))==len(wanted) and set(names)==set(wanted),'all unique original members')
    output=folder/'restored';output.mkdir(exist_ok=False);decoded=0
    for i in infos:
        p=Path(i.filename);need(not p.is_absolute() and '..' not in p.parts and not i.is_dir(),'safe member')
        need(not i.flag_bits&1,'unencrypted member');b=z.read(i);r=wanted[i.filename];ident=pin(b)
        need(all(ident[k]==r[k] for k in ident) and i.CRC==r['CRC'],'full ZIP CRC and body')
        target=output/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
        need(target.read_bytes()==b,'whole restored member')
        if p.suffix=='.gz':
            dec=zlib.decompressobj(31);body=dec.decompress(b)+dec.flush()
            need(dec.eof and not dec.unused_data and not dec.unconsumed_tail,'whole nested gzip EOF')
            decoded+=len(body)
    need(decoded==c['nested_gzip_decoded_bytes'],'complete nested gzip population')
    reports.append({'case':case,'original_ZIP':pin(raw),'members':len(names),'nested_decoded_bytes':decoded,'new_root':str(output),'old_physical_identity_inherited':False})
result={'schema':'heptatorch.original-six-complete-sgd-inputs.new-entity-recovery.v1','status':'PASS_ALL_SIX_COMPLETE_ARCHIVES','cases':reports,'model_execution':False}
(ROOT/'ORIGINAL_SIX_RESTORATION_REPORT.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps({'status':result['status'],'cases':len(reports),'members':sum(x['members'] for x in reports)}))
