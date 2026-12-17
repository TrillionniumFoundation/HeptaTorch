from pathlib import Path
import ast,base64,hashlib,json,shutil
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(value):return (json.dumps(value,sort_keys=True,indent=2)+'\n').encode()
old=Path('signbit_unknown_successors2504_v2');new=Path('signbit_unknown_successors2504_v3');new.mkdir(exist_ok=False)
edits={
 'entry.py':[("EXACT_PARENT_PATH='tests/signbit_unknown_successors2504_v2/entry.py'","EXACT_PARENT_PATH='tests/signbit_unknown_successors2504_v3/entry.py'")],
 'prepare.py':[("    candidates.append(repo/'build/pytorch-install.json')","    entry.stable(repo/'build/pytorch-reference-support-install.json','32b74c2a7c93f254cff9d252eaefbcfc96466b63691f6b08a843101efe39e742')\n    candidates.extend([repo/'build/pytorch-install.json',repo/'build/pytorch-reference-support-install.json'])")]
}
rows=[]
for p in sorted(old.iterdir()):
 if not p.is_file():continue
 raw=p.read_bytes();changed=raw;changes=[]
 for before,after in edits.get(p.name,[]):
  a,b=before.encode(),after.encode();assert changed.count(a)==1 and b not in changed;changed=changed.replace(a,b);changes.append(dict(before=before,after=after,occurrences=1))
 inverse=changed
 for row in reversed(changes):
  a,b=row['before'].encode(),row['after'].encode();assert inverse.count(b)==1;inverse=inverse.replace(b,a)
 assert inverse==raw
 (new/p.name).write_bytes(changed)
 if p.suffix=='.py':ast.parse(changed)
 rows.append(dict(name=p.name,original=identity(raw),derived=identity(changed),edits=changes,complete_inverse_equal=True))
extra='''
## Complete original NumPy installation record in version 3

Both version 2 attempts observed all 97 actual Torch cases, then the unchanged
strict custody reader refused the missing NumPy pip report before any HIA
frame. Those original failures remain preserved. Version 3 supplies the exact
56,699-byte original report, SHA256
`32b74c2a7c93f254cff9d252eaefbcfc96466b63691f6b08a843101efe39e742`,
from the actual original official NumPy installation and checks equality with
two already captured original copies. The report identifies the fixed NumPy
2.3.5 wheel and its original requested installation. The shared environment is
not modified. The added report is frozen as a complete producer input before
execution and reread by the unchanged strict custody path. Only the actual
wrapper path and source-preparation dependency census change in this version;
all native recipes, numerical comparisons and resource gates remain unchanged.
'''
(new/'README.md').write_bytes((new/'README.md').read_bytes()+extra.encode())
readme_row=next(row for row in rows if row['name']=='README.md')
readme_raw=(new/'README.md').read_bytes()
assert readme_raw.endswith(extra.encode()) and readme_raw[:-len(extra.encode())]==(old/'README.md').read_bytes()
readme_row.update(derived=identity(readme_raw),appended_documentation_suffix=extra)
(new/'source-correction-from-v2.json').write_bytes(dump(dict(status='PASS_COMPLETE_SOURCE_INVERSES_BEFORE_EXECUTION',files=rows,
 actual_native_or_Torch_executed=False,old_failed_attempts_reclassified=False,numerical_or_resource_predicates_modified=False,
 readonly_actual_install_report=dict(bytes=56699,sha256='32b74c2a7c93f254cff9d252eaefbcfc96466b63691f6b08a843101efe39e742'))))
body=Path('signbit2504_v2_stage_body.py').read_text()
assert body.count("ROOT=Path('/data/heptatorch-26f138-signbit97-unknown2504-v2')")==1
body=body.replace("ROOT=Path('/data/heptatorch-26f138-signbit97-unknown2504-v2')","ROOT=Path('/data/heptatorch-26f138-signbit97-unknown2504-v3')")
assert body.count("package=repo/'tests/signbit_unknown_successors2504_v2';package.mkdir()")==1
body=body.replace("package=repo/'tests/signbit_unknown_successors2504_v2';package.mkdir()","package=repo/'tests/signbit_unknown_successors2504_v3';package.mkdir()")
addition='''
numpy_original=Path('/data/heptatorch-1b03-f64-reference-official-numpy-target-v3/official-numpy-install.json')
numpy_copies=[numpy_original,Path('/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2/build/pytorch-reference-support-install.json'),Path('/data/heptatorch-1b03-originalf64view-run-v3/original/reference/reference-custody/reference-inputs/numpy-pip-install.json')]
numpy_raw=numpy_original.read_bytes()
need(ident(numpy_raw)==dict(bytes=56699,sha256='32b74c2a7c93f254cff9d252eaefbcfc96466b63691f6b08a843101efe39e742'),'entire actual original NumPy install report')
need(all(p.is_file() and not p.is_symlink() and p.read_bytes()==numpy_raw for p in numpy_copies),'all three independent prior original report copies equal')
numpy_report=json.loads(numpy_raw);numpy_rows=numpy_report['install']
need(len(numpy_rows)==1 and numpy_rows[0]['metadata']['name']=='numpy' and numpy_rows[0]['metadata']['version']=='2.3.5'
    and numpy_rows[0]['requested'] is True and numpy_rows[0]['download_info']['archive_info']['hashes']['sha256']=='0d8163f43acde9a73c2a33605353a4f1bc4798745a8b1d73183b28e5b435ae28','original requested fixed NumPy wheel')
numpy_target=repo/'build/pytorch-reference-support-install.json';need(not numpy_target.exists(),'fresh original NumPy report destination')
shutil.copy2(numpy_original,numpy_target);need(numpy_target.read_bytes()==numpy_raw,'literal original NumPy report copy')
save(ROOT/'numpy-original-record-copy.json',dict(originals=[dict(path=str(p),**ident(p.read_bytes())) for p in numpy_copies],destination=dict(path=str(numpy_target),**ident(numpy_target.read_bytes())),shared_environment_modified=False,original_report_reconstructed=False))
'''
needle="save(ROOT/'source-copy.json',"
assert body.count(needle)==1;body=body.replace(needle,addition+'\n'+needle)
Path('signbit2504_v3_stage_body.py').write_text(body)
payload=dict(files=[dict(name=p.name,**identity(p.read_bytes()),content_base64=base64.b64encode(p.read_bytes()).decode()) for p in sorted(new.iterdir()) if p.is_file()])
program='PAYLOAD='+repr(payload)+'\n'+body
ast.parse(program);Path('signbit2504_v3_stage_program.py').write_text(program)
print(json.dumps(dict(files=len(payload['files']),program=identity(program.encode()),source_edits=edits)))
