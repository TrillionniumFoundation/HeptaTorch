from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
OUT=HERE/'package'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,b):
 with p.open('xb')as f:f.write(b)
 p.chmod(0o644)
raw=(OUT/'basis-admission-v4/run_admission.py').read_bytes()
before=b'spec=importlib.util.spec_from_file_location("joint3836_readonly",HERE/"admission.py")'
after=b'spec=importlib.util.spec_from_file_location("joint3837_readonly",HERE/"admission.py")'
assert raw.count(before)==1
run=raw.replace(before,after)
anchor=b' report=m.admit('
insert=b' check_spec=importlib.util.spec_from_file_location("joint3837_package_source_check",HERE/"source_check.py");check=importlib.util.module_from_spec(check_spec);check_spec.loader.exec_module(check);check.validate()\n report=m.admit('
assert run.count(anchor)==1;run=run.replace(anchor,insert)
inverse=dict(original=pin(raw),derived=pin(run),changes=[dict(before=before.decode(),after=after.decode(),count=1),dict(before=anchor.decode(),after=insert.decode(),count=1)])
save(OUT/'run_admission.py',run);save(OUT/'source_check.py',(HERE/'source_check.py').read_bytes())
# The runner inverse is preparation evidence outside the closed source package.
save(HERE/'run-admission-inverse.json',(json.dumps(inverse,sort_keys=True,indent=2)+'\n').encode())
rows=[dict(path=p.relative_to(OUT).as_posix(),**pin(p.read_bytes()),mode=0o644)for p in sorted(OUT.rglob('*'))if p.is_file()]
assert len(rows)==15
lock=dict(schema='heptatorch.joint3837.complete-readonly-admission-source-lock.v1',files=rows,source_only=True,actual_admission_pending=True)
save(OUT/'source-lock.json',(json.dumps(lock,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(files=16,source_lock=pin((OUT/'source-lock.json').read_bytes()),admission=pin((OUT/'admission.py').read_bytes()),run_admission=pin(run)),sort_keys=True))
