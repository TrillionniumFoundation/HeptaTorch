#!/usr/bin/env python3
"""Independently read all selected runtime/six-tool evidence, without native execution."""
import hashlib,io,json,os,stat,tarfile,zlib
from pathlib import Path
ROOT=Path('/tmp/HeptaTorch-I64-full35-continuation-v1/custody-v1')
ARCHIVE=ROOT/'complete-selected-records.tar.gz'
def need(v,m):
    if not v:raise ValueError('entire selected evidence readback: '+m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
    before=ARCHIVE.stat();compressed=ARCHIVE.read_bytes()
    need(pin(compressed)==dict(bytes=830550,sha256='61bad68f9197addca69bf79d6387a4b412e77f797d15af5b226499c0fc35895d'),'whole archive')
    d=zlib.decompressobj(31);raw=d.decompress(compressed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail,'whole gzip CRC and exact EOF')
    need(pin(raw)==dict(bytes=5201920,sha256='1a6c3393a22ca04702a83de94648b21067b2bba20150e0ec0624eb0f31f394b2'),'entire decompressed archive')
    extracted=ROOT/'extracted';need(not extracted.exists(),'fresh extraction');extracted.mkdir()
    records={};members={}
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as archive:
        listing=archive.getmembers();names=[x.name for x in listing]
        need(len(names)==len(set(names))==17,'all17 members, no duplicates')
        manifest=json.loads(archive.extractfile('archive-manifest.json').read())
        need(manifest['selected_complete_files']==16 and len(manifest['members'])==16,'all16 original selected files')
        need(set(names)=={'archive-manifest.json',*manifest['members']},'exact manifest population')
        for item in listing:
            name=item.name;p=Path(name)
            need(item.isfile()and not item.issym()and not item.islnk()and not p.is_absolute()and '..'not in p.parts and str(p)==name,'safe complete regular member')
            value=archive.extractfile(item).read();need(len(value)==item.size,'whole member EOF')
            if name=='archive-manifest.json':need(item.mode==0o644,'manifest mode')
            else:
                r=manifest['members'][name];need(pin(value)=={k:r[k]for k in ('bytes','sha256')}and item.mode==r['mode'],'every original complete size/SHA/mode')
            target=extracted/name;target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb')as h:h.write(value)
            target.chmod(item.mode);need(target.read_bytes()==value and stat.S_IMODE(target.stat().st_mode)==item.mode,'every independent local member bytes and mode')
            members[name]=value;records[name]=dict(pin(value),mode=item.mode)
    six=json.loads(members['six/complete-report.json']);runtime=json.loads(members['runtime/complete-report.json']);config=json.loads(members['candidate/run-config.json'])
    need(six['status']=='PASS_SIX_ORIGINAL_NATIVE_TOOLS_AND_COMPLETE_READBACK_ONLY'and six['all_complete_inputs_unchanged']is True,'complete original six pass')
    need(six['complete_readback']['actual_native_processes']==6 and six['complete_readback']['original_entry_deadline_seconds']==30,'all unchanged original tool processes')
    need(pin(members['six/native-build.json'])==six['build'],'whole native build')
    receipt=json.loads(members['six/stage-runner.json']);need(receipt==six['stages'][0]['receipt'],'whole original process receipt')
    for channel in ('stdout','stderr'):
        r=pin(members['six/stage-runner.'+channel]);need(r['bytes']==receipt[channel+'_bytes']and r['sha256']==receipt[channel+'_sha256']and receipt[channel+'_EOF']is True,'all original stage streams and EOF')
    need(runtime['status']=='PASS_COMPLETE_RUNTIME_COPY_AND_ACTUAL_VERSION_ONLY'and len(runtime['files'])==1012 and len(runtime['actual_H_system_dependencies'])==8,'whole actual copied runtime')
    need(json.loads(members['runtime/exact-runtime-smoke.stdout'])==runtime['actual_runtime'],'whole actual runtime stdout')
    need(json.loads(members['runtime/exact-runtime-smoke.process.json'])==runtime['smoke_process'],'whole actual runtime process')
    for name,key in [('derivations.json','derivations_sha256'),('actual-profile.json','actual_profile_sha256')]:need(pin(members['candidate/'+name])['sha256']==config[key],'whole actual candidate source configuration')
    after=ARCHIVE.stat();need((before.st_dev,before.st_ino,before.st_mode,before.st_size,before.st_mtime_ns)==(after.st_dev,after.st_ino,after.st_mode,after.st_size,after.st_mtime_ns),'archive unchanged')
    result=dict(schema='heptatorch.original-six-runtime.complete-Primary-selected-readback.v1',status='PASS_ALL17_MEMBERS_AND_COMPLETE_ORIGINAL_REPORTS',archive=pin(compressed),tar=pin(raw),members=records,complete_original_tool_processes=6,whole_runtime_files=1012,all_complete_original_reports_verified=True,original_H_physical_identity_not_projected_to_local_copy=True,original_source_execution_qualified=False,native_executed=False,Torch_executed=False)
    p=ROOT/'readback.json';need(not p.exists(),'fresh full readback report');p.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(dict(status=result['status'],members=17,report=pin(p.read_bytes())),sort_keys=True))
if __name__=='__main__':main()
