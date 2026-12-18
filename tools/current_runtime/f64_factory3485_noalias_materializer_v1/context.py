"""Complete E48 source ancestry; historical subjects are never execution profiles."""
import ast
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
RELATIVE='tools/current_runtime/f64_factory3485_noalias_materializer_v1'
OLD=HERE/'basis/c755/repository/tools/current_runtime/f64_factory3485_original35_materializer_v1'
RESOURCE=ROOT/'tools/current_runtime/f64_factory3485_noalias_resource37_v1/resource_noalias.py'
LOCK='4cd83fce34cca3268021ece8f2046619ac5fe09176ade6dcc59e4e958951077e'
SOURCE=dict(bytes=11598882,sha256='e48c4e1a0b19e42a98ac541ee863c3770221a0101f3f802d7306eddc5113a24d')
BF=dict(bytes=11582524,sha256='bf03720529a4afca0dc18f7294f4b60e8335ec8c4c4ba3c87697a0dab3f262e8')
PARENT=dict(bytes=11582508,sha256='8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f')
CANONICAL=dict(bytes=2664217,sha256='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')
FIELDS=('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')

def need(ok,message):
    if not ok:raise ValueError('E48 materializer: '+message)

def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def encoded(value):return (json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()

def read(path,expected=None,bind=None):
    path=Path(path)
    before=path.stat(follow_symlinks=False)
    need(not path.is_symlink() and stat.S_ISREG(before.st_mode) and before.st_nlink==1,
         'physical single-link regular input: '+str(path))
    raw=path.read_bytes()
    need(tuple(getattr(before,k) for k in FIELDS)==tuple(getattr(path.stat(follow_symlinks=False),k) for k in FIELDS),
         'physical source stable through full read')
    need(expected is None or sha(raw)==expected,'whole fixed source SHA: '+str(path))
    if bind is not None:need(bind(path,expected)==raw,'caller reads the same complete bytes')
    return raw

def configuration(bind=None):
    value=json.loads(read(HERE/'fixed-inputs.json',LOCK,bind))
    need(value['source']==SOURCE and value['count']==len(value['files'])==475,
         'whole original independent source populations')
    need(len({r['path'] for r in value['files']})==475,'unique complete input paths')
    return value

def source_paths():
    return [Path(__file__).resolve(),HERE/'fixed-inputs.json',*[ROOT/r['path'] for r in configuration()['files']]]

def dependencies(bind=None):
    rows=configuration(bind)['files'];result={}
    for row in rows:
        relative=Path(row['path']);need(not relative.is_absolute() and '..' not in relative.parts,'safe relative source')
        path=ROOT/relative;raw=read(path,row['sha256'],bind)
        need(len(raw)==row['bytes'] and stat.S_IMODE(path.stat().st_mode)==row['mode']
             and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==row['git_blob_sha1'],
             'complete file length/mode/Git identity: '+row['path'])
        result[row['path']]=pin(raw)
    return result

def load(path,bind=None,role='E48_materializer_input'):
    path=Path(path).resolve(strict=True)
    relative=path.relative_to(ROOT).as_posix()
    rows={r['path']:r for r in configuration()['files']}
    need(relative in rows,'every imported old producer is in the whole fixed closure')
    raw=read(path,rows[relative]['sha256'],bind)
    module=types.ModuleType(role);module.__file__=str(path);sys.modules[role]=module
    exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),module.__dict__)
    need(read(path)==raw,'imported source unchanged')
    return module

def old(name,bind=None):return load(OLD/name,bind,'E48_unchanged_c755_'+name.replace('.','_'))
def resource(bind=None):return load(RESOURCE,bind,'E48_unchanged_d99_resource')

def functions(raw,count=3485):
    matches=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S))
    value={m[1].decode():m[0] for m in matches}
    need(len(matches)==len(value)==count,'all complete HIA definitions')
    return value

def chain(source,canonical,bind=None):
    need(__debug__ and not sys.flags.optimize,'all source predicates enabled')
    need(type(source) is bytes and pin(source)==SOURCE and type(canonical) is bytes and pin(canonical)==CANONICAL,
         'actual E48 and canonical800 full files')
    before=dependencies(bind)
    complete=resource(bind);bf_bridge,noalias,_,_=complete.implementations(bind)
    bf,reverse=noalias.inverse(source,bind)
    relation=noalias.prove(bf,source,bind)
    _,headers,_,_=bf_bridge.implementations(bind)
    parent,header_inverse=headers.inverse(bf,bind)
    header_relation=headers.prove(parent,bf,bind)
    need(pin(bf)==BF and pin(parent)==PARENT,'each reconstructed historical subject keeps its own identity')
    rebuilt,_=headers.transform(parent,bind);current,_=noalias.transform(rebuilt,bind)
    need(rebuilt==bf and current==source,'both entire forward rounds')
    restored,callback=complete.runtime_callback(bind).verify(source,bind)
    need(restored==canonical,'whole actual root callback reconstructs the same canonical800')
    af,bfmap,pf=functions(source),functions(bf),functions(parent)
    need(list(af)==list(bfmap)==list(pf),'whole source order unchanged')
    need(all(af[n]==bfmap[n] for n in af if n!='command'),'3484 non-command complete functions unchanged')
    need(all(af[n].split(b'\n',1)[1]==pf[n].split(b'\n',1)[1] for n in af if n!='command'),
         'all other complete instruction/block bodies equal after the eight explicit headers')
    need(dependencies(bind)==before,'complete source closure unchanged through actual source proofs')
    return parent,dict(schema='heptatorch.E48.materializer.complete-source-chain.v1',actual_source=SOURCE,
        explicit_BF_subject=BF,explicit_8c_subject=PARENT,canonical=CANONICAL,
        complete_noalias_inverse=reverse,complete_noalias_relation=relation,
        complete_eight_header_inverse=header_inverse,complete_eight_header_relation=header_relation,
        complete_actual_canonical_callback=callback,whole_forward_roundtrip=True,
        historical_subjects_not_execution_profiles=True,source_only=True,
        compiler_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)

def function(raw,name):
    text=raw.decode();nodes=[n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==name]
    need(len(nodes)==1,'one complete Python function '+name)
    return ast.get_source_segment(text,nodes[0])

def adapt(raw,changes):return old('derive.py').adapt(raw,changes)

def loader(name):
    path=HERE/name;raw=read(path)
    return ('    path = HERE.parent / '+repr('f64_factory3485_noalias_materializer_v1/'+name)+'\n'
        +'    raw = path.read_bytes()\n    need(sha(raw) == '+repr(sha(raw))+', "whole fixed E48 generated source bridge")\n'
        +'    implementation = types.ModuleType("E48_generated_'+name.replace('.','_')+'")\n'
        +'    implementation.__file__ = str(path)\n'
        +'    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), implementation.__dict__)\n'
        +'    need(path.read_bytes() == raw, "complete source bridge unchanged")\n')

