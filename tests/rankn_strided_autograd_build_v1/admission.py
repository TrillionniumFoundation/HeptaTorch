"""Full original image admission specialized reversibly to the2394 native build."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = ROOT / 'tests/rankn_triangle_write_overlap_v1/admission.py'
ORIGINAL_SHA256 = '29bc8780859ecb3aa2bd5c76aed406424c49f73639ccecce07f376e44299dbaa'
EDITS = HERE / 'admission-edits.json'


def derive():
    raw, specification = ORIGINAL.read_bytes(), EDITS.read_bytes()
    spec = json.loads(specification)
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA256 or spec['original']['sha256'] != ORIGINAL_SHA256:
        raise ValueError('entire original image admission source')
    source = raw
    for edit in spec['edits']:
        before,after=edit['before'].encode(),edit['after'].encode()
        if not before or not after or source.count(before)!=edit['count'] or after in source:
            raise ValueError('complete counted admission scope edit')
        source=source.replace(before,after)
    inverse=source
    for edit in reversed(spec['edits']):
        before,after=edit['before'].encode(),edit['after'].encode()
        if inverse.count(after)!=edit['count']:
            raise ValueError('complete counted admission scope inverse')
        inverse=inverse.replace(after,before)
    if inverse!=raw or len(source)!=spec['derived']['bytes'] or hashlib.sha256(source).hexdigest()!=spec['derived']['sha256']:
        raise ValueError('whole original admission recovered byte for byte')
    def functions(data):
        text=data.decode()
        return {n.name:ast.get_source_segment(text,n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
    a,b=functions(raw),functions(source)
    if any(a[n]!=b[n] for n in spec['unchanged_complete_helpers']):
        raise ValueError('whole identity and configuration helper bodies unchanged')
    if ORIGINAL.read_bytes()!=raw or EDITS.read_bytes()!=specification:
        raise ValueError('complete admission derivation inputs unchanged')
    return source, dict(original_sha256=ORIGINAL_SHA256,derived_sha256=hashlib.sha256(source).hexdigest(),
        edits_sha256=hashlib.sha256(specification).hexdigest(),complete_original_inverse=True,
        native_functions=2394,cold_units=43,paired_native_products=272,paired_native_processes=88)


_source, _derivation = derive()
_namespace = dict(__name__='strided2394_complete_image_admission', __file__=str(HERE / 'admission.py'))
exec(compile(_source,str(HERE / 'derived-admission.py'),'exec'),_namespace)
for _name in ('need','identity','arguments','configure','commandline'):
    globals()[_name]=_namespace[_name]


def producer_paths():
    return sorted(set(_namespace['producer_paths']()) | {Path(__file__).resolve(), ORIGINAL, EDITS})


def bind(binary, report_path):
    paths=(Path(__file__).resolve(),ORIGINAL,EDITS)
    before={str(p):identity(p) for p in paths}
    proof=_namespace['bind'](binary,report_path)
    need(before=={str(p):identity(p) for p in paths},'all complete admission producers unchanged during full build read')
    proof['admission_derivation']=_derivation
    proof['admission_producers']=before
    return proof
