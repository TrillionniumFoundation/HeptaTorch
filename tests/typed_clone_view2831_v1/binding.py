"""Bind original direct-view96 to the complete newly built 2831 HIA image."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE="b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
NATIVE="adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
PARENT="c084af1fc758538d153687f74d5b7c83cf3a5e6dd673e1d4f5b95a740f03c202"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
PINS={
 "tests/rankn_strided_sum2831_v1/cold_pair.py":(5434,"90e80039bfb1e343c07aa963991b394056ad67a5afaafdae942a30ed41fef52a"),
 "tests/native_extensions_v3/cold_pair.py":(9857,"4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"),
 "tools/current_runtime/linker_image16_v1/application_reader.py":(4953,"f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2"),
 "tools/current_runtime/rankn_strided_sum2831_v1/compose.py":(8200,"1f64462095e7171bafb36422df27e87db75a83634dedf7ed689d1aab0937ce7e"),
 "tools/current_runtime/rankn_strided_sum2831_v1/basis-source-checker.py":(9493,"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),
 "tools/current_runtime/rankn_strided_sum2831_v1/build.py":(8794,"33fe574d98b42bc81f68bbacb0978323cb315f7a67940209e9ab10316e9c675f"),
 "tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py":(18770,"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"),
 "tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta":(19708,"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"),
 "tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py":(6372,"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"),
 "tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta":(23515,"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"),
 "tools/current_runtime/linker_image16_v1/native-lock.json":(1029,"90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38"),
 "tools/current_runtime/linker_image16_v1/portable.py":(3844,"2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"),
 "tools/current_runtime/linker_input32_v1/portable.py":(18771,"ce3a497d236630c1d819158bba6bf8831afe14c84460ae5b31382018cbc0d21a"),
 "tools/stack_budget/inspect_stack.py":(4962,"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92"),
}
def need(ok,message):
    if not ok: raise ValueError(message)
def signature(st):
    return (st.st_dev,st.st_ino,st.st_mode,st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"one complete ordinary physical input")
    raw=path.read_bytes()
    need(signature(before)==signature(path.lstat()) and len(raw)==before.st_size,"whole physical input stable")
    return raw
def pin(path):
    raw=read(path)
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def expected(row):
    return dict(bytes=row[0],sha256=row[1])
def source_paths():
    return [Path(__file__).resolve(),*(ROOT/rel for rel in sorted(PINS))]
def load(path,name,wanted):
    before=pin(path);need(before==wanted,"entire frozen imported reader before import")
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(pin(path)==before,"whole imported reader unchanged")
    return module
def bind(report_path,binary):
    report=Path(report_path).resolve(strict=True);binary=Path(binary).resolve(strict=True)
    root=report.parent.parent
    need(report==root/"native/build.json" and binary==root/"native/heptatorch",
         "one actual native receipt and ELF in their complete build root")
    reader_inputs={str(ROOT/rel):pin(ROOT/rel) for rel in PINS}
    need(reader_inputs=={str(ROOT/rel):expected(row) for rel,row in PINS.items()},
         "all complete fixed source and original artifact reader files before import")
    top_raw=read(root/"build.json");top=json.loads(top_raw)
    need(top["schema"]=="heptatorch.rankn-strided-sum2831.build.v1"
         and top["runtime_qualified"] is False and top["full_pytorch_rewrite_complete"] is False
         and top["component_numerical_qualification_transferred"] is False
         and top["native_executed"] is False and top["Torch_executed"] is False,
         "actual cold-only 2831 receipt scope")
    for key,path in (("source",root/"aggregate.hepta"),("native",binary),
                     ("source_admission",root/"source-admission.json"),("native_build",report)):
        need(Path(top[key]["path"]).resolve(strict=True)==path
             and pin(path)=={k:top[key][k] for k in ("bytes","sha256")},
             "complete actual output path and bytes: "+key)
    need(pin(root/"aggregate.hepta")==dict(bytes=9255978,sha256=SOURCE)
         and pin(binary)["sha256"]==NATIVE,"whole exact current source and native image")
    support=Path(top["support_root"]).resolve(strict=True)
    core=Path(top["composer"]["path"]).resolve(strict=True).parent
    fixed_production={}
    for rel,wanted in PINS.items():
        if rel.startswith("tools/current_runtime/rankn_strided_sum2831_v1/"):
            path=core/Path(rel).name
        elif rel.startswith("tools/") and not rel.endswith("/application_reader.py"):
            path=support/rel
        else:
            continue
        need(pin(path)==expected(wanted),"every actual complete producer or support input")
        fixed_production[str(path)]=expected(wanted)
    for field,name,digest,size in (("parent",None,PARENT,9251174),
                                  ("tools","compiler",COMPILER,729088),
                                  ("tools","linker_image16",LINKER,450560)):
        record=top[field] if name is None else top[field][name]
        path=Path(record["path"]).resolve(strict=True)
        need(pin(path)==dict(bytes=size,sha256=digest)
             and {k:record[k] for k in ("bytes","sha256")}==dict(bytes=size,sha256=digest),
             "whole exact parent and native tool inputs")
        fixed_production[str(path)]=dict(bytes=size,sha256=digest)
    need(len(fixed_production)==14,"all14 actual producer, support, parent and native tool inputs")
    need(json.loads(read(root/"inputs-before.json"))==fixed_production
         and json.loads(read(root/"inputs-after.json"))==fixed_production,
         "entire before/after actual input population")
    need(Path(top["builder"]["path"]).resolve(strict=True)==core/"build.py"
         and pin(core/"build.py")=={k:top["builder"][k] for k in ("bytes","sha256")}
         and pin(core/"compose.py")=={k:top["composer"][k] for k in ("bytes","sha256")},
         "whole actual builder and composer records")
    gate_rel="tests/rankn_strided_sum2831_v1/cold_pair.py"
    gate=load(ROOT/gate_rel,"directview2831_original_top_reader",expected(PINS[gate_rel]))
    artifact_rel="tools/current_runtime/linker_image16_v1/application_reader.py"
    artifact=load(ROOT/artifact_rel,"directview2831_original_artifact_reader",expected(PINS[artifact_rel]))
    artifact.PROFILES["combined2831"]=gate.PROFILE.copy()
    top_bound=gate.top_binding(root)
    native=artifact.bind(report.parent,"combined2831")
    admission=json.loads(read(root/"source-admission.json"))
    need(native["functions"]==2831 and native["units"]==54 and len(native["artifacts"])==168
         and native["source_sha256"]==SOURCE and native["native_sha256"]==NATIVE
         and native["external_inputs_rechecked"] is True
         and native["artifact_reader_inverse"]["complete_original_source_inverse"] is True
         and native["artifact_reader_inverse"]["all_original_source_object_request_stream_tool_and_inode_predicates_preserved"] is True,
         "complete original artifact reader and every54-unit/55-process predicate")
    need(admission["functions"]==2831
         and admission["complete_parent_source_inverse"] is True
         and admission["complete_second_parent_source_inverse"] is True
         and admission["complete_common_ancestor_source_inverse"] is True,
         "independent full-source parent, second-parent and common-ancestor inverses")
    need(read(root/"build.json")==top_raw and gate.top_binding(root)==top_bound
         and artifact.bind(report.parent,"combined2831")==native
         and {str(ROOT/rel):pin(ROOT/rel) for rel in PINS}==reader_inputs,
         "every complete actual source, receipt and native artifact unchanged")
    objects={name:row for name,row in native["artifacts"].items() if name.endswith(".o")}
    need(len(objects)==54,"entire declared cold object population")
    return dict(schema="heptatorch.typed-view2831.native96-complete-build-binding.v1",
        functions=2831,units=54,native_processes=55,external_inputs=14,
        source_sha256=SOURCE,native_sha256=NATIVE,source_bytes=9255978,
        exact_full_artifact_reader=True,exact_source_reconstructed=True,
        independent_complete_parent_byte_inverse=True,
        independent_complete_second_parent_byte_inverse=True,
        independent_complete_common_ancestor_byte_inverse=True,
        component_numerical_qualification_transferred=False,objects=objects,
        top_binding=top_bound,native_binding=native,reader_source_inputs=reader_inputs,
        actual_complete_production_inputs=fixed_production,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)
def bind_build(report_path,binary):
    return bind(report_path,binary)
