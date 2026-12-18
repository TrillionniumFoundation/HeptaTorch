"""Read every actual2934 artifact and complete2929/2925/2912/2904/2895 source inverses; native identity observed from this new cold build."""
import hashlib
import importlib.util
import json
from pathlib import Path

SOURCE="3a335691e9d4cf84b42cd9817fb0564d2cd1b38e16a7882cd126f21a9fe2f80b"
SOURCE_BYTES=9706126
NATIVE_BYTES=11116544
UNITS=55
NATIVE_PROCESSES=56
NATIVE="1e477a19ae7a4b183081e97b2325af12518c7392430403117820226b9f8ceda7"
PARENT="b22d6d47de1fbf8118c0a528d2cca87d45c5653567a37aa227332754b99193e5"
COMPOSER="412dc62bdcafa0658f8e661b0c8c3dc4d84b799b88a7866a5c9e5a6c8b4f574b"
BUILDER="06b1689a65d1ec41ba2c45a100c248c61eed2844ef26fbc25a23ac531117f461"
KERNELS="dea3b3e08c73a7c37a2cc0a9caef82ef143492ae39e2880666c79d77c04c5974"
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
         and top["schema"]=="heptatorch.bf16-accum-layout2934.build.v1"
         and top["functions"]==2934 and top["units"]==UNITS and top["native_processes"]==NATIVE_PROCESSES,
         "complete fixed actual2934 cold identity")
    need(binary==root/"native/heptatorch" and pin(binary)==dict(bytes=NATIVE_BYTES,sha256=NATIVE)
         and pin(root/"aggregate.hepta")==dict(bytes=SOURCE_BYTES,sha256=SOURCE),
         "entire exact source and actual ELF")
    for name in ["source","native","native_build","source_admission","builder","composer","parent"]:
        item=top[name]
        need(pin(item["path"])=={k:item[k] for k in ["bytes","sha256"]},
             "whole recorded outer file: "+name)
    need(top["parent"]["sha256"]==PARENT and top["parent"]["bytes"]==9679306,
         "whole exact frozen2929 parent")
    if parent_source is not None:
        need(pin(parent_source)=={k:top["parent"][k] for k in ["bytes","sha256"]},
             "complete separately supplied parent identity")
    producer=Path(top["composer"]["path"]).parent
    support=Path(top["support_root"])
    partition=support/"tools/current_runtime/integrated_is_set_to1317_v1"
    expected=[
        producer/"compose.py",producer/"basis-source-checker.py",producer/"kernels.hepta",producer/"generate.py",producer/"basis-parent-composer.py",
        Path(top["builder"]["path"]),Path(top["parent"]["path"]),
        Path(top["tools"]["compiler"]["path"]),Path(top["tools"]["linker_image16"]["path"]),
        partition/"partition_portable.py",partition/"build_portable.py",
        partition/"rng03.hepta",partition/"owners.hepta",
        support/"tools/current_runtime/linker_image16_v1/portable.py",
        support/"tools/current_runtime/linker_image16_v1/native-lock.json",
        support/"tools/current_runtime/linker_input32_v1/portable.py",
        support/"tools/stack_budget/inspect_stack.py"]
    original=json.loads((root/"inputs-before.json").read_bytes())
    need(len(original)==17 and set(original)=={str(p.resolve(strict=True)) for p in expected}
         and original==json.loads((root/"inputs-after.json").read_bytes())
         and {p:pin(p) for p in original}==original,
         "all seventeen complete build inputs before and after")
    for path,digest in [(producer/"compose.py",COMPOSER),(Path(top["builder"]["path"]),BUILDER),
                        (producer/"kernels.hepta",KERNELS),
                        (producer/"generate.py","8f9e5d14d01d55a68fcc610d09a6684351499bab4e180c44953dba09dab2440b"),
                        (producer/"basis-parent-composer.py","faa83ec90d0aba353cf3d41ec0e4daa543ad43b2e69adfa2b14179da09a5c749"),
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
    reader=load(reader_path,"gradlayout2934_original_complete_artifact_reader")
    reader.PROFILES["gradlayout2934"]=dict(functions=2934,units=UNITS,prefix="hiagradlayout2934",
        source=SOURCE,native=NATIVE,linker=LINKER)
    native=reader.bind(root/"native","gradlayout2934")
    composer=load(producer/"compose.py","gradlayout2934_complete_parent_source_inverse")
    rebuilt,admission=composer.compose(Path(top["parent"]["path"]))
    saved=json.loads((root/"source-admission.json").read_bytes())
    need(rebuilt==(root/"aggregate.hepta").read_bytes() and admission==saved
         and (root/"composed/source-admission.json").read_bytes()==(root/"source-admission.json").read_bytes(),
         "complete independently reconstructed aggregate and every saved admission field")
    need(admission["status"]=="PASS_COMPLETE_2929_2925_2912_2904_2895_SOURCE_INVERSES_ONLY"
         and admission["complete_parent_byte_inverse"] is True
         and admission["complete2925_byte_inverse"] is True
         and admission["output_identity_frozen"] is True
         and admission["complete2912_byte_inverse"] is True
         and admission["complete2904_byte_inverse"] is True
         and admission["complete2895_byte_inverse"] is True
         and admission["changed_functions"]==["typedclone2711_backward","typed_autograd217_backward"]
         and admission["added_functions"]==["accumlayout2929_canonical_extent","accumlayout2929_fill","accumlayout2929_accumulate","accumlayout2929_previous_clone_backward","accumlayout2929_previous_view_backward"],
         "all entire original2929,2925,2912,2904,2895 source inverses and exact modification population")
    need(before==census(root) and {p:pin(p) for p in original}==original,
         "every cold artifact and original input unchanged through full bind")
    return dict(status="PASS_COMPLETE_BF16_ACCUM_LAYOUT2934_BUILD_BINDING",
        functions=2934,source_sha256=SOURCE,native_sha256=NATIVE,objects=UNITS,
        native_processes=NATIVE_PROCESSES,exact_full_artifact_reader=True,
        exact_source_reconstructed=True,independent_complete_parent_byte_inverse=True,
        independent_complete_2925_ancestor_byte_inverse=True,
        independent_complete_2912_ancestor_byte_inverse=True,
        independent_complete_2904_ancestor_byte_inverse=True,
        independent_complete_2895_ancestor_byte_inverse=True,
        complete_outer_build=dict(inputs=17,processes=3,all_three_outer_processes_read_completely=True),
        native_artifact_binding=native,source_admission=admission,original_inputs=original,
        original_outer_processes=top["processes"],cold_census=before,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)

