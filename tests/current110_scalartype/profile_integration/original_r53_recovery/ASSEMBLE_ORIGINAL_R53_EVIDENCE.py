#!/usr/bin/env python3
"""Restore only the exact original R53 bytes from fully frozen H transport groups."""
import argparse,base64,hashlib,importlib.util,json,os,zipfile
from pathlib import Path
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw):
    need(not path.exists(),'create-only original evidence restoration');path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb') as f:need(f.write(raw)==len(raw),'whole restored write');f.flush();os.fsync(f.fileno())
    need(path.read_bytes()==raw,'whole restored readback')
def restore(progress_path,role,destination):
    progress=json.loads(progress_path.read_bytes());source=progress['source'];wanted={'build':(51152768,'06867c28ded242d6a7444b8926304ec2e9ba5488d9ec677405dd4bf68cde5a3e'),'readback':(658903,'dc5f7f5a48f06bd2ce73a61c97e9ad8fd413719d8ff8df4421aa1775d93144ac')}[role]
    need(progress['role']==role and (source['size'],source['sha256'])==wanted,'exact original source role')
    pages=(source['size']+65535)//65536;need(len(progress['groups'])==(pages+7)//8,'all complete original transport groups')
    offset=0;hasher=hashlib.sha256();observations=[];destination.parent.mkdir(parents=True,exist_ok=True)
    with destination.open('xb') as target:
        for number,row in enumerate(progress['groups']):
            path=Path(row['path']);raw=path.read_bytes()
            need(pin(raw)=={k:row[k] for k in ('bytes','sha256')} and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob_sha'],'entire frozen original group bytes')
            group=json.loads(raw);need(group['role']==role and group['source']==source and group['host']=='desktop','whole unchanged original transport identity')
            need(row['first_page']==number*8 and row['last_page']==min((number+1)*8,pages)-1 and len(group['responses'])==row['pages'],'complete contiguous original group population')
            for item in group['responses']:
                texts=[x['text'] for x in item['original_response']['content'] if x['type']=='text'];need(len(texts)==1 and not item['original_response'].get('isError'),'entire successful original H response')
                d=json.loads(texts[0]);request=item['request'];need(request=={'host':'desktop','path':source['path'],'expected_version':source['version'],'offset':offset,'limit':65536},'exact fixed original page request')
                chunk=base64.b64decode(d['data_base64'],validate=True)
                need(item['page']==offset//65536 and d['path']==source['path'] and d['version']==source['version'] and d['size']==source['size'] and d['offset']==offset and d['next_offset']==min(offset+65536,source['size']) and d['eof']==(d['next_offset']==source['size']),'whole original response version and contiguous endpoints')
                need(len(chunk)==d['next_offset']-offset and hashlib.sha256(chunk).hexdigest()==d['chunk_sha256'],'whole actual original page bytes')
                need(target.write(chunk)==len(chunk),'whole original page reconstruction');hasher.update(chunk);offset+=len(chunk)
            observations.append({'group':number,'git_blob_sha':row['git_blob_sha'],'first_page':row['first_page'],'last_page':row['last_page']})
        target.flush();os.fsync(target.fileno())
    need(offset==wanted[0] and hasher.hexdigest()==wanted[1] and pin(destination.read_bytes())=={'bytes':wanted[0],'sha256':wanted[1]},'entire original archive byte identity')
    return {'role':role,'source':source,'pages':pages,'groups':observations,'restored':{'path':str(destination),**pin(destination.read_bytes())},'historical_archive_recaptured_or_regenerated':False}
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--progress-root',type=Path,required=True);p.add_argument('--evidence',type=Path,required=True);p.add_argument('--observation',type=Path,required=True);p.add_argument('--verifier',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);evidence=a.evidence.resolve();need(not evidence.exists(),'fresh complete old evidence root')
    reports=[restore(a.progress_root/(role+'-PROGRESS.json'),role,evidence/(role+'.zip')) for role in ('build','readback')]
    spec=importlib.util.spec_from_file_location('_unchanged_R53_complete_archive_reader',a.verifier.resolve(strict=True));V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)
    build_raw=(evidence/'build.zip').read_bytes();readback_raw=(evidence/'readback.zip').read_bytes();build=V.Archive(build_raw,V.LOCKS['build'],True);readback=V.Archive(readback_raw,V.LOCKS['readback'],True)
    bundle=V.Bundle([build]);first=V.R53_PROFILE['first'];cold=V.strict_json(bundle.read(first['root']+'/native/build.json',first['build']))
    need(cold['native_basename']=='heptatorch' and cold['native_sha256']==V.LOCKS['native']['sha256'],'entire original first cold native product')
    native=bundle.read(first['root']+'/native/'+cold['native_basename'],V.LOCKS['native']);put(evidence/'native.heptatorch',native)
    execution=V.Bundle([readback]).read(V.Q_LOCK['native_root']+'/actual/report.json',V.LOCKS['execution']);put(evidence/'execution.json',execution)
    with zipfile.ZipFile(a.observation) as archive:reference=archive.read('heptatorch-current110-scalartype-52939468252-1/prepared/reference.zip')
    need(V.pin(reference)==V.LOCKS['reference'],'unchanged exact shared original reference');put(evidence/'reference.zip',reference)
    census={}
    for role in ('build','readback'):
        rows=[]
        with zipfile.ZipFile(evidence/(role+'.zip')) as archive:
            for info in archive.infolist():
                raw=archive.read(info);rows.append({'name':info.filename,**pin(raw),'crc32':'%08x'%info.CRC,'mode':info.external_attr>>16,'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()})
            need(archive.testzip() is None,'complete original archive CRC census')
        census[role]={'members':rows,'decoded_bytes':sum(row['bytes'] for row in rows)}
    put(out/'COMPLETE_ORIGINAL_ARCHIVE_CENSUS.json',enc(census))
    roles={name:pin((evidence/name).read_bytes()) for name in ('build.zip','readback.zip','native.heptatorch','execution.json','reference.zip')}
    report={'schema':'heptatorch.scalartype.complete-original-R53-evidence-restoration.v1','status':'PASS_ALL_FIVE_ORIGINAL_ROLES_RESTORED_EXACTLY','transport':reports,'evidence':str(evidence),'roles':roles,'original_build_members':len(build.files),'original_readback_members':len(readback.files),'native_extracted_from_original_cold_product':True,'execution_extracted_from_original_complete_capture':True,'reference_shared_identical_bytes':True,'archive_census':pin(enc(census)),'new_native_execution':False,'new_reference_execution':False,'original_frozen_roles_regenerated':False,'qualified_contracts_claimed':0}
    put(out/'REPORT.json',enc(report));print(json.dumps({k:v for k,v in report.items() if k not in ('transport','roles')},sort_keys=True));return 0
if __name__=='__main__':raise SystemExit(main())
