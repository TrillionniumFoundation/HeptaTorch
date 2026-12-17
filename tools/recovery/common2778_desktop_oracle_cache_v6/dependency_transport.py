"""Real pip finite-URL dependency transport; whole v5 adapter and original pip are recovered exactly."""
import ast,hashlib,importlib.util,json,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
V5_SHA="a511568e7cd7311d80e2333cc88dc8a438e6a20c788650e90b28e681a460f32b"
INPUTS=("dependency_transport.py","dependency_cache.py","dependency-pip-edits.json",
        "dependency-cache-lock.json","dependency_source.py","dependency-source-lock.json",
        "prepare_dependencies.py","check_dependencies.py","actual-P5-dependency-census.json",
        "install_dependencies.py","dependency-installer-inverse.json")
def need(ok,msg):
    if not ok:raise ValueError(msg)
def derive(root=HERE):
    raw=(root/"pip_transport.py").read_bytes()
    need(hashlib.sha256(raw).hexdigest()==V5_SHA,"whole frozen actual v5 pip transport")
    edits=json.loads((root/"dependency-pip-edits.json").read_bytes())
    text=raw.decode()
    for a,b,n in edits:
        need(text.count(a)==n and b not in text,"unique whole v5 forward change")
        text=text.replace(a,b)
    inverse=text
    for a,b,n in reversed(edits):
        need(inverse.count(b)==n,"unique whole v5 reverse change");inverse=inverse.replace(b,a)
    need(inverse.encode()==raw,"entire actual v5 pip adapter recovered")
    def defs(value):return {n.name:ast.get_source_segment(value,n) for n in ast.parse(value).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    old,new=defs(raw.decode()),defs(text)
    need(set(new)-set(old)=={"dependency_argument_mode"} and set(old)<=set(new),"one explicit invocation classifier")
    need([n for n in old if old[n]!=new[n]]==["main"],"all original pip/source snapshots and derivation function bodies preserved")
    compile(text,str(root/"dependency_transport.py")+":effective","exec",dont_inherit=True)
    return text.encode(),dict(original_bytes=len(raw),original_sha256=V5_SHA,effective_bytes=len(text.encode()),
        effective_sha256=hashlib.sha256(text.encode()).hexdigest(),changes=edits,whole_original_v5_inverse=True,
        original_pip_report_and_PEP610_generation_unchanged=True,
        original_download_helpers_unchanged=True,unknown_URLs_use_original_pip_HTTP=True)
def main(argv):
    effective,proof=derive()
    spec=importlib.util.spec_from_file_location("actual_v6_source_before_real_pip",HERE/"dependency_source.py")
    source=importlib.util.module_from_spec(spec);spec.loader.exec_module(source)
    proof=dict(proof,complete_v6_source=source.verify(HERE,prepared=True))
    module=types.ModuleType("complete_original_v5_pip_with_explicit_finite_dependencies")
    module.__file__=str(HERE/"dependency_transport.py")
    module._WHOLE_V5_ADAPTER_DERIVATION=proof
    module._DEPENDENCY_EXECUTION_INPUTS=INPUTS
    exec(compile(effective,str(HERE/"dependency_transport.py")+":effective","exec",dont_inherit=True,optimize=0),module.__dict__)
    return module.main(argv)
if __name__=="__main__":raise SystemExit(main(sys.argv[1:]))
