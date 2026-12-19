#!/usr/bin/env python3
"""Independent complete-byte restoration of the preserved eight-case strict failure."""
import argparse,hashlib,io,json,pathlib,stat,struct,tarfile,zlib
EXPECTED_Z={'bytes':221162,'sha256':'4498c9067ee6000dbbf6f33ae0c20729375de29434a9c71bff8fc72b07367faf'}
EXPECTED_T={'bytes':1361920,'sha256':'75f5054963efe4ba9a7b5fa7aac2a07bc728cc4bff378faa1b10337fdc11230a'}
def need(value,message):
    if not value: raise ValueError(message)
def pin(data): return {'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
def count_frames(raw,magic):
    at=count=0
    while at<len(raw):
        need(at+16<=len(raw),'complete outer header')
        got,size=struct.unpack_from('<8sQ',raw,at);at+=16
        need(got==magic and 32<=size<=1<<20 and at+size<=len(raw),'complete bounded public frame')
        at+=size;count+=1
    need(at==len(raw),'whole stream EOF')
    return count
def main():
    a=argparse.ArgumentParser();a.add_argument('--archive',type=pathlib.Path,required=True);a.add_argument('--output',type=pathlib.Path,required=True);x=a.parse_args()
    st=x.archive.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not x.archive.is_symlink(),'one ordinary archive')
    compressed=x.archive.read_bytes();need(pin(compressed)==EXPECTED_Z,'whole compressed identity')
    d=zlib.decompressobj(16+zlib.MAX_WBITS);raw=d.decompress(compressed)+d.flush()
    need(d.eof and not d.unused_data and not d.unconsumed_tail,'single complete gzip CRC/EOF')
    need(pin(raw)==EXPECTED_T,'whole uncompressed tar identity')
    files={};modes={}
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:') as t:
        for m in t.getmembers():
            p=pathlib.PurePosixPath(m.name)
            need(m.isfile() and not m.issym() and not m.islnk() and not p.is_absolute() and '..' not in p.parts and m.name not in files and str(p)==m.name,'unique safe ordinary member')
            b=t.extractfile(m).read();need(len(b)==m.size,'complete member')
            files[m.name]=b;modes[m.name]=m.mode
    need(len(files)==179,'all179 members')
    manifest=json.loads(files.pop('archive-manifest.json'));need(set(files)==set(manifest['files']) and len(files)==178,'all pinned originals without extras')
    for name,want in manifest['files'].items():
        need(pin(files[name])=={k:want[k] for k in ('bytes','sha256')} and modes[name]==want['mode'],'complete member bytes and mode '+name)
    n=json.loads(files['native-actual-v1/report.json']);p=json.loads(files['pure-actual-v1/report.json'])
    need(pin(files['native-actual-v1/report.json'])==manifest['native_report'] and pin(files['pure-actual-v1/report.json'])==manifest['pure_report'],'complete two reports')
    for key,want in [('status','FAIL'),('cases',8),('passed',6),('failed',2),('frames',240),('fields_compared',312)]:
        need(n[key]==p[key]==want,'original strict result '+key)
    need(n['rows']==p['rows'] and n['differences']==p['differences']==manifest['differences'],'all actual result fields and differences identical')
    need(not n['complete_pure_replay_verified'] and p['complete_pure_replay_verified'],'original producer and pure roles')
    need([v['case'] for v in n['differences']]==[6,7] and all(v['node']=='loss' and v['field']=='storage_hex' and v['actual'][:8]==v['expected'][:8] for v in n['differences']),'two exact retained unused-tail mismatches')
    total=0
    for i,row in enumerate(n['rows']):
        need(row['index']==i,'complete ordered8 population')
        prefix='native-actual-v1/case-%03d/'%i
        receipt=json.loads(files[prefix+'transport.json'])
        need(json.loads(files[prefix+'result.json'])==row and row['process']==receipt,'complete case results and receipt')
        need(receipt['exit_code']==0 and receipt['started'] and receipt['stdout_EOF'] and receipt['stderr_EOF'] and not receipt['forced_cleanup'] and receipt['public_stdio_only'] and not receipt['raw_memory_access'],'actual ordinary child terminal')
        for name,want in receipt['streams'].items():need(pin(files[prefix+name])==want,'whole saved stream')
        birth=files[prefix+'birth.proc-stat.bin'];need(pin(birth)==receipt['birth'],'whole process birth record')
        need(int(birth.split(b' ',1)[0])==receipt['pid'] and int(birth.rsplit(b')',1)[1].split()[19])==receipt['start_ticks'],'actual PID/birth identity')
        need(not files[prefix+'stderr.bin'] and not files[prefix+'stdout.tail.bin'],'empty actual extra streams')
        nr=count_frames(files[prefix+'requests.frames.bin'],b'HTOWNR01');ns=count_frames(files[prefix+'responses.frames.bin'],b'HTOWNS01')
        need(nr==ns==receipt['frames']==row['frames'],'every complete paired public frame')
        total+=nr
    need(total==240,'all240 original public frames')
    x.output.mkdir(parents=True,exist_ok=False)
    restored=x.output/'files';restored.mkdir()
    for name,b in files.items():
        dst=restored/name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b);dst.chmod(modes[name])
        need(pin(dst.read_bytes())==pin(b) and stat.S_IMODE(dst.stat().st_mode)==modes[name],'independent restored member')
    need(pin(x.archive.read_bytes())==EXPECTED_Z,'original archive rechecked unchanged')
    result={'schema':'heptatorch.storage8.independent-complete-readback.v1','status':'PASS_COMPLETE_PRESERVATION_OF_STRICT_FAIL','archive':EXPECTED_Z,'tar':EXPECTED_T,'members':179,'files':178,'cases':8,'passed':6,'failed':2,'frames':240,'fields':312,'matching_fields':310,'original_strict_status':'FAIL','differences':n['differences'],'all_members_bytes_modes_verified':True,'all_processes_and_complete_streams_verified':True,'whole_native_pure_rows_equal':True,'reference_deterministic_flags_captured':False,'remote_full_custody_in_this_archive':False,'native_executed':False,'Torch_executed':False,'Owner_capture_executed':False}
    out=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode();(x.output/'report.json').write_bytes(out);print(json.dumps({k:v for k,v in result.items() if k!='differences'}))
if __name__=='__main__':main()

