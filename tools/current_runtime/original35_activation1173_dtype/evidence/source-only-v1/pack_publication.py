#!/usr/bin/env python3
"""Complete dtype1173 source-control publication, with physical originals and exact Git tree."""
from pathlib import Path
import hashlib,json,os,re,stat,subprocess,sys
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d');R=B/'HeptaTorch';T=R/'tools/current_runtime'
S=T/'original35_activation1173_dtype';D=B/'original35-1173-dtype-templates-v1'
P=B/'publication-original35-dtype1173-source-v1';G=B/'ordinary-git-publication-selu-refresh-v1/publish.git'
BASE='98e98341e9ed9a0fb55d1c83c9687470ccf791e0'
PREFIX=S.relative_to(R).as_posix();E=PREFIX+'/evidence/source-only-v1'
CONTRACT='019b5f8e4a28264f11e1bea0138f01990cd12583e2221545bf7f6267f6d97e8c'
REPORT='f102952eb4df47de2a74b8df094df8ce095638636a070513216388251a9e1608'
RECEIPT='29ce895ccb5805a65c6b2179c94a6e28c8ed5f29fc86d6e03735f939b8fa5d2f'
inputs={};rows=[];payload={}
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def blob(b):return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
def read(p,pin=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1,'single regular original')
 b=p.read_bytes();z=p.lstat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==
  (z.st_dev,z.st_ino,z.st_size,z.st_mode,z.st_mtime_ns,z.st_ctime_ns),'stable original')
 row=dict(path=str(p),bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(a.st_mode))
 need(pin is None or sha(b)==pin,'complete input '+str(p));need(str(p) not in inputs or inputs[str(p)]==row,'unchanged input')
 inputs[str(p)]=row;return b
def output(relative,b,source=None,kind='source'):
 p=P/'payload'/relative;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 mode='100755' if source is not None and inputs[str(source)]['mode']&0o111 else '100644'
 row=dict(path=relative,mode=mode,type='blob',bytes=len(b),sha256=sha(b),git_blob_sha=blob(b),local_path=str(p),
  source_path=None if source is None else str(source),kind=kind)
 rows.append(row);payload[relative]=b;return row
def git(*args,input=None):
 x=subprocess.run(['git','--git-dir='+str(G),*args],input=input,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
  env=dict(os.environ,GIT_INDEX_FILE=str(P/'index')),check=False)
 need(x.returncode==0 and not x.stderr,'Git '+str(args)+':'+x.stderr.decode(errors='replace'));return x.stdout
need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated pure pack')
P.mkdir(exist_ok=False)
own=json.loads(read(S/'template-contract.json',CONTRACT));owned=set(own['inputs'])|{'template-contract.json'}
actual=set()
for p in S.iterdir():
 if re.fullmatch(r'\.hepta-lock-[0-9a-f]{24}',p.name):
  st=p.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and st.st_size==0,'exact empty controller lock')
 else:actual.add(p.name)
need(len(owned)==5 and actual==owned and own['candidate_native_sha256'] is None and own['baseline_preparation_sha256'] is None,'complete unbound5 source')
for name in sorted(owned):
 p=S/name;output(p.relative_to(R).as_posix(),read(p,CONTRACT if name=='template-contract.json' else own['inputs'][name]),p)
report=json.loads(read(D/'report.json',REPORT));receipt=json.loads(read(D/'root-actual-process-receipt.json',RECEIPT))
terminal=json.loads(read(D/'authoritative-terminal.json','2cf923bcaa9e65db025a9fda3ef943247a30a66e4ab93b76439f1deeb67b7cfb'))
need(terminal==receipt['authoritative_status'] and terminal['job_id']=='1a2624c65ca-10ced-5b59' and
 terminal['state']=='succeeded' and type(terminal['exit_code']) is int and terminal['exit_code']==0,'actual unique source terminal')
need(all(terminal[k] is True for k in ('audit_recorded','output_complete','output_durable','terminal_publication_confirmed'))
 and all(terminal[k] is False for k in ('timed_out','cancelled','automatic_retry')),'complete source terminal')
for ch,size in (('stdout',162),('stderr',0)):
 row=receipt['complete_log'][ch];raw=row['text'].encode()
 need(row['eof'] and row['offset']==0 and row['next_offset']==row['size']==len(raw)==size and bytes.fromhex(row['bytes_hex'])==raw
  and terminal['log_bytes'][ch]==dict(seen=size,stored=size) and terminal['log_synced'][ch] is True
  and terminal['log_truncated'][ch] is False and terminal['log_errors'][ch] is None,'complete actual log '+ch)
observed=json.loads(receipt['complete_log']['stdout']['text'])
need(all(report[k]==v for k,v in observed.items()) and report['refused']==len(report['controls'])==120
 and all(x['refused'] is True for x in report['controls']) and report['template_contract_sha256']==CONTRACT
 and report['original_inputs']==own['original_inputs'] and report['native_executed'] is False
 and report['Torch_executed'] is False and report['numerical_qualification_transferred'] is False
 and report['output_candidate_module_written'] is False,'actual120 source-only result')
need(report['positive']['original_files']==report['positive']['whole_file_inverse_files']==10
 and report['positive']['original_groups']==35 and report['positive']['original_cases']==16365
 and report['positive']['mandatory_f64_cases']==1124 and report['positive']['mandatory_f64_sessions']==1175
 and report['positive']['fixed_reference_unique_files']==12570 and
 report['positive']['original_execution_timeouts_seconds']==dict(f64=9000,original35=45000),'original denominators unchanged')
for name,h in sorted(own['original_inputs'].items()):
 p=T/'successor_dtype_observers'/name;raw=read(p,h);proof=report['whole_source_inverses'][name]
 need(sha(raw)==proof['original_sha256'] and len(raw)==proof['original_bytes'],'whole original template basis')
 output(E+'/original-inputs/'+name,raw,p,kind='original-source')
 derived=raw
 for ed in proof['edits']:
  before,after=ed['before'].encode(),ed['after'].encode()
  need(derived.count(before)==ed['count'] and after not in derived,'one exact forward source edit')
  derived=derived.replace(before,after,ed['count'])
 need(len(derived)==proof['derived_bytes'] and sha(derived)==proof['derived_sha256'],'reconstruct complete recorded in-memory output')
 inverse=derived
 for ed in reversed(proof['edits']):
  before,after=ed['before'].encode(),ed['after'].encode()
  need(inverse.count(after)==ed['count'],'one exact inverse edit');inverse=inverse.replace(after,before,ed['count'])
 need(inverse==raw,'every original byte recovered')
 output(E+'/synthetic-source-control-fixtures/'+name,derived,kind='reconstructed-source-only-fixture')
for name in ('report.json','authoritative-terminal.json','root-actual-process-receipt.json'):
 p=D/name;output(E+'/'+name,read(p),p,kind='actual-source-evidence')
p=Path(__file__).resolve();output(E+'/pack_publication.py',read(p),p,kind='publication-code')
members=sorted(inputs.values(),key=lambda x:x['path'])
output(E+'/complete-original-inputs.json',enc(members),kind='complete-input-index')
readme=(
 '# Unbound dtype1173 source control evidence\n\n'
 'All5 production sources, all10 whole original helper/contract files, actual120 source-control refusals '
 'and the complete authoritative process result are included. The job actually exited0 with162 stdout bytes,0 stderr and full durable EOF.\n\n'
 'synthetic-source-control-fixtures contains deterministic reconstruction of the10 complete in-memory outputs '
 'from the original run, using its complete ordered source edits and exact original bytes. '
 'Every reconstructed SHA256 and full inverse matches that original report. These files intentionally carry '
 'historical/synthetic test identities. They are not an admitted1173 candidate and must not be treated as runtime qualification.\n\n'
 'The actual binder requires the real unique1173 cold image and complete fresh206 preparation. Original87 requests, '
 '1124 F64 cases/1175 sessions,35 groups/16365 cases,12570 independent reference files and9000/45000-second budgets are unchanged. '
 'No native, Torch or compiler execution is credited by this publication.\n'
).encode()
output(E+'/README.md',readme,kind='scope')
need(len(rows)==31 and len({x['path'] for x in rows})==31,'complete31 publication files')
for path,row in list(inputs.items()):read(path,row['sha256'])
old=git('ls-tree','-r','-z',BASE);need((PREFIX+'/').encode() not in old,'new source family absent in actual parent')
git('read-tree',BASE)
for row in rows:
 need(blob(read(row['local_path'],row['sha256']))==row['git_blob_sha'],'actual complete payload')
 need(git('hash-object','-w','--stdin',input=payload[row['path']]).decode().strip()==row['git_blob_sha'],'actual Git object')
 git('update-index','--add','--cacheinfo',row['mode'],row['git_blob_sha'],row['path'])
tree_sha=git('write-tree').decode().strip()
def tree(raw):return {x.split(b'\t',1)[1].decode():x.split(b'\t',1)[0].decode() for x in raw.split(b'\0') if x}
expected=tree(old);expected.update({x['path']:x['mode']+' blob '+x['git_blob_sha'] for x in rows})
need(tree(git('ls-tree','-r','-z',tree_sha))==expected,'whole Git tree only31 additions')
manifest=dict(status='PASS_COMPLETE_DTYPE1173_SOURCE_AND_ACTUAL120_EVIDENCE_ONLY',production_files=5,files=31,
 original_physical_files=len(members),original_physical_bytes=sum(x['bytes'] for x in members),
 source_control_fixtures_reconstructed=10,all10_whole_original_inverses=True,source_refusals=120,
 base_tree=BASE,expected_tree=tree_sha,entries=rows,inputs=members,
 native_executed=False,Torch_executed=False,actual1173_native_bound=False,numerical_qualification_transferred=False)
(P/'publication-manifest.json').write_bytes(enc(manifest))
(P/'tree-entries.json').write_bytes(enc([dict(path=x['path'],mode=x['mode'],type='blob',sha=x['git_blob_sha']) for x in rows]))
print(json.dumps({**{k:v for k,v in manifest.items() if k not in ('entries','inputs')},'manifest_sha256':sha((P/'publication-manifest.json').read_bytes())},sort_keys=True),flush=True)
