"""Reproduce the whole prior cache/pip/installer wrappers; no execution of them."""
import ast,hashlib,importlib.util,json
from pathlib import Path
ORIGINALS={
 "cache_admission.py":(6497,"d99f24cd180ac956e1e7073823e721a47c56a8687d4a8081d25841cd72edbddb"),
 "pip_transport.py":(11777,"0ac5c961616e0e8e67fda9cacb8b1cb93babb30e6db168b4011a4a27017e0d78"),
 "check.py":(5169,"f891be22386caa2ec56909a2bc1a24f9bfd879a9c86146cd3cbf489f85666811"),
 "prepare.py":(10889,"8d8dabce6b4442d10426528adda43b603c03572e8b5fe1874bd0c10dda558e0d")}
FILES=("cache_admission.py","cache_provenance.py","pip_transport.py","prepare.py","check.py",
       "provenance_check.py","source_derivation.py","source-edits.json","original-pip-download.py",
       "original/cache_admission.py","original/pip_transport.py","original/prepare.py","original/check.py","v3_inverse.py","v3-changes.json","v4_inverse.py")
def need(ok,message):
    if not ok:raise ValueError(message)
def source_paths(root):
    former=load(root/"v4_inverse.py","complete_v4_source_paths")
    return [root/name for name in FILES]+former.source_paths()
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def verify(root):
    previous=load(root/"v3_inverse.py","whole_previous_cache_v3_inverse")
    previous_proof=previous.verify(root)
    previous_v4=load(root/"v4_inverse.py","whole_previous_cache_v4_representation_inverse")
    previous_v4_proof=previous_v4.verify(root)
    proof={};original={}
    for name,(size,sha) in ORIGINALS.items():
        raw=(root/"original"/name).read_bytes()
        need(len(raw)==size and hashlib.sha256(raw).hexdigest()==sha,"whole frozen original source "+name)
        original[name]=raw
    api=load(root/"cache_admission.py","complete_v3_admission_inverse")
    proof["cache_admission.py"]=api.DERIVATION
    changes=json.loads((root/"source-edits.json").read_bytes())
    need(set(changes)=={"pip_transport.py","check.py","prepare.py"},"complete derived-source edit census")
    allowed={"pip_transport.py":["main"],"check.py":["main"],"prepare.py":["derive_wrappers","main"]}
    for name,edits in changes.items():
        raw=original[name];text=raw.decode()
        for before,after in edits:
            need(text.count(before)==1 and after not in text,"one full-source forward change "+name)
            text=text.replace(before,after)
        actual=(root/name).read_bytes()
        need(text.encode()==actual,"entire current file matches explicit original-source derivation "+name)
        inv=text
        for before,after in reversed(edits):
            need(inv.count(after)==1,"one full-source reverse change "+name);inv=inv.replace(after,before)
        need(inv.encode()==raw,"entire original bytes recovered "+name)
        def bodies(value):return {n.name:ast.get_source_segment(value,n) for n in ast.parse(value).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        old,new=bodies(raw.decode()),bodies(text)
        changed=[n for n in old if old[n]!=new[n]]
        need(old.keys()==new.keys() and changed==allowed[name],"all other original function bodies retained "+name)
        compile(text,str(root/name),"exec",dont_inherit=True)
        proof[name]=dict(original_bytes=len(raw),original_sha256=ORIGINALS[name][1],
            effective_bytes=len(actual),effective_sha256=hashlib.sha256(actual).hexdigest(),
            changes=edits,changed_functions=changed,whole_original_inverse=True)
    for path in source_paths(root):
        if path.suffix==".py":compile(path.read_bytes(),str(path),"exec",dont_inherit=True)
    pip=load(root/"pip_transport.py","whole_original_pip_derivation_only")
    raw=(root/"original-pip-download.py").read_bytes();unused,pip_proof=pip.derive(raw)
    prepare=load(root/"prepare.py","whole_original_installer_derivation_only")
    originals={name:(prepare.OLD/"original"/name).read_bytes() for name in prepare.OLD_PINS}
    for name,raw in originals.items():
        need(hashlib.sha256(raw).hexdigest()==prepare.OLD_PINS[name],"actual entire original primary installer")
    unused,installer_proof=prepare.derive_wrappers(originals,api)
    return dict(status="PASS_COMPLETE_V2_V3_CACHE_PIPELINES_AND_ORIGINAL_PIP_INSTALLER_INVERSES",
        whole_previous_v3_inverse=previous_proof,whole_previous_v4_inverse=previous_v4_proof,complete_source_derivations=proof,original_pip_inverse=pip_proof,
        original_installation_inverses=installer_proof,old_installation_and_numerical_deadlines_unchanged=True,
        original_eleven_provenance_predicates_unchanged=True,
        source_inputs={str(p):api.identity(p) for p in source_paths(root)},
        all_original_primary_installer_inputs={str(prepare.OLD/"original"/name):api.identity(prepare.OLD/"original"/name) for name in originals},
        actual_installation_executed=False,actual_complete_W4_cache_admitted=False)
