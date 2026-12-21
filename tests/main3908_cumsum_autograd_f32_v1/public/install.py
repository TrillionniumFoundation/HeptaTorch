"""Install two cumsum files only after the original complete dtype/Tensor installer."""
import argparse
from pathlib import Path
from types import SimpleNamespace
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import common as C

PARENT="tools/public_tensor_autograd_main3908_frontend_v1"
COMMON="tests/public_tensor_autograd_main3908_frontend_v1/common.py"

def original_sources(env,parent):
    parent=Path(parent).absolute()
    C.need(parent.resolve(strict=True)==parent,"canonical fixed parent Tensor checkout")
    pins=env["config"]["parent_tensor"]
    for key,relative in (("common",COMMON),("installer",PARENT+"/install.py"),
                         ("contract",PARENT+"/contract.json")):
        env["inputs"].bind(parent/relative,pins[key])
    old=C.boot(parent/COMMON,pins["common"],"cumsum_original_tensor_install_common")
    contract,custody=old.sources()
    C.need(len(contract["installed_package"])==15 and contract["native"] is None
           and contract["native_execution_enabled"] is False,
           "the untouched historical Tensor15 package is source installation only")
    for path,fact in custody.items():env["inputs"].bind(Path(path),fact["identity"])
    return old,contract,custody

def validate_existing(env,result):
    old,parent_contract,old_custody=original_sources(env,result["parent_tensor"])
    root=Path(result["package_root"])
    old_path=Path(result["original_installation_path"])
    original_raw=env["inputs"].bind(old_path,result["original_installation_identity"])
    original=old.decode(original_raw)
    C.need(original["schema"]=="heptatorch.public.tensor-autograd-installation.v1"
           and original["status"]=="PASS_PUBLIC_TENSOR_AUTOGRAD_SOURCE_INSTALLATION_UNEXECUTED"
           and original["package_root"]==str(root)
           and original["source_root"]==result["parent_tensor"]
           and original["source"]==parent_contract["source"] and original["native"] is None
           and original["source_contract"]==old_custody[str(Path(result["parent_tensor"])/PARENT/"contract.json")]
           and original["installed_files"]==result["original_Tensor_files"]
           and original["unchanged_dtype_files"]==result["unchanged_dtype_files"]
           and original["native_executed"] is False and original["public_Tensor_API_executed"] is False,
           "entire original installer output and unqualified historical source remain distinct")
    frontend=Path(result["dtype_frontend"])
    C.need(frontend.is_absolute() and frontend.resolve(strict=True)==frontend,
           "canonical actual original dtype frontend")
    C.need(parent_contract["complete_original_dtype_files"]==env["config"]["dtype_source_files"],
           "all fifteen exact original dtype frontend SOURCE files")
    for name,pin in env["config"]["dtype_source_files"].items():env["inputs"].bind(frontend/name,pin)
    dtype=old.module(frontend/"tests/public_dtype_frontend_v1/common.py",
        "cumsum_original_dtype_join",env["config"]["dtype_source_files"]["tests/public_dtype_frontend_v1/common.py"])
    ctx=dtype.context(root,Path(original["dtype_installation"]))
    pure_raw=env["inputs"].bind(Path(original["dtype_qualification"]))
    pure=old.decode(pure_raw)
    C.need(pure["schema"]=="heptatorch.public.dtype-complete-readback.v1"
           and pure["status"]=="PASS_COMPLETE_ORIGINAL_DTYPE_PUBLIC_ENTRY_TWO_COLD_AND_SCOPED_PICKLE_READBACK"
           and pure["actual_public_entry_receipts_received"] is True
           and pure["all_original_semantic_assertions_retained"] is True
           and pure["all_complete_inputs_unchanged"] is True
           and pure["complete_two_cold_join"]==original["original_dtype_complete_two_cold_join"],
           "complete original dtype qualification and exact six-process join")
    counts={"actual_public_argument_rows":60372,"actual_property_observations":658,
            "actual_object_controls":2504,"actual_surviving_owner_modes":8,
            "actual_pickle_value_protocol_pairs":684,"actual_pickle_type_protocol_pairs":12}
    C.need(all(type(pure["complete_two_cold_join"][k]) is int and
               pure["complete_two_cold_join"][k]==v for k,v in counts.items()),
           "all original dtype populations remain mandatory")
    for path,pin in pure["inputs"].items():ctx["inputs"].read(path,pin)
    producer=pure["original_producer"]
    producer_raw=env["inputs"].bind(Path(producer["path"]),
        {k:producer[k] for k in ("bytes","sha256")})
    C.need(old.decode(producer_raw)["complete_two_cold_join"]==pure["complete_two_cold_join"],
           "entire unchanged actual dtype producer agrees with pure readback")
    C.need([row["directory"] for row in ctx["installation"]["cold"]]==result["dtype_runtime_directories"],
           "both actual qualified dtype runtime directories")
    for field in ("installed_files","unchanged_dtype_files"):
        for name,fact in original[field].items():
            C.need(old.whole(root/name,fact["identity"])[1]==fact,"every original installed byte and stat field")
    for fact in original["complete_admission_inputs"]:
        C.need(old.whole(fact["path"],fact["identity"])[1]==fact,"all original installation admission inputs")
    old.recheck(original["complete_source_custody"]);old.recheck(old_custody)
    dtype_readback=dtype.finish(ctx)
    return dict(original_installation=C.identity(original_raw),dtype_qualification=C.identity(pure_raw),
        complete_original_dtype_join=pure["complete_two_cold_join"],
        complete_dtype_input_readback=dtype_readback,
        old_Tensor_numerical_qualification_transferred=False,
        candidate_AD_qualification=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("repository","parent-tensor","legacy-root","dtype-frontend","dtype-installation",
                 "dtype-qualification","build","base","upstream","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--contract-sha256",required=True)
    a=p.parse_args();env=C.load(a.repository,a.contract_sha256)
    out=a.output.absolute()
    C.need(out==out.resolve() and not out.exists(),"fresh complete candidate installer report directory")
    out.mkdir(parents=True)
    result=dict(schema="heptatorch.cumsum-ad-f32.public-installation.v1",status="FAIL",
        contract=env["contract"],source=C.SOURCE,native_executed=False,public_cumsum_executed=False)
    try:
        old,parent_contract,old_custody=original_sources(env,a.parent_tensor)
        installer=C.boot(a.parent_tensor/PARENT/"install.py",env["config"]["parent_tensor"]["installer"],
                         "cumsum_original_tensor15_installer")
        original=installer.install(SimpleNamespace(legacy_root=a.legacy_root,dtype_frontend=a.dtype_frontend,
            dtype_installation=a.dtype_installation,dtype_qualification=a.dtype_qualification,
            output=out/"original-Tensor15"))
        original_path=out/"original-Tensor15/installation.json"
        original_raw=env["inputs"].bind(original_path)
        C.need(C.canonical(C.decode(original_raw))==C.canonical(original),"complete original installer return persisted")
        build_result=C.decode(env["inputs"].bind(a.build/"result.json"))
        context=build_result["context"]
        admitted=C.binding(env,a.build,a.base,a.upstream,context)
        root=Path(original["package_root"]);installed={}
        for name,pin in env["config"]["installed_candidate_files"].items():
            source=env["producer"]/env["config"]["candidate_package_namespace"]/name
            raw=env["inputs"].bind(source,pin);destination=root/name
            C.need(destination.resolve()==destination and not destination.exists(),"two fresh candidate files only")
            C.write(destination,raw);installed[name]=env["G"].read(destination,pin)[1]
        C.need(len(installed)==2 and not set(installed)&set(original["installed_files"])
               and not set(installed)&set(original["unchanged_dtype_files"]),
               "no original Tensor or dtype file replaced")
        result.update(parent_tensor=str(a.parent_tensor.resolve()),dtype_frontend=str(a.dtype_frontend.resolve()),
            package_root=str(root),original_installation_path=str(original_path),
            original_installation_identity=C.identity(original_raw),
            original_Tensor_files=original["installed_files"],unchanged_dtype_files=original["unchanged_dtype_files"],
            dtype_runtime_directories=original["dtype_runtime_directories"],candidate_files=installed,
            complete_candidate_build_admission=admitted,build_context=context,
            complete_original_installer=original)
        result["complete_original_installation_readback"]=validate_existing(env,result)
        C.need(C.canonical(C.binding(env,a.build,a.base,a.upstream,context))==C.canonical(admitted),
               "complete same actual cold image admission unchanged after installation")
        result["complete_source_custody"]=dict(env["inputs"].rows)
        result["complete_input_readback"]=env["inputs"].finish()
        result["status"]="PASS_ORIGINAL_DTYPE_AND_TENSOR15_PLUS_CUMSUM2_INSTALLATION_UNEXECUTED"
    except BaseException as e:
        result["failure"]=C.error(e);C.bounded_save(env,out/"installation.json",result);raise
    C.bounded_save(env,out/"installation.json",result)
    print(result["status"],flush=True)
    return result

if __name__=="__main__":main()
