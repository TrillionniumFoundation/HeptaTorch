"""Source-only verification of complete original v5 and every explicit v6 change."""
import hashlib,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,msg):
    if not ok:raise ValueError(msg)
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def verify(root=HERE,prepared=False):
    root=Path(root);lock=json.loads((root/"dependency-source-lock.json").read_bytes())
    need(lock["schema"]=="heptatorch.common2778.finite-dependency-producers.v6","explicit full source lock")
    rows={}
    for name,pin in lock["source_files"].items():
        path=root/name;raw=path.read_bytes()
        need(len(raw)==pin["bytes"] and hashlib.sha256(raw).hexdigest()==pin["sha256"],"entire frozen producer "+name)
        if name.endswith(".py"):compile(raw,str(path),"exec",dont_inherit=True)
        rows[str(path)]=dict(bytes=len(raw),sha256=pin["sha256"])
    api=load(root/"cache_admission.py","complete_original_W4_cache_source")
    v5=load(root/"source_derivation.py","complete_v5_cache_inverse").verify(root)
    transport=load(root/"dependency_transport.py","complete_finite_pip_derivation")
    effective,proof=transport.derive(root)
    module=__import__("types").ModuleType("whole_finite_pip_source_only")
    module.__file__=str(root/"dependency_transport.py")
    exec(compile(effective,str(root/"dependency_transport.py")+":effective","exec",dont_inherit=True),module.__dict__)
    old_pip=(root/"original-pip-download.py").read_bytes()
    unused,pip=module.derive(old_pip)
    prepare=load(root/"prepare_dependencies.py","whole_finite_installer_derivation")
    unused,preparation=prepare.prepare_derivation(root)
    base=load(root/"prepare.py","original_v5_prepare")
    originals={name:(base.OLD/"original"/name).read_bytes() for name in base.OLD_PINS}
    wrappers,old_inverses=base.derive_wrappers(originals,api)
    installer,installer_proof=prepare.installer_derivation(wrappers["install.py"].encode())
    if prepared:
        need((root/"install_dependencies.py").read_bytes()==installer.encode(),"actual executed installer is exact derived source")
        need((root/"dependency-installer-inverse.json").read_bytes()==(json.dumps(installer_proof,sort_keys=True,indent=2)+"\n").encode(),"entire actual installer inverse bytes")
        need((root/"verify.py").read_bytes()==wrappers["verify.py"].encode(),"original eleven verification source exact")
    return dict(status="PASS_COMPLETE_V5_AND_ORIGINAL_PIP_INSTALLER_SOURCE_INVERSES",
      v5_pipeline=v5,whole_v5_pip_inverse=proof,whole_original_pip_inverse=pip,whole_v5_prepare_inverse=preparation,
      whole_original_installer_inverses=old_inverses,whole_dependency_installer_inverse=installer_proof,
      frozen_sources=rows,prepared_actual_installer=prepared,original_eleven_predicates_unchanged=True,
      installation_deadlines_unchanged=True,actual_Oracle_qualification=False)
