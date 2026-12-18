"""Add an explicit whole-common module loader; keep the v1 rules immutable."""
import ast, hashlib, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
raw=(HERE/'basis/parent-common.py').read_bytes()
rules=json.loads((HERE/'nested-loader-rules.json').read_bytes())
before="    exec(compile(raw,str(path),'exec'),value.__dict__)\n"
after="    _explicit_nested_reader.execute(raw, path, value.__dict__, compile_defaults=True)\n"
assert raw.count(before.encode())==1
rules['parent-common']={
    'basis':{'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()},
    'filename':'parent-common.py','changed_functions':['module'],
    'edits':[{'before':before,'after':after}]}
data=(json.dumps(rules,sort_keys=True,indent=2)+'\n').encode()
with (HERE/'nested-loader-rules-v2.json').open('xb') as f:f.write(data)
print(json.dumps({'rules':len(rules),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}))
