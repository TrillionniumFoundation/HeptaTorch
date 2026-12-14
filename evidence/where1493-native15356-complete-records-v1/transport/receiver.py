#!/usr/bin/env python3
"""Decode the complete fixed record transport locally; never import or execute a candidate."""
import argparse,base64,hashlib,json,os,stat,zlib
from pathlib import Path
RECORD_SHA='e97f06234e384260302b4106367c72581f61b3f63a74ac1e00044605ad98c897'
REPORT_SHA='63defd5d4e4eecd08a6e47ac0d26e50840583143bada0967a8f0e341319d1649'
ROOT='/home/qq/heptatorch-work/20261210-96be4b2d/where1493-fixed48-native-qualification-v1'
def need(v,m):
    if not v:raise AssertionError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+'\n').encode()
def exact_read(path):
    p=Path(path);s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,'ordinary local transport file')
    b=p.read_bytes();t=p.lstat()
    need((s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)==(t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_nlink)and len(b)==s.st_size,'stable local transport')
    return b
def relative(s):
    need(type(s)is str and s and not s.startswith('/')and '\\'not in s and Path(s).as_posix()==s and all(p not in('.','..')for p in Path(s).parts),'bounded unique member path')
    return s
def original_identity(m):
    need(type(m)is list and len(m)==7 and all(type(x)is int for x in m),'lossless seven-word metadata')
    return [m[0],m[1],m[3],m[2],m[4],m[5],m[6]]
def main(a):
    seal_raw=exact_read(a.seal_report);need(sha(seal_raw)==a.expected_seal_report_sha256,'actual seal report whole SHA')
    seal=json.loads(seal_raw);tr=seal['transports']['bundle']
    index_raw=exact_read(a.index);need(len(index_raw)==tr['bytes']and sha(index_raw)==tr['sha256'],'actual complete transport index')
    index=json.loads(index_raw);need(index['codec']=='zlib9'and 0<index['source_bytes']<=64000000,'fixed bounded decoder')
    parts=[];seen=set()
    for n,row in enumerate(index['chunks']):
        name=relative(row['name']);need(name=='part-%04d.b64'%n and '/'not in name and name not in seen,'ordered unique exact transport parts');seen.add(name)
        text=exact_read(a.parts/name);need(len(text)==row['base64_bytes']and sha(text)==row['base64_sha256'],'entire original base64 chunk')
        part=base64.b64decode(text,validate=True);need(base64.b64encode(part)==text and len(part)==row['bytes']and sha(part)==row['sha256'],'entire decoded chunk')
        parts.append(part)
    packed=b''.join(parts);need(len(packed)==index['compressed_bytes']and sha(packed)==index['compressed_sha256'],'entire compressed stream')
    decoder=zlib.decompressobj();raw=decoder.decompress(packed,index['source_bytes']+1)
    need(len(raw)==index['source_bytes']and decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data,'exact compressed EOF and bounded size')
    need(sha(raw)==index['source_sha256']and git(raw)==index['source_git_blob_sha1'],'entire original bundle SHA and Git blob')
    need(seal['bundle']==dict(bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)),'seal report exact whole bundle')
    bundle=json.loads(raw)
    need(bundle['schema']=='heptatorch.where15356.complete1180-original-record-export.v1'and bundle['source_root']==ROOT,'exact native source root')
    need(bundle['original_native_job']=='1a271915981-10ced-15356'and bundle['original_record_files']==1180 and bundle['total_files']==1182 and bundle['total_bytes']==14971590,'original job and whole population')
    rows=bundle['files'];need(len(rows)==1182 and [x['path']for x in rows]==sorted(x['path']for x in rows),'all ordered full files')
    values={};byname={}
    for row in rows:
        name=relative(row['path']);need(name not in values and row['source_path']==ROOT+'/'+name and row['encoding']=='base64','unique exact member/source')
        data=base64.b64decode(row['data_base64'],validate=True)
        need(base64.b64encode(data).decode('ascii')==row['data_base64']and len(data)==row['bytes']and sha(data)==row['sha256']and git(data)==row['git_blob_sha1'],'every full original member bytes/SHA/Git')
        need(row['source_mode']==0o600,'all original native record modes preserved')
        values[name]=data;byname[name]=row
    need(sum(map(len,values.values()))==14971590,'all original byte denominator')
    need(sha(values['records.json'])==RECORD_SHA and sha(values['report.json'])==REPORT_SHA,'immutable original census and report')
    records=json.loads(values['records.json']);report=json.loads(values['report.json'])
    need(set(records)=={'schema','files'}and records['schema']=='heptatorch.where1493.fixed48-complete-record-census.v1','whole original census')
    need(len(records['files'])==1180 and set(values)==set(records['files'])|{'records.json','report.json'},'no omitted or substituted record')
    for name,row in records['files'].items():
        data=values[name];need(set(row)=={'bytes','sha256','mode','physical_metadata'},'unchanged complete metadata schema')
        need(len(data)==row['bytes']and sha(data)==row['sha256']and byname[name]['source_mode']==row['mode'],'every original census file')
        need(original_identity(row['physical_metadata'])==byname[name]['physical_identity'],'every exact original inode/mode/size/ns/link identity')
    need(sum(r['bytes']for r in records['files'].values())==14514756,'exact original1180 byte total')
    need(values['inputs-before.json']==values['inputs-after.json'],'original complete native input ledger unchanged')
    for field,name in [('source_proof_sha256','source-proof.json'),('reference_binding_sha256','reference-binding.json'),('actual_sha256','actual.jsonl')]:
        need(report[field]==sha(values[name]),'original whole report binding '+name)
    processes=json.loads(values['native-processes.json'])['processes']
    need(len(processes)==report['native_processes']==48,'all original native children')
    names=['case-%04d'%i for i in range(48)if i!=40]+['protocol-controls']
    need([p['name']for p in processes]==names and [p['path']for p in processes]==names,'all original processes in order')
    for p in processes:
        need(p['exit_code']==0 and p['native_sha256']==report['native_sha256'],'actual original child terminal and image')
        need(set(p['files'])=={'observations.json','events.json','owner-objects.json','transport/requests.frames.bin','transport/responses.frames.bin','transport/transport.json'},'all six full child records')
        for tail,desc in p['files'].items():need(desc==records['files'][p['path']+'/'+tail],'whole child file/census metadata equality')
    for name in ['frames','owner_observations','owner_objects','rollback_bytes','readonly_bytes']:
        need(sum(p[name]for p in processes)==report[name],'full original child totals '+name)
    need(not a.output.exists()and not a.output.is_symlink(),'new local restore output only')
    a.output.mkdir(parents=False)
    for name,data in values.items():
        target=a.output/'records'/name;target.parent.mkdir(parents=True,exist_ok=True)
        with target.open('xb')as f:f.write(data);f.flush();os.fsync(f.fileno())
        os.chmod(target,byname[name]['source_mode'])
        need(exact_read(target)==data and stat.S_IMODE(target.stat().st_mode)==byname[name]['source_mode'],'every physically restored full byte/mode')
    actual_names=sorted(p.relative_to(a.output/'records').as_posix()for p in(a.output/'records').rglob('*')if p.is_file())
    need(actual_names==sorted(values),'complete physical restored population')
    result=dict(schema='heptatorch.where15356.complete1180-transport-local-verification.v1',status='PASS_ALL1182_FULL_ORIGINAL_BYTES_MODES_AND_CENSUS_METADATA',
        original_record_files=1180,original_record_bytes=14514756,restored_files=1182,restored_bytes=14971590,bundle_sha256=sha(raw),bundle_git_blob_sha1=git(raw),
        original_records_sha256=RECORD_SHA,original_report_sha256=REPORT_SHA,original_child_count=48,original_directory_metadata_retained=bundle['directories'],
        source_root_never_written=True,no_candidate_or_Torch_or_H_executed=True,original_numeric_expectations_not_recomputed=True,
        transport_integrity_only_not_independent_numeric_replay=True)
    with(a.output/'verification.json').open('xb')as f:f.write(encoded(result))
    print(json.dumps({k:v for k,v in result.items()if k!='original_directory_metadata_retained'},sort_keys=True),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--seal-report',type=Path,required=True);p.add_argument('--expected-seal-report-sha256',required=True)
    p.add_argument('--index',type=Path,required=True);p.add_argument('--parts',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    main(p.parse_args())
