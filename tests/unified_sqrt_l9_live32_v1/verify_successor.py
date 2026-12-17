"""Recover every original Live32 runner and reader byte before actual execution."""
import ast
import base64
import gzip
import hashlib
import json
from pathlib import Path
import stat

HERE=Path(__file__).resolve().parent
REPOSITORY=Path('/data/heptatorch-26f138-live32-common2662-source-v1/repository')
ARCHIVE_SHA='d7d252db2784bf495c51cf257d31369eee87758beb3b7ab3a81043e0c4a3c598'
def need(ok,rule):
    if not ok:raise AssertionError(rule)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'ordinary single-link complete source')
    raw=path.read_bytes()
    signature=lambda value:(value.st_dev,value.st_ino,value.st_size,value.st_mode,value.st_mtime_ns,value.st_ctime_ns,value.st_nlink)
    need(signature(before)==signature(path.lstat()) and len(raw)==before.st_size,'whole stable source bytes')
    return raw
def declarations(raw):
    text=raw.decode()
    return {node.name:ast.get_source_segment(text,node) for node in ast.parse(text).body
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def verify():
    need(__debug__,'all original assertions remain enabled')
    inputs={}
    def bind(path):
        raw=read(path);inputs[str(path)]=pin(raw);return raw
    archive=bind(HERE/'basis-complete-source.json.gz')
    need(pin(archive)['sha256']==ARCHIVE_SHA,'whole four-file predecessor source archive')
    originals=json.loads(gzip.decompress(archive))
    plan_raw=bind(HERE/'successor-inverse.json');plan=json.loads(plan_raw)
    need(set(originals)=={'run.py','readers.py','archive.py','family_original.py'},'complete four-source predecessor census')
    current={name:bind(HERE/name) for name in ('run.py','readers.py','archive.py')}
    need({name:pin(raw) for name,raw in current.items()}==plan['derived_files'],'every complete executed source')
    restored=dict(current)
    for edit in reversed(plan['edits']):
        before,after=edit['before'].encode(),edit['after'].encode();raw=restored[edit['file']]
        need(raw.count(after)==edit['count'],'exact whole-file inverse edit count')
        restored[edit['file']]=raw.replace(after,before)
    for name,record in originals.items():
        raw=base64.b64decode(record['base64'])
        need(pin(raw)==plan['predecessor_files'][name] and bind(REPOSITORY/record['path'])==raw,
             'whole fixed original source and archive remain byte identical')
        if name!='family_original.py':need(restored[name]==raw,'complete original runner or reader byte inverse')
    old_run=base64.b64decode(originals['run.py']['base64'])
    a,b=declarations(old_run),declarations(current['run.py'])
    need(a.keys()==b.keys() and {name for name in a if a[name]!=b[name]}=={'bind_current','main'},
         'only complete new build admission and additive image/source labels change')
    for name in ('replay_child','current_observation','old_observation','cleanup','capture_manifest','history_population','current_inputs'):
        need(a[name]==b[name],'entire original process, raw Owner, wire and population predicate unchanged')
    old_readers=base64.b64decode(originals['readers.py']['base64'])
    a,b=declarations(old_readers),declarations(current['readers.py'])
    need(a.keys()==b.keys() and {name for name in a if a[name]!=b[name]}=={'derive_owner'},
         'only the explicit current Owner profile count changes in historical readers')
    family=declarations(base64.b64decode(originals['family_original.py']['base64']))['check_requests']
    need(declarations(bind(HERE/'family_scan.py'))['check_requests']==family,
         'complete original command-family scan function unchanged')
    for name,row in plan['added_source_pins'].items():need(pin(bind(HERE/name))==row,'whole new source addition')
    need({p.name for p in HERE.iterdir()}==set(plan['derived_files'])|set(plan['added_source_pins'])|{'successor-inverse.json'},
         'complete current source directory census')
    for relative,row in plan['fixed_dependency_pins'].items():need(pin(bind(REPOSITORY/relative))==row,'complete fixed original dependency')
    need(read(HERE/'successor-inverse.json')==plan_raw,'entire inverse plan unchanged')
    return dict(schema='heptatorch.unified2662.live32.whole-source-inverse.v1',
        status='PASS_COMPLETE_ORIGINAL3_AND_FAMILY_SCAN_INVERSE',inputs=inputs,
        whole_native_transport_and_numeric_Owner_predicates_unchanged=True,
        native_executed=False,Torch_executed=False,historical_PASS_transferred=False,full_pytorch_rewrite_complete=False)
