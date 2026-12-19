"""Share equal immutable byte objects without dropping any full comparison."""
from pathlib import Path
import ast,hashlib,json
ROOT=Path(__file__).resolve().parent;OLD=ROOT/'admission-package-v1';OUT=ROOT/'admission-package-v2'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def encode(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def derive(before,edits):
 value=before;rows=[]
 for a,b,count in edits:
  need=value.count(a.encode());assert need==count,(a[:80],need,count);value=value.replace(a.encode(),b.encode());rows.append(dict(before=a,after=b,count=count))
 after=value
 for row in reversed(rows):
  a,b=row['before'].encode(),row['after'].encode();assert value.count(b)==row['count'];value=value.replace(b,a)
 assert value==before;ast.parse(after);return after,dict(schema='heptatorch.joint3837.complete-byte-interning-whole-inverse.v1',original=pin(before),derived=pin(after),changes=rows,whole_forward=True,whole_reverse=True,all_full_byte_comparisons_preserved=True,no_resource_limit_changed=True)
files={p.relative_to(OLD).as_posix():p.read_bytes()for p in OLD.rglob('*')if p.is_file()};assert len(files)==25
before=files['admission.py'];assert pin(before)==dict(bytes=41213,sha256='42834741f999538bae3ce5ed425b957c86fff83b4ebbc509e13cc287a010ee90')
files['previous-admission-v1.py']=before;files['previous-source-check-v1.py']=files['source_check.py']
edits=[
 ('import ast,hashlib,importlib.util,json,re,stat,struct,sys,types','import ast,gc,hashlib,importlib.util,json,re,stat,struct,sys,types',1),
 (' ledger={};cache={}',' ledger={};cache={};complete_content={}',1),
 ('  ledger[key]=row;cache[key]=b;return b','''  content_key=(row["bytes"],row["sha256"])
  if content_key in complete_content:
   previous=complete_content[content_key];need(previous==b,"complete bytes equal before immutable-object sharing");b=previous
  else:complete_content[content_key]=b
  ledger[key]=row;cache[key]=b;return b''',1),
 (' need(legacy["source"]==E.PARENT',' gc.collect()\n need(legacy["source"]==E.PARENT',1),
 (' evidence_raw=R(build_root.parent/"source-capacity-admission.json",head["source_capacity_admission"])',' gc.collect()\n evidence_raw=R(build_root.parent/"source-capacity-admission.json",head["source_capacity_admission"])',1),
 (' partition_root=build_root/"partition";',' gc.collect()\n partition_root=build_root/"partition";',1),
 ('original_parent_admission_raw=pin(legacy_raw),new_native_executed=False','original_parent_admission_raw=pin(legacy_raw),complete_byte_cache_statistics=dict(paths=len(cache),unique_contents=len(complete_content),path_bytes=sum(len(b)for b in cache.values()),unique_bytes=sum(len(b)for b in complete_content.values()),all_sharing_required_whole_byte_equality=True),new_native_executed=False',1)]
files['admission.py'],record=derive(before,edits);files['admission-memory-inverse.json']=encode(record)
before=files['source_check.py']
edits=[
 ('len(names)==25 and len(rows)==24','len(names)==29 and len(rows)==28',1),
 ('closed complete25 portable J/E sources','closed complete29 portable J/E sources',1),
 ("before=source['basis-original/admission.py'];after=source['admission.py'];record=json.loads(source['admission-portable-inverse.json']);inverse(before,after,record)","before=source['basis-original/admission.py'];previous=source['previous-admission-v1.py'];after=source['admission.py'];record=json.loads(source['admission-portable-inverse.json']);inverse(before,previous,record)\n memory_record=json.loads(source['admission-memory-inverse.json']);inverse(previous,after,memory_record)\n inverse(source['previous-source-check-v1.py'],source['source_check.py'],json.loads(source['source-check-memory-inverse.json']))",1),
 ("cases=[('derived-byte',before,after+b'\\n',record),('original-byte',before+b'\\n',after,record)]","cases=[('derived-byte',before,previous+b'\\n',record),('original-byte',before+b'\\n',previous,record)]",1),
 ("cases.append(('forward-count',before,after,d))","cases.append(('forward-count',before,previous,d))",1),
 ("cases.append(('changed-edit',before,after,d))","cases.append(('changed-edit',before,previous,d))\n cases.extend([('memory-derived-byte',previous,after+b'\\n',memory_record),('memory-original-byte',previous+b'\\n',after,memory_record)])\n d=json.loads(json.dumps(memory_record));d['changes'][0]['count']+=1;cases.append(('memory-forward-count',previous,after,d))\n d=json.loads(json.dumps(memory_record));d['changes'][2]['after']+=' ';cases.append(('memory-edit',previous,after,d))",1),
 ('source_files=25,files=files','source_files=29,files=files',1),
 ("whole_admission_edits=len(record['changes']),whole_original_helpers_unchanged=helpers","whole_admission_edits=len(record['changes']),whole_memory_edits=len(memory_record['changes']),all_original_full_byte_checks_preserved=True,whole_original_helpers_unchanged=helpers",1)]
files['source_check.py'],record=derive(before,edits);files['source-check-memory-inverse.json']=encode(record)
assert len(files)==29,len(files)
files['source-lock.json']=encode(dict(schema='heptatorch.joint3837.portable-admission-source-lock.v2',files=[dict(path=n,**pin(b),mode=420)for n,b in sorted(files.items())if n!='source-lock.json']))
OUT.mkdir(exist_ok=False)
for n,b in files.items():
 p=OUT/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b);p.chmod(0o644);assert p.read_bytes()==b
 if p.suffix=='.py':ast.parse(b)
print(json.dumps(dict(status='PREPARED_SOURCE_ONLY',files=len(files),admission=pin(files['admission.py']),source_lock=pin(files['source-lock.json']),whole_memory_edits=len(json.loads(files['admission-memory-inverse.json'])['changes']),whole_source_checker_edits=len(edits),limits_changed=False),sort_keys=True))
