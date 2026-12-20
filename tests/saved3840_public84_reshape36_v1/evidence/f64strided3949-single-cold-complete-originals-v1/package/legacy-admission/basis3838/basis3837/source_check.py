"""Whole portable J/E source inverses; imports have no global audit hook."""
from pathlib import Path
import ast,hashlib,importlib.util,json,stat
HERE=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def inverse(before,after,d):
 need(pin(before)==d['original']and pin(after)==d['derived'],'whole portable inverse identities');v=before
 for row in d['changes']:
  a,b=row['before'].encode(),row['after'].encode();need(v.count(a)==row['count'],'whole forward count');v=v.replace(a,b)
 need(v==after,'whole forward equality')
 for row in reversed(d['changes']):
  a,b=row['before'].encode(),row['after'].encode();need(v.count(b)==row['count'],'whole reverse count');v=v.replace(b,a)
 need(v==before,'whole original reader recovered')
def node(raw,name):
 nodes=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name];need(len(nodes)==1,'one exact full function '+name);return ast.dump(nodes[0],include_attributes=False)
def constants(raw):
 wanted={'LIMITS','BAD','LINKER_DERIVATION'};result={}
 for n in ast.parse(raw).body:
  if isinstance(n,ast.Assign)and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in wanted:result[n.targets[0].id]=ast.literal_eval(n.value)
 need(set(result)==wanted,'all original limit constants');return result
def validate(root=HERE):
 root=Path(root);lock_raw=(root/'source-lock.json').read_bytes();lock=json.loads(lock_raw);rows=lock['files'];names={row['path']for row in rows}|{'source-lock.json'}
 need(len(names)==29 and len(rows)==28 and not any(p.is_symlink()for p in root.rglob('*'))and {p.relative_to(root).as_posix()for p in root.rglob('*')if p.is_file()}==names,'closed complete29 portable J/E sources')
 source={};files={}
 for row in rows:
  p=root/row['path'];s=p.lstat();raw=p.read_bytes();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and pin(raw)=={k:row[k]for k in ('bytes','sha256')}and p.lstat()==s,'complete stable exact-mode source '+row['path']);source[row['path']]=raw;files[row['path']]=pin(raw)
  if p.suffix=='.py':ast.parse(raw)
 files['source-lock.json']=pin(lock_raw)
 need(pin(source['basis-original/source-lock.json'])==dict(bytes=2952,sha256='1b14e12a02b89ec1157b99ea7b67840531a88454e3eb546c6739ff6f840a5be7'),'whole original sixteen-source lock')
 spec=importlib.util.spec_from_file_location('complete_original3837_admission_source_check',root/'basis-original/source_check.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old);original=old.validate(root/'basis-original')
 before=source['basis-original/admission.py'];previous=source['previous-admission-v1.py'];after=source['admission.py'];record=json.loads(source['admission-portable-inverse.json']);inverse(before,previous,record)
 memory_record=json.loads(source['admission-memory-inverse.json']);inverse(previous,after,memory_record)
 inverse(source['previous-source-check-v1.py'],source['source_check.py'],json.loads(source['source-check-memory-inverse.json']))
 inverse(source['basis-original/source_evidence.py'],source['source_evidence.py'],json.loads(source['source-evidence-portable-inverse.json']))
 helpers=['need','pin','ident','load','explicit_functions','original_adapter_controls']
 for name in helpers:need(node(before,name)==node(after,name),'complete unchanged admission helper '+name)
 need(constants(before)==constants(after)and len(constants(after)['LIMITS'])==14,'all14 limits and exact cleanup predicates unchanged')
 old_text,new_text=before.decode(),after.decode();start=' partition_root=build_root/"partition";';end=' return dict(schema='
 old_tail=old_text[old_text.index(start):old_text.index(end)];new_tail=new_text[new_text.index(start):new_text.index(end)]
 need(old_tail==new_tail,'whole unchanged partition31, products66x2, processes64, stack, frames, phases1200 and complete-stream checker block')
 need(source['run_admission.py']==source['basis-original/run_admission.py'],'entire original standalone-only audit-hook CLI')
 need(pin(source['source_evidence.py'])==dict(bytes=19034,sha256='b6f076bc2ab69fdd0968442eea6bb0936f8f90a6a0e1b23994660e7e5f002d19')and pin(source['portable_binding.py'])==dict(bytes=13040,sha256='d31b9538cb2afcdc075c17508ec0d82c36ee7aea5b6e690a46bd0acbcd258e32'),'entire frozen E and explicit bindings')
 controls=[]
 cases=[('derived-byte',before,previous+b'\n',record),('original-byte',before+b'\n',previous,record)]
 d=json.loads(json.dumps(record));d['changes'][0]['count']+=1;cases.append(('forward-count',before,previous,d))
 d=json.loads(json.dumps(record));d['changes'][0]['after']+=' ';cases.append(('changed-edit',before,previous,d))
 cases.extend([('memory-derived-byte',previous,after+b'\n',memory_record),('memory-original-byte',previous+b'\n',after,memory_record)])
 d=json.loads(json.dumps(memory_record));d['changes'][0]['count']+=1;cases.append(('memory-forward-count',previous,after,d))
 d=json.loads(json.dumps(memory_record));d['changes'][2]['after']+=' ';cases.append(('memory-edit',previous,after,d))
 for name,a,b,d in cases:
  try:inverse(a,b,d)
  except (ValueError,KeyError):controls.append(dict(name=name,rejected=True))
  else:raise ValueError('corrupt complete inverse accepted '+name)
 return dict(status='PASS_COMPLETE_PORTABLE_JE_SOURCE_INVERSES_ONLY',source_files=29,files=files,complete_original_sixteen_source_gate=original,whole_admission_edits=len(record['changes']),whole_memory_edits=len(memory_record['changes']),all_original_full_byte_checks_preserved=True,whole_original_helpers_unchanged=helpers,whole_native_and_phase_checker_unchanged=pin(new_tail.encode()),original14_limits_and_bad_predicates_unchanged=True,whole_original_cli_unchanged=True,negative_controls=controls,native_executed=False,Torch_executed=False,numeric_qualification_granted=False)
if __name__=='__main__':print(json.dumps(validate(),sort_keys=True))
