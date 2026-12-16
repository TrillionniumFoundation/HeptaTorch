"""Invert all seven predecessor gate files and every inherited binding predicate."""
import ast
import base64
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE=Path(__file__).resolve().parent
PREDECESSOR=Path('/data/heptatorch-26f138-original35-remaining-source-v1/repository/tests/common2019_base270_v1')
ORIGINAL35=PREDECESSOR.parent/'common2019_original35_v1'
ARCHIVE_SHA='ef1115e0885ab548cc57c72de3099ae80094fca821d5f5427bb839a1b9dacfd6'

def need(ok,rule):
    if not ok:raise AssertionError(rule)

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def read(path):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,'regular single-link complete source')
    raw=path.read_bytes()
    signature=lambda value:(value.st_dev,value.st_ino,value.st_size,value.st_mode,value.st_mtime_ns,value.st_ctime_ns,value.st_nlink)
    need(signature(before)==signature(path.lstat()) and len(raw)==before.st_size,'stable complete source')
    return raw

def verify():
    need(__debug__,'original predicates remain enabled')
    inputs={}
    def bind(path):
        raw=read(path);inputs[str(path)]=pin(raw);return raw
    archive=bind(HERE/'basis-complete-source.json.gz')
    need(pin(archive)['sha256']==ARCHIVE_SHA,'complete fixed predecessor source archive')
    originals=json.loads(gzip.decompress(archive))
    plan_raw=bind(HERE/'successor-inverse.json');plan=json.loads(plan_raw)
    need(set(originals)==set(plan['predecessor_files']) and len(originals)==9,'whole seven gate and two binding predecessors')
    restored={}
    for name,row in plan['derived_files'].items():
        raw=bind(HERE/name);need(pin(raw)==row,'every complete executed derivative')
        restored[name]=raw
    for edit in reversed(plan['edits']):
        before,after=edit['before'].encode(),edit['after'].encode()
        raw=restored[edit['file']]
        need(raw.count(after)==edit['count'],'unique whole-source inverse edit')
        restored[edit['file']]=raw.replace(after,before)
    for name,record in originals.items():
        raw=base64.b64decode(record['base64'])
        need(pin(raw)==plan['predecessor_files'][name],'whole predecessor archived bytes')
        origin=(ORIGINAL35/record['origin']) if record['origin_group']=='original35' else (PREDECESSOR/record['origin'])
        need(bind(origin)==raw and restored[name]==raw,'whole predecessor physical file and inverse remain exact')
        if name.endswith('.py'):
            need(ast.dump(ast.parse(restored[name]),include_attributes=False)==
                 ast.dump(ast.parse(raw),include_attributes=False),'complete original AST inverse')
    original_names={record['origin'] for record in originals.values() if record['origin_group']=='base270'}
    need(len(original_names)==7 and {p.name for p in PREDECESSOR.iterdir()}==original_names,
         'complete original seven-file directory census')
    expected=set(plan['derived_files'])|set(plan['added_source_pins'])|{'successor-inverse.json'}
    need({p.name for p in HERE.iterdir()}==expected,'whole explicit successor directory census')
    for name,row in plan['added_source_pins'].items():
        need(pin(bind(HERE/name))==row,'whole newly introduced admission source')
    for path,row in plan['external_source_pins'].items():
        need(pin(bind(Path(path)))==row,'complete exact four-alias custody source')
    old_admission=base64.b64decode(originals['admission.py']['base64']).decode()
    current_admission=read(HERE/'admission.py').decode()
    declarations=lambda text:{node.name:ast.get_source_segment(text,node) for node in ast.parse(text).body
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
    need(declarations(old_admission)==declarations(current_admission),
         'every inherited numerical, provenance, Owner and transport qualifier declaration unchanged')
    old_binding=base64.b64decode(originals['binding.py']['base64']).decode()
    current_binding=read(HERE/'binding.py').decode()
    before,after=declarations(old_binding),declarations(current_binding)
    need(set(before)==set(after) and {name for name in before if before[name]!=after[name]}=={'bind_build'},
         'only complete build admission changes; original Inputs and assertion helpers byte exact')
    spec=importlib.util.spec_from_file_location('base270_complete_original7_migration',PREDECESSOR/'verify_migration.py')
    previous=importlib.util.module_from_spec(spec);spec.loader.exec_module(previous)
    original_proof=previous.verify()
    need(original_proof['status']=='PASS_COMPLETE_ORIGINAL270_WRAPPER_SOURCE_INVERSE',
         'entire original270 migration and immutable frozen package still pass')
    need(read(HERE/'successor-inverse.json')==plan_raw,'inverse plan unchanged during complete proof')
    return dict(schema='heptatorch.unified2662.original270.whole-source-successor.v1',
        status='PASS_COMPLETE_ORIGINAL7_AND_TWO_BINDINGS_INVERSE',original_migration=original_proof,
        complete_predecessor_gate_files=7,complete_inherited_binding_files=2,
        complete_current_files=len(expected),inputs=inputs,numerical_Owner_and_transport_predicates_modified=False,
        native_executed=False,Torch_executed=False,original270_qualified=False,full_pytorch_rewrite_complete=False)
