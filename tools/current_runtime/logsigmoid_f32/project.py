#!/usr/bin/env python3
"""Project native F32 LogSigmoid with saved buffer and complete incoming layout."""
import argparse
import importlib.util
import json
import re
from pathlib import Path
import subprocess
import stat
import sys

HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT="241bdef757c0a1c7785c841ec648190a4d8f779bbb18f13231c55051b71234dc"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BASE_PROJECT="e262028e3ad5aa888c46b46ad14f0db1dd425c0ac9725d5fde8558e58a173a11"
BASE_CONTRACT="e526e5bc88b2a5fdea35730d0358e73b4225a8a46d6c17b9ccd81f43039d12ce"
FUNCTIONS=1029
WIRE=65550
GRAPH=71
KERNELS=("forward.hepta","backward.hepta","words.hepta","incoming_layout.hepta","dispatch.hepta")
ALIASES=(("native_parameterized_elu_unary","logsigmoid_previous_parameterized_unary"),("partial_apply_node","logsigmoid_previous_apply_node"))
ADDED=("logsigmoid_previous_parameterized_unary","logsigmoid_previous_apply_node","native_f32_logsigmoid","native_f32_logsigmoid_backward","native_logsigmoid_buffer_word","native_logsigmoid_output_word","native_logsigmoid_backward_word","native_logsigmoid_incoming_axis_order","native_logsigmoid_incoming_layout")
CHANGED={"native_parameterized_elu_unary","partial_apply_node","record_body","to_original_incoming_describe","scalar_previous_incoming_mark_preserve_targets","gradient_direct"}
LOCAL=("project.py","source_controls.py","build_pair.py","seal.py","README.md","oracle-contract.json","cases.py","primary-source-pins.json","ownership-contract.json","build-driver-derivation.json","upstream/TensorFactories.cpp","upstream/ExpandUtils.cpp","upstream/Contiguity.h","upstream/TensorImpl.h")
HOOKS={
"gradient_direct":((b'  direct_edge:bool = bool.or(v11,softplus_or_previous)\n',b'  logsigmoid_direct_graph:u64 = const() {"value":71}\n  logsigmoid_direct_selected:bool = compare.eq(v6,logsigmoid_direct_graph)\n  logsigmoid_direct_or_previous:bool = bool.or(softplus_or_previous,logsigmoid_direct_selected)\n  direct_edge:bool = bool.or(v11,logsigmoid_direct_or_previous)\n'),),
"record_body":((b"  v378:u64 = select(softplus_or_previous,v377,v363)\n",b"  logsigmoid_graph:u64 = const() {\"value\":71}\n  logsigmoid_selected:bool = compare.eq(v357,logsigmoid_graph)\n  logsigmoid_or_previous:bool = bool.or(softplus_or_previous,logsigmoid_selected)\n  v378:u64 = select(logsigmoid_or_previous,v377,v363)\n"),(b"  v381:u64 = select(v380,v362,v364)\n",b"  logsigmoid_previous_save_b:u64 = select(v380,v362,v364)\n  v381:u64 = select(logsigmoid_selected,v377,logsigmoid_previous_save_b)\n"),),
"to_original_incoming_describe":((b"  elu_graph_operation:u64 = const() {\"value\":66}\n  softplus_elu_graph_match:bool = compare.eq(v11,elu_graph_operation)\n  softplus_layout_graph:u64 = const() {\"value\":70}\n  softplus_layout_selected:bool = compare.eq(v11,softplus_layout_graph)\n  elu_graph_match:bool = bool.or(softplus_elu_graph_match,softplus_layout_selected)\n  branch elu_graph_match elu_layout(v0,v1) elu_passthrough(v0,v1,v2,v3,v8,v11,v33)\n",b"  logsigmoid_graph_operation:u64 = const() {\"value\":71}\n  logsigmoid_graph_match:bool = compare.eq(v11,logsigmoid_graph_operation)\n  branch logsigmoid_graph_match logsigmoid_layout(v0,v1) logsigmoid_prior_route(v0,v1,v2,v3,v8,v11,v33)\nblock logsigmoid_layout(logsigmoid_s:mutbuf,logsigmoid_parent:u64)\n  logsigmoid_destination:u64 = const() {\"value\":3856}\n  logsigmoid_result:u64 = call(logsigmoid_s,logsigmoid_parent,logsigmoid_destination) {\"function\":\"native_logsigmoid_incoming_layout\"}\n  ret(logsigmoid_result)\nblock logsigmoid_prior_route(lgs:mutbuf,lgp:u64,lgt:u64,lgi:u64,lgd:u64,lgo:u64,lgr:bool)\n  elu_graph_operation:u64 = const() {\"value\":66}\n  softplus_elu_graph_match:bool = compare.eq(lgo,elu_graph_operation)\n  softplus_layout_graph:u64 = const() {\"value\":70}\n  softplus_layout_selected:bool = compare.eq(lgo,softplus_layout_graph)\n  elu_graph_match:bool = bool.or(softplus_elu_graph_match,softplus_layout_selected)\n  branch elu_graph_match elu_layout(lgs,lgp) elu_passthrough(lgs,lgp,lgt,lgi,lgd,lgo,lgr)\n"),),
"scalar_previous_incoming_mark_preserve_targets":((b"  v63:bool = bool.or(elu_preserve_previous,softplus_preserve_or_elu)\n",b"  logsigmoid_preserve_previous:bool = bool.or(elu_preserve_previous,softplus_preserve_or_elu)\n  logsigmoid_preserve_graph:u64 = const() {\"value\":71}\n  logsigmoid_preserve_selected:bool = compare.eq(v61,logsigmoid_preserve_graph)\n  v63:bool = bool.or(logsigmoid_preserve_previous,logsigmoid_preserve_selected)\n"),)
}
LIFECYCLE={
  "descriptor": "6d099df3c6e89788479ba289c0e252dc663a2e5f0efab1a2bdd25612c906772e",
  "saved_create": "e8e4894dc542979155e18bbf002015c9c11f5d2baf47a5f7f93ebf086161a3c0",
  "saved_release": "e2be363cfe70e44786855b9cc17d5b79c72a3e626f482490920b51e2f22194df",
  "graph_saved_check": "7b1628c3a4f9ed697663f5f3f95af73d239f5619ce82abd3eed81fbd5ddbf2af",
  "node_retain": "f68a352fe796f8790a74e60d9ee95ef23cb235286d6933d4b1ed050d93f73e38",
  "node_release": "e20100692a377aaf90beb95264fcdf1ec6483ed5322562558d9d2013fa9e132e",
  "graph_parent_at": "d2ed07f97ee48e714eca3c05c51760953a5fd5dd466e75671ef018229cfd6efa",
  "graph_edge_enabled": "ea5090289dc8f0cab758b5408be62faa94a62312ee08ecf721c8a5afb901b2b1",
  "gradient_parent_count": "a320a98f12baa9b41dab1413c4c46a83542fd4e8690e1047eaf6ae5ea78fc961",
  "gradient_parent_at": "1fe4e030a517a017f1f642c4bbbcc18ca2f9cdfab32c568ba1b9c7e1ebd16db3",
  "release_backward_saved_body": "3c22140585252376ab2ff2a5962e3b9934dbab394b9fd82c054b9faa4b52dccd",
  "dtype_original_graph_node_release": "27e38365f1384ebb3bbcddf337bf6d654644c8cccff0b6eb10561ca5f3641612",
  "graph_release_edge": "a684a9097103e000ccca364dff89f84fda2235ea3b457dbd56372ccfecb74ba4",
  "graph_collect_since": "0ce7ac90003ece9dc86a1c3ac92fa14be860c3760740618281952fa66367acde",
  "finish_command": "dcd20e76ed0473860d8e5c13b89ed071fc788666c29637fa0b9212a3e5d5ebe7",
  "incoming_dense": "262aa105940c3932157129139d7270cd6c5363c8950964189680d9fb0e2fc1fc"
}


def sha(raw):
    import hashlib
    return hashlib.sha256(raw).hexdigest()


def need(value,message):
    if not value:raise ValueError(message)


def base():
    path=RUNTIME/"softplus_cpu_f32/project.py"
    raw=path.read_bytes()
    need(sha(raw)==BASE_PROJECT,"entire fixed1020 projector")
    spec=importlib.util.spec_from_file_location("logsigmoid_fixed1020",path)
    value=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=value
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    value.read(path,BASE_PROJECT)
    value.read(path.with_name("source-contract.json"),BASE_CONTRACT)
    return value


def read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "canonical single-link complete input: " + str(path))
    raw = path.read_bytes()
    after = path.lstat()
    key = lambda row:(row.st_dev, row.st_ino, row.st_mode, row.st_size, row.st_mtime_ns, row.st_ctime_ns)
    need(key(before) == key(after), "input unchanged during complete read")
    need(expected is None or sha(raw) == expected, "entire source SHA256: " + str(path))
    return raw


def bodies(raw,aggregate=True):
    return base().bodies(raw,aggregate=aggregate)


def contract():
    need(__debug__ and not sys.flags.optimize,"all source assertions enabled")
    c=json.loads(read(HERE/"source-contract.json"))
    need(c["schema"]=="heptatorch.logsigmoid-f32.source-contract.v1"
         and c["parent_source_sha256"]==PARENT and c["parent_functions"]==1020
         and c["functions"]==FUNCTIONS and c["changed_functions"]==sorted(CHANGED)
         and c["added_functions"]==list(ADDED) and set(c["kernel_files"])==set(KERNELS)
         and set(c["local_inputs"])==set(LOCAL)
         and c["operation"]==dict(command=3,wire=WIRE,graph=GRAPH),
         "exact complete LogSigmoid successor contract")
    return c


def kernel_bytes():
    c=contract()
    return b"".join(read(HERE/name,c["kernel_files"][name]) for name in KERNELS)


def verify_driver_derivation(watched):
    original_path=RUNTIME/"softplus_cpu_f32/build_pair.py"
    current_path=HERE/"build_pair.py"
    original=watched[original_path]
    current=watched[current_path]
    record=json.loads(watched[HERE/"build-driver-derivation.json"])
    expected=[{"before":"softplus_cpu1020_cold_projection","after":"logsigmoid1029_cold_projection","count":1},{"before":"projection[\"functions\"]==1020","after":"projection[\"functions\"]==1029","count":1},{"before":"softplus_cpu1020_original_build_admission","after":"logsigmoid1029_original_build_admission","count":1},{"before":"built[\"functions\"]==built[\"complete_core_bodies_matched\"]==1020","after":"built[\"functions\"]==built[\"complete_core_bodies_matched\"]==1029","count":1},{"before":"heptatorch.softplus-cpu-f32.two-cold.v1","after":"heptatorch.logsigmoid-f32.two-cold.v1","count":1},{"before":"native_sha256=builds[0][\"native_sha256\"],functions=1020","after":"native_sha256=builds[0][\"native_sha256\"],functions=1029","count":1}]
    need(record["schema"]=="heptatorch.logsigmoid-f32.build-driver-derivation.v1"
         and record["parent_path"]=="tools/current_runtime/softplus_cpu_f32/build_pair.py"
         and record["parent_sha256"]=="48c60f36471acac16d8aca4c29863d529cefbd491f4367bb097fc078085db53d"
         and sha(original)==record["parent_sha256"] and sha(current)==record["derived_sha256"]
         and record["transforms"]==expected and record["whole_file_inverse"] is True,
         "fixed complete original two-cold driver and exact permitted derivation")
    forward=original
    for row in expected:
        before,after=row["before"].encode(),row["after"].encode()
        need(forward.count(before)==row["count"],"one declared driver substitution")
        forward=forward.replace(before,after)
    inverse=current
    for row in reversed(expected):
        before,after=row["before"].encode(),row["after"].encode()
        need(inverse.count(after)==row["count"],"one exact inverse driver substitution")
        inverse=inverse.replace(after,before)
    need(forward==current and inverse==original,"whole driver inverse with every original physical assertion")


def verify_inputs(repository=ROOT):
    need(repository==ROOT,"one physical repository")
    old=base()
    watched=old.verify_inputs()
    for path,digest in ((RUNTIME/"softplus_cpu_f32/project.py",BASE_PROJECT),
                        (RUNTIME/"softplus_cpu_f32/source-contract.json",BASE_CONTRACT)):
        watched[path]=old.read(path,digest)
    c=contract()
    for name,digest in {**c["kernel_files"],**c["local_inputs"]}.items():
        watched[HERE/name]=old.read(HERE/name,digest)
    watched[HERE/"source-contract.json"]=old.read(HERE/"source-contract.json")
    verify_driver_derivation(watched)
    return watched


def replace(raw,before,after):
    need(raw.count(before)==1,"one entire replacement body")
    return raw.replace(before,after,1)


def calls(raw):
    return set(value.decode() for value in re.findall(rb'"function"\s*:\s*"([^"]+)"',raw))


def rename(raw,previous,current):
    before=("fn "+previous+"(").encode()
    need(raw.startswith(before) and raw.count(before)==1,"one complete alias definition")
    return raw.replace(before,("fn "+current+"(").encode(),1)


def edit_hook(raw,pairs,inverse=False):
    for before,after in reversed(pairs) if inverse else pairs:
        if inverse:before,after=after,before
        need(raw.count(before)==1,"one complete LogSigmoid source hook")
        raw=raw.replace(before,after,1)
    return raw


def construct(parent,kernels):
    old_project=base()
    need(sha(parent)==PARENT,"entire fixed1020 source")
    old=old_project.bodies(parent)
    new=old_project.bodies(kernels,aggregate=False)
    dispatched={name for name,_ in ALIASES}
    need(len(old)==1020 and not set(old)&set(ADDED)
         and set(new)==dispatched|set(ADDED[2:]),
         "all1020 original functions and exactly nine supplied kernel roles")
    need(all(name in old and sha(old[name])==digest for name,digest in LIFECYCLE.items()),
         "complete fixed inherited buffer lifetime, collection and layout functions")
    changed={name:new[name] for name in dispatched}
    for name,pairs in HOOKS.items():changed[name]=edit_hook(old[name],pairs)
    extra={alias:rename(old[name],name,alias) for name,alias in ALIASES}
    extra.update({name:new[name] for name in ADDED[2:]})
    need(all(name not in calls(old[name]) for name,_ in ALIASES),
         "complete original dispatch wrappers have no self-recursive calls")
    source=parent
    for name in sorted(CHANGED):source=replace(source,old[name],changed[name])
    suffix=b"".join(extra[name] for name in ADDED)
    source+=suffix
    actual=old_project.bodies(source)
    need(list(actual)==list(old)+list(ADDED) and len(actual)==FUNCTIONS
         and {name for name in old if actual[name]!=old[name]}==CHANGED,
         "six changed bodies, nine appended roles, all1014 other bodies unchanged")
    need(calls(source)-actual.keys()==calls(parent)-old.keys()
         and all(calls(actual[name])<=actual.keys() for name in CHANGED|set(ADDED)),
         "same original external call domain and complete internal native resolution")
    restored=source[:-len(suffix)]
    for name in sorted(CHANGED):restored=replace(restored,changed[name],old[name])
    need(restored==parent,"complete independent1020 byte inverse")
    return source


def recover_parent(candidate,kernels=None):
    if kernels is None:kernels=kernel_bytes()
    old_project=base()
    new=old_project.bodies(kernels,aggregate=False)
    actual=old_project.bodies(candidate)
    need(len(actual)==FUNCTIONS and list(actual)[-len(ADDED):]==list(ADDED),
         "complete candidate function order and fixed appended suffix")
    need(all(actual[name]==new[name] for name in ADDED[2:]),
         "every complete supplied native helper body")
    suffix=b"".join(actual[name] for name in ADDED)
    need(candidate.endswith(suffix),"entire fixed native suffix in order")
    parent=candidate[:-len(suffix)]
    for previous,alias in ALIASES:
        need(actual[previous]==new[previous],"complete declared dispatch body")
        prior=rename(actual[alias],alias,previous)
        parent=replace(parent,new[previous],prior)
    for name,pairs in HOOKS.items():
        prior=edit_hook(actual[name],pairs,inverse=True)
        parent=replace(parent,actual[name],prior)
    need(sha(parent)==PARENT and construct(parent,kernels)==candidate,
         "whole parent identity and independently reconstructed candidate")
    return parent


def apply_extension(parent):
    candidate=construct(parent,kernel_bytes())
    need(sha(candidate)==contract()["source_sha256"],"entire sealed1029 native source")
    return candidate


def admit(parent,candidate):
    need(apply_extension(parent)==candidate and recover_parent(candidate)==parent,
         "both complete LogSigmoid source directions through the production admission")
    old,actual=bodies(parent),bodies(candidate)
    return dict(schema="heptatorch.logsigmoid-f32.source-proof.v1",status="PASS_SOURCE_ONLY",
        parent_source_sha256=PARENT,source_sha256=sha(candidate),functions=FUNCTIONS,
        changed_functions=sorted(CHANGED),added_functions=list(ADDED),original_functions_unchanged=1014,
        changed_original_function_sha256={name:sha(old[name]) for name in sorted(CHANGED)},
        complete_parent_byte_inverse=True,complete_original_function_order_preserved=True,
        lifecycle_functions_sha256=dict(LIFECYCLE),new_private_ownership_fields=False,
        saved_input_and_buffer_slots=[280,288],input_and_buffer_parent_slots=[48,56],
        saved_buffer_requires_grad=False,forward_result_and_buffer_contiguous=True,
        forward_vector_math_includes_all_tail_elements=True,
        backward_iterator_operand_order=["saved_input","saved_buffer","incoming_gradient"],
        incoming_allocation="empty_like(incoming_gradient, Preserve)",
        incoming_empty_and_dense_strides_preserved=True,incoming_owned_storage_offset=0,
        nondense_incoming_order="pinned single-input infer_dense_strides",
        original_scalar_exp_and_log_bodies_unchanged=True,
        original_vector_negative_exp_and_phase_bodies_unchanged=True,
        zero_classification_rule_unchanged=True,
        numerical_qualification_transferred=False,native_execution_performed=False,
        full_pytorch_rewrite_complete=False)


def verify_parent(parent,candidate):
    return admit(parent,candidate)


def project(fixed858):
    need(sha(fixed858)==FIXED858,"complete original fixed858 source")
    return apply_extension(base().project(fixed858))


def verify_complete(fixed858,candidate):
    parent=recover_parent(candidate)
    inherited=base().verify_complete(fixed858,parent)
    need(inherited["complete_source_inverse_chain_verified"],"whole858 through1020 source chain")
    proof=verify_parent(parent,candidate)
    proof.update(inherited1020_source_proof=inherited,complete_source_inverse_chain_verified=True)
    return proof


def verify_source(candidate,bind):
    watched=verify_inputs()
    for path,raw in watched.items():
        need(bind(path,sha(raw))==raw,"complete physically bound source closure")
    parent=recover_parent(candidate)
    proof=verify_parent(parent,candidate)
    canonical800,inherited=base().verify_source(parent,bind)
    need(inherited["whole_actual_to_original800_source_chain_verified"]
         and inherited["source_sha256"]==PARENT,"entire1020 to original800 inverse")
    for path,raw in watched.items():
        need(read(path)==bind(path,sha(raw))==raw,"all original and new source bytes unchanged")
    proof.update(inherited1020_source_proof=inherited,
        whole_actual_to_original800_source_chain_verified=True,
        canonical800_source_sha256=sha(canonical800),historical_native_PASS_transferred=False)
    return canonical800,proof


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source","fixed858-source","output"):
        p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args()
    watched=verify_inputs()
    parent=read(a.parent_source.resolve(strict=True),PARENT)
    fixed=read(a.fixed858_source.resolve(strict=True),FIXED858)
    candidate=apply_extension(parent)
    proof=verify_complete(fixed,candidate)
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"aggregate.hepta").write_bytes(candidate)
    (a.output/"projection.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
    subprocess.run([sys.executable,"-I","-S","-B",str(RUNTIME/"partition.py"),
        "--runtime",str(a.output/"aggregate.hepta"),"--name","native-logsigmoid-f32",
        "--prefix","logsigmoid1029","--output",str(a.output/"source")],check=True)
    need(all(read(path)==raw for path,raw in watched.items()),"all projection inputs unchanged")
    print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)


if __name__=="__main__":main()
