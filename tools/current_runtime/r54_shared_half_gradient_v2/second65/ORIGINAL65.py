#!/usr/bin/env python3
"""Fresh original 64+1 build of the Module80 successor; no qualification inheritance."""
import hashlib,io,json,os,resource,signal,subprocess,sys,tarfile,time,traceback
from pathlib import Path
BASE=Path('/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1')
SOURCE=BASE/'r54-module80-candidate-source-v5b'
EXPECTED_SOURCE_INDEX={"bytes":22939,"sha256":"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a"}
EXPECTED_SOURCE_REPORT={"bytes":118219,"sha256":"d327ff20aac5722ad4e6e14aa29e1c37f1c0f9339f01a9fd024dc405843c0d93"}
TOOLS=Path('/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain')
OUT=BASE/'r54-module80-cold-v5'
LIMITS={'source_bytes':1048576,'object_bytes':1048576,'functions':256,'blocks':2560,'blocks_per_function':256,'instructions':8192,'parameters':16,'results':3,'objects':64,'link_bytes':33554432,'image_bytes':16777216,'stack_path_bytes':8384512,'stack_bytes':8388608,'stack_reserve_bytes':4096}
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(name,v):(OUT/name).write_bytes(v if type(v)is bytes else enc(v))
def main():
 need(EXPECTED_SOURCE_INDEX is not None and EXPECTED_SOURCE_REPORT is not None,'actual source receipts must be explicitly bound')
 need(not sys.flags.optimize and not OUT.exists(),'fresh output and original assertion flags')
 OUT.mkdir()
 watched={}
 def read(p,expected=None):
  p=Path(p);b=p.read_bytes();v=pin(b)
  if expected is not None:need(v=={k:expected[k]for k in('bytes','sha256')},'complete fixed input '+str(p))
  need(str(p)not in watched or watched[str(p)]==v,'repeated full input');watched[str(p)]=v;return b
 index_raw=read(SOURCE/'SOURCE_INDEX.json',EXPECTED_SOURCE_INDEX)
 index=json.loads(index_raw);need(index['status']=='PASS_INTEGRATED_SOURCE_ONLY'and len(index['files'])==110 and index['unit_count']==64 and index['limits']==LIMITS,'complete approved source and original14')
 need(index['original_SOURCE_gate_qualified']is False and not index['runtime_qualified'],'preserve separate outstanding qualifications')
 for n,v in index['files'].items():read(SOURCE/'candidate'/n,v)
 read(Path(__file__).resolve())
 source_report=json.loads(read(SOURCE/'REPORT.json',EXPECTED_SOURCE_REPORT))
 need(source_report['status']=='PASS_CURRENT110_ORIGINAL64_SOURCE_CANDIDATE_ONLY' and source_report['source_index']==dict(path=str(SOURCE/'SOURCE_INDEX.json'),**EXPECTED_SOURCE_INDEX),'actual complete source preparation report')
 core=SOURCE/'candidate/source82/tools/current_runtime';builder=core/'build.py'
 read(builder,dict(bytes=18797,sha256='7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46'))
 compiler=TOOLS/'stack-module-compiler';linker=TOOLS/'stack-linker-session'
 read(compiler,dict(bytes=729088,sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'))
 read(linker,dict(bytes=450560,sha256='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'))
 command=[sys.executable,'-I','-S','-B',str(builder),'--manifest',str(core/'source/manifest.json'),'--source-root',str(core/'source'),'--compiler',str(compiler),'--linker',str(linker),'--output',str(OUT/'native')]
 report=dict(schema='heptatorch.unified-r54.exact-cold.v1',status='RUNNING',source_index=pin(index_raw),argv=command,limits=LIMITS,objects_reused=False,original_builder_unchanged=True,original_tool_wall_seconds=120,controller_wall_seconds=900,outer_memory_max_bytes=4294967296,outer_timeout_seconds=1100,original_SOURCE_gate_qualified=False,runtime_qualified=False,native_executed=False,inputs_before=watched.copy(),meminfo_before=Path('/proc/meminfo').read_text(),started_ns=time.time_ns())
 save('COLD_PROCESS.json',report);start=time.monotonic()
 try:
  p=subprocess.Popen(command,cwd=OUT,env={'PATH':''},stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  report['pid']=p.pid;report['timed_out']=False
  try:stdout,stderr=p.communicate(timeout=900)
  except subprocess.TimeoutExpired:
   report['timed_out']=True;os.killpg(p.pid,signal.SIGKILL);stdout,stderr=p.communicate(timeout=10)
  save('stdout.txt',stdout);save('stderr.txt',stderr)
  report.update(exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,stdout=pin(stdout),stderr=pin(stderr))
  raw=(OUT/'native/build.json').read_bytes();build=json.loads(raw);report['build']=pin(raw)
  need(p.returncode==0 and not stderr and not report['timed_out'],'complete original builder termination')
  need(build['status']=='PASS_NATIVE_BUILD_ONLY'and build['all_inputs_unchanged']and build['objects_reused']is False,'original cold only gate')
  need(build['limits']==LIMITS and len(build['units'])==64 and len(build['processes'])==65,'complete64+1 and original14')
  need(all(p['exit_code']==0 and p['stdout_EOF']and p['stderr_EOF']and p['stderr_bytes']==0 for p in build['processes']),'every original native tool complete clean EOF')
  need(build['functions']==4470 and build['source_sha256']==index['files']['source82/tools/current_runtime/source/runtime.hepta']['sha256'],'actual complete aggregate identity')
  native=pin((OUT/'native/heptatorch').read_bytes());need(native==dict(bytes=build['native_bytes'],sha256=build['native_sha256'])and native['bytes']<=LIMITS['image_bytes'],'actual native within original image bound')
  report.update(status='PASS_MODULE80_R54_ORIGINAL_COLD_ONLY',native=native,image_headroom_bytes=LIMITS['image_bytes']-native['bytes'],all65_complete=True)
 except BaseException as e:report.update(status='FAIL_MODULE80_R54_ORIGINAL_COLD',error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 after={p:pin(Path(p).read_bytes())for p in watched}
 report.update(inputs_after=after,all_inputs_unchanged=after==watched,elapsed_seconds=time.monotonic()-start,finished_ns=time.time_ns(),child_maxrss_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,meminfo_after=Path('/proc/meminfo').read_text())
 if after!=watched:report['status']='FAIL_MODULE80_R54_INPUT_READBACK'
 save('COLD_PROCESS.json',report)
 save('SOURCE_INDEX.json',index_raw);save('COLD_CONTROLLER.py',Path(__file__).read_bytes())
 files={str(p.relative_to(OUT)):pin(p.read_bytes())for p in sorted(OUT.rglob('*'))if p.is_file()}
 save('OUTPUT_CUSTODY.json',dict(files=files,all_inputs_unchanged=after==watched,source_index=pin(index_raw),objects_reused=False,native_executed=False))
 files['OUTPUT_CUSTODY.json']=pin((OUT/'OUTPUT_CUSTODY.json').read_bytes())
 archive=OUT/'COMPLETE_COLD_ORIGINALS.tar.xz'
 with tarfile.open(archive,'w:xz',format=tarfile.USTAR_FORMAT,preset=9)as tar:
  for name in sorted(files):
   b=(OUT/name).read_bytes();need(pin(b)==files[name],'stable complete archive input')
   info=tarfile.TarInfo(name);info.size=len(b);info.mode=0o500 if name=='native/heptatorch'else 0o600;tar.addfile(info,io.BytesIO(b))
  b=enc(dict(files=files));info=tarfile.TarInfo('ARCHIVE_INDEX.json');info.size=len(b);info.mode=0o600;tar.addfile(info,io.BytesIO(b))
 members={}
 with tarfile.open(archive,'r:xz')as tar:
  for member in tar:
   need(member.isfile()and member.name not in members,'unique complete archive member');b=tar.extractfile(member).read();members[member.name]=pin(b)
   if member.name=='ARCHIVE_INDEX.json':need(json.loads(b)==dict(files=files),'entire archive index')
   else:need(b==(OUT/member.name).read_bytes(),'entire original output member equality')
 need(set(members)==set(files)|{'ARCHIVE_INDEX.json'},'complete original output population')
 summary={k:report.get(k)for k in('status','source_index','native','image_headroom_bytes','all65_complete','all_inputs_unchanged','exit_code','elapsed_seconds','child_maxrss_kib','error')}
 summary.update(archive=pin(archive.read_bytes()),archive_members=len(members),all_archive_members_read_back=True,original_SOURCE_gate_qualified=False,runtime_qualified=False,native_executed=False)
 save('SUMMARY.json',summary);print(json.dumps(summary,sort_keys=True),flush=True)
 return 0 if report['status']=='PASS_MODULE80_R54_ORIGINAL_COLD_ONLY'else 1
if __name__=='__main__':raise SystemExit(main())
