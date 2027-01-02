#!/usr/bin/env python3
"""Complete read-only custody of fixed public Cat/Stack parents d690c378 native65 and MACHINE64 originals."""
import argparse,base64,hashlib,io,json,os,resource,signal,stat,struct,time,zipfile,zlib
from pathlib import Path,PurePosixPath
SNAPSHOT=Path('/workspace/library-files/heptatorch-execution-cp175/source/public-cat-stack-parents-d690c378-native65-machine64-v1/custody-controls-v1/FIXED_SNAPSHOT.v2.json')
SNAPSHOT_PIN={'bytes': 529958, 'sha256': 'c7f74f824bdb4a47ac692e3668b23055044bc97c2bcf37492252ce2cd05dde6f'}
SOURCE={'bytes': 16112131, 'sha256': 'd690c3787792f2183a3a89f826c13634a6f835d297b32c63e5f4f68afb0c94b1'}
PROFILE={'bytes': 44213, 'sha256': 'cdb4f6bbf1f3fa04841e7f192be9b483010175c612e8667fe35c497a423a090a'}
IMAGE={'bytes': 16666624, 'sha256': '94049df15eb5ae195a4a80b721fff2d0c15fb86a32bb6c10a59e0e2403f9943d'}
NR={'bytes': 218136, 'sha256': '63410a26a7646196c7574326a71849470a7076f7106a02e9522b989d32b95b12'}
MR={'bytes': 160562, 'sha256': '30028503e39daa74e26769c1c2a0708f152e69e124686705f89de659dd0f0cad'}
COUNTS={'blocks': 45035, 'external_calls': 27264, 'functions': 4634, 'instructions': 213152, 'unit_count': 64}
CAPS={'blocks':2560,'blocks_per_function':256,'functions':256,'image_bytes':16777216,'instructions':8192,'link_bytes':33554432,'object_bytes':1048576,'objects':64,'parameters':16,'results':3,'source_bytes':1048576,'stack_bytes':8388608,'stack_path_bytes':8384512,'stack_reserve_bytes':4096}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def short(p):return {k:p[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def equal(a,b,m):need(enc(a)==enc(b),m)
def parse(b):
    def pairs(xs):
        d={}
        for k,v in xs:need(k not in d,"duplicate JSON key");d[k]=v
        return d
    def bad(x):raise ValueError("nonfinite:"+x)
    return json.loads(b,object_pairs_hook=pairs,parse_constant=bad)
def fields(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_uid,s.st_gid,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def ordinary(p):
    p=Path(os.path.abspath(p));need(not any(q.is_symlink()for q in(p,*p.parents)),"no symlink path");return p
def read(p,want=None):
    p=ordinary(p);fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        a=os.fstat(fd);need(stat.S_ISREG(a.st_mode),"ordinary file")
        with os.fdopen(os.dup(fd),"rb")as f:b=f.read()
        need(fields(a)==fields(os.fstat(fd))==fields(p.lstat())and len(b)==a.st_size,"whole stable EOF")
        row={"path":str(p),**pin(b),"physical_fields":fields(a)}
        if want:
            for k in("bytes","sha256","git_blob_sha"):
                if k in want:equal(row[k],want[k],"whole fixed "+k+" "+str(p))
        return b,row
    finally:os.close(fd)
def put(p,b,mode=0o644):
    p=ordinary(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only write")
    p.chmod(mode);raw,row=read(p);need(raw==b and stat.S_IMODE(row["physical_fields"][2])==mode,"whole created bytes/mode")
    return row
def rel(n):
    q=PurePosixPath(n);need(type(n)is str and n and q.as_posix()==n and not q.is_absolute()and ".."not in q.parts and "."not in q.parts and "\\"not in n and "\0"not in n,"safe relative member");return q
def bounded():
    need(resource.getrlimit(resource.RLIMIT_CPU)==(60,60)and resource.getrlimit(resource.RLIMIT_AS)==(536870912,536870912)and os.getpriority(os.PRIO_PROCESS,0)==19,"actual60CPU90wall512MiB nice19")
    resource.setrlimit(resource.RLIMIT_CORE,(0,0));signal.alarm(90)
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();bounded()
    start,cpu=time.monotonic(),time.process_time();out=ordinary(a.output);out.mkdir(parents=True,exist_ok=False)
    manifest,sm=read(SNAPSHOT,SNAPSHOT_PIN);s=parse(manifest);rows=s['files']
    need(s['status']=='PASS_FIXED_NATIVE_MACHINE_AND_COMPLETE_INPUT_SCOPE' and len(rows)==379 and sum(r['bytes'] for r in rows)==131455413,'fixed complete scope')
    need(len({r['name'] for r in rows})==379 and len({r['original_path'] for r in rows})==379,'unique names and physical paths')
    byname={r['name']:r for r in rows};bypath={r['original_path']:r for r in rows}
    def body(name,want=None):
        row=byname[name];rel(name);b,pr=read(Path(row['original_path']),row)
        need(pr['physical_fields']==row['original_nine_fields'] and stat.S_IMODE(pr['physical_fields'][2])==row['mode'],'whole unchanged original entity and mode')
        if want:equal(short(pin(b)),want,'whole exact role '+name)
        return b
    for row in rows:body(row['name'])
    n='actual/native-d690c378/';c=n+'cold/';m='actual/machine-v1/controls/result/'
    native=parse(body(n+'REPORT.json',NR));machine=parse(body(m+'REPORT.json',MR));profile=parse(body('input/package/PROFILE.json',PROFILE))
    need(native['status']=='PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY' and native['exit_code']==0 and native['stdout_EOF']is True and native['stderr_EOF']is True and native['whole_inputs_after_equal']is True and not native['cleanup_actions'],'native actual terminal')
    need(native['original_wall_seconds']==600 and native['elapsed_seconds']==91.39399149100063 and native['elapsed_seconds']<=600 and native['original_per_tool_wall_seconds']==120 and native['requested_memory_bytes']==4294967296,'original native limits')
    for k in ('aggregate_cgroup_enforced','hard_resource_qualification','runtime_qualified','native_application_executed','whole_machine_readback','historical_H_job_completion_claimed'):need(native[k]is False,'native qualification scope')
    need(machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY' and machine['all_inputs_unchanged']is True and machine['imported_call_occurrences']==27264 and machine['all14_limits_unchanged']is True,'machine actual terminal')
    need(machine['stack']['required_stack_bytes']==471696 and machine['stack']['maximum_path_bytes']==467600 and machine['image_headroom_bytes']==110592,'actual stack/image')
    for v in (native['original14_limits'],machine['original_limits'],profile['original14_limits']):equal(v,CAPS,'complete original14')
    equal(profile['source_counts'],COUNTS,'complete source counts')
    need(len(profile['files'])==110 and sum(r['name'].startswith('input/package/') for r in rows)==113,'all113')
    for path,w in profile['files'].items():body('input/package/'+str(rel(path)),short(w))
    for k in ('builder','stack_inspector'):body('input/package/'+profile[k]['path'],short(profile[k]))
    body('input/package/source82/tools/current_runtime/source/runtime.hepta',SOURCE)
    build=parse(body(c+'build.json',{'bytes': 110500, 'sha256': 'd2020f7b2b3a04456b8477c55ac6fb83a8f14ca4f030616f2d13fd5f1126df29'}))
    need(build['status']=='PASS_NATIVE_BUILD_ONLY' and build['objects_reused']is False and build['all_inputs_unchanged']is True and build['link_exit']==0 and build['complete_core_bodies_matched']==4634,'actual original fresh build')
    equal({k:build[k] for k in COUNTS},COUNTS,'actual full source population');equal(build['limits'],CAPS,'build original14')
    need(len(build['units'])==64 and len(build['processes'])==65,'all64/all65');equal(build['processes'],native['products']['actual_tool_processes'],'whole65 terminal join')
    body(c+'runtime.hepta',SOURCE);body(c+'heptatorch',IMAGE);objects=[]
    for u,t in zip(build['units'],build['processes'][:64]):
        name=u['name'];need(name==t['name'],'ordered process role')
        src=body(c+name+'.hepta',{'bytes':t['input_bytes'],'sha256':t['input_sha256']})
        need(src==body('input/package/source82/tools/current_runtime/source/units/'+name+'.hepta') and hashlib.sha256(src).hexdigest()==u['source_sha256'],'entire compiled source')
        obj=body(c+name+'.o',{'bytes':t['stdout_bytes'],'sha256':t['stdout_sha256']});objects.append(obj)
        need(short(pin(obj))=={'bytes':u['object_bytes'],'sha256':u['object_sha256']} and len(obj)<=CAPS['object_bytes'] and len(src)<=CAPS['source_bytes'],'whole object and original caps')
        need(not body(c+name+'.stderr',{'bytes':t['stderr_bytes'],'sha256':t['stderr_sha256']}),'actual stderr')
    for t in build['processes']:need(t['started']is True and type(t['exit_code'])is int and t['exit_code']==0 and t['stdout_EOF']is True and t['stderr_EOF']is True and not t.get('timed_out',False) and 0<=t['elapsed_seconds']<=120,'all original65 actual bounds')
    link=b'HIACGS01'+struct.pack('<3Q',64,4,0)+b'step'+b''.join(struct.pack('<Q',len(b))+b for b in objects)
    need(link==body(c+'link.request.bin') and len(link)<=CAPS['link_bytes'] and not body(c+'link.stderr'),'complete ordered link inverse')
    last=build['processes'][-1];need(last['name']=='link' and short(pin(link))=={'bytes':last['input_bytes'],'sha256':last['input_sha256']} and IMAGE=={'bytes':last['stdout_bytes'],'sha256':last['stdout_sha256']},'whole final link role');del objects,link
    for name,role in [('stack-module-compiler','compiler'),('stack-linker-session','linker')]:
        tool=body('input/toolchain/'+name,profile['toolchain'][role]);need(tool==body(c+'toolchain/'+name) and pin(tool)['sha256']==build[role+'_sha256'],'complete same fixed tools')
    for path,w in build['inputs'].items():body(bypath[path]['name'],short(w))
    need(len(s['native116_original_inputs'])==116 and len(s['machine326_original_inputs'])==326,'full input populations')
    for row in s['native116_original_inputs']:
        body(row['member'],short(row['original']));need(bypath[row['original_path']]['original_nine_fields']==row['original']['physical_fields'],'native original nine fields')
    for row in s['machine326_original_inputs']:body(row['member'],short(row['original']))
    equal(parse(body(n+'PRE_BUILD_INPUT_BINDING.json'))['whole_inputs_before'],native['whole_inputs_before'],'whole before/final native join')
    cp=machine['complete_machine_proof'];packed=body(m+'COMPLETE64_MACHINE_STACK_PROOF.json.zlib',short(cp['compressed']))
    d=zlib.decompressobj();decoded=d.decompress(packed,cp['decoded']['bytes']+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail and short(pin(decoded))==short(cp['decoded']),'whole proof Adler32 and EOF')
    proof=parse(decoded);need(len(proof['units'])==64 and len(proof['original_processes'])==65,'full machine proof')
    equal(proof['original_processes'],build['processes'],'full machine original65')
    for k,v in machine['stack'].items():equal(proof['complete_stack'][k],v,'whole stack '+k)
    terminal=parse(body('actual/machine-process-v1/TERMINAL.json'))
    need(terminal['status']=='PASS' and terminal['exit_code']==0 and terminal['wait_returned']is True and terminal['stdout_EOF']is True and terminal['stderr_EOF']is True and terminal['actual_resources_pass']is True,'actual machine wrapper')
    for role in ('stdout','stderr'):body('actual/machine-process-v1/'+role,terminal[role])
    bindings={'schema':'heptatorch.public-cat-stack-parents-d690c378.complete-custody-bindings.v1','snapshot':short(sm),'native116':s['native116_original_inputs'],'machine326':s['machine326_original_inputs'],'complete65_terminals':True,'complete64_sources_objects':True,'complete_link_request_inverse':True,'complete_proof_zlib_inverse':cp,'original_resource_scope_preserved':True,'raw64bit_JSON_and_modes_preserved':True,'native_or_model_reexecuted':False}
    br=put(out/'COMPLETE_INPUT_BINDINGS.json',enc(bindings));mr=put(out/'MANIFEST.json',manifest);zp=out/'COMPLETE_ORIGINALS.zip'
    with zipfile.ZipFile(zp,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=False) as zf:
        for name,b,mode in [('MANIFEST.json',manifest,0o644),('COMPLETE_INPUT_BINDINGS.json',enc(bindings),0o644)]:
            i=zipfile.ZipInfo(name,(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|mode)<<16;zf.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
        for row in rows:
            b=body(row['name']);i=zipfile.ZipInfo(row['name'],(1980,1,1,0,0,0));i.create_system=3;i.external_attr=(stat.S_IFREG|row['mode'])<<16
            zf.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=6)
    zipraw,zrow=read(zp);total=0
    with zipfile.ZipFile(io.BytesIO(zipraw)) as zf:
        need(zf.namelist()==['MANIFEST.json','COMPLETE_INPUT_BINDINGS.json']+[r['name'] for r in rows],'full exact ordered ZIP')
        need(zf.read('MANIFEST.json')==manifest and zf.read('COMPLETE_INPUT_BINDINGS.json')==enc(bindings),'whole manifest/bindings')
        for row in rows:
            i=zf.getinfo(row['name']);h=struct.unpack_from('<IHHHHHIIIHH',zipraw,i.header_offset);offset=i.header_offset+30+h[-2]+h[-1]
            need(h[0]==0x04034b50 and h[3]==8 and h[2]==0 and h[6]==i.CRC and h[7]==i.compress_size and h[8]==i.file_size,'all local ZIP headers')
            d=zlib.decompressobj(-15);b=d.decompress(zipraw[offset:offset+i.compress_size],row['bytes']+1)
            need(d.eof and not d.unused_data and not d.unconsumed_tail and b==zf.read(i) and zlib.crc32(b)==i.CRC and pin(b)=={k:row[k] for k in ('bytes','sha256','git_blob_sha')} and stat.S_IMODE(i.external_attr>>16)==row['mode'],'whole CRC/SHA/Git/DEFLATE EOF/mode')
            total+=len(b)
    parts=[]
    for index,offset in enumerate(range(0,len(zipraw),196608)):
        part=zipraw[offset:offset+196608];name='part-'+str(index).zfill(4)+'.json'
        pr=put(out/name,enc({'schema':'heptatorch.public-cat-stack-parents-d690c378.complete-originals.part.v1','index':index,'offset':offset,'decoded':pin(part),'base64':base64.b64encode(part).decode()}))
        parts.append({'name':name,'index':index,'offset':offset,'decoded':pin(part),'encoded':short(pr),'encoded_git_blob_sha':pr['git_blob_sha']})
    for row in rows:body(row['name'])
    transport={'schema':'heptatorch.public-cat-stack-parents-d690c378.complete-originals.transport.v1','archive':pin(zipraw),'manifest':short(mr),'bindings':short(br),'parts':parts,'part_bytes':196608,'part_count':len(parts),'members':len(rows)+2,'payload_files':len(rows),'payload_bytes':total,'decoded_bytes':total+len(manifest)+len(enc(bindings)),'source':SOURCE,'profile':PROFILE,'image':IMAGE,'source_counts':COUNTS,'imported_calls':27264,'required_stack_bytes':471696,'native_session':48631,'machine_session':59835,'native_or_model_reexecuted':False,'runtime_qualified':False,'full_SOURCE_admission':None}
    tr=put(out/'TRANSPORT.json',enc(transport))
    report={'schema':'heptatorch.public-cat-stack-parents-d690c378.complete-originals.capture.v1','status':'PASS_COMPLETE_SOURCE_NATIVE65_MACHINE64_AND_INPUT_CUSTODY','archive':zrow,'manifest':mr,'bindings':br,'transport':tr,'payload_files':len(rows),'payload_bytes':total,'part_count':len(parts),'all_CRC_SHA_GitSHA_DEFLATE_EOF_modes':True,'all116_native_and326_machine_inputs':True,'all_original_raw_JSON_and64bit_ns_preserved':True,'native_session':48631,'machine_session':59835,'source':SOURCE,'profile':PROFILE,'image':IMAGE,'original14_limits':CAPS,'limits':{'CPU_seconds':60,'wall_seconds':90,'AS_bytes':536870912,'nice':19},'CPU_seconds':time.process_time()-cpu,'wall_seconds':time.monotonic()-start,'native_or_model_reexecuted':False,'aggregate_cgroup_qualification':False,'runtime_qualified':False,'full_SOURCE_admission':None}
    need(report['CPU_seconds']<=60 and report['wall_seconds']<=90,'actual complete custody budgets')
    rr=put(out/'REPORT.json',enc(report));signal.alarm(0)
    print(json.dumps({'status':report['status'],'report':rr,'archive':pin(zipraw),'members':len(rows)+2,'parts':len(parts),'CPU_seconds':report['CPU_seconds'],'wall_seconds':report['wall_seconds']},sort_keys=True),flush=True)
if __name__=='__main__':main()

