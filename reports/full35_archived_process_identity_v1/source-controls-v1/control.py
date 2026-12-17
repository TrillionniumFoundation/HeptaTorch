import ast,hashlib,json,sys,types,traceback
from pathlib import Path
root=Path('/tmp/heptatorch-archive8-source-controls-c10d-v1')
payload=json.load(sys.stdin);root.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def save(p,b):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
results=[]
try:
    for name,row in payload['files'].items():
        raw=row['text'].encode();assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
        save(root/name,raw)
        if name.endswith('.py'):ast.parse(raw)
    path=root/'full35_archived_process_identity.py'
    mod=types.ModuleType('archive8_controls');mod.__file__=str(path);sys.modules[mod.__name__]=mod
    exec(compile(path.read_bytes(),str(path),'exec'),mod.__dict__)
    data,fixed=mod.basis()
    for kind,variant in [('original76','legacy'),('sum32','integral'),('asstrided16','asstrided')]:
        original=types.ModuleType('original_'+variant);original.__file__=str(root/(variant+'.py'))
        sys.modules[original.__name__]=original
        raw=data['observers'][variant]['derived_text'];save(Path(original.__file__),raw.encode())
        exec(compile(raw,original.__file__,'exec'),original.__dict__)
        before=mod.pin_observer(original,variant)
        original_wire=original.wire
        mod.bind_observer(original,kind=kind,capture_root=root/'future-capture')
        after=mod.pin_observer(original,variant,original._full35_archived_identity['replacements'])
        assert mod.same(before,after) and original.wire is original_wire and not (root/'future-capture').exists()
        results.append(dict(kind=kind,whole_original_methods=True,capture_not_created=True,status='PASS_SOURCE_ONLY'))
    report=dict(status='PASS_COMPLETE_OBSERVER_SOURCE_BINDINGS',results=results,
        input_sha256={k:v['sha256'] for k,v in payload['files'].items()},
        native_executed=False,Torch_executed=False,synthetic_only=True)
    save(root/'report.json',(json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
    print(json.dumps(report,sort_keys=True))
except BaseException:
    save(root/'failure.json',(json.dumps(dict(status='FAIL',traceback=traceback.format_exc(),results=results),indent=2)+'\n').encode())
    raise
