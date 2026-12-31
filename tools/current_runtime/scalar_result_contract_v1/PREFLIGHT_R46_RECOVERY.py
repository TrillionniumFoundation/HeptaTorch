#!/usr/bin/env python3
"""Check disk and resolve only the three exact already-pinned wheel hashes."""
import hashlib,json,os,stat,sys,urllib.parse,urllib.request
from pathlib import Path
PYTHON=Path('/home/qq/.local/share/uv/python/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12')
ORIGIN=Path('/home/qq/HeptaTorch-work/r46-reference-uv31216-torch215-revision-cast-v1/support-url-revision-v2/repository/build/pytorch-install.json')
OUT=Path('/home/qq/HeptaTorch-work/scalar-result-contract-v1/oracle-input-preflight-v1')
WANTED={'setuptools':'3e386e96793c8702ae83d17b853fb93d3e09ef82ec62722e61da5cd22376dcd8',
        'filelock':'301241438c57936ef93f4243a94f2559022268bfcf9b375a9a72eb0f8db8358e',
        'MarkupSafe':'d6dd0be5b5b189d31db7cda48b91d7e0a9795f31430b7f271219ab30f1d3ac9d'}
def pin(path):
 h=hashlib.sha256();n=0
 with path.open('rb') as f:
  while b:=f.read(1048576):h.update(b);n+=len(b)
 return {'bytes':n,'sha256':h.hexdigest()}
assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
python=pin(PYTHON);assert python=={'bytes':31062600,'sha256':'4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d'}
before=pin(ORIGIN);assert before=={'bytes':159247,'sha256':'ce555e297279949a903bd5f4b9d0e7a288a7fef4308527f2eafac62d5ea8aa57'}
original=json.loads(ORIGIN.read_bytes());prefix=PYTHON.parent.parent
rows=[];total=0;links=[];entries=0
for directory,dirs,names in os.walk(prefix,followlinks=False):
 dirs.sort();names.sort()
 if Path(directory)==prefix/'lib/python3.12' and 'site-packages' in dirs:dirs.remove('site-packages')
 for name in list(dirs)+names:
  path=Path(directory)/name;st=path.lstat();entries+=1;assert entries<=30000
  if stat.S_ISLNK(st.st_mode):links.append({'path':str(path.relative_to(prefix)),'target':os.readlink(path)})
  elif stat.S_ISREG(st.st_mode):rows.append({'path':str(path.relative_to(prefix)),'bytes':st.st_size});total+=st.st_size
  else:assert stat.S_ISDIR(st.st_mode)
v=os.statvfs(OUT.parent);disk={'free_bytes':v.f_bavail*v.f_frsize,'total_bytes':v.f_blocks*v.f_frsize}
OUT.mkdir(parents=True,exist_ok=False);metadata=[];failures=[]
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
for entry in original['install']:
 name=entry['metadata']['name'];version=entry['metadata']['version']
 if name not in WANTED:continue
 sha=entry['download_info']['archive_info']['hashes']['sha256'];assert sha==WANTED[name]
 url='https://pypi.org/pypi/'+urllib.parse.quote(name,safe='')+'/'+urllib.parse.quote(version,safe='')+'/json'
 try:
  with opener.open(urllib.request.Request(url,headers={'User-Agent':'HeptaTorch-fixed-input-recovery/1'}),timeout=20) as response:
   assert response.status==200 and urllib.parse.urlsplit(response.geturl()).hostname=='pypi.org'
   raw=response.read(2097153);assert len(raw)<=2097152
  data=json.loads(raw);assert data['info']['version']==version
  matches=[x for x in data['urls'] if x['digests']['sha256']==sha]
  assert len(matches)==1 and matches[0]['packagetype']=='bdist_wheel'
  chosen=matches[0];assert urllib.parse.urlsplit(chosen['url']).scheme=='https' and urllib.parse.urlsplit(chosen['url']).hostname=='files.pythonhosted.org'
  filename=urllib.parse.unquote(urllib.parse.urlsplit(entry['download_info']['url']).path).rsplit('/',1)[-1]
  assert chosen['filename']==filename
  destination=OUT/(name+'.pypi.json');destination.write_bytes(raw)
  metadata.append({'name':name,'version':version,'original_sha256':sha,'source_url':url,'metadata':pin(destination),'metadata_path':str(destination),'selected_url_record':chosen})
 except Exception as error:failures.append({'name':name,'version':version,'source_url':url,'error_type':type(error).__name__,'message':str(error)})
assert pin(PYTHON)==python and pin(ORIGIN)==before
report={'schema':'heptatorch.scalar-result.exact-r46-wheel-recovery-preflight.v1','python':python,'original_install_report':before,
 'interpreter_prefix':str(prefix),'interpreter_prefix_metadata_only':{'regular_files':len(rows),'regular_bytes':total,'symlinks':links,'entries':entries,'existing_site_packages_excluded':True},
 'disk':disk,'exact_metadata':metadata,'failures':failures,'nice':os.getpriority(os.PRIO_PROCESS,0),
 'Torch_executed':False,'wheel_downloaded':False,'physical_environment_admitted':False}
raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode();assert len(raw)<=1048576;(OUT/'REPORT.json').write_bytes(raw)
print(json.dumps({'output':str(OUT/'REPORT.json'),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),'disk':disk,'interpreter_regular_bytes':total,'exact_resolved':len(metadata),'failures':len(failures),'Torch_executed':False}),flush=True)
raise SystemExit(bool(failures))
