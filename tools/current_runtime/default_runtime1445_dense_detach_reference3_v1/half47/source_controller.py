#!/usr/bin/env python3
"""Freeze two original Half47 input recipes; execute no Torch or candidate."""
from pathlib import Path
import ast,hashlib,json,stat,struct,sys,types
B=Path('/home/qq/heptatorch-work/20261210-96be4b2d');ROOT=B/'HeptaTorch'
Q=ROOT/'tools/current_runtime/half47_dense2_detach_reference_v1'
WORK=B/'half47-dense2-detach-fixed-reference-v1';OUT=WORK/'source-admission-v1'
OLD=B/'typed-detach1300-draft-v1/reference-v2'
CONTROLS=B/'default-runtime1445-integration-v1/actual-original35-complete16365-after-F64-12426-v1/native/half47-source/frozen737/controls.py'
WATCH={}
def need(v,m):
 if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def js(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def read(path,pin,size=None,mode=None):
 path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,'regular single-link source')
 raw=path.read_bytes();b=path.lstat();key=lambda x:(x.st_dev,x.st_ino,x.st_mode,x.st_size,x.st_mtime_ns,x.st_ctime_ns)
 need(key(a)==key(b)and len(raw)==a.st_size and sha(raw)==pin and(size is None or len(raw)==size)and(mode is None or stat.S_IMODE(a.st_mode)==mode),'whole pinned stable source '+str(path))
 row=(raw,stat.S_IMODE(a.st_mode));need(str(path)not in WATCH or WATCH[str(path)]==row,'unchanged source');WATCH[str(path)]=row;return raw
def put(path,raw):
 with path.open('xb')as f:f.write(raw)
 path.chmod(0o600);need(path.read_bytes()==raw and stat.S_IMODE(path.stat().st_mode)==0o600,'create-only exact byte/mode')
 return dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=0o600)
def definitions(raw):
 lines=raw.splitlines(keepends=True)
 return {n.name:b''.join(lines[n.lineno-1:n.end_lineno])for n in ast.parse(raw).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def verify(files,cfg,parents,controls):
 expected={'cases.py','reference.py','reference-contract.json','complete-source-derivation.json','original-half47-controls.py'}
 need(set(files)==set(cfg['files'])==expected,'exact five complete sources')
 for name,row in cfg['files'].items():need(len(files[name])==row['bytes']and sha(files[name])==row['sha256'],'whole frozen source '+name)
 c=json.loads(files['reference-contract.json'])
 need(c['schema']=='heptatorch.default1445.half47-two-root-detach-reference.v1'and c['cases']==2 and c['native_qualification_transferred']is False and c['observations_not_yet_generated']is True,'new independent2 reference contract')
 need(set(c['local_inputs'])==expected-{'reference-contract.json'},'all four local reference inputs')
 for name,pin in c['local_inputs'].items():need(sha(files[name])==pin,'complete local pin')
 d=json.loads(files['complete-source-derivation.json']);need(len(d['records'])==2 and d['new_actual_reference_denominator']==2 and d['expected_observations_computed']is False,'two source inverses and no invented results')
 for row in d['records']:
  name=row['path'];before=row['before_text'].encode();after=row['after_text'].encode()
  need(before==parents[name]and after==files[name]and sha(before)==row['before']['sha256']and sha(after)==row['after']['sha256'],'whole original source endpoints')
  value=before
  for e in row['edits']:
   a,z=e['before'].encode(),e['after'].encode();need(value.count(a)==1 and value.count(z)==0,'unique complete forward edit');value=value.replace(a,z,1)
  need(value==after,'whole forward source equality')
  for e in reversed(row['edits']):
   a,z=e['before'].encode(),e['after'].encode();need(value.count(z)==1,'unique complete inverse edit');value=value.replace(z,a,1)
  need(value==before,'whole old source restored')
  old,new=definitions(before),definitions(after);need(old.keys()==new.keys(),'complete original declarations')
  need([n for n in old if old[n]!=new[n]]==(['rows']if name=='cases.py'else['observe']),'only input rows/construction differ')
 need(files['original-half47-controls.py']==controls and sha(controls)=='5ea842f9ffcde2bab021773d61e78ea33023b64ad37bbcd7a7a52b6f112bb25b','whole original239 controls remain')
 entry=definitions(controls)['entry_controls'];need(sha(entry)=='7b1db2c47be5e94c23455ea49fd4a74fde9184516f1e4c400a9d46538222fc0a','actual original input recipe body')
 fn=ast.parse(entry).body[0];specs=[n for n in fn.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='specs'for t in n.targets)];need(len(specs)==1,'one original input table')
 def value(n):
  if isinstance(n,ast.Constant):return n.value
  if isinstance(n,(ast.List,ast.Tuple)):return [value(x)for x in n.elts]
  need(isinstance(n,ast.Call)and ast.unparse(n.func)=='struct.pack'and not n.keywords,'only original struct.pack input words');return struct.pack(*(value(x)for x in n.args))
 raw_inputs={dtype:raw for _,dtype,raw in value(specs[0].value)if dtype in(5,6)}
 factories=[n for n in ast.walk(fn)if isinstance(n,ast.Call)and ast.unparse(n)=='driver.n.create(dtype, [2], raw)']
 need(len(factories)==1 and "('detach', (19, token))"in ast.unparse(fn),'original dense2 factory and public19 input')
 m=types.ModuleType('half47_input_recipes_only');exec(compile(files['cases.py'],'cases.py','exec',dont_inherit=True,optimize=0),m.__dict__)
 rows=m.rows();need(len(rows)==2 and m.digest(rows)==c['cases_sha256']and [r['dtype']for r in rows]==[5,6],'all two exact ordered input recipes')
 for r in rows:need(r['shape']==[2]and r['strides']==[1]and r['offset']==0 and r['width']==2 and r['requires_grad']is False and bytes.fromhex(r['physical_hex'])==raw_inputs[r['dtype']],'actual original input geometry/words, no expected result')
 obs=definitions(files['reference.py']);old=definitions(parents['reference.py']);need(obs['snapshot']==old['snapshot']and obs['main']==old['main'],'complete original real observations and custody unchanged')
 ret=[n for n in ast.walk(ast.parse(obs['snapshot']))if isinstance(n,ast.Return)];need(len(ret)==1 and isinstance(ret[0].value,ast.Call)and ast.unparse(ret[0].value.func)=='dict','one actual snapshot record')
 keys=[kw.arg for kw in ret[0].value.keywords]
 need(keys==['shape','strides','numel','storage_offset','storage_bytes','version','dtype','requires_grad','is_leaf','is_view','base_is_none','physical_hex','logical_hex','gradient_is_none'],'all14 original snapshot fields')
 return dict(cases=2,cases_sha256=c['cases_sha256'],snapshot_fields=keys,snapshot_fields_count=14,whole_source_inverses=2,original239_entry_recipe_unchanged=True,original21_observations_transferred=False,expected_observations_generated=False)
def controls(files,cfg,parents,old):
 variants=[('F16-word','cases.py','physical_hex="003c0080"','physical_hex="003e0080"'),('BF16-word','cases.py','physical_hex="803f0080"','physical_hex="00400080"'),('first-label','cases.py','original_label="unsupported-half5-detach"','original_label="invented-other-input"'),('real-detach','reference.py','  y=x.detach()\n','  y=x\n'),('first-Version','reference.py','root._version==x._version==y._version==1','root._version==x._version==y._version==0'),('second-Version','reference.py','root._version==x._version==y._version==2','root._version==x._version==y._version==3'),('shared-Storage','reference.py','y.untyped_storage()._cdata==x.untyped_storage()._cdata==root.untyped_storage()._cdata','y.untyped_storage()._cdata!=x.untyped_storage()._cdata'),('parent-release','reference.py','  old_input=weakref.ref(x);old_root=weakref.ref(root);del x,root\n','  old_input=weakref.ref(x);old_root=weakref.ref(root);del x\n'),('full-installed-after','reference.py','receipt=strict.finish_oracle(state,a.output)','receipt={}'),('original-input','original-half47-controls.py',"('F16',5,struct.pack('<2H',0x3c00,0x8000))","('F16',5,struct.pack('<2H',0x3e00,0x8000))")]
 results=[]
 for label,name,a,z in variants:
  a,z=a.encode(),z.encode();need(files[name].count(a)==1 and files[name].count(z)==0,'unique whole-source control '+label);bad=dict(files);bad[name]=files[name].replace(a,z,1);error=None
  try:verify(bad,cfg,parents,old)
  except ValueError as e:error=str(e)
  need(error is not None,'source mutation refused '+label);results.append(dict(label=label,source=name,sha256=sha(bad[name]),refusal_type='ValueError',reason=error))
 for label,key,value in [('case-denominator','cases',1),('qualification-transfer','native_qualification_transferred',True)]:
  c=json.loads(files['reference-contract.json']);c[key]=value;bad=dict(files);bad['reference-contract.json']=js(c);error=None
  try:verify(bad,cfg,parents,old)
  except ValueError as e:error=str(e)
  need(error is not None,'contract mutation refused '+label);results.append(dict(label=label,source='reference-contract.json',sha256=sha(bad['reference-contract.json']),refusal_type='ValueError',reason=error))
 need(len(results)==len({r['label']for r in results})==12,'all12 SOURCE identity refusals');return results
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,12)and 'torch'not in sys.modules,'isolated SOURCE-only Python3.12')
 raw=sys.stdin.buffer.read();cfg=json.loads(raw);need(cfg['schema']=='heptatorch.default1445.half47-two-root-detach-source-config.v1'and cfg['source_directory']==str(Q)and cfg['output_directory']==str(OUT),'exact fresh source namespace')
 need(not Q.exists()and not WORK.exists(),'one new source/output tree')
 files={name:row['text'].encode()for name,row in cfg['files'].items()}
 for row in cfg['fixed_inputs']:read(row['path'],row['sha256'],row['bytes'],row['mode'])
 parents={name:read(OLD/'source-inputs'/(pin+'.bin'),pin)for name,pin in [('cases.py','79b44e67eb3d633ea83c661a6b85c8e6c7ef807932dd9e096279a18e93578a70'),('reference.py','b5a000f16280a55eb102e82022e6e7408dad89f0832e3d641867955a1664ae41')]}
 old=read(CONTROLS,'5ea842f9ffcde2bab021773d61e78ea33023b64ad37bbcd7a7a52b6f112bb25b',15168)
 result=verify(files,cfg,parents,old);refusals=controls(files,cfg,parents,old)
 need('torch'not in sys.modules,'no Torch imported by source checks')
 for name in('cases.py','reference.py'):compile(files[name],str(Q/name),'exec',dont_inherit=True,optimize=0)
 Q.mkdir();WORK.mkdir();OUT.mkdir();put(OUT/'source-config.json',raw)
 for name,raw in files.items():put(Q/name,raw)
 for name,raw in files.items():need(read(Q/name,sha(raw),len(raw),0o600)==raw,'whole written local source bytes/mode')
 for path in list(WATCH):
  raw,mode=WATCH[path];need(read(path,sha(raw),len(raw),mode)==raw,'complete final source bytes/mode recheck')
 negative=put(OUT/'source-controls.json',js(refusals));inventory=put(OUT/'input-inventory.json',js({p:dict(bytes=len(v[0]),sha256=sha(v[0]),mode=v[1])for p,v in WATCH.items()}))
 result.update(schema='heptatorch.default1445.half47-two-root-detach-source-result.v1',status='PASS_SOURCE_ONLY',source_contract_sha256=sha(files['reference-contract.json']),source_identity_refusals=len(refusals),controls=negative,input_inventory=inventory,all_inputs_unchanged=True,Torch_executed=False,native_executed=False,compiler_executed=False,reference_executed=False,original47_pass_claimed=False)
 put(OUT/'report.json',js(result));print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
