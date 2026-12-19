"""Restore the nine external original RECORD artifacts without importing packages."""
from pathlib import Path,PurePosixPath
import argparse,ast,base64,configparser,csv,hashlib,json,stat,sys,textwrap,urllib.request,zipfile
HERE=Path(__file__).resolve().parent
PREFIX=Path('/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1/oracle')
SITE=PREFIX/'lib/python3.12/site-packages'
OLD=Path('/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1')
ORIGINAL_PYTHON='/home/qq/heptatorch-cbbf7222-20261208/strict-oracle-v1/bin/python'
def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(path,raw,mode=0o644):
 need(not path.exists(),'new artifact only')
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open('xb')as f:f.write(raw)
 path.chmod(mode)
def expected(row):
 algo,word=row['hash'].split('=',1);need(algo=='sha256','original complete RECORD SHA256')
 return base64.urlsafe_b64decode(word+'='*((-len(word))%4)).hex()
def facts(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and not path.is_symlink()and s.st_nlink==1,'regular independent artifact')
 return dict(**pin(path.read_bytes()),mode=stat.S_IMODE(s.st_mode))
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--expected-source-lock-sha256',required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
 need(__debug__ and sys.version_info[:3]==(3,12,16)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'exact original isolated CPython3.12.16')
 lockraw=(HERE/'source-lock.json').read_bytes();need(pin(lockraw)['sha256']==a.expected_source_lock_sha256,'entire frozen restoration source')
 lock=json.loads(lockraw);need({p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==set(lock['files'])|{'source-lock.json'},'whole frozen source population')
 for rel,want in lock['files'].items():need(facts(HERE/rel)==want,'all complete frozen source bytes and modes')
 cfg=json.loads((HERE/'configuration.json').read_bytes())
 evidence=[]
 for row in cfg['prefix_sources']:
  raw=(HERE/row['stored']).read_bytes();need(pin(raw)==row['pin']and Path(row['original_path']).read_bytes()==raw,'entire old supervised source path provenance')
  argv=json.loads(raw)['argv'];need(argv[argv.index('--torch-python')+1]==ORIGINAL_PYTHON,'exact original oracle prefix argument')
  evidence.append(dict(**row,exact_original_torch_python=ORIGINAL_PYTHON))
 support=(HERE/'basis-support-report.json').read_bytes()
 need(pin(support)==dict(bytes=20465,sha256='fb1cbbf248df9609f636e3e5b94ff1df4bcdd527a7b805c020c3789fc7c14121'),'entire actual25 support restoration report')
 need(Path('/tmp/HeptaTorch-original35-ai395-original-support-recovery-v3/report.json').read_bytes()==support,'whole prior support actual remains unchanged')
 prior=json.loads(support);missing=prior['external_original_script_and_manpage_records_still_missing'];need(len(missing)==9,'all original9 external artifacts')
 records={};record_rows={}
 for name,row in missing.items():
  found=[]
  for path in SITE.glob('*.dist-info/RECORD'):
   raw=path.read_bytes()
   if pin(raw)['sha256']==row['record_sha256']:found.append((path,raw))
  need(len(found)==1,'unique complete original installed RECORD')
  path,raw=found[0];records[str(path)]=raw
  selected=[x for x in csv.reader(raw.decode().splitlines())if x[0]==name]
  need(len(selected)==1 and selected[0][1]==row['hash']and selected[0][2]==str(row['bytes']),'whole original RECORD entry unchanged')
  record_rows[name]=dict(record_path=str(path),record_pin=pin(raw),original_record_entry=selected[0])
 template_raw=(HERE/'basis/pip-wheel.py').read_bytes()
 need((SITE/'pip/_internal/operations/install/wheel.py').read_bytes()==template_raw,'whole original installed pip template source')
 need((SITE/'pip/_vendor/distlib/scripts.py').read_bytes()==(HERE/'basis/distlib-scripts.py').read_bytes(),'whole original distlib source')
 tree=ast.parse(template_raw);classes=[x for x in tree.body if isinstance(x,ast.ClassDef)and x.name=='PipScriptMaker'];need(len(classes)==1,'unique full original PipScriptMaker')
 assignments=[x for x in classes[0].body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='script_template'for t in x.targets)]
 need(len(assignments)==1,'unique original script template assignment')
 call=assignments[0].value;need(isinstance(call,ast.Call)and isinstance(call.func,ast.Attribute)and isinstance(call.func.value,ast.Name)and call.func.value.id=='textwrap'and call.func.attr=='dedent'and len(call.args)==1 and not call.keywords,'exact original textwrap.dedent literal')
 template=textwrap.dedent(ast.literal_eval(call.args[0]))
 prepared={};entry_sources={}
 for name,row in cfg['scripts'].items():
  package=row['package'];candidates=list(SITE.glob(package+'-*.dist-info/entry_points.txt'));need(len(candidates)==1,'unique original package entry_points')
  raw=candidates[0].read_bytes();parser=configparser.ConfigParser();parser.read_string(raw.decode());name0='pip'if name.startswith('pip')else name
  spec=parser['console_scripts'][name0];module,fun=spec.split(':',1);module=module.strip();fun=fun.strip();need(module==row['module']and fun==row['function'],'original whole console entry point')
  executable=ORIGINAL_PYTHON+'3.12'if name.startswith('pip')else ORIGINAL_PYTHON
  derived=('#!'+executable+'\n'+template%dict(module=module,import_name=fun.split('.')[0],func=fun)).encode()
  frozen=(HERE/'launchers'/name).read_bytes();need(derived==frozen and pin(derived)==row['pin'],'complete original template, prefix and entry point derive every frozen byte')
  original=missing['../../../bin/'+name];need(len(derived)==int(original['bytes'])and pin(derived)['sha256']==expected(original),'complete generated launcher equals original RECORD')
  prepared['../../../bin/'+name]=derived;entry_sources[str(candidates[0])]=dict(pin=pin(raw),entry=dict(name=name0,specification=spec))
 need(len(prepared)==8,'all eight original launchers')
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 original_pip=(OLD/'HeptaTorch/build/pytorch-install.json').read_bytes()
 need(pin(original_pip)==dict(bytes=158235,sha256='f2e5733b34e426f89cfa6854c9605843aabb1ab9d24baba74d0dd229b8c5621c'),'whole original pip receipt')
 pip=json.loads(original_pip);rows=[r for r in pip['install']if r['metadata']['name'].lower()=='sympy'];need(len(rows)==1,'exact original sympy pip row')
 frozen_row=json.loads((HERE/'basis-sympy-row.json').read_bytes());need(rows[0]==frozen_row['sympy_row'],'entire frozen original Sympy row')
 row=rows[0];url=row['download_info']['url'];want=row['download_info']['archive_info']['hashes']['sha256']
 need(want=='e091cc3e99d2141a0ba2847328f5479b05d94a6635cb96148ccb3f34671bd8f5','exact old official Sympy wheel hash')
 archive=out/'sympy-1.14.0-py3-none-any.whl'
 with urllib.request.urlopen(url,timeout=45)as response,archive.open('xb')as f:
  http=dict(status=response.status,url=response.url,headers=list(response.headers.items()))
  while block:=response.read(1048576):f.write(block)
 archive.chmod(0o644);wheelraw=archive.read_bytes();need(pin(wheelraw)['sha256']==want,'all original official wheel bytes')
 with zipfile.ZipFile(archive)as wheel:
  items=[x for x in wheel.infolist()if x.filename.endswith('/share/man/man1/isympy.1')]
  need(len(items)==1,'one complete original wheel manpage member');item=items[0];man=wheel.read(item)
  man_name='../../../share/man/man1/isympy.1';old=missing[man_name]
  need(len(man)==int(old['bytes'])and pin(man)['sha256']==expected(old),'whole manpage equals original RECORD')
  prepared[man_name]=man
 need(set(prepared)==set(missing),'exactly all9 missing original hashed external artifacts')
 before={}
 for name,raw in prepared.items():
  destination=(SITE/name).resolve();need(destination.is_relative_to(PREFIX)and not destination.exists(),'only the new physical original-record destination')
  before[name]=dict(path=str(destination),present=False,expected=pin(raw))
 put(out/'verified-before-write.json',encode(dict(prefix=str(PREFIX),original_prefix=ORIGINAL_PYTHON,prefix_sources=evidence,complete_RECORD_entries=record_rows,original_pip_report=pin(original_pip),official_sympy_wheel=pin(wheelraw),original9=before,Torch_executed=False,native_executed=False)))
 restored={}
 for name,raw in sorted(prepared.items()):
  destination=(SITE/name).resolve();mode=0o755 if '/bin/'in name else ((item.external_attr>>16)&0o777&~0o022)
  put(destination,raw,mode);put(out/'restored-exact-bytes'/destination.relative_to(PREFIX),raw,mode)
  need(destination.read_bytes()==raw,'entire written artifact byte recheck')
  restored[name]=dict(path=str(destination),**facts(destination),original_record=record_rows[name],method='deterministic-original-pip-template-and-original-prefix-reconstruction'if '/bin/'in name else 'original-official-wheel-member')
 for path,raw in records.items():need(Path(path).read_bytes()==raw,'all original RECORD bytes untouched')
 need((OLD/'HeptaTorch/build/pytorch-install.json').read_bytes()==original_pip,'all old pip report bytes unchanged')
 for rel,want in lock['files'].items():need(facts(HERE/rel)==want,'all frozen restoration source bytes unchanged')
 report=dict(schema='heptatorch.original35.original-nine-external-record-recovery.v1',status='PASS_ALL_NINE_ORIGINAL_EXTERNAL_RECORD_BYTES_RESTORED',restored=restored,original_prefix_provenance=evidence,entry_point_sources=entry_sources,original_pip_template=pin(template_raw),original_sympy_download=dict(url=url,http=http,archive=pin(wheelraw),member=item.filename,member_pin=pin(man)),all_original_RECORD_files_unchanged=True,script_bytes_reconstructed_and_exact_RECORD_verified=True,old_executable_paths_not_executed=True,artifact_modes_are_explicit_restoration_modes_not_new_original_mode_evidence=True,unhashed_old_bytecode_records_still_missing=6083,Torch_executed=False,native_executed=False,numerical_qualification_transferred=False)
 raw=encode(report);put(out/'report.json',raw);print(json.dumps(dict(status=report['status'],restored_count=len(restored),report=pin(raw),Torch_executed=False),sort_keys=True),flush=True)
if __name__=='__main__':main()
