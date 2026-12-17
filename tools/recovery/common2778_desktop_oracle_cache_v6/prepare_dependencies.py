"""Create a new v6 environment; original failed P5 and every old producer remain unchanged."""
import ast,hashlib,importlib.util,json,os,shutil,sys,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
NEW=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v6")
OLD_PREPARE_SHA="0733447aa6871715b7f301270a9364ebbc72f0301a322251bf35d5e6c5f7f1ee"
EXTRA=("dependency_transport.py","dependency_cache.py","dependency-pip-edits.json",
       "dependency_source.py","dependency-source-lock.json","prepare_dependencies.py",
       "check_dependencies.py","actual-P5-dependency-census.json")
def need(ok,msg):
    if not ok:raise ValueError(msg)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def save(path,value):
    with Path(path).open("x") as out:json.dump(value,out,sort_keys=True,indent=2);out.write("\n")
def prepare_derivation(root):
    raw=(root/"prepare.py").read_bytes()
    need(hashlib.sha256(raw).hexdigest()==OLD_PREPARE_SHA,"whole original v5 preparation source")
    old='NEW=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v5")'
    new='NEW=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v6")'
    text=raw.decode();need(text.count(old)==1 and new not in text,"exact fresh-prefix-only preparation derivation")
    text=text.replace(old,new);need(text.replace(new,old).encode()==raw,"entire original preparation inverse")
    return text,dict(original_sha256=OLD_PREPARE_SHA,effective_sha256=hashlib.sha256(text.encode()).hexdigest(),
       changes=[[old,new]],all_function_bodies_byte_identical=True,whole_original_inverse=True)
def installer_derivation(raw):
    old_numpy='("official-numpy-install", common+["--report",str(SOURCE/"build/pytorch-reference-support-install.json"),"-r",str(SOURCE/"compatibility/pytorch-reference-requirements.txt")],180,False),'
    new_numpy='("official-numpy-install", [python,"-I","-B",str(HERE/"dependency_transport.py"),"install","--disable-pip-version-check","--no-input","--no-cache-dir","--no-compile"]+["--report",str(SOURCE/"build/pytorch-reference-support-install.json"),"-r",str(SOURCE/"compatibility/pytorch-reference-requirements.txt")],180,False),'
    old_end='"original/cache_admission.py","original/pip_transport.py","original/prepare.py","original/check.py")})'
    names=list(EXTRA)+["dependency-cache-lock.json","install_dependencies.py","dependency-installer-inverse.json"]
    new_end=old_end[:-3]+","+",".join(json.dumps(n) for n in names)+")})"
    edits=[
      ('str(HERE/"pip_transport.py")','str(HERE/"dependency_transport.py")'),
      (old_numpy,new_numpy),(old_end,new_end),
      ('name="explicit_verified_v4_final_five_with_original_v3_and_v2_failures_and_all_attempts_retained"',
       'name="explicit_W4_Torch_failed_P5_dependency_bytes_and_fixed_NumPy_Range_cache_v6",previous_P5_original_600_second_timeout_retained=True')]
    text=raw.decode()
    for a,b in edits:
        need(text.count(a)==1 and b not in text,"unique original installer dependency-route change");text=text.replace(a,b)
    inverse=text
    for a,b in reversed(edits):
        need(inverse.count(b)==1,"unique whole installer reverse");inverse=inverse.replace(b,a)
    need(inverse.encode()==raw,"entire original v5 installer recovered")
    def defs(s):return {n.name:ast.get_source_segment(s,n) for n in ast.parse(s).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
    old,new=defs(raw.decode()),defs(text)
    need(old.keys()==new.keys() and [n for n in old if old[n]!=new[n]]==["main"],"original resource/process/EOF/cleanup bodies byte identical")
    compile(text,str(NEW/"install_dependencies.py"),"exec",dont_inherit=True)
    return text,dict(original_bytes=len(raw),original_sha256=hashlib.sha256(raw).hexdigest(),
       effective_bytes=len(text.encode()),effective_sha256=hashlib.sha256(text.encode()).hexdigest(),changes=edits,
       whole_v5_inverse=True,all_original_eleven_provenance_checks_unchanged=True,original_deadlines_120_600_180_240_unchanged=True,
       original_resource_and_cleanup_predicates_unchanged=True,original_real_pip_report_and_PEP610_unchanged=True)
def main():
    need(not NEW.exists(),"new environment prefix; do not resume old failed installation")
    api=load(HERE/"dependency_cache.py","finite_original_dependency_reader")
    source=load(HERE/"dependency_source.py","whole_v6_source_preparation")
    source_proof=source.verify(HERE)
    fixture=json.loads((HERE/"dependency-source-check/report.json").read_bytes())
    need(fixture["status"]=="PASS_COMPLETE_V5_PIP_INSTALLER_INVERSES_AND_FINITE_URL_CONTROLS"
      and fixture["HTTP_requests"]==0 and fixture["pip_installations"]==0,"actual full original pip offline fixture")
    for p,pin in fixture["source_inputs"].items():api.check_file(p,pin)
    admission=api.validate(api.ROOT/"dependency-lock.json")
    body,proof=prepare_derivation(HERE)
    module=types.ModuleType("whole_original_v5_prepare_explicit_new_P6")
    module.__file__=str(HERE/"prepare.py")
    exec(compile(body,str(HERE/"prepare.py")+":fresh-P6","exec",dont_inherit=True),module.__dict__)
    module.main()
    try:
        for name in EXTRA:shutil.copy2(HERE/name,NEW/name)
        shutil.copy2(api.ROOT/"dependency-lock.json",NEW/"dependency-cache-lock.json")
        text,installer=installer_derivation((NEW/"install.py").read_bytes())
        (NEW/"install_dependencies.py").write_text(text)
        save(NEW/"dependency-installer-inverse.json",installer)
        save(NEW/"complete-dependency-prepare-inverse.json",proof)
        actual=api.validate(NEW/"dependency-cache-lock.json")
        save(NEW/"complete-dependency-cache-before-install.json",actual)
        actual_source=source.verify(NEW,prepared=True)
        save(NEW/"complete-dependency-source-before-install.json",actual_source)
        save(NEW/"dependency-preflight.json",dict(status="PASS_FRESH_V6_PREFIX_COMPLETE_ORIGINAL_INSTALLER_AND_FINITE_DEPENDENCY_CUSTODY",
           new_prefix=str(NEW),old_failed_prefix=str(api.P5),whole_preparation_inverse=proof,whole_installer_inverse=installer,
           full_source_inverse=source_proof,actual_complete_dependency_cache=actual,actual_offline_fixture=fixture,
           actual_installation_started=False,Oracle_qualification=False))
        print(json.dumps(dict(status="PASS_FRESH_V6_PREFIX_COMPLETE_ORIGINAL_INSTALLER_AND_FINITE_DEPENDENCY_CUSTODY",
             new_prefix=str(NEW),dependencies=len(admission["entries"]),installation_started=False)),flush=True)
    except BaseException:
        save(NEW/"dependency-preparation-failure.json",dict(status="FAIL_DEPENDENCY_PREPARATION_PRESERVED",traceback=traceback.format_exc()));raise
if __name__=="__main__":main()
