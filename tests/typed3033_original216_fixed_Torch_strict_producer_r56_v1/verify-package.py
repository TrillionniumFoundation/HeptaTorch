#!/usr/bin/env python3
import sys
AUDIT=dict(process_attempts=0,torch_import_attempts=0)
def audit(event,args):
 if event in ('subprocess.Popen','os.system','os.fork','os.forkpty','os.posix_spawn','os.posix_spawnp','pty.spawn') or event.startswith(('os.exec','os.spawn')):
  AUDIT['process_attempts']+=1;raise RuntimeError('complete source gate starts no process')
 if event=='import' and args and (str(args[0])=='torch' or str(args[0]).startswith('torch.')):
  AUDIT['torch_import_attempts']+=1;raise RuntimeError('complete source gate imports no Torch')
sys.addaudithook(audit)
import argparse,hashlib,json,stat
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def simple(w):return {k:w[k] for k in ('bytes','sha256')}
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'ordinary whole source')
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_size','st_mtime_ns','st_ctime_ns')),'stable full source');return b
def inverse(before,after,changes):
 value=before
 for e in changes:
  need(value.count(e['before'])==e.get('count',1),'whole forward occurrence');value=value.replace(e['before'],e['after'])
 need(value==after,'whole derived bytes')
 for e in reversed(changes):
  need(value.count(e['after'])==e.get('count',1),'whole inverse occurrence');value=value.replace(e['after'],e['before'])
 need(value==before,'every original source byte')
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'true isolated source gate')
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--source-index-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 raw=read(HERE/'source-index.json');need(pin(raw)['sha256']==a.source_index_sha256,'external whole source index');index=json.loads(raw);paths=set();text={}
 for path in HERE.rglob('*'):
  need(not path.is_symlink(),'no source symlink')
  if path.is_file():paths.add(path.relative_to(HERE).as_posix())
 need(paths==set(index['files'])|{'source-index.json'},'all and only source files')
 for name,w in index['files'].items():
  b=read(HERE/name);need(pin(b)==w and stat.S_IMODE((HERE/name).stat().st_mode)==0o644,'whole source and mode')
  text[name]=b.decode()
  if name.endswith('.py'):compile(b,str(HERE/name),'exec',dont_inherit=True)
 prior2970_raw=text['basis2970/source-index.json'];prior2970=json.loads(prior2970_raw)
 need(pin(prior2970_raw.encode())==dict(bytes=28357,sha256='487ba5a4bda26b933255fedbc647071a916489e072d27315a4a9c8b9adb370d5'),'entire original2970 strict216 index')
 changed_names=set(["native216/native48.py","original-native216.py","native-observer-index.json","derive.py","preflight.py","verify-package.py","README.md"])
 need({n[len('basis2970/'):] for n in paths if n.startswith('basis2970/')}==changed_names|{'source-index.json'},'exact preserved changed producer sources')
 prior_text={n:(text['basis2970/'+n] if n in changed_names else text[n]) for n in prior2970['files']}
 for n,w in prior2970['files'].items():need(pin(prior_text[n].encode())==w,'all177 original2970 source bytes reconstruct exactly')
 prior_raw=text['basis2846/source-index.json'];prior=json.loads(prior_raw)
 need(pin(prior_raw.encode())==dict(bytes=13638,sha256='f5476dad30eb739081bf864fda4395f6d3c81f1e2812afb82c3c687d3bfe076f'),'entire original216 producer index')
 need({n[len('basis2846/'):] for n in paths if n.startswith('basis2846/')}==set(prior['files'])|{'source-index.json'},'all and only original216 producer source')
 for n,w in prior['files'].items():need(pin(text['basis2846/'+n].encode())==w,'every original216 producer source byte')
 for r in json.loads(text['complete-image-source-inverse.json'])['inverses']:
  before=prior_text[r['basis']];after=prior_text[r['derived']]
  need(pin(before.encode())==simple(r['basis_pin']) and pin(after.encode())==simple(r['derived_pin']),'entire new image producer inverse pins')
  inverse(before,after,r['edits'])
 for r in json.loads(text['complete3033-image-source-inverse.json'])['inverses']:
  before=text[r['basis']];after=text[r['derived']]
  need(pin(before.encode())==simple(r['basis_pin']) and pin(after.encode())==simple(r['derived_pin']),'all exact3033 image source pins')
  inverse(before,after,r['edits'])
 old_index=json.loads(text['basis54/source-index.json'])
 need(pin(text['basis54/source-index.json'].encode())==dict(bytes=4274,sha256='269743ff3e199495fff39200ba1941ae27309f81892f52ff675c9d341ef159c0'),'entire original54 producer source index')
 need({n[len('basis54/'):] for n in paths if n.startswith('basis54/')}==set(old_index['files'])|{'source-index.json'},'all and only original54 producer files')
 for n,w in old_index['files'].items():need(pin(text['basis54/'+n].encode())==w,'every original54 producer byte')
 for r in json.loads(text['complete-producer-inverse.json'])['inverses']:
  before=text['basis2846/'+r['basis']];after=text['basis2846/'+r['derived']]
  need(pin(before.encode())==simple(r['basis_pin']) and pin(after.encode())==simple(r['derived_pin']),'whole producer inverse pins')
  inverse(before,after,r['edits'])
 for r in json.loads(text['basis54/complete-image-source-inverse.json'])['inverses']:
  inverse(text['basis54/'+r['basis']],text['basis54/'+r['derived']],r['edits'])
 for n in ('basis-tail48-compare.py','original-oracle/tests/pytorch_oracle.py','original-oracle/compatibility/pytorch-oracle-lock.json','original-oracle/compatibility/upstream-lock.json'):
  need(text[n]==text['basis54/'+n],'whole original reader and eleven source unchanged')
 reference=json.loads(text['reference216/source-index.json']);native=json.loads(text['native-observer-index.json'])
 need(len(reference['files'])==21 and {n[len('reference216/'):] for n in paths if n.startswith('reference216/')}==set(reference['files'])|{'source-index.json'},'complete22 reference sources')
 for n,w in reference['files'].items():need(pin(text['reference216/'+n].encode())==w,'every actual reference source byte')
 need(len(native['files'])==21 and {n[len('native216/'):] for n in paths if n.startswith('native216/')}==set(native['files']),'complete21 native observer sources')
 for n,w in native['files'].items():need(pin(text['native216/'+n].encode())==w,'every original native source byte')
 ni=json.loads(text['native216/unary-input216-inverse.json'])
 inverse(text['basis2846/native216/basis-unary-input-clone54.py'],text['basis2846/native216/native48.py'],ni['changes'])
 need(text['native216/basis-unary-input-clone54.py']==text['basis54/original-native54.py'] and pin(text['basis2846/native216/native48.py'].encode())==simple(ni['derived']),'whole original54-to216 native lineage')
 for n,w in ni['unchanged_files'].items():need(pin(text['native216/'+n].encode())==simple(w),'unchanged whole native helper')
 ri=json.loads(text['reference216/source-inverse.json'])
 for n in ('worker.py','run.py'):
  r=ri['files'][n];before=text['reference216/basis-input54-'+n];after=text['reference216/'+n]
  need(pin(before.encode())==simple(r['base']) and pin(after.encode())==simple(r['derived']),'whole actual reference inverse pins');inverse(before,after,r['records'])
 need(text['reference216/basis-input54-worker.py']==text['basis54/original-reference54-worker.py'] and text['reference216/basis-input54-cases.json']==text['basis54/original-reference-cases.json'],'whole previous actual54 source and literals')
 for a_name,b_name in [('original-native216.py','native216/native48.py'),('original-reference216-worker.py','reference216/worker.py'),('original-reference-source-index.json','reference216/source-index.json'),('original-reference-cases.json','reference216/cases.json')]:
  need(text[a_name]==text[b_name],'entire explicit duplicate source')
 for name,w in index['files'].items():need(pin(read(HERE/name))==w,'all sources unchanged')
 need(AUDIT==dict(process_attempts=0,torch_import_attempts=0),'earliest no-process no-Torch audit')
 report=dict(status='PASS_COMPLETE_STRICT216_IMAGE3033_ALL_INVERSES_AND_ORIGINAL22_REFERENCE',files=len(paths),source_index=pin(raw),original54_producer_preserved=True,native_source_files=21,reference_source_files=22,all_original14_fields_and_eleven_custody_unchanged=True,actual_strict_join_executed=False,audit=AUDIT)
 with a.output.open('x') as f:f.write(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps(report),flush=True)
if __name__=='__main__':main()
