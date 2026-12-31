#!/usr/bin/env python3
"""Restore a new isolated oracle from the exact original R46 wheel hashes.

This does not import Torch or inherit any old physical-environment admission.
It bounds writes, checks every wheel member/RECORD, and inventories the whole
new interpreter and package prefix for subsequent independent admission.
"""
import base64,csv,hashlib,io,json,os,stat,subprocess,sys,time,traceback
import urllib.parse,urllib.request,zipfile
from pathlib import Path,PurePosixPath

PYTHON=Path('/home/qq/.local/share/uv/python/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12')
ORIGIN=Path('/home/qq/HeptaTorch-work/r46-reference-uv31216-torch215-revision-cast-v1/support-url-revision-v2/repository/build/pytorch-install.json')
LOCK=Path('/home/qq/HeptaTorch-work/r46-reference-uv31216-torch215-revision-cast-v1/original-suite-adapter-v1/repository/compatibility/pytorch-oracle-lock.json')
PREFLIGHT=Path('/home/qq/HeptaTorch-work/scalar-result-contract-v1/oracle-input-preflight-v1/REPORT.json')
OUT=Path('/home/qq/HeptaTorch-work/scalar-result-contract-v1/oracle-restored-r46-v1')
PREFIX=OUT/'prefix'
SITE=PREFIX/'lib/python3.12/site-packages'
MAX_WRITTEN=2*1024**3
MAX_ARCHIVES=512*1024**2
MAX_PREFIX=1536*1024**2
RESERVE=256*1024**2
DEADLINE=time.monotonic()+1500
KNOWN_URLS={
 '0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3':'https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl',
 '0d8163f43acde9a73c2a33605353a4f1bc4798745a8b1d73183b28e5b435ae28':'https://files.pythonhosted.org/packages/b6/23/2a1b231b8ff672b4c450dac27164a8b2ca7d9b7144f9c02d2396518352eb/numpy-2.3.5-cp312-cp312-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl',
 '8dd6e646e99ea382bd85f97a45e6b526a442d79423a7dc673f1e2756d05fcb5f':'https://files.pythonhosted.org/packages/6c/c0/a98505f18594f1bce828bb159cec0fcf9860562f1a2c85913409fc8f3d9e/fsspec-2026.9.0-py3-none-any.whl',
 'e3fd2c13a7814cee3746340d8d7f8598a67f16a58bf47fb7f8793fab6efca1b0':'https://files.pythonhosted.org/packages/7e/cd/fe58041e9011f307c490e3e17dd48cc516448f7c698a3f2d9d9d65d7e6a8/networkx-3.7-py3-none-any.whl',
 'e091cc3e99d2141a0ba2847328f5479b05d94a6635cb96148ccb3f34671bd8f5':'https://files.pythonhosted.org/packages/a2/09/77d55d46fd61b4a135c444fc97158ef34a095e5681d0a6c10b75bf356191/sympy-1.14.0-py3-none-any.whl',
 'a0b2b9fe80bbcd81a6647ff13108738cfb482d481d826cc0e02f5b35e5c88d2c':'https://files.pythonhosted.org/packages/43/e3/7d92a15f894aa0c9c4b49b8ee9ac9850d6e63b03c9c32c0367a13ae62209/mpmath-1.3.0-py3-none-any.whl',
 '481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8':'https://files.pythonhosted.org/packages/49/d3/b8441a820a491ddfc024b0b0cf0393375b75ea13866d9c66727e54c2fc80/typing_extensions-4.16.0-py3-none-any.whl',
 '85ece4451f492d0c13c5dd7c13a64681a86afae63a5f347908daf103ce6d2f67':'https://files.pythonhosted.org/packages/62/a1/3d680cbfd5f4b8f15abc1d571870c5fc3e594bb582bc3b64ea099db13e56/jinja2-3.1.6-py3-none-any.whl'}
written=0
prefix_bytes=0
installed={}
archives=[]
source_rows=[]
wheel_census=[]
def need(c,m):
 if not c:raise ValueError(m)
def deadline():need(time.monotonic()<DEADLINE,'1500 second inner restoration deadline')
def identity(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
def version(s):return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def pin(p):
 deadline();s=p.lstat();need(stat.S_ISREG(s.st_mode),'regular input required '+str(p));h=hashlib.sha256();n=0
 with p.open('rb') as f:
  while b:=f.read(1048576):deadline();h.update(b);n+=len(b)
 need(version(s)==version(p.lstat()),'input changed '+str(p));return {'bytes':n,'sha256':h.hexdigest()}
def expect(p,b,s):
 value=pin(p);need(value=={'bytes':b,'sha256':s},'complete exact input '+str(p));return value
def reserve(n):
 global written
 deadline();v=os.statvfs(OUT.parent);need(v.f_bavail*v.f_frsize>=n+RESERVE,'write free-space reserve')
 need(written+n<=MAX_WRITTEN,'2 GiB total writes');written+=n
def fresh_write(p,raw):
 reserve(len(raw));p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:need(f.write(raw)==len(raw),'complete output write')
 return identity(raw)
def dump(p,value):return fresh_write(p,(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode())
def destination(name,distribution):
 p=PurePosixPath(name);need(name and not p.is_absolute() and str(p)==name and '..' not in p.parts and '\\' not in name,'canonical wheel member')
 if p.parts[0].endswith('.data'):
  need(len(p.parts)>=3,'wheel data payload');kind=p.parts[1];tail=Path(*p.parts[2:])
  bases={'purelib':SITE,'platlib':SITE,'scripts':PREFIX/'bin','headers':PREFIX/'include/python3.12'/distribution,'data':PREFIX}
  need(kind in bases,'known wheel data scheme');return bases[kind]/tail
 return SITE.joinpath(*p.parts)
def stream_file(src,dst,size,expected=None):
 global prefix_bytes
 need(size>=0 and prefix_bytes+size<=MAX_PREFIX,'1.5 GiB prefix bytes');prefix_bytes+=size
 need(dst.is_relative_to(PREFIX),'prefix target');rel=dst.relative_to(PREFIX).as_posix();need(rel not in installed,'no cross-input overwrite '+rel)
 reserve(size);dst.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();n=0
 with dst.open('xb') as f:
  while b:=src.read(1048576):
   deadline();n+=len(b);need(n<=size,'stream exceeds declared size');h.update(b);need(f.write(b)==len(b),'complete member write')
 need(n==size,'exact stream size');row={'bytes':n,'sha256':h.hexdigest()}
 if expected is not None:need(row==expected,'expected whole member content')
 installed[rel]={'kind':'regular',**row};return row
def resources():
 out={'nice':os.getpriority(os.PRIO_PROCESS,0),'proc_cgroup':Path('/proc/self/cgroup').read_text()}
 for line in out['proc_cgroup'].splitlines():
  if line.startswith('0::'):
   root=Path('/sys/fs/cgroup')/line[3:].lstrip('/')
   for key in ('memory.max','memory.current','memory.peak','memory.events','pids.current','cpu.max'):
    try:out[key]=(root/key).read_text().strip()
    except OSError as e:out[key]={'unavailable':type(e).__name__}
 return out
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'isolated original interpreter')
 py=expect(PYTHON,31062600,'4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d')
 origin=expect(ORIGIN,159247,'ce555e297279949a903bd5f4b9d0e7a288a7fef4308527f2eafac62d5ea8aa57')
 lock=expect(LOCK,5091,'3f57416826a03a6a8a20b874ce916d7782ddb795913bb0fce0cfe7b2995e60e6')
 pre=expect(PREFLIGHT,102792,'b0ef66c32dcbc5131aa0a955d57f03ea4a27f00c79a0fd01189b56b44db8f334')
 entries=json.loads(ORIGIN.read_bytes())['install'];need(len(entries)==11,'all original11 wheels')
 preflight=json.loads(PREFLIGHT.read_bytes());need(not preflight['failures'] and len(preflight['exact_metadata'])==3,'exact three metadata matches')
 transport=dict(KNOWN_URLS)
 for row in preflight['exact_metadata']:
  expect(Path(row['metadata_path']),row['metadata']['bytes'],row['metadata']['sha256'])
  actual=json.loads(Path(row['metadata_path']).read_bytes());matches=[x for x in actual['urls'] if x['digests']['sha256']==row['original_sha256']]
  need(matches==[row['selected_url_record']],'whole selected metadata record');transport[row['original_sha256']]=row['selected_url_record']['url']
 need(len(transport)==11,'one exact transport per original wheel')
 need(not OUT.exists(),'fresh isolated restoration output');v=os.statvfs(OUT.parent);need(v.f_bavail*v.f_frsize>=MAX_WRITTEN+RESERVE,'complete bounded restoration space')
 OUT.mkdir();begin=resources();need(begin['nice']==19,'nice19 restoration')
 fresh_write(OUT/'ORIGINAL_INSTALL.json',ORIGIN.read_bytes());fresh_write(OUT/'ORIGINAL_ORACLE_LOCK.json',LOCK.read_bytes())
 opener=urllib.request.build_opener(urllib.request.ProxyHandler({}));archive_total=0
 for entry in entries:
  deadline();name=entry['metadata']['name'];sha=entry['download_info']['archive_info']['hashes']['sha256'];url=transport[sha]
  u=urllib.parse.urlsplit(url);need(u.scheme=='https' and u.hostname in ('download-r2.pytorch.org','files.pythonhosted.org'),'exact HTTPS artifact host')
  filename=urllib.parse.unquote(urllib.parse.urlsplit(entry['download_info']['url']).path).rsplit('/',1)[-1]
  need(urllib.parse.unquote(u.path).rsplit('/',1)[-1]==filename,'exact original wheel filename')
  target=OUT/'archives'/filename;target.parent.mkdir(exist_ok=True)
  h=hashlib.sha256();n=0;limit=256*1024**2 if name=='torch' else 64*1024**2
  with opener.open(urllib.request.Request(url,headers={'User-Agent':'HeptaTorch-fixed-input-recovery/1'}),timeout=30) as response:
   final=urllib.parse.urlsplit(response.geturl());need(response.status==200 and final.scheme=='https' and final.hostname==u.hostname,'exact final HTTPS source')
   header=response.headers.get('Content-Length');need(header is None or 0<=int(header)<=limit,'bounded artifact Content-Length')
   with target.open('xb') as f:
    while b:=response.read(1048576):
     deadline();n+=len(b);archive_total+=len(b);need(n<=limit and archive_total<=MAX_ARCHIVES,'bounded complete archive stream');reserve(len(b));h.update(b);need(f.write(b)==len(b),'complete archive write')
  need(h.hexdigest()==sha,'whole original wheel SHA256 '+name)
  if name=='torch':need(n==209530490,'whole original Torch wheel size')
  if header is not None:need(n==int(header),'whole HTTP response body')
  archives.append({'name':name,'version':entry['metadata']['version'],'path':str(target.relative_to(OUT)),'bytes':n,'sha256':sha,'url':url})
  print(json.dumps({'phase':'download','name':name,'bytes':n,'sha256':sha}),flush=True)
 source_prefix=PYTHON.parent.parent;excluded=source_prefix/'lib/python3.12/site-packages';seen=0
 for directory,dirs,names in os.walk(source_prefix,followlinks=False):
  dirs.sort();names.sort()
  if Path(directory)==excluded.parent and excluded.name in dirs:dirs.remove(excluded.name)
  for name in list(dirs)+names:
   path=Path(directory)/name;rel=path.relative_to(source_prefix);dst=PREFIX/rel;s=path.lstat();seen+=1;need(seen<=30000,'bounded interpreter membership')
   if stat.S_ISDIR(s.st_mode):dst.mkdir(parents=True,exist_ok=True);continue
   if stat.S_ISLNK(s.st_mode):
    target=os.readlink(path);need(not os.path.isabs(target) and path.resolve().is_relative_to(source_prefix),'internal relative interpreter symlink')
    dst.parent.mkdir(parents=True,exist_ok=True);os.symlink(target,dst);installed[rel.as_posix()]={'kind':'symlink','target':target};source_rows.append({'path':rel.as_posix(),'source_version':version(s),'kind':'symlink','target':target});continue
   need(stat.S_ISREG(s.st_mode),'ordinary interpreter member')
   with path.open('rb') as f:row=stream_file(f,dst,s.st_size)
   need(version(s)==version(path.lstat()),'interpreter source changed');os.chmod(dst,s.st_mode&0o777);os.utime(dst,ns=(s.st_atime_ns,s.st_mtime_ns));source_rows.append({'path':rel.as_posix(),'source_version':version(s),'kind':'regular',**row})
 for archive in archives:
  with zipfile.ZipFile(OUT/archive['path']) as z:
   infos=z.infolist();need(len(infos)<=30000 and len({x.filename for x in infos})==len(infos),'whole unique wheel members')
   records=[x for x in infos if x.filename.endswith('.dist-info/RECORD')];need(len(records)==1,'one complete wheel RECORD')
   record_name=records[0].filename;need(records[0].file_size<=8388608,'bounded RECORD')
   record_raw=z.read(record_name);declared={}
   for row in csv.reader(io.StringIO(record_raw.decode('utf-8'))):
    need(len(row)==3 and row[0] not in declared,'unique complete RECORD rows');declared[row[0]]=(row[1],row[2])
   observed=set()
   for info in infos:
    deadline()
    if info.is_dir():continue
    need(not stat.S_ISLNK(info.external_attr>>16) and stat.S_IFMT(info.external_attr>>16) in (0,stat.S_IFREG),'ordinary wheel payload')
    need(info.filename in declared,'every wheel payload in RECORD');observed.add(info.filename)
    dst=destination(info.filename,archive['name']);need(info.file_size<=MAX_PREFIX,'bounded individual wheel member')
    with z.open(info) as src:row=stream_file(src,dst,info.file_size)
    digest,size=declared[info.filename]
    if info.filename==record_name:need(digest=='' and size=='','RECORD self row')
    else:
     need(digest.startswith('sha256=') and size==str(info.file_size),'complete RECORD SHA256 and size')
     wanted=base64.urlsafe_b64decode(digest[7:]+'='*((-len(digest[7:]))%4)).hex();need(row['sha256']==wanted,'whole wheel RECORD content')
    mode=(info.external_attr>>16)&0o777;os.chmod(dst,mode or 0o644)
    wheel_census.append({'distribution':archive['name'],'wheel_member':info.filename,'installed_path':dst.relative_to(PREFIX).as_posix(),'crc32':'%08x'%info.CRC,'compressed_bytes':info.compress_size,**row})
   need(observed==set(declared),'complete RECORD/member set equality')
  print(json.dumps({'phase':'extract','name':archive['name'],'complete_members':len(observed)}),flush=True)
 need(pin(PREFIX/'bin/python3.12')==py,'whole restored original interpreter')
 physical=[];actual=set()
 for directory,dirs,names in os.walk(PREFIX,followlinks=False):
  for name in sorted(list(dirs)+names):
   p=Path(directory)/name;s=p.lstat();rel=p.relative_to(PREFIX).as_posix()
   if stat.S_ISDIR(s.st_mode):continue
   need(rel in installed,'no undeclared prefix member');wanted=installed[rel];actual.add(rel)
   if wanted['kind']=='symlink':need(stat.S_ISLNK(s.st_mode) and os.readlink(p)==wanted['target'] and p.resolve().is_relative_to(PREFIX),'complete relocated internal symlink');row=dict(wanted)
   else:row={'kind':'regular',**pin(p)};need(row==wanted,'whole installed member readback')
   physical.append({'path':rel,'physical_version':version(s),**row})
 need(actual==set(installed),'complete prefix membership equality')
 py_probe='import json,sys;print(json.dumps(dict(executable=sys.executable,prefix=sys.prefix,base_prefix=sys.base_prefix,path=sys.path,version=sys.version,isolated=sys.flags.isolated,no_site=sys.flags.no_site,dont_write_bytecode=sys.flags.dont_write_bytecode)))'
 process=subprocess.run([str(PREFIX/'bin/python3.12'),'-I','-S','-B','-c',py_probe],env={'PATH':''},capture_output=True,timeout=30,check=False)
 fresh_write(OUT/'python-probe.stdout',process.stdout);fresh_write(OUT/'python-probe.stderr',process.stderr)
 need(process.returncode==0 and not process.stderr,'restored interpreter probe complete zero exit')
 probe=json.loads(process.stdout);need(probe['prefix']==str(PREFIX) and probe['base_prefix']==str(PREFIX),'restored interpreter prefix binding')
 need(probe['isolated'] and probe['no_site'] and probe['dont_write_bytecode'],'restored interpreter isolated flags')
 need(pin(PYTHON)==py and pin(ORIGIN)==origin and pin(LOCK)==lock and pin(PREFLIGHT)==pre,'original frozen inputs unchanged')
 source_manifest=dump(OUT/'INTERPRETER_SOURCE_MANIFEST.json',{'source_root':str(source_prefix),'excluded_existing_site_packages':str(excluded),'rows':source_rows})
 wheel_manifest=dump(OUT/'WHEEL_CENSUS.json',{'archives':archives,'rows':wheel_census,'all_member_CRC_and_RECORD_SHA256_checked':True})
 physical_manifest=dump(OUT/'COMPLETE_PREFIX_MANIFEST.json',{'prefix':str(PREFIX),'rows':physical,'regular_bytes':prefix_bytes,'complete_readback_equal':True})
 report={'schema':'heptatorch.scalar-result.exact-r46-environment-restoration.v1','status':'PASS_COMPLETE_FROZEN_INPUT_RESTORATION_ONLY','python':py,'original_install':origin,'original_oracle_lock':lock,'preflight':pre,'archives':archives,'interpreter_source_manifest':source_manifest,'wheel_census':wheel_manifest,'complete_prefix_manifest':physical_manifest,'prefix':str(PREFIX),'site_packages':str(SITE),'python_probe':{'exit_code':process.returncode,'stdout_EOF':True,'stderr_EOF':True,'value':probe},'resource_start':begin,'resource_end':resources(),'total_written_bytes_before_report':written,'bounds':{'total_written_bytes':MAX_WRITTEN,'archive_bytes':MAX_ARCHIVES,'prefix_bytes':MAX_PREFIX,'reserve':RESERVE,'child_seconds':1500,'outer_seconds':1800,'MemoryMax':4294967296,'nice':19},'old_physical_environment_identity_claimed':False,'Torch_executed':False,'Scalar_contract_observed':False,'runtime_qualified':False}
 result=dump(OUT/'REPORT.json',report);print(json.dumps({'phase':'complete','report':result,'prefix_files':len(physical),'wheel_members':len(wheel_census),'prefix_regular_bytes':prefix_bytes,'Torch_executed':False}),flush=True)

if __name__=='__main__':
 try:main()
 except BaseException as error:
  failure={'schema':'heptatorch.scalar-result.exact-r46-restoration-failure.v1','error_type':type(error).__name__,'error':str(error),'traceback':traceback.format_exc(),'completed_archives':archives,'written_bytes':written,'prefix_bytes':prefix_bytes,'installed_members':len(installed),'Torch_executed':False,'runtime_qualified':False}
  if OUT.is_dir() and not (OUT/'FAILURE.json').exists():dump(OUT/'FAILURE.json',failure)
  print(json.dumps(failure),file=sys.stderr,flush=True);raise
