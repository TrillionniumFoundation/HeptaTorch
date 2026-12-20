"""Rebind the entire original physical reader to the formal v4 seven-report gate."""
from pathlib import Path
import ast,hashlib,json,os,shutil
ROOT=Path(__file__).resolve().parent
OLD=Path('/run/heptatorch-scan3924-rank5-public-regressions-v1/physical-reader-v1')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
VERIFY='''def verify_driver(O):
 basis_index=O.read(HERE/'basis-v3/source-lock.json',dict(bytes=943,sha256='b64fb02fae0fd449d633fb90e0291004178fd1aa727a65aec3d84f9277727e8c'))
 for name,want in json.loads(basis_index)['files'].items():O.read(HERE/'basis-v3'/name,want)
 before=O.read(HERE/'basis-v3/read_native.py');after=O.read(HERE/'read_native.py');proof=json.loads(O.read(HERE/'driver-inverse.json'))
 need(pin(before)==proof['basis']and pin(after)==proof['derived'],'entire driver identities');text=before.decode()
 for row in proof['edits']:
  need(text.count(row['before'])==row['count'],'whole counted driver forward');text=text.replace(row['before'],row['after'],row['count'])
 need(text.encode()==after,'whole driver forward equality')
 for row in reversed(proof['edits']):
  need(text.count(row['after'])==row['count'],'whole counted driver reverse');text=text.replace(row['after'],row['before'],row['count'])
 need(text.encode()==before,'whole original physical driver recovered')
 trees=[ast.parse(raw)for raw in(before,after)]
 for name in('audit','need','pin','encode','ident','load','R','module'):
  nodes=[next(n for n in ast.walk(t)if isinstance(n,ast.FunctionDef)and n.name==name)for t in trees]
  need(ast.dump(nodes[0],include_attributes=False)==ast.dump(nodes[1],include_attributes=False),'entire unchanged physical helper '+name)

'''
def main():
 os.umask(0o022);out=ROOT/'physical-reader-v4';out.mkdir(exist_ok=False);shutil.copytree(OLD,out/'basis-v3')
 originals={p.name:p.read_bytes()for p in OLD.iterdir()if p.is_file()}
 for name in('basis-source-evidence3844.py','basis-admission3844.py','original-physical-reader.fragment'):save(out/name,originals[name])
 evidence=originals['source-evidence3924.py'];old_sha=b'e9aeb0563896bf01912041ef66cd18b2a9f02267496be52549178e5faf294603';new_sha=b'c0d3543464a91c785d41c74d490796b789fc6febff9830335733d319ef7971bf';assert evidence.count(old_sha)==1;evidence=evidence.replace(old_sha,new_sha,1)
 inverse=json.loads(originals['reader-inverse.json']);inverse['derived']=pin(evidence);inverse['edits'][1]['after']=inverse['edits'][1]['after'].replace(old_sha.decode(),new_sha.decode());inverse['schema']='scan3924.tracked-leaf-public-native-reader-inverse.v4'
 save(out/'source-evidence3924.py',evidence);save(out/'reader-inverse.json',enc(inverse))
 before=originals['read_native.py'];text=before.decode();entry_start=text.index(' entryraw=O.read(a.entry_report)');entry_end=text.index(" before=O.read(HERE/'basis-source-evidence3844.py')",entry_start);entryblock=text[entry_start:entry_end]
 changes=[('def main():\n',VERIFY+'def main():\n',1),
  ("ap.add_argument('--entry-report',type=Path,required=True);ap.add_argument('--entry-sha256',required=True)","ap.add_argument('--source-root',type=Path,required=True);ap.add_argument('--build-basis',type=Path,required=True)",1),
  ("own['schema']=='scan3924.public-complete-native-reader.v3'and len(own['files'])==6","own['schema']=='scan3924.tracked-leaf-complete-native-reader.v4'and len(own['files'])==14",1),
  ("{p.name for p in HERE.iterdir()}==set(own['files'])|{'source-lock.json'},'closed7 complete native reader source'","{p.relative_to(HERE).as_posix()for p in HERE.rglob('*')if p.is_file()}==set(own['files'])|{'source-lock.json'} and not any(p.is_symlink()for p in HERE.rglob('*')),'closed15 complete native reader source'",1),
  (" for name,want in own['files'].items():O.read(HERE/name,want)\n"," for name,want in own['files'].items():O.read(HERE/name,want)\n verify_driver(O)\n",1),
  (entryblock," source_root=a.source_root.resolve(strict=True)\n need(source_root.is_dir()and not source_root.is_symlink(),'ordinary actual formal source root')\n",1),
  (" entryroot=a.entry_report.resolve(strict=True).parent;tree=entryroot/'inputs/tree'\n basis=tree/'tmp/HeptaTorch-joint3838-public-entry-H-v2/actual/previous3837/parent/inputs/build-basis'"," basis=a.build_basis.resolve(strict=True)",1),
  ("partition=entryroot/'rank5-v3/partition'","partition=source_root/'partition'",1),
  ("R(entryroot/'rank5-v3/reachable/aggregate.hepta',O.PROJECTED)","R(source_root/'reachable/aggregate.hepta',O.PROJECTED)",1),
  ("schema='scan3924.portable.complete-public-native-admission.v3',status='PASS_COMPLETE_SCAN3924_PORTABLE_SOURCE_AND_ORIGINAL_NATIVE_PHYSICAL_ADMISSION',scope='PRIMARY_PORTABLE_CURRENT_PAIRED_IMAGE'","schema='scan3924.tracked-leaf.complete-public-native-admission.v4',status='PASS_COMPLETE_SCAN3924_TRACKED_LEAF_SOURCE_AND_ORIGINAL_NATIVE_PHYSICAL_ADMISSION',scope='PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE'",1),
  ('complete_six_report_source_admission=pin(source_admission_raw),actual_entry=pin(entryraw)','complete_seven_report_source_admission=pin(source_admission_raw),formal_source_root=str(source_root),formal_build_basis=str(basis)',1),
  ("reader_inverse=pin((HERE/'reader-inverse.json').read_bytes()),","reader_inverse=pin((HERE/'reader-inverse.json').read_bytes()),driver_inverse=pin((HERE/'driver-inverse.json').read_bytes()),",1)]
 rows=[]
 for a,b,n in changes:
  assert text.count(a)==n,(a,text.count(a),n);text=text.replace(a,b,n);rows.append(dict(before=a,after=b,count=n))
 after=text.encode();compile(after,'read_native.py','exec')
 for r in reversed(rows):
  assert text.count(r['after'])==r['count'];text=text.replace(r['after'],r['before'],r['count'])
 assert text.encode()==before;save(out/'read_native.py',after);save(out/'driver-inverse.json',enc(dict(schema='scan3924.tracked-leaf-physical-reader-driver-inverse.v4',basis=pin(before),derived=pin(after),edits=rows,whole_original_inverse=True,all_original_native_products_predicates_preserved=True,old_physical_qualification_transferred=False)))
 files={p.relative_to(out).as_posix():pin(p.read_bytes())for p in sorted(out.rglob('*'))if p.is_file()};assert len(files)==14;lock=enc(dict(schema='scan3924.tracked-leaf-complete-native-reader.v4',files=files));save(out/'source-lock.json',lock)
 print(json.dumps(dict(status='PASS_WHOLE_PHYSICAL_READER_DERIVATION_ONLY',files=15,source_lock=pin(lock)),sort_keys=True))
if __name__=='__main__':main()
