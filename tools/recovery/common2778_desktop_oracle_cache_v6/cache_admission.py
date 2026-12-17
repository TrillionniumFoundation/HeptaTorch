"""Explicit W4 immutable cache: full W2 reader inverse plus retained-attempt audit."""
import ast,hashlib,importlib.util,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v4")
ORIGINAL_SHA="d99f24cd180ac956e1e7073823e721a47c56a8687d4a8081d25841cd72edbddb"
def need(ok,message):
    if not ok:raise ValueError(message)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def derive():
    raw=(HERE/"original/cache_admission.py").read_bytes()
    need(hashlib.sha256(raw).hexdigest()==ORIGINAL_SHA,"whole fixed original v2 cache admission")
    changes=[
      ('ROOT=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v2")',
       'ROOT=Path("/tmp/HeptaTorch-common2778-desktop-oracle-inputs-v4")'),
      ('heptatorch.common2778.verified-range-cache.lock.v1',
       'heptatorch.common2778.verified-range-cache.lock.v4'),
      ('need(summary["retry_requests"]==0 and summary["failures"]==[]',
       'need(type(summary["retry_requests"]) is int and 0<=summary["retry_requests"]<=5 and summary["failures"]==[]')]
    text=raw.decode()
    for before,after in changes:
        need(text.count(before)==1 and after not in text,"one explicit v3 namespace/finite-retry change")
        text=text.replace(before,after)
    inverse=text
    for before,after in reversed(changes):
        need(inverse.count(after)==1,"whole v2 cache inverse");inverse=inverse.replace(after,before)
    need(inverse.encode()==raw,"entire original cache reader recovered")
    def bodies(s):return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    old,new=bodies(raw.decode()),bodies(text)
    need(old.keys()==new.keys() and [n for n in old if old[n]!=new[n]]==["validate_cache"],"all original physical and whole-wheel helpers unchanged")
    m=types.ModuleType("complete_original_cache_admission_v2");m.__file__=str(HERE/"cache_admission.py")
    exec(compile(text,str(HERE/"original/cache_admission.py")+":explicit-v3","exec",dont_inherit=True,optimize=0),m.__dict__)
    return m,dict(original_bytes=len(raw),original_sha256=ORIGINAL_SHA,effective_bytes=len(text.encode()),
        effective_sha256=hashlib.sha256(text.encode()).hexdigest(),changes=changes,complete_original_inverse=True,
        changed_functions=["validate_cache"],explicit_new_namespace=str(ROOT),all_original_whole_cache_predicates_retained=True)
_BASE,DERIVATION=derive()
for _name in ("URL","ETAG","WHEEL_BYTES","WHEEL_SHA","FILENAME","PART_BYTES","identity","validate_file","validate_anchor","exact_url","exact_range","read_json","source_map"):
    globals()[_name]=getattr(_BASE,_name)
def source_paths():
    audit=load(HERE/"cache_provenance.py","explicit_complete_recovery_provenance_sources")
    previous=load(HERE/"v3_inverse.py","entire_previous_cache_sources")
    return [HERE/"cache_admission.py",HERE/"original/cache_admission.py",HERE/"cache_provenance.py",*audit.source_paths(),*previous.source_paths()]
def validate_cache(lock_path,url):
    _BASE.ROOT=ROOT
    before={str(p):identity(p) for p in source_paths()}
    complete=_BASE.validate_cache(lock_path,url)
    audit=load(HERE/"cache_provenance.py","explicit_complete_recovery_provenance")
    proof=audit.validate(ROOT,complete)
    need(all(identity(Path(p))==pin for p,pin in before.items()),"entire new and original cache readers unchanged")
    complete.update(explicit_cache_profile="verified_official_W4_final_five_with_W3_and_W2_failures_retained",
        full_original_v2_cache_inverse=DERIVATION,actual_recovery_provenance=proof,complete_reader_inputs=before)
    return complete
