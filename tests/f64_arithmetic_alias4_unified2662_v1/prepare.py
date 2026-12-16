import ast,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=Path('/data/heptatorch-26f138-f64-arithmetic-unified2662-v1')
OUT=Path('/data/heptatorch-26f138-f64-arithmetic-alias4-unified2662-v1')
HELPER=Path('/data/heptatorch-26f138-private-v2-wheel-alias4-v1')
HELPER_FILES={'build.py': {'bytes': 2076, 'sha256': '73f7498d8535caec4346aa8b138d01239e85e0774c109bcc00714f1e5e3aebce'}, 'derived_reference_environment.py': {'bytes': 7839, 'sha256': '50a7f3704f6dc720140e1ae9ba19d592ff6ec0d786aebb11938eb053c0e284a4'}, 'original_reference_environment.py': {'bytes': 7644, 'sha256': '04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1'}, 'source-inverse.json': {'bytes': 1172, 'sha256': '91ea7de10f8d0326d1ccead4834ba30c695a23c5527e736f30a938de9d081d5c'}, 'wheel_alias4.py': {'bytes': 8134, 'sha256': '871e3cb3471a23ed18a4d702abd14852d92e443b3cd8053bf8c989fe0243e047'}}
PREFLIGHTS={'public_f64_arithmetic':(2177907,'5173ce58d01b035766c297c713c037426c5eedb6e13826f712a1a3cdd8233ff3'),
 'same_f64_arithmetic':(2697378,'cac0be41948da01622a743695ea5861e48b987a07686d084b923c7d75a00fa1e')}
def need(ok,message):
 if not ok:raise ValueError(message)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 before=path.lstat();need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary full source')
 raw=path.read_bytes();after=path.lstat()
 key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(before)==key(after) and len(raw)==before.st_size,'complete stable file')
 return raw
def save(path,value):
 with path.open('xb') as stream:stream.write((json.dumps(value,sort_keys=True,indent=2)+'\n').encode())
def main():
 need(HERE==OUT/'source/tests/f64_arithmetic_alias4_unified2662_v1','exact separate successor source')
 basis=read(HERE/'basis-run.py');derived=read(HERE/'run.py');proof=json.loads(read(HERE/'source-inverse.json'))
 need(basis==read(OLD/'source/tests/f64_arithmetic_unified2662_v1/run.py'),'entire unchanged original runner')
 text=basis.decode()
 for row in proof['edits']:
  need(text.count(row['before'])==row['count']==1 and row['after'] not in text,'one counted edit')
  text=text.replace(row['before'],row['after'])
 need(text.encode()==derived and proof['original']==identity(basis) and proof['derived']==identity(derived),'full derived bytes')
 for row in reversed(proof['edits']):
  need(text.count(row['after'])==1,'one inverse edit');text=text.replace(row['after'],row['before'])
 need(text.encode()==basis,'entire original runner recovered')
 producers={str(path):identity(read(path)) for path in sorted(HERE.iterdir()) if path.is_file()}
 for name,pin in HELPER_FILES.items():
  path=HELPER/name;need(identity(read(path))==pin,'all complete custodian source bytes');producers[str(path)]=pin
 helper_report=HELPER/'verification-v1/report.json'
 need(identity(read(helper_report))==dict(bytes=6999744,sha256='1e5858ef66a95fc1c86fa57c41ade00ced9110f4daa145b74dcd94f8c199b285'),'complete original zero-process alias verification')
 producers[str(helper_report)]=identity(read(helper_report))
 results=[]
 for family,(size,digest) in PREFLIGHTS.items():
  prior=OLD/'preflight'/family;config_raw=read(prior/'admission-config.json');old=json.loads(config_raw)
  preflight_raw=read(prior/'source-preflight.json')
  need(identity(preflight_raw)==dict(bytes=size,sha256=digest),'whole previous common2662 source admission')
  preflight=json.loads(preflight_raw)
  need(preflight['status']=='PASS_COMPLETE_SOURCE_AND_CURRENT_IMAGE_ADMISSION_ONLY' and preflight['family']==family
   and preflight['native_executed'] is False and preflight['Torch_executed'] is False,'retain source-only qualification')
  directory=OUT/'preflight'/family;directory.mkdir(parents=True,exist_ok=False)
  current=json.loads(config_raw);current['execution_directory']=str(directory/'execution-v1')
  current['custody_successor']=dict(custodian=str(HELPER/'wheel_alias4.py'),exact_current_aliases=4,
   original_config=dict(path=str(prior/'admission-config.json'),**identity(config_raw)),
   original_preflight=dict(path=str(prior/'source-preflight.json'),**identity(preflight_raw)),
   all_original_reference_records_unchanged=True,all_arithmetic_and_Owner_predicates_unchanged=True)
  additions=dict(producers)
  additions[str(prior/'admission-config.json')]=identity(config_raw)
  additions[str(prior/'source-preflight.json')]=identity(preflight_raw)
  for path,pin in additions.items():
   need(path not in current['producers'] or current['producers'][path]==pin,'no producer replaced')
   current['producers'][path]=pin
  recovered=json.loads(json.dumps(current));recovered['execution_directory']=old['execution_directory'];del recovered['custody_successor']
  for path in additions:
   if path not in old['producers']:del recovered['producers'][path]
  need(recovered==old,'every original configuration field restored after explicit custody and output changes')
  path=directory/'admission-config.json';save(path,current)
  rows=dict(family=family,config=dict(path=str(path),**identity(read(path))),
   original_config=identity(config_raw),source_preflight=identity(preflight_raw),
   original_configuration_recovered=True,native_executed=False,numerical_qualification=False)
  save(directory/'source-stage.json',rows);results.append(rows)
 result=dict(status='PASS_EXACT_ALIAS4_SOURCE_AND_CONFIGURATION_ONLY',families=results,
  complete_original_runner_recovered=True,complete_original_configs_recovered=True,native_executed=False,
  all_numeric_and_replay_predicates_unchanged=True,full_pytorch_rewrite_complete=False)
 save(OUT/'source-stage.json',result);print(json.dumps(result),flush=True)
if __name__=='__main__':main()
