"""Preserve complete v3 entry and derive a fully inverse-checked v4 entry."""
from pathlib import Path
import ast,hashlib,json,os,shutil
ROOT=Path(__file__).resolve().parent
OLD=Path('/run/heptatorch-scan3924-rank5-portable-v1/package')
V4=Path('/tmp/HeptaTorch-scan3924-tracked-leaf-H-v4b/source')
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
def edits(before,changes):
 text=before.decode();rows=[]
 for a,b in changes:
  need(text.count(a)==1,'one exact entry forward '+a[:120]);text=text.replace(a,b,1);rows.append(dict(before=a,after=b))
 after=text.encode()
 for r in reversed(rows):
  need(text.count(r['after'])==1,'one exact entry reverse '+r['after'][:120]);text=text.replace(r['after'],r['before'],1)
 need(text.encode()==before,'whole original entry inverse');return after,dict(basis=pin(before),derived=pin(after),edits=rows)
VERIFY='''def verify_entry_derivation():
 original_index_raw=read(HERE/'entry-source-index.json',dict(bytes=2031,sha256='37b78de934bd9313ef132b0878fb830c8ecbd9f8853cefddeabe09fa0e42fd0b'))
 original_index=json.loads(original_index_raw);need(len(original_index['files'])==13,'all original13 entry sources')
 for name,want in original_index['files'].items():read(HERE/name,want)
 before=read(HERE/'run-rank5.py');after=read(HERE/'run-tracked-leaf.py');proof=json.loads(read(HERE/'tracked-leaf-entry-inverse.json'))
 need(pin(before)==proof['basis']and pin(after)==proof['derived'],'whole original and current entry identities');text=before.decode()
 for row in proof['edits']:
  need(text.count(row['before'])==1,'one whole entry forward');text=text.replace(row['before'],row['after'],1)
 need(text.encode()==after,'whole current entry forward equality')
 for row in reversed(proof['edits']):
  need(text.count(row['after'])==1,'one whole entry reverse');text=text.replace(row['after'],row['before'],1)
 need(text.encode()==before,'entire original v3 entry recovered')
 trees=[ast.parse(raw)for raw in(before,after)]
 for name in('need','pin','enc','ident','read','save','module','phase'):
  nodes=[next(n for n in ast.walk(t)if isinstance(n,ast.FunctionDef)and n.name==name)for t in trees]
  need(ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),'whole unchanged entry helper '+name)
 return dict(basis=pin(before),derived=pin(after),whole_original_inverse=True,original_source_index=pin(original_index_raw),original_phase_function_AST_unchanged=True,old_physical_qualification_transferred=False)

'''
EXTRA='''  rank5=current;rank5_source_raw=source_raw
  current=module(HERE/'prepare-tracked-leaf-source.py','tracked_leaf_portable_prepare_v4').prepare(out/'inputs',out/'rank5-v3',HERE/'tracked-leaf-source-basis',out/'tracked-leaf-v4')
  phase('tracked-leaf-source',[out/'tracked-leaf-v4/source/check.py','--source-lock-sha256',current['source_index']['sha256'],'--prepare','--output',out/'tracked-leaf-source.json'])
  source_raw=read(out/'tracked-leaf-source.json');source=json.loads(source_raw)
  need(source['status']=='PASS_COMPLETE_PARENT_AND_TRACKED_LEAF_SOURCE_ONLY'and source['external_calls']==31898 and source['unit_count']==31
       and source['changed_functions']==['rankn_descriptor_valid']and source['added_import_units']==[],'whole actual tracked-leaf source gate')
  need(source['source']==dict(bytes=12854820,sha256='64f3cdb5d211eb9e3f3b4fe9ebb543a0d2fdc05e50e674fdc906985bf37f75d5')
       and source['projected']==dict(bytes=11713841,sha256='c5f1ce5c1cc325f8e6731d042d0ee6644759f0655be3d7f04730aa6476b3ab72'),'whole unchanged formal v4 HIA')
'''
def main():
 os.umask(0o022);out=ROOT/'package'
 raw=(OLD/'entry-source-index.json').read_bytes();need(pin(raw)==dict(bytes=2031,sha256='37b78de934bd9313ef132b0878fb830c8ecbd9f8853cefddeabe09fa0e42fd0b'),'fixed complete original13 entry source index');old=json.loads(raw)
 for name,want in old['files'].items():
  b=(OLD/name).read_bytes();need(pin(b)==want,'whole original entry source '+name);save(out/name,b)
 save(out/'entry-source-index.json',raw)
 raw=(V4/'source-index.json').read_bytes();need(pin(raw)==dict(bytes=1312,sha256='1f378f6698ab08c1974760d82b8746cc4f7549949c9f17864333a949c93dd863'),'entire original v4 source index');v4=json.loads(raw)
 for name,want in v4['files'].items():
  b=(V4/name).read_bytes();need(pin(b)==want,'whole original v4 '+name);save(out/'tracked-leaf-source-basis'/name,b)
 save(out/'tracked-leaf-source-basis/source-index.json',raw)
 before=(OLD/'run-rank5.py').read_bytes()
 expected="expected={'run-rank5.py','restore-inputs.py','prepare-source.py','prepare-rank5-source.py'}|{'rank5-source-basis/'+n for n in('after.hepta','before.hepta','build-paired-inverse.json','build-paired.py','check.py','inverse.json','parent-build-paired.py','parent-check.py','source-index.json')}"
 newexpected=expected+"|{'entry-source-index.json','prepare-tracked-leaf-source.py','run-tracked-leaf.py','tracked-leaf-entry-inverse.json'}|{'tracked-leaf-source-basis/'+n for n in('after.hepta','before.hepta','build-paired-inverse.json','build-paired.py','check.py','checker-inverse.json','inverse.json','parent-build-paired.py','parent-check.py','source-index.json')}"
 oldphase="  phase('paired',[out/'rank5-v3/source/build-paired.py','--partition',out/'rank5-v3/partition','--manifest-sha256',source['candidate_manifest']['sha256'],'--external-calls','31898','--output',out/'paired-native','--source-lock-sha256',current['source_index']['sha256']])"
 newphase=EXTRA+oldphase.replace("out/'rank5-v3/", "out/'tracked-leaf-v4/")
 changes=[('import argparse,hashlib,','import argparse,ast,hashlib,'),('def main():\n',VERIFY+'def main():\n'),("indexraw=read(HERE/'entry-source-index.json')","indexraw=read(HERE/'entry-v4-source-index.json')"),(expected,newexpected),("index['schema']=='scan3924.portable-rank5-entry-source.v3'and set(index['files'])==expected,'exact13 entry sources'","index['schema']=='scan3924.portable-tracked-leaf-entry-source.v4'and set(index['files'])==expected and len(expected)==27,'exact27 complete v4 entry sources'"),
 (" for name,want in index['files'].items():read(HERE/name,want)\n"," for name,want in index['files'].items():read(HERE/name,want)\n derivation=verify_entry_derivation()\n need({p.name for p in(HERE/'tracked-leaf-source-basis').iterdir()}=={n.split('/',1)[1]for n in expected if n.startswith('tracked-leaf-source-basis/')},'closed original10 tracked-leaf source basis')\n"),
 ("schema='scan3924.portable-rank5-entry.v3'","schema='scan3924.portable-tracked-leaf-entry.v4'"),(oldphase,newphase),
 ("paired['native']==dict(bytes=13639680,sha256='e9aeb0563896bf01912041ef66cd18b2a9f02267496be52549178e5faf294603'),'complete independently rebuilt formal rank5 native image'","paired['native']==dict(bytes=13639680,sha256='c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf'),'complete independently rebuilt formal tracked-leaf native image'"),
 ("report.update(status='PASS_COMPLETE_PORTABLE_V3_PAIRED_BUILD_ONLY'","report.update(status='PASS_COMPLETE_PORTABLE_V4_PAIRED_BUILD_ONLY',entry_derivation=derivation,rank5_source_index=rank5['source_index'],rank5_source_report=pin(rank5_source_raw)"),
 ("status='FAIL_PORTABLE_V3_ENTRY'","status='FAIL_PORTABLE_V4_ENTRY'"),("report['status']=='PASS_COMPLETE_PORTABLE_V3_PAIRED_BUILD_ONLY'","report['status']=='PASS_COMPLETE_PORTABLE_V4_PAIRED_BUILD_ONLY'")]
 after,proof=edits(before,changes);compile(after,'run-tracked-leaf.py','exec');save(out/'run-tracked-leaf.py',after);save(out/'tracked-leaf-entry-inverse.json',enc(proof))
 files={}
 for p in sorted(out.rglob('*')):
  if p.is_file():
   if p.suffix=='.py':compile(p.read_bytes(),str(p),'exec')
   p.chmod(0o644);files[p.relative_to(out).as_posix()]=pin(p.read_bytes())
 need(len(files)==27,'complete v4 entry27 files');index=enc(dict(schema='scan3924.portable-tracked-leaf-entry-source.v4',files=files));save(out/'entry-v4-source-index.json',index)
 save(ROOT/'entry-preparation.json',enc(dict(schema='scan3924.portable-tracked-leaf-entry-preparation.v4',status='PASS_COMPLETE_SOURCE_DERIVATION_ONLY',source_files=27,source_index=pin(index),original_v3_entry_index=pin((OLD/'entry-source-index.json').read_bytes()),original_v4_source_index=pin((V4/'source-index.json').read_bytes()),original_HIA_unchanged=True,original14_limits_unchanged=True,original_phase_seconds=1200,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)))
 print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_DERIVATION_ONLY',source_files=27,source_index=pin(index)),sort_keys=True))
if __name__=='__main__':main()
