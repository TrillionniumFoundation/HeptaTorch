"""Read every actual hole2895 artifact and reconstruct the complete exact2894 parent."""
import hashlib
import importlib.util
import json
from pathlib import Path

SOURCE="c4a4c4b8b57539508907ed06f6470fdb062c9f736bca6765bc9a621947bfc556"
NATIVE="c61f6d7e965588d22e46f5ed20941fccdfda6f651daee64b482bf69ee55eecdc"
PARENT="757e56cd113ddeca31867b8d7380e5e518a00909915476e56298570fe72170e5"
COMPOSER="f32240776d55dba0ec38d8b1fc2ed3bee19ce74b5677cf9189e27cf336dfc8ab"
BUILDER="00a6d76c48c26e0340a68fe7f7eb9ed632b360d0209e8dcb77d986ecc696c1dd"
KERNELS="5088a203fa35831a4cf477cb546df3ccf5a48bc7ea8ee984798c17bf6cf6c405"
READER_SHA="f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2"
READER=Path(__file__).resolve().parents[2]/"tools/current_runtime/linker_image16_v1/application_reader.py"
COMPILER="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"


def need(value,message):
    if not value:
        raise AssertionError(message)


def pin(path):
    path=Path(path)
    with path.open("rb") as stream:
        return dict(bytes=path.stat().st_size,sha256=hashlib.file_digest(stream,"sha256").hexdigest())


def load(path,name):
    raw=Path(path).read_bytes()
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(Path(path).read_bytes()==raw,"whole imported reader/composer unchanged")
    return module


def census(root):
    return {str(p.relative_to(root)):dict(**pin(p),mode=p.stat().st_mode&0o7777)
            for p in sorted(root.rglob("*")) if p.is_file()}


def bind(report_path,binary,parent_source=None,artifact_reader=None):
    report_path=Path(report_path).resolve(strict=True)
    binary=Path(binary).resolve(strict=True)
    root=report_path.parent if report_path.parent.name!="native" else report_path.parent.parent
    before=census(root)
    top=json.loads((root/"build.json").read_bytes())
    need(top["status"]=="PASS_COMPLETE_NATIVE_BUILD_ONLY"
         and top["schema"]=="heptatorch.typed-leaf-hole2895.build.v1"
         and top["functions"]==2895 and top["units"]==55 and top["native_processes"]==56,
         "complete fixed actual2895 cold identity")
    need(binary==root/"native/heptatorch" and pin(binary)==dict(bytes=10891264,sha256=NATIVE)
         and pin(root/"aggregate.hepta")==dict(bytes=9470918,sha256=SOURCE),
         "entire exact source and actual ELF")
    for name in ["source","native","native_build","source_admission","builder","composer","parent"]:
        item=top[name]
        need(pin(item["path"])=={k:item[k] for k in ["bytes","sha256"]},
             "whole recorded outer file: "+name)
    need(top["parent"]["sha256"]==PARENT and top["parent"]["bytes"]==9461791,
         "whole exact frozen2894 parent")
    if parent_source is not None:
        need(pin(parent_source)=={k:top["parent"][k] for k in ["bytes","sha256"]},
             "complete separately supplied parent identity")
    producer=Path(top["composer"]["path"]).parent
    support=Path(top["support_root"])
    partition=support/"tools/current_runtime/integrated_is_set_to1317_v1"
    expected=[
        producer/"compose.py",producer/"basis-source-checker.py",producer/"kernels.hepta",
        Path(top["builder"]["path"]),Path(top["parent"]["path"]),
        Path(top["tools"]["compiler"]["path"]),Path(top["tools"]["linker_image16"]["path"]),
        partition/"partition_portable.py",partition/"build_portable.py",
        partition/"rng03.hepta",partition/"owners.hepta",
        support/"tools/current_runtime/linker_image16_v1/portable.py",
        support/"tools/current_runtime/linker_image16_v1/native-lock.json",
        support/"tools/current_runtime/linker_input32_v1/portable.py",
        support/"tools/stack_budget/inspect_stack.py"]
    original=json.loads((root/"inputs-before.json").read_bytes())
    need(len(original)==15 and set(original)=={str(p.resolve(strict=True)) for p in expected}
         and original==json.loads((root/"inputs-after.json").read_bytes())
         and {p:pin(p) for p in original}==original,
         "all fifteen original complete build inputs before and after")
    for path,digest in [(producer/"compose.py",COMPOSER),(Path(top["builder"]["path"]),BUILDER),
                        (producer/"kernels.hepta",KERNELS),
                        (producer/"basis-source-checker.py","9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),
                        (Path(top["tools"]["compiler"]["path"]),COMPILER),
                        (Path(top["tools"]["linker_image16"]["path"]),LINKER)]:
        need(pin(path)["sha256"]==digest,"whole fixed producer/tool "+str(path))
    need(len(top["processes"])==3,"all three original outer processes")
    for i,stage in enumerate(["compose","partition","cold-native"]):
        directory=root/"processes"/stage
        request=json.loads((directory/"request.json").read_bytes())
        terminal=json.loads((directory/"terminal.json").read_bytes())
        need(terminal==top["processes"][i] and request["argv"]==terminal["argv"],
             "whole original outer request and terminal")
        need(terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"]
             and not terminal["timed_out"] and terminal["stderr"]["bytes"]==0,
             "every actual outer terminal successful")
        need(pin(directory/"stdout")==terminal["stdout"] and pin(directory/"stderr")==terminal["stderr"],
             "every original outer stdout and stderr byte")
    reader_path=Path(artifact_reader) if artifact_reader is not None else READER
    need(pin(reader_path)["sha256"]==READER_SHA,"whole exact original artifact reader adapter")
    reader=load(reader_path,"holeleaf2895_original_complete_artifact_reader")
    reader.PROFILES["holeleaf2895"]=dict(functions=2895,units=55,prefix="hialeafhole2895",
        source=SOURCE,native=NATIVE,linker=LINKER)
    native=reader.bind(root/"native","holeleaf2895")
    composer=load(producer/"compose.py","holeleaf2895_complete_parent_source_inverse")
    rebuilt,admission=composer.compose(Path(top["parent"]["path"]))
    saved=json.loads((root/"source-admission.json").read_bytes())
    need(rebuilt==(root/"aggregate.hepta").read_bytes() and admission==saved
         and (root/"composed/source-admission.json").read_bytes()==(root/"source-admission.json").read_bytes(),
         "complete independently reconstructed aggregate and every saved admission field")
    need(admission["status"]=="PASS_COMPLETE_ACTUAL2894_SOURCE_INVERSE_ONLY"
         and admission["complete_parent_source_inverse"] is True
         and admission["changed_functions"]==["leaflayout2849_scatter"]
         and admission["added_functions"]==["holeleaf2894_previous_scatter"],
         "entire original2894 source inverse and exact modification population")
    need(before==census(root) and {p:pin(p) for p in original}==original,
         "every cold artifact and original input unchanged through full bind")
    return dict(status="PASS_COMPLETE_TYPED_LEAF_HOLE2895_BUILD_BINDING",
        functions=2895,source_sha256=SOURCE,native_sha256=NATIVE,objects=55,
        native_processes=56,exact_full_artifact_reader=True,
        exact_source_reconstructed=True,independent_complete_parent_byte_inverse=True,
        complete_outer_build=dict(inputs=15,processes=3,all_three_outer_processes_read_completely=True),
        native_artifact_binding=native,source_admission=admission,original_inputs=original,
        original_outer_processes=top["processes"],cold_census=before,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)

