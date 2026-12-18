import hashlib,json,sys
from pathlib import Path
raw=sys.stdin.buffer.read()
assert hashlib.sha256(raw).hexdigest()==sys.argv[1]
package=json.loads(raw)
assert package['schema']=='heptatorch.actual3398-readonly-cold-reader-package.r153.v1'
root=Path(package['output'])
assert str(root)=='/data/heptatorch-audit-cold3398-source-r153-v1' and not root.exists()
root.mkdir(parents=True)
for relative,item in package['files'].items():
    name=Path(relative)
    assert not name.is_absolute() and '..' not in name.parts
    content=item['content'].encode()
    assert len(content)==item['pin']['bytes'] and hashlib.sha256(content).hexdigest()==item['pin']['sha256']
    path=root/name
    path.parent.mkdir(parents=True,exist_ok=True)
    assert not path.exists()
    path.write_bytes(content)
    assert path.read_bytes()==content
(root/'frozen-package.json').write_bytes(raw)
path=root/'run.py'
sys.argv=[str(path)]
exec(compile(path.read_bytes(),str(path),'exec',dont_inherit=True,optimize=0),{'__name__':'__main__','__file__':str(path),'__package__':None})
