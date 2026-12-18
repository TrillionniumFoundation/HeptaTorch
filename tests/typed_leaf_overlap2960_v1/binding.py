"""Read every actual2960 artifact, its complete2954 inverse, and the entire unchanged physical2954 parent and ancestor binding."""
import hashlib
import importlib.util
import json
from pathlib import Path

SOURCE="2215f496575c2779cba9fd7831c769d68aa5daf392435ddf2d85fb217b6036f6"
SOURCE_BYTES=9798409
NATIVE_BYTES=11206656
UNITS=56
NATIVE_PROCESSES=57
NATIVE="36935b01bd0f7553a86e73e31c610e7d5ea789062d6af9815d243469af87f0fa"
PARENT="9ef8ba587d086047a2a94da125583b330bae302787539e87078e04d953fc257e"
COMPOSER="81d50900719972f08ec15f7b4a628ffc63a09bd90756a7a1292058609dd3adea"
BUILDER="33c6dc19e9270139c34c15010c2b9718bd73b53dd8d2cbb0c034140b9c317369"
KERNELS="1299449b6a545c0aee5be46bcf006001e7905387f9c81e0cb4e7fa50e57c0d7a"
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


def same(left,right):
    return json.dumps(left,sort_keys=True,separators=(",",":"),allow_nan=False)==json.dumps(right,sort_keys=True,separators=(",",":"),allow_nan=False)


def bind(report_path,binary,parent_source=None,artifact_reader=None):
    report_path=Path(report_path).resolve(strict=True)
    binary=Path(binary).resolve(strict=True)
    root=report_path.parent if report_path.parent.name!="native" else report_path.parent.parent
    before=census(root)
    top=json.loads((root/"build.json").read_bytes())
    need(top["status"]=="PASS_COMPLETE_NATIVE_BUILD_ONLY"
         and top["schema"]=="heptatorch.typed-leaf-overlap2960.build.v1"
         and top["functions"]==2960 and top["units"]==UNITS and top["native_processes"]==NATIVE_PROCESSES,
         "complete fixed actual2960 cold identity")
    need(binary==root/"native/heptatorch" and pin(binary)==dict(bytes=NATIVE_BYTES,sha256=NATIVE)
         and pin(root/"aggregate.hepta")==dict(bytes=SOURCE_BYTES,sha256=SOURCE),
         "entire exact source and actual ELF")
    for name in ["source","native","native_build","source_admission","builder","composer","parent","parent_reader","parent_binding_before","parent_binding_after"]:
        item=top[name]
        need(pin(item["path"])=={k:item[k] for k in ["bytes","sha256"]},
             "whole recorded outer file: "+name)
    need(top["parent"]["sha256"]==PARENT and top["parent"]["bytes"]==9773569,
         "whole exact frozen2954 parent")
    if parent_source is not None:
        need(pin(parent_source)=={k:top["parent"][k] for k in ["bytes","sha256"]},
             "complete separately supplied parent identity")
    producer=Path(top["composer"]["path"]).parent
    support=Path(top["support_root"])
    partition=support/"tools/current_runtime/integrated_is_set_to1317_v1"
    expected=[
        producer/"compose.py",producer/"kernels.hepta",producer/"basis-full-parser.py",
        producer/"basis-source-checker.py",producer/"basis-parent-build.py",Path(top["builder"]["path"]),
        Path(top["parent"]["path"]),Path(top["parent_reader"]["path"]),
        Path(top["tools"]["compiler"]["path"]),Path(top["tools"]["linker_image16"]["path"]),
        partition/"partition_portable.py",partition/"build_portable.py",partition/"rng03.hepta",partition/"owners.hepta",
        support/"tools/current_runtime/linker_image16_v1/portable.py",
        support/"tools/current_runtime/linker_image16_v1/native-lock.json",
        support/"tools/current_runtime/linker_input32_v1/portable.py",support/"tools/stack_budget/inspect_stack.py"]
    original=json.loads((root/"inputs-before.json").read_bytes())
    need(len(original)==18 and set(original)=={str(p.resolve(strict=True)) for p in expected}
         and original==json.loads((root/"inputs-after.json").read_bytes())
         and {p:pin(p) for p in original}==original,
         "all eighteen current inputs and complete separately bound parent inputs")
    for path,digest in [(producer/"compose.py",COMPOSER),(Path(top["builder"]["path"]),BUILDER),
                        (producer/"kernels.hepta",KERNELS),
                        (producer/"basis-full-parser.py","6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"),
                        (producer/"basis-source-checker.py","9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"),
                        (producer/"basis-parent-build.py","b4bc14d2c1c49cae489c8b5cb1257d385cbbb150a97fe9c064575939ffcbe8e6"),
                        (Path(top["parent_reader"]["path"]),"c26b32ee27d3c4856b2e9ed967610157fe7d70277a9e3b73797ef965b10f0e54"),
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
    reader=load(reader_path,"leafoverlap2960_original_complete_artifact_reader")
    reader.PROFILES["leafoverlap2960"]=dict(functions=2960,units=UNITS,prefix="hiaoverlap2960",
        source=SOURCE,native=NATIVE,linker=LINKER)
    native=reader.bind(root/"native","leafoverlap2960")
    composer=load(producer/"compose.py","leafoverlap2960_complete_parent_source_inverse")
    rebuilt,admission=composer.compose(Path(top["parent"]["path"]))
    saved=json.loads((root/"source-admission.json").read_bytes())
    parent_reader=load(Path(top["parent_reader"]["path"]),"overlap2960_whole_original2954_reader")
    parent_root=Path(top["parent"]["path"]).parent
    parent_proof=parent_reader.bind(parent_root/"build.json",parent_root/"native/heptatorch")
    parent_before=json.loads((root/"parent-binding-before.json").read_bytes())
    parent_after=json.loads((root/"parent-binding-after.json").read_bytes())
    need(top["complete_original_parent_binding_unchanged"] is True
         and parent_proof["status"]=="PASS_COMPLETE_TYPED_LEAF_OVERLAP2954_BUILD_BINDING"
         and parent_proof["functions"]==2954 and parent_proof["source_sha256"]==PARENT
         and parent_proof["exact_full_artifact_reader"] is True
         and parent_proof["exact_source_reconstructed"] is True
         and parent_proof["independent_complete_parent_byte_inverse"] is True
         and all(parent_proof["independent_complete_"+str(n)+"_ancestor_byte_inverse"] is True for n in (2939,2937,2934,2929,2925,2912,2904,2895))
         and same(parent_proof,parent_before) and same(parent_proof,parent_after),
         "whole original physical2954 and every old source ancestor proof, exact JSON scalar types")
    need(rebuilt==(root/"aggregate.hepta").read_bytes() and admission==saved
         and (root/"composed/source-admission.json").read_bytes()==(root/"source-admission.json").read_bytes(),
         "complete independently reconstructed aggregate and every saved admission field")
    need(admission["status"]=="PASS_COMPLETE_2954_BYTE_INVERSE_AND_ALL2960_SOURCE_ONLY"
         and admission["complete_parent_byte_inverse"] is True and admission["complete2954_byte_inverse"] is True
         and admission["original_complete_top_level_parser_functions"]==2960
         and admission["all_functions_ssa_and_call_arity_checked"] is True
         and admission["complete_call_graph_acyclic"] is True and admission["output_identity_frozen"] is True
         and admission["changed_parent_functions"]==list(composer.CHANGED)
         and admission["added_functions"]==sorted([*composer.HELPERS,*("leafbounds2960_old_"+n for n in composer.CHANGED)]),
         "entire new2954 source inverse and exact modification population")
    final_parent_proof=parent_reader.bind(parent_root/"build.json",parent_root/"native/heptatorch")
    need(same(final_parent_proof,parent_proof),"complete parent artifact population and inputs unchanged through current full bind")
    need(before==census(root) and {p:pin(p) for p in original}==original,
         "every cold artifact and original input unchanged through full bind")
    return dict(status="PASS_COMPLETE_TYPED_LEAF_OVERLAP2960_BUILD_BINDING",
        functions=2960,source_sha256=SOURCE,native_sha256=NATIVE,objects=UNITS,
        native_processes=NATIVE_PROCESSES,exact_full_artifact_reader=True,
        exact_source_reconstructed=True,independent_complete_parent_byte_inverse=True,
        independent_complete_2954_ancestor_byte_inverse=True,
        independent_complete_2939_ancestor_byte_inverse=True,
        independent_complete_2937_ancestor_byte_inverse=True,
        independent_complete_2934_ancestor_byte_inverse=True,
        independent_complete_2929_ancestor_byte_inverse=True,
        independent_complete_2925_ancestor_byte_inverse=True,
        independent_complete_2912_ancestor_byte_inverse=True,
        independent_complete_2904_ancestor_byte_inverse=True,
        independent_complete_2895_ancestor_byte_inverse=True,
        complete_outer_build=dict(inputs=18,processes=3,all_three_outer_processes_read_completely=True),
        complete_original_parent_binding=parent_proof,
        native_artifact_binding=native,source_admission=admission,original_inputs=original,
        original_outer_processes=top["processes"],cold_census=before,
        runtime_qualified=False,full_pytorch_rewrite_complete=False)

