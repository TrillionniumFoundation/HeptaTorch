#!/usr/bin/env python3
"""Read every frozen numerical source/model/build/wire byte without executing native."""
import base64, gzip, hashlib, io, json, re, tarfile, zlib
from pathlib import Path

ROOT=Path('/workspace/heptatorch-souget-fixed8-v1')
V12=Path('/workspace/heptatorch-numeric-v12-prefix-v1')
SOURCES=Path('/dev/shm/heptatorch-souget-fixed8-source-transport-v1')
TRANSPORT=Path('/dev/shm/heptatorch-numeric-actual-transport-v1')
def need(value,message):
    if not value: raise ValueError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def gitsha(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def decode(packed,expected):
    decoder=zlib.decompressobj(16+zlib.MAX_WBITS)
    result=decoder.decompress(packed,expected['bytes']+1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'one complete bounded gzip stream and EOF')
    need(pin(result)==expected,'entire decoded bytes and digest')
    return result
def parts(root,envelope):
    raw=(root/envelope).read_bytes();j=json.loads(raw);buffers=[];offset=0
    for row in j['parts']:
        member=(root/row['name']).read_bytes()
        need(pin(member)=={k:row[k]for k in('bytes','sha256')}and gitsha(member)==row['git_blob_sha'],'entire frozen part bytes')
        part=json.loads(member);block=base64.b64decode(part['data_base64'],validate=True)
        field='raw' if part['schema']=='heptatorch.lossless-fixed-binary-part.v1' else 'compressed_part'
        need(part['offset']==offset and pin(block)==part[field],'complete contiguous raw part')
        buffers.append(block);offset+=len(block)
    packed=b''.join(buffers);need(pin(packed)==j['compressed'],'complete compressed collection')
    return j,packed
def definitions(raw):return {m[1]:m[0]for m in re.finditer(rb'^fn (\w+)\([^\n]*\nblock [\s\S]*?^end\n',raw,re.M)}

def main():
    inputs=json.loads((ROOT/'COMPLETE_SMALL_FILE_INVENTORY.json').read_bytes())
    inputs+=json.loads((ROOT/'ACTUAL_TRANSPORT_FILES.json').read_bytes())
    unique={row['git_blob_sha']:row for row in inputs}
    receipts={}
    for folder in (ROOT/'git-receipts',V12/'git-receipts'):
        for p in folder.glob('*.json'):
            j=json.loads(p.read_bytes());receipts[j['row']['git_blob_sha']]=j
    for sha,row in unique.items():
        raw=Path(row['path']).read_bytes()
        need(pin(raw)=={k:row[k]for k in('bytes','sha256')}and gitsha(raw)==sha,'complete original file remains frozen')
        receipt=receipts[sha]
        need(receipt['whole_utf8_equal'] is True and receipt['fetched_blob_sha']==sha
             and all(receipt['row'][k]==row[k]for k in('bytes','sha256','git_blob_sha')),'durable complete Git readback receipt')
    source_envelope,source_gzip=parts(SOURCES,'COMPLETE_THREE_FILE_INVERSES.envelope.json')
    source_raw=decode(source_gzip,source_envelope['decoded']);relation=json.loads(source_raw)
    need([row['name']for row in relation['files']]==['runtime.hepta','units/scan3920v1_00.hepta','manifest.json'],'all three complete source inverses')
    function=json.loads((ROOT/'COMPLETE_FUNCTION_INVERSE.json').read_bytes())
    old,new=function['before']['whole_utf8'].encode(),function['after']['whole_utf8'].encode()
    source_rows=[]
    for row in relation['files']:
        before,after=(row[side]['whole_utf8'].encode()for side in('before','after'))
        need(all(pin(value)=={k:row[side][k]for k in('bytes','sha256')}for side,value in(('before',before),('after',after))),
             'both whole source endpoints')
        if row['name']!='manifest.json':
            need(before.count(old)==after.count(new)==1 and before.replace(old,new)==after and after.replace(new,old)==before,
                 'entire two-direction one-body replacement')
            a,b=definitions(before),definitions(after)
            need(set(a)==set(b) and [name for name in a if a[name]!=b[name]]==[b'so_uget'],'all other complete HIA bodies unchanged')
            if row['name']=='runtime.hepta':need(len(a)==4470,'whole aggregate4470')
        source_rows.append({'name':row['name'],'before':pin(before),'after':pin(after)})
    proof_envelope=json.loads((ROOT/'COMPLETE_MODEL_PROOF.envelope.json').read_bytes())
    packed=base64.b64decode(proof_envelope['data_base64'],validate=True)
    need(pin(packed)==proof_envelope['compressed'],'whole model compression')
    proof_raw=decode(packed,proof_envelope['decoded']);proof=json.loads(proof_raw)
    need(len(proof['cases'])==20020 and len(proof['mutants'])==4
         and sum(row['outcome']['trap'] is not None for row in proof['cases'])==10440
         and proof['candidate'].encode()==new,'every original source-model case and mutant retained')
    model_counts={name:sum(row['entry']==name for row in proof['cases'])for name in('getw','so_uget')}
    need(model_counts=={'getw':9918,'so_uget':10102},'whole model entry populations')
    snapshots=[]
    for label in ('souget-build','souget-original','souget-candidate','v12-candidate'):
        envelope,packed=parts(TRANSPORT,label+'.envelope.json')
        decoded=decode(packed,envelope['decoded_tar'])
        with tarfile.open(fileobj=io.BytesIO(decoded),mode='r:')as archive:
            members=archive.getmembers();need(all(m.isfile()for m in members)and len({m.name for m in members})==len(members),'closed ordinary unique tar members')
            manifest_raw=archive.extractfile('MANIFEST.json').read();need(pin(manifest_raw)==envelope['complete_manifest'],'whole actual manifest')
            manifest=json.loads(manifest_raw);need(manifest['files_count']==len(manifest['files'])==envelope['files_count'],'all actual logical members')
            expected={'MANIFEST.json'}|{row['member']for row in manifest['files']}
            need({m.name for m in members}==expected,'no missing or extra actual content')
            restored={}
            for row in manifest['files']:
                raw=archive.extractfile(row['member']).read();need(pin(raw)=={k:row[k]for k in('bytes','sha256')},'every whole actual output restored')
                restored[row['logical']]=pin(raw)
            need(sum(row['bytes']for row in manifest['files'])==manifest['physical_bytes']==envelope['physical_bytes'],'all original physical output bytes')
        snapshots.append({'label':label,'compressed':envelope['compressed'],'decoded_tar':envelope['decoded_tar'],
                          'logical_files':restored,'logical_file_count':len(restored),'original_physical_bytes':manifest['physical_bytes']})
    comparisons=[]
    for root in (ROOT,V12):
        raw=(root/'ACTUAL_COMPLETE_COMPARISON.json').read_bytes();j=json.loads(raw)
        need(j['actual_total_frames_each']==12220 and j['original_prefix_frames']==11812
             and j['original_boundary_controls']==24 and len(j['original_owner_observations'])==140
             and j['all_original_new_raw_streams_equal'] is True
             and j['all_reported_full_owner_comparisons_equal'] is True,'complete actual prefix, Owner and boundary observations')
        need(j['fresh65_qualification'] is None and j['original3043_qualification'] is None,
             'finite diagnostics confer no full admission')
        comparisons.append({'reader':pin(raw),'frames':j['actual_total_frames_each'],'owner_observations':len(j['original_owner_observations']),
                            'timing':{k:v for k,v in j['timing'].items()if not k.startswith('complete_')}})
    report={'schema':'heptatorch.souget-v12.complete-delivery-readback.v1','status':'PASS_ALL_FROZEN_SOURCE_MODEL_AND_ACTUAL_BYTES',
            'unique_files':len(unique),'unique_bytes':sum(row['bytes']for row in unique.values()),
            'source_inverses':source_rows,'model':{'decoded':pin(proof_raw),'cases':20020,'first_traps':10440,'mutants':4,'entries':model_counts},
            'snapshots':snapshots,'comparisons':comparisons,'all_complete_Git_receipts_verified':True,
            'native_executed_by_this_reader':False,'fresh65_qualification':None,'original3043_qualification':None,
            'full_pytorch_rewrite_complete':False}
    target=Path('/dev/shm/heptatorch-root-souget-delivery-review/REPORT.json');need(not target.exists(),'fresh delivery verification report')
    with target.open('xb')as f:f.write(enc(report))
    need(target.read_bytes()==enc(report),'whole delivery report readback')
    print(json.dumps({'status':report['status'],'files':report['unique_files'],'bytes':report['unique_bytes'],
                      'logical_actual_files':sum(row['logical_file_count']for row in snapshots),'report':pin(enc(report))},sort_keys=True))
if __name__=='__main__':main()
