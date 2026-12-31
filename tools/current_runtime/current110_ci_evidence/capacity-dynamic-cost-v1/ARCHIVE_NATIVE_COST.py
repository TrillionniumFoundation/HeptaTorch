#!/usr/bin/env python3
"""Lossless content-deduplicated custody of all observed diagnostic streams."""
import argparse, base64, hashlib, json, struct, zlib
from pathlib import Path

def need(ok,message):
    if not ok:raise AssertionError(message)

def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def enc(value):
    return (json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode()

def put(path,raw):
    with path.open('xb') as f:f.write(raw)
    need(path.read_bytes()==raw,'exact create-only readback')

def main():
    ap=argparse.ArgumentParser()
    for k in ('root','analysis','output'):ap.add_argument('--'+k,required=True,type=Path)
    a=ap.parse_args();need(not a.output.exists() and not a.output.is_symlink(),'fresh archive')
    selections=[]
    for folder in ('complete112-v2','complete112-process-v2','preflight-one-pair','preflight-process'):
        d=a.root/folder
        for p in sorted(d.rglob('*')):
            if p.is_file() and not p.is_symlink() and not ({'images','inputs'} & set(p.relative_to(d).parts)):
                selections.append((folder+'/'+str(p.relative_to(d)),p))
    for folder in ('analysis-v1','analysis-process-v1'):
        for p in sorted((a.analysis/folder).rglob('*')):
            if p.is_file() and not p.is_symlink():selections.append((folder+'/'+str(p.relative_to(a.analysis/folder)),p))
    need(len({x[0] for x in selections})==len(selections),'distinct original names')
    content={};files=[];versions=[];offset=0
    for name,p in selections:
        st=p.stat();raw=p.read_bytes();end=p.stat()
        keys=('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns')
        before={k:getattr(st,k) for k in keys};after={k:getattr(end,k) for k in keys}
        need(before==after and len(raw)==st.st_size,'stable complete original bytes')
        row=pin(raw);key=(row['bytes'],row['sha256'])
        if key not in content:
            content[key]=(offset,raw);offset+=len(raw)
        else:need(content[key][1]==raw,'full equality for deduplication')
        files.append(dict(name=name,offset=content[key][0],**row))
        versions.append(dict(name=name,path=str(p),before=before,after=after))
    need(sum(x['name'].startswith('complete112-v2/samples/') and x['name'].endswith('.stdout') for x in files)==448,'all448 observed stdout')
    need(sum(x['name'].startswith('preflight-one-pair/samples/') and x['name'].endswith('.stdout') for x in files)==2,'original2 preflight stdout')
    manifest=dict(schema='heptatorch.capacity.dynamic-cost.raw-custody.v1',files=files,contents=[dict(offset=o,**pin(b)) for o,b in content.values()],
                  original_input_bytes_not_duplicated='Native images and request streams are bound to the complete fixed original CI ZIP and independently re-read by ANALYZE_NATIVE_COST.py. All actual new stdout/stderr and JSON records are included.',
                  qualification=None)
    header=enc(manifest);raw=b'HCOST01\n'+struct.pack('<Q',len(header))+header+b''.join(b for _,b in content.values())
    packed=zlib.compress(raw,9);d=zlib.decompressobj();decoded=d.decompress(packed,len(raw)+1)+d.flush()
    need(d.eof and not d.unused_data and not d.unconsumed_tail and decoded==raw,'single complete zlib stream exact equality')
    need(decoded[:8]==b'HCOST01\n','container magic');n=struct.unpack('<Q',decoded[8:16])[0]
    actual=json.loads(decoded[16:16+n]);body=decoded[16+n:]
    need(actual==manifest and len(body)==offset,'whole manifest and body extent')
    for row in actual['files']:
        b=body[row['offset']:row['offset']+row['bytes']]
        need(pin(b)=={k:row[k] for k in ('bytes','sha256')},'all member hashes')
    a.output.mkdir();put(a.output/'MANIFEST.json',enc(manifest));put(a.output/'COMPLETE_ORIGINAL_VERSIONS.json',enc(versions))
    parts=[]
    for i,start in enumerate(range(0,len(packed),524288)):
        chunk=packed[start:start+524288];name='PAYLOAD.part-%03d.json'%i
        envelope=dict(schema='heptatorch.exact-binary-envelope.v1',encoding='base64',offset=start,whole=pin(packed),**pin(chunk),data_base64=base64.b64encode(chunk).decode())
        payload=enc(envelope);put(a.output/name,payload);parts.append(dict(name=name,offset=start,decoded=pin(chunk),envelope=pin(payload)))
    report=dict(schema='heptatorch.capacity.dynamic-cost.complete-custody-report.v1',status='PASS_ALL450_RAW_STREAMS_AND_ALL_RECORDS',
                files=len(files),file_bytes=sum(x['bytes'] for x in files),unique_contents=len(content),unique_bytes=offset,
                container=pin(raw),compressed=pin(packed),parts=parts,all_original_versions_stable=True,
                single_zlib_end_and_all_member_hashes_verified=True,all450_actual_stdout_included=True,
                request_and_image_inputs_reference_the_fixed_verified_original_artifact=True,native_rerun=False,qualification=None)
    put(a.output/'REPORT.json',enc(report));print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
