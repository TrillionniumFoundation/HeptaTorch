#!/usr/bin/env python3
"""Read one exact GitHub artifact completely and retain original evidence bytes."""
import argparse,hashlib,json,os,stat,sys,time,zipfile,zlib
from pathlib import Path,PurePosixPath

STAGES=('source','toolchain','native','machine','capacity-semantics','capacity-prepare','capacity-native','capacity-machine','capacity-readback','capacity-api112','capacity-copy112','capacity-fixed208','capacity-sgd-lifecycle')
AUDIT='_capacity-collection'
def need(ok,message):
    if not ok:raise AssertionError(message)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pairs(rows):
    result={}
    for k,v in rows:
        need(k not in result,'duplicate JSON key')
        result[k]=v
    return result
def parse(b):return json.loads(b,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in()).throw(ValueError('nonfinite JSON')))
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in('bytes','sha256')}
def put(base,name,raw):
    p=base/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(raw)
    need(p.read_bytes()==raw,'complete output readback')
    return dict(path=str(p),**pin(raw))
def safe(name,directory=False):
    s=name[:-1]if directory and name.endswith('/')else name
    p=PurePosixPath(s)
    need(s and not p.is_absolute()and '..'not in p.parts and '.'not in p.parts
         and str(p)==s and '\\'not in s,'canonical ZIP member')
    return p
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--zip',required=True,type=Path);ap.add_argument('--metadata',required=True,type=Path);ap.add_argument('--output',required=True,type=Path)
    a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated assertions')
    m=parse(a.metadata.read_bytes());need(m['run_id']==52901716347 and m['head']=='b6bbc25ef118ae630be1dc510a77444eba1cb8a6','exact repaired run identity')
    need(not a.output.exists()and not a.output.is_symlink(),'fresh archive review output')
    a.output.mkdir(mode=0o700);start=time.monotonic()
    before=a.zip.stat();need(stat.S_ISREG(before.st_mode),'ordinary artifact ZIP')
    sha=hashlib.sha256();n=0
    with a.zip.open('rb')as f:
        for b in iter(lambda:f.read(1048576),b''):n+=len(b);sha.update(b)
    need(dict(bytes=n,sha256=sha.hexdigest())==m['zip'],'entire original artifact digest')
    rows={};dirs=[];total=0;selected={};stage_facts=[]
    with zipfile.ZipFile(a.zip)as z:
        need(z.comment==b'','no unaccounted ZIP comment')
        for info in z.infolist():
            p=safe(info.filename,info.is_dir())
            mode=info.external_attr>>16;kind=stat.S_IFMT(mode)
            need(not info.flag_bits&1,'unencrypted complete ZIP')
            if info.is_dir():
                need(kind in(0,stat.S_IFDIR),'ordinary ZIP directory')
                need(str(p)not in dirs and str(p)not in rows,'unique ZIP directory')
                dirs.append(str(p));continue
            name=str(p);need(name not in rows and name not in dirs,'unique ordinary ZIP member')
            need(kind in(0,stat.S_IFREG),'no ZIP special member')
            h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(info.file_size).encode()+b'\0');crc=0;size=0
            with z.open(info)as f:
                for block in iter(lambda:f.read(1048576),b''):
                    size+=len(block);h.update(block);g.update(block);crc=zlib.crc32(block,crc)
            need(size==info.file_size and crc==info.CRC,'complete ZIP extent and CRC')
            rows[name]=dict(bytes=size,sha256=h.hexdigest(),git_blob_sha1=g.hexdigest(),crc32=crc,compressed_bytes=info.compress_size)
            total+=size
            # Keep original top-level control/result records; all other members stay in the exact ZIP.
            parts=p.parts
            take=(parts[0]==AUDIT or
                  (parts[0]in STAGES and len(parts)==2)or
                  (parts[0]in STAGES and len(parts)==3 and parts[1]=='result'
                   and (p.suffix in('.json','.py','.log','.txt')or p.name.endswith(('.stdout','.stderr','.bin')))))
            take=take and size<=8*1024*1024
            if take:
                raw=z.read(info);need(pin(raw)==ident(rows[name]),'selected exact whole bytes')
                selected[name]=put(a.output/'original',name,raw)
        need(all(not any(parent.as_posix()in rows for parent in PurePosixPath(name).parents if parent.as_posix()!='.')for name in rows),'ZIP file-directory collisions')
        coll=parse(z.read(AUDIT+'/REPORT.json'));invraw=z.read(AUDIT+'/COMPLETE_ARTIFACT_INVENTORY.json');inv=parse(invraw)
        need(coll['head']==m['head']and int(coll['run_id'])==m['run_id']and coll['job']=='capacity','collector exact actual CI identity')
        need(coll['status']=='PASS_COMPLETE_QUIESCENT_ARTIFACT_CUSTODY_ONLY','complete actual collector')
        need(pin(invraw)==ident(coll['complete_inventory']),'original complete inventory bytes')
        need(inv['root']==coll['root']and inv['excluded_only_collector_owned_directory']==AUDIT
             and inv['all_files_complete_EOF']is True and inv['second_snapshot_equal']is True,'complete stable original inventory')
        ordinary={name:r for name,r in rows.items()if not name.startswith(AUDIT+'/')}
        need(set(ordinary)==set(inv['files'])and len(ordinary)==inv['file_count']==coll['file_count'],'all original members, no omitted or extra files')
        need(sum(x['bytes']for x in ordinary.values())==inv['total_bytes']==coll['total_bytes'],'all original decoded bytes')
        for name,r in ordinary.items():
            old=inv['files'][name]
            need(ident(old)==ident(r)and old['git_blob_sha1']==r['git_blob_sha1']and old['EOF']is True
                 and old['version_before']==old['version_after'],'complete original member binding: '+name)
        for s in STAGES:
            name=s+'/REPORT.json';need(name in rows,'original stage report exists: '+s)
            r=parse(z.read(name))
            need(r['stage']==s and r['head']==m['head'],'stage exact name/head: '+s)
            stage_facts.append(dict(stage=s,report=ident(rows[name]),status=r.get('status'),child_status=r.get('child',{}).get('status'),error=r.get('error')))
    after=a.zip.stat();need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns)==(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns),'artifact version unchanged')
    manifest=dict(schema='r56.capacity.repaired.full-zip-readback.v1',head=m['head'],run_id=m['run_id'],artifact=m,zip=dict(path=str(a.zip),**m['zip']),members=rows,directories=dirs,files_count=len(rows),decoded_bytes=total,all_CRC_SHA256_GitSHA1_verified=True,all_original_inventory_members_equal=True)
    mr=put(a.output,'COMPLETE_ZIP_READBACK.json',enc(manifest))
    report=dict(schema='r56.capacity.repaired.archive-custody.v1',status='PASS_COMPLETE_ARCHIVE_CUSTODY_ONLY',head=m['head'],run_id=m['run_id'],zip=m['zip'],files_count=len(rows),decoded_bytes=total,manifest=mr,selected_originals=selected,stages=stage_facts,all_original_integer_lexemes_preserved_in_raw=True,elapsed_seconds=time.monotonic()-start,application_semantics_replayed=False,new_native_processes_started=False)
    row=put(a.output,'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],report=row,files=len(rows),decoded_bytes=total,stage_statuses=[(r['stage'],r['status'])for r in stage_facts]),sort_keys=True))
if __name__=='__main__':main()
