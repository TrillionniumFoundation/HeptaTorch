#!/usr/bin/env python3
"""Verify complete observer derivations and actual public-source contracts; no native/Torch execution."""
import argparse,ast,copy,hashlib,importlib.util,json,pathlib,re,stat,struct,subprocess,sys
HERE=pathlib.Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def text_function(text,name,cls=None):
 tree=ast.parse(text);body=tree.body
 if cls:body=next(n for n in body if isinstance(n,ast.ClassDef)and n.name==cls).body
 return ast.dump(next(n for n in body if isinstance(n,ast.FunctionDef)and n.name==name),include_attributes=False)
def inverses(files):
 doc=json.loads(files['derivation.json']);checked=[]
 for item in doc['files']:
  before=files[item['basis_path']];after=files[item['path']]
  need(pin(before)==item['before'] and pin(after)==item['after'],'whole derivation pins')
  value=before.decode()
  for e in item['edits']:
   need(value.count(e['before'])==1,'one complete forward edit');value=value.replace(e['before'],e['after'])
  need(value.encode()==after,'whole forward equality')
  value=after.decode()
  for e in reversed(item['edits']):
   need(value.count(e['after'])==1,'one complete inverse edit');value=value.replace(e['after'],e['before'])
  need(value.encode()==before,'whole inverse equality')
  checked.append({'path':item['path'],'edits':len(item['edits']),'before':item['before'],'after':item['after']})
 need(len(checked)==4,'all four derived full consumers')
 return checked
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--source',type=pathlib.Path,required=True);ap.add_argument('--output',type=pathlib.Path,required=True);a=ap.parse_args()
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'original isolated Python controls')
 inputs={};files={}
 def read(p,w=None):
  st=p.lstat();need(stat.S_ISREG(st.st_mode)and st.st_nlink==1 and not p.is_symlink(),'ordinary source file')
  raw=p.read_bytes();z=p.lstat();need(all(getattr(st,k)==getattr(z,k)for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')),'whole source stable')
  if w is not None:need(pin(raw)==w,'whole source pin '+str(p))
  inputs[str(p)]=pin(raw);return raw
 lock=json.loads(read(HERE/'source-lock.json'))
 names={p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}
 need(names=={r['path']for r in lock['files']}|{'source-lock.json'},'closed complete source population')
 for item in lock['files']:
  p=HERE/item['path'];need(stat.S_IMODE(p.stat().st_mode)==0o644,'frozen source0644')
  files[item['path']]=read(p,{k:item[k]for k in ('bytes','sha256')})
 for name,b in files.items():
  if name.endswith('.py'):compile(b,name,'exec')
 basis=json.loads(files['basis/source-lock.json'])
 need({x[6:]for x in files if x.startswith('basis/')}=={r['path']for r in basis['files']}|{'source-lock.json'},'all twelve original sources')
 for item in basis['files']:need(pin(files['basis/'+item['path']])=={k:item[k]for k in ('bytes','sha256')},'whole original source')
 inverse=inverses(files);controls=[]
 for key in ['native.py','cases.json','reference.py']:need(files[key]==files['basis/'+key],'complete original observer/plan/reference '+key)
 for item in json.loads(files['basis/derivation.json'])['files']:
  key=item['successor'];original=files['basis/originals/'+item['original']];target=files['basis/'+key]
  value=original.decode()
  for e in item['edits']:need(value.count(e['before'])==1,'original forward uniqueness');value=value.replace(e['before'],e['after'])
  need(value.encode()==target,'all original wide8 derivations')
  for e in reversed(item['edits']):need(value.count(e['after'])==1,'original reverse uniqueness');value=value.replace(e['after'],e['before'])
  need(value.encode()==original,'complete original inverse')
 for item in json.loads(files['derivation.json'])['files']:
  bad=dict(files);bad[item['path']]=bad[item['path']]+b'\n'
  try:inverses(bad)
  except ValueError:controls.append('changed_complete_'+item['path']+'_rejected')
  else:raise AssertionError('modified successor accepted')
 unchanged=[]
 for name,cls,functions in [
  ('public_wire.py',None,['need','pin','save','Q','parse']),
  ('public_wire.py','Session',['__init__','read_exact','issue','run','one','finish']),
  ('reader.py',None,['audit','need','pin','wire_words','command_words','literal_description','literal_factory_frame','scalar_option_words','group_payload','optimizer_create_frame','group_inventory_response','state_inventory_response','main']),
  ('reader.py','SavedAdamDefaultReader',['__init__','take','one','keep','drop','default_dtype','set_default','members','gradient','inventory','phase','run'])]:
  for fn in functions:
   need(text_function(files[name].decode(),fn,cls)==text_function(files['basis/'+name].decode(),fn,cls),'entire original gate unchanged '+name+':'+fn);unchanged.append(name+':'+(cls+'.'if cls else '')+fn)
 source_doc=json.loads(files['actual-public-source.json']);raw=read(a.source,source_doc['source']);s=raw.decode()
 bodies={m[1]:m[0]for m in re.finditer(r'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',s,re.M)}
 need(len(bodies)==3786,'complete actual HIA source census')
 for name,row in source_doc['functions'].items():need(bodies[name]==row['body']and pin(row['body'].encode())=={k:row[k]for k in ('bytes','sha256')},'complete current public factory/inspection/storage body '+name)
 helps=[]
 for name in ('run_native.py','compare_component.py'):
  p=subprocess.run([sys.executable,'-I','-S','-B',str(HERE/name),'--help'],capture_output=True,timeout=30)
  need(p.returncode==0 and not p.stderr and b'--output' in p.stdout,'real unchanged CLI gate '+name)
  helps.append({'path':name,'exit_code':p.returncode,'stdout':pin(p.stdout),'stderr':pin(p.stderr)})
 # Import the original audit-protected pure reader only after CLI source checks.
 spec=importlib.util.spec_from_file_location('full14_source_wire',HERE/'public_wire.py');W=importlib.util.module_from_spec(spec);spec.loader.exec_module(W)
 spec=importlib.util.spec_from_file_location('full14_source_reader',HERE/'reader.py');C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
 plan=json.loads(files['cases.json'])
 need(tuple(plan['native_tensor_fields'])==C.BASIS_FIELDS and set(plan['original_tensor_fields'])==set(C.FULL)and len(C.FIELDS)==14,'unchanged original twelve-field plan with explicit fourteen-field successor')
 census=[C.plan_census(case)for case in plan['cases']]
 need(len(census)==8 and sum(x['snapshots']for x in census)==1552,'whole original eight cases and1552 snapshots')
 def saved(body,query):
  payload=struct.pack('<5Q',4,8,99,1,1)if query==2 else bytes.fromhex('000000000000f03f')
  value=4 if query==2 else len(payload)
  response=b'HTORSP03'+W.Q([3,1,0])+W.Q([96,0,value,len(payload)])+payload
  rq=b'HTOWNR01'+W.Q([len(body)])+body;rs=b'HTOWNS01'+W.Q([len(response)])+response
  ledger=[dict(frame=1,pid=123,opcodes=[96],request=pin(rq),response=pin(rs))]
  return rq,rs,ledger
 for query,magic in [(2,b'HTINSP01'),(3,b'HTSTOR01')]:
  body=W.packet([(96,42,query)]);need(body[:8]==magic and len(body)==96,'explicit versioned complete public request')
  rq,rs,ledger=saved(body,query);need(len(C.decode_saved_frames(rq,rs,ledger,123))==1,'whole new frame source acceptance')
  changes=[('old_magic',0,b'HTORCH03'),('wrong_version',24,W.Q([0])),('wrong_count',8,W.Q([2])),('wrong_size',16,W.Q([95])),('reserved_word',56,W.Q([1]))]
  for label,offset,replacement in changes:
   bad=bytearray(body);bad[offset:offset+len(replacement)]=replacement;bq,br,bl=saved(bytes(bad),query)
   try:C.decode_saved_frames(bq,br,bl,123)
   except ValueError:controls.append('query'+str(query)+'_'+label+'_rejected')
   else:raise AssertionError('mutated versioned request accepted')
 need(C.AUDIT=={'process_attempts':0,'Torch_import_attempts':0},'pure reader source tests executed neither backend')
 for path,w in inputs.items():need(pin(pathlib.Path(path).read_bytes())==w,'all source inputs unchanged')
 a.output.mkdir(parents=True,exist_ok=False)
 result={'schema':'heptatorch.scalar65.wide8-public14.source.v1','status':'PASS_COMPLETE_SOURCE_AND_FRAME_CONTRACTS','source_files':len(files)+1,'whole_inverses':inverse,'unchanged_full_gate_functions':unchanged,'original_numeric_observer_bytes_unchanged':len(files['native.py']),'original_case_plan_unchanged':pin(files['cases.json']),'source':source_doc['source'],'source_function_census':3786,'complete_public_bodies':{n:{k:v[k]for k in ('bytes','sha256')}for n,v in source_doc['functions'].items()},'cases':8,'snapshots':1552,'expected_frames':sum(c['frames']for c in census),'expected_direct_fields':1552*14,'census':census,'rejection_controls':controls,'CLI':helps,'inputs':inputs,'all_inputs_unchanged':True,'native_executed':False,'Torch_executed':False,'original14_Owner_qualified':False,'original35_qualified':False}
 (a.output/'report.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps({k:result[k]for k in ('status','source_files','cases','snapshots','expected_frames','expected_direct_fields','native_executed','Torch_executed')}))
if __name__=='__main__':main()

