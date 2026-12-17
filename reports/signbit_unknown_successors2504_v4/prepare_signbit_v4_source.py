from pathlib import Path
import ast,base64,hashlib,json,shutil
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
old=Path('signbit_unknown_successors2504_v3');new=Path('signbit_unknown_successors2504_v4');new.mkdir(exist_ok=False)
for p in old.iterdir():
 if p.is_file():shutil.copy2(p,new/p.name)
edits={}
def edit(name,before,after):
 p=new/name;b=p.read_text();assert b.count(before)==1 and after not in b,(name,before)
 p.write_text(b.replace(before,after));edits.setdefault(name,[]).append(dict(before=before,after=after,count=1))
edit('entry.py',"EXACT_PARENT_PATH='tests/signbit_unknown_successors2504_v3/entry.py'","EXACT_PARENT_PATH='tests/signbit_unknown_successors2504_v4/entry.py'")
edit('entry.py','import admission,derive','import admission,derive,reference_environment')
before="""            return custody.supervise(supervisor,argv,directory,timeout,repository,bind)"""
after="""            before=reference_environment.verify(prefix)
            before_path=Path(directory).parent/'complete-private-installation-before.json'
            with before_path.open('xb') as stream:stream.write(encoded(before))
            bind(before_path)
            try:
                return custody.supervise(supervisor,argv,directory,timeout,repository,bind)
            finally:
                after=reference_environment.verify(prefix)
                after_path=Path(directory).parent/'complete-private-installation-after.json'
                with after_path.open('xb') as stream:stream.write(encoded(after))
                bind(after_path)
                need(before==after,'entire actual official-NumPy private installation unchanged')"""
edit('entry.py',before,after)
edit('derive.py',"    changes=[(\"signbit=script_relative=='tests/signbit/reference.py'\",", "    changes=[(\"report['allow_unverified_local'] is False\",\n        \"context.get('script_relative')=='tests/signbit/reference.py' and report['local_observed_oracle'] is False\",1),\n        (\"signbit=script_relative=='tests/signbit/reference.py'\",")
edit('derive.py',"[n for n in before if before[n]!=after[n]]==['read']","[n for n in before if before[n]!=after[n]]==['read_reference','read']")
edit('derive.py',"'only original pure reader parent-role binding changes'","'only pure reader actual signbit strict flag and parent-role bindings change'")
edit('derive.py',"changed_functions=['read'],","changed_functions=['read_reference','read'],")
edit('derive.py',"expected_parent_path='tests/signbit_unknown_successors2504_v2/entry.py'","expected_parent_path='tests/signbit_unknown_successors2504_v4/entry.py'")
edit('derive.py','adapt only the pure parent-script role.','adapt pure role bindings to the actual signbit producer.')
extra='''
## Version 4: bind the actual installation and strict signbit flag

The original NumPy report belongs to the existing independent official-NumPy
private prefix, not the shared original35 prefix. This version executes that
actual independent prefix. It rereads every one of its 17,481 manifest members
before and after each actual reference process under its existing lock. Both
complete inventories must agree with the fixed installation manifest and with
each other. No private environment or old run is modified.

Source inspection also found that the shared strict custody reader expected
`allow_unverified_local`, while the actual unchanged signbit producer writes
`local_observed_oracle`. Its signbit-only pure-reader adapter now requires the
actual flag to be exactly false and the script role to be exactly signbit. All
eleven installation predicates and actual process flags remain unchanged, with
a complete whole-source inverse. The recorded parent path matches the actual
version 4 wrapper. Version 3 completed source preflight only and executed no
reference or native gate; it is not presented as a numerical failure or success.
'''
(new/'README.md').write_bytes((new/'README.md').read_bytes()+extra.encode())
rows=[]
for p in sorted(old.iterdir()):
 if not p.is_file():continue
 before=p.read_bytes();after=(new/p.name).read_bytes();r=after
 if p.name=='README.md':assert r.endswith(extra.encode());r=r[:-len(extra.encode())]
 for e in reversed(edits.get(p.name,[])):
  assert r.count(e['after'].encode())==e['count'];r=r.replace(e['after'].encode(),e['before'].encode())
 assert r==before
 rows.append(dict(name=p.name,original=identity(before),derived=identity(after),edits=edits.get(p.name,[]),appended_documentation_suffix=extra if p.name=='README.md' else '',whole_inverse_equal=True))
(new/'source-correction-from-v3.json').write_bytes(encoded(dict(status='PASS_ALL_COMPLETE_V3_SOURCE_INVERSES',files=rows,
    actual_reference_helper_unchanged=True,actual_reference_script_unchanged=True,mathematical_and_resource_predicates_unchanged=True,
    strict_signbit_flag_false_required=True,original_failed_attempts_reclassified=False)))
for p in new.glob('*.py'):ast.parse(p.read_bytes())
print(json.dumps(dict(status='PASS_SOURCE_CORRECTIONS_BEFORE_EXECUTION',files=len(list(new.iterdir())),edits=edits)))
