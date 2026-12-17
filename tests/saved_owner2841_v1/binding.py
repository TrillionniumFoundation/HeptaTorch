"""Bind one fixed native2841 complete cold build before and after original Saved4."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PROFILE = dict(functions=2841, units=54, prefix="hiamultizero2841",
    source="eefc98e9d91675263e9a93cf74a26a0fca84145736d99ef71dc9a2230914470d",
    native="9ae89790f55ef90a53268d90bcaa400c4a7a950f818f977a1c611562298737ca",
    linker="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
BUILDER = "01acec973687d5696fa8a882ded3b5d1b22b7990c59263251373315bac7514d6"
COMPOSER = "f1e26d7e5b7636c72a95990cca594c23ce69feb3df45f35cdfa3fb9dba7a98ff"
PARENT = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
READER = "f91c93b10c2456c5d48a1d82a5aaa09617f0da1e92c9a3a4a0bbfd80d4c6b6a2"
COLD_PAIR = "4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"
PROTOCOL = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
CLIENT = "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
_ACTIVE = {}

def need(value, message):
    if not value:
        raise ValueError(message)

def read(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "whole ordinary input")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before,k)==getattr(after,k) for k in fields) and len(raw)==before.st_size,
         "input stable throughout complete read")
    return raw

def identity(path):
    raw = read(path)
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load(path, name):
    before = read(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(read(path)==before, "entire imported producer unchanged")
    return module

def save(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")

def census(root):
    result = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), "cold complete ordinary artifact tree")
        if path.is_file():
            result[str(path.relative_to(root))] = dict(**identity(path), mode=path.stat().st_mode & 0o7777)
    return result

def record(record, path):
    need(Path(record["path"]).resolve(strict=True)==Path(path).resolve(strict=True),
         "actual canonical recorded path")
    value = identity(path)
    need(value=={k:record[k] for k in ("bytes","sha256")}, "entire recorded input bytes")
    return value

def verify_build(build):
    build = Path(build).resolve(strict=True)
    before = census(build)
    top = json.loads(read(build / "build.json"))
    native = json.loads(read(build / "native/build.json"))
    need(top["schema"]=="heptatorch.multiple-zero2841.build.v1"
         and top["status"]=="PASS_COMPLETE_NATIVE_BUILD_ONLY"
         and top["functions"]==2841 and top["units"]==54 and top["native_processes"]==55,
         "complete exact native2841 population")
    need(top["all_inputs_unchanged"] is True and top["objects_reused"] is False
         and all(top[k] is False for k in ("native_executed","Torch_executed","runtime_qualified",
             "component_numerical_qualification_transferred","full_pytorch_rewrite_complete")),
         "finite original build-only scope")
    for role, path in (("source",build/"aggregate.hepta"),("native",build/"native/heptatorch"),
                       ("native_build",build/"native/build.json"),("source_admission",build/"source-admission.json")):
        record(top[role],path)
    need(identity(build/"aggregate.hepta")==dict(bytes=9283804,sha256=PROFILE["source"])
         and identity(build/"native/heptatorch")==dict(bytes=10702848,sha256=PROFILE["native"]),
         "fixed complete source and actual ELF")
    parent=Path(top["parent"]["path"]).resolve(strict=True)
    builder=Path(top["builder"]["path"]).resolve(strict=True)
    composer_path=Path(top["composer"]["path"]).resolve(strict=True)
    need(record(top["parent"],parent)==dict(bytes=9255978,sha256=PARENT)
         and record(top["builder"],builder)==dict(bytes=8552,sha256=BUILDER)
         and record(top["composer"],composer_path)==dict(bytes=10354,sha256=COMPOSER),
         "fixed whole ancestor and actual producers")
    composer=load(composer_path,"saved4_actual_2841_composer")
    combined,admission=composer.compose(parent)
    need(combined==read(build/"aggregate.hepta")==read(build/"composed/aggregate.hepta")
         and admission==json.loads(read(build/"source-admission.json"))
         and read(build/"source-admission.json")==read(build/"composed/source-admission.json"),
         "complete parent/source recomposition and original source proof")
    need(admission["functions"]==2841 and admission["parent_functions"]==2831
         and admission["complete_parent_source_inverse"] is True
         and admission["complete_top_level_non_function_bytes_unchanged"] is True
         and admission["complete_original_finish_and_Owner_collectors_unchanged"] is True
         and admission["unchanged_original_single_axis_routes"] is True
         and admission["unchanged_original_sum_kernels"] is True
         and admission["changed_functions"]==["tvjp216_tensor"]
         and len(admission["added_functions"])==10,
         "entire actual2841 production source inverse and unchanged original collectors")
    basis_path=HERE/"basis2831/binding.py"
    need(identity(basis_path)["sha256"]=="eadb38da6aaa3c2fbea5aad1b917f6a616d75ad87c22c13baadd532421988a86",
         "whole original strict2831 parent cold reader")
    basis=load(basis_path,"saved4_complete_unchanged2831_parent_reader")
    parent_build=basis.verify_build(parent.parent)
    need(parent_build["profile"]["source"]==PARENT
         and parent_build["source_admission"]["complete_parent_source_inverse"] is True
         and parent_build["source_admission"]["complete_second_parent_source_inverse"] is True
         and parent_build["source_admission"]["complete_common_ancestor_source_inverse"] is True
         and parent_build["all_cold_inputs_unchanged"] is True,
         "whole original2831 cold build and both complete parent source inverses retained")
    bodies={match[1].decode():match[0] for match in re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n",combined,re.M|re.S)}
    need(len(bodies)==2841,"complete unique current HIA function population")
    roles=("to_view_root_retain","to_view_base_node","to_view_base_release","to_view_audit",
           "publish_tensor","retained_publish_original","binary_saved_command","saved_create",
           "saved_public_release","tensor_row_release")
    production_functions={name:dict(bytes=len(bodies[name]),sha256=hashlib.sha256(bodies[name]).hexdigest()) for name in roles}
    support=Path(top["support_root"]).resolve(strict=True)
    compiler=Path(top["tools"]["compiler"]["path"]).resolve(strict=True)
    linker=Path(top["tools"]["linker_image16"]["path"]).resolve(strict=True)
    need(record(top["tools"]["compiler"],compiler)["sha256"]=="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
         and record(top["tools"]["linker_image16"],linker)["sha256"]==PROFILE["linker"],
         "entire original compiler and image16 linker")
    partitioner=support/"tools/current_runtime/integrated_is_set_to1317_v1"
    portable=support/"tools/current_runtime/linker_image16_v1/portable.py"
    expected_inputs=[composer_path,builder,parent,compiler,linker,
        partitioner/"partition_portable.py",partitioner/"build_portable.py",partitioner/"rng03.hepta",
        partitioner/"owners.hepta",portable,support/"tools/current_runtime/linker_image16_v1/native-lock.json",
        support/"tools/current_runtime/linker_input32_v1/portable.py",support/"tools/stack_budget/inspect_stack.py",
        composer_path.parent/"basis-source-checker.py",composer_path.parent/"kernels.hepta"]
    need(identity(composer_path.parent/"kernels.hepta")==dict(bytes=15438,sha256="ea79ab9dc2f127f5c019261adf916580c3e6e4a3ee21b9889b4d684256e67225"),
         "entire original multiple-zero numerical producer input")
    declared=json.loads(read(build/"inputs-before.json"))
    actual={str(p):identity(p) for p in expected_inputs}
    need(declared==json.loads(read(build/"inputs-after.json"))==actual,
         "all fifteen actual outer inputs complete before and after")
    rows=top["processes"]
    need(len(rows)==3, "all original outer processes")
    python=rows[0]["argv"][0]
    flags=[python,"-I","-S","-B"]
    stages=[
        ("compose",1200,[*flags,str(composer_path),"--parent",str(parent),"--output",str(build/"composed")]),
        ("partition",1200,[*flags,str(partitioner/"partition_portable.py"),"--runtime",str(build/"aggregate.hepta"),
            "--rng",str(partitioner/"rng03.hepta"),"--owners",str(partitioner/"owners.hepta"),
            "--name","multiple-zero2841-v1","--prefix",PROFILE["prefix"],"--output",str(build/"partition")]),
        ("cold-native",1800,[*flags,str(portable),"--manifest",str(build/"partition/manifest.json"),
            "--source-root",str(build/"partition"),"--compiler",str(compiler),"--linker",str(linker),
            "--output",str(build/"native")]),
    ]
    outer={}
    for (name,timeout,argv),terminal in zip(stages,rows):
        directory=build/"processes"/name
        need(json.loads(read(directory/"terminal.json"))==terminal
             and terminal["argv"]==argv and terminal["exit_code"]==0 and terminal["pid"]>0
             and terminal["timed_out"] is False and terminal["stdout_EOF"] is True
             and terminal["stderr_EOF"] is True,"original complete successful outer child")
        need(json.loads(read(directory/"request.json"))==dict(argv=argv,cwd=str(builder.parent.parents[2]),timeout_seconds=timeout),
             "exact original isolated process request")
        for stream in ("stdout","stderr"):
            need(identity(directory/stream)==terminal[stream],"every original whole process stream")
        need(terminal["stderr"]["bytes"]==0,"clean original outer stderr")
        outer[name]={f:identity(directory/f) for f in ("request.json","terminal.json","stdout","stderr")}
    repo=HERE/"reader-repository"
    reader_path=repo/"tools/current_runtime/linker_image16_v1/application_reader.py"
    original=repo/"tests/native_extensions_v3/cold_pair.py"
    need(identity(reader_path)["sha256"]==READER and identity(original)["sha256"]==COLD_PAIR,
         "whole unchanged original complete artifact readers")
    reader=load(reader_path,"saved4_full_original_54unit_artifact_reader")
    reader.PROFILES["saved4_native2841"]=dict(PROFILE)
    proof=reader.bind(build/"native","saved4_native2841")
    need(native["units_planned"]==54 and len(native["processes"])==55
         and len([p for p in proof["artifacts"] if p.endswith(".o")])==54,
         "all fifty-four actual native objects and fifty-five processes")
    upstream_path=HERE/"basis2841/binding.py"
    need(identity(upstream_path)["sha256"]=="16df97331226f3bbef1a4e5c31bbbcf3de206ddb51579c17fa29be284c3ff03c",
         "whole original independent2841 cold reader")
    upstream=load(upstream_path,"saved4_whole_independent2841_cold_reader")
    upstream_proof=upstream.bind(build/"build.json",build/"native/heptatorch",
                                parent_source=parent,artifact_reader=reader_path)
    need(upstream_proof["status"]=="PASS_COMPLETE_MULTIPLE_ZERO2841_BUILD_BINDING"
         and upstream_proof["source_sha256"]==PROFILE["source"]
         and upstream_proof["native_sha256"]==PROFILE["native"]
         and upstream_proof["original_inputs"]==actual,
         "independent complete15-input reader agrees on every actual cold input")
    after=census(build)
    need(after==before and actual=={str(p):identity(p) for p in expected_inputs},
         "complete original cold tree and fifteen external inputs unchanged")
    return dict(profile=PROFILE,cold_root=str(build),cold_census=before,
        original_artifact_reader=proof,source_admission=admission,outer_processes=outer,
        complete_actual_Saved_and_ViewInfo_HIA_functions=production_functions,
        actual_external_inputs=actual,all_cold_inputs_unchanged=True,
        source_recomposed_exactly=True,complete_original_artifact_reader=True,
        parent2831_complete_build=parent_build,independent2841_complete_build=upstream_proof,
        numerical_qualification_transferred=False)

def load_complete(custody,build,protocol,reference,expected_source,expected_image):
    build=Path(build).resolve(strict=True);protocol=Path(protocol).resolve(strict=True)
    need(reference is None and expected_source==PROFILE["source"] and expected_image==PROFILE["native"],
         "explicit finite native2841 Saved4 target, no historical reference transfer")
    before=verify_build(build)
    save(custody.output/"complete-build-before.json",before)
    paths=list(sorted(p for p in HERE.rglob("*") if p.is_file()))
    inverse=json.loads(read(HERE/"source-inverse.json"))
    paths += [Path(row["path"]) for row in inverse["originals"].values()]
    paths += [build/p for p in before["cold_census"]]
    paths += [Path(p) for p in before["actual_external_inputs"]]
    parent=before["parent2831_complete_build"]
    paths += [Path(parent["cold_root"])/p for p in parent["cold_census"]]
    paths += [Path(p) for p in parent["actual_external_inputs"]]
    paths += [Path(p) for p in json.loads(read(build/"native/build.json"))["inputs"]]
    paths += [protocol,protocol.with_name("owner_client.py")]
    for path in dict.fromkeys(paths):
        custody.bind(path)
    custody.bind(protocol,PROTOCOL,"wire/protocol.py")
    custody.bind(protocol.with_name("owner_client.py"),CLIENT,"wire/owner_client.py")
    _ACTIVE[id(custody)]=dict(build=build,before=before)
    wire=load(protocol,"saved4_unchanged_original_wire")
    return wire,build/"native/heptatorch",json.loads(read(build/"build.json")),None

def finish_complete(custody):
    state=_ACTIVE.pop(id(custody))
    after=verify_build(state["build"])
    need(after==state["before"],"every complete actual cold artifact/source/process before and after Saved4")
    save(custody.output/"complete-build-after.json",after)
