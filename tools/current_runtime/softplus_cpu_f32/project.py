#!/usr/bin/env python3
"""Project explicit scalar/AVX2 Softplus mathematics over the retained failing1017 source."""
import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import stat
import sys

HERE=Path(__file__).resolve().parent
RUNTIME=HERE.parent
ROOT=RUNTIME.parents[1]
PARENT="8856e75e25d596e15ff955ebe56de1d9f72bdc91987a6528c8f71076a884a761"
FIXED858="6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BASE_PROJECT="bd172426546bc13ae8157b8dcd78dce5b3c65e2c3dc85032d3e19970f1965bca"
BASE_CONTRACT="64df9fcbbeb751a22ff2c7a411660cac7815338671128dc6a0b80cc1138761f6"
FUNCTIONS=1020
WIRE=65549
GRAPH=70
KERNELS=("forward.hepta","backward.hepta","words.hepta","vector_math.hepta")
CHANGED={"native_f32_softplus","native_f32_softplus_backward",
         "native_f32_softplus_word","native_f32_softplus_backward_word"}
ADDED=("native_softplus_phase_exp","native_softplus_vector_exp_positive","native_softplus_phase_log1p")
LOCAL=("project.py","source_controls.py","build_pair.py","seal.py","README.md","oracle-contract.json",
       "probe_backend.py","upstream/sleefsimdsp.c","upstream/Loops.h","upstream/vec256_float.h",
       "upstream/sleef-submodule.json","upstream/sleef-LICENSE.txt")


def sha(raw):
    import hashlib
    return hashlib.sha256(raw).hexdigest()


def need(value,message):
    if not value:raise ValueError(message)


def base():
    path=RUNTIME/"softplus_f32/project.py"
    raw=path.read_bytes()
    need(sha(raw)==BASE_PROJECT,"entire retained1017 projector")
    spec=importlib.util.spec_from_file_location("softplus_cpu_original1017",path)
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
    need(c["schema"]=="heptatorch.softplus-cpu-f32.source-contract.v1"
         and c["parent_source_sha256"]==PARENT and c["parent_functions"]==1017
         and c["functions"]==FUNCTIONS and c["changed_functions"]==sorted(CHANGED)
         and c["added_functions"]==list(ADDED) and set(c["kernel_files"])==set(KERNELS)
         and set(c["local_inputs"])==set(LOCAL)
         and c["operation"]==dict(command=3,wire=WIRE,graph=GRAPH),
         "exact complete scalar/AVX2 successor contract")
    return c


def kernel_bytes():
    c=contract()
    return b"".join(read(HERE/name,c["kernel_files"][name]) for name in KERNELS)


def verify_inputs(repository=ROOT):
    need(repository==ROOT,"one physical repository")
    old=base()
    watched=old.verify_inputs()
    for path,digest in ((RUNTIME/"softplus_f32/project.py",BASE_PROJECT),
                        (RUNTIME/"softplus_f32/source-contract.json",BASE_CONTRACT)):
        watched[path]=old.read(path,digest)
    c=contract()
    for name,digest in {**c["kernel_files"],**c["local_inputs"]}.items():
        watched[HERE/name]=old.read(HERE/name,digest)
    watched[HERE/"source-contract.json"]=old.read(HERE/"source-contract.json")
    return watched


def construct(parent,kernels):
    old_project=base()
    need(sha(parent)==PARENT,"entire retained failing1017 source")
    old=old_project.bodies(parent)
    new=old_project.bodies(kernels,aggregate=False)
    need(len(old)==1017 and not set(old)&set(ADDED)
         and set(new)==CHANGED|set(ADDED),"all original functions and exactly seven kernel roles")
    source=parent
    for name in sorted(CHANGED):
        source=old_project.replace(source,old[name],new[name])
    suffix=b"".join(new[name] for name in ADDED)
    source+=suffix
    actual=old_project.bodies(source)
    need(list(actual)==list(old)+list(ADDED) and len(actual)==FUNCTIONS
         and {name for name in old if actual[name]!=old[name]}==CHANGED,
         "four changed bodies, three appended helpers, all1013 other bodies unchanged")
    need(old_project.calls(source)-actual.keys()==old_project.calls(parent)-old.keys()
         and all(old_project.calls(actual[name])<=actual.keys() for name in CHANGED|set(ADDED)),
         "same original external call domain and complete internal native resolution")
    restored=source[:-len(suffix)]
    for name in sorted(CHANGED):
        restored=old_project.replace(restored,new[name],old[name])
    need(restored==parent,"complete independent1017 byte inverse")
    return source


def recover_parent(candidate):
    old_project=base()
    new=old_project.bodies(kernel_bytes(),aggregate=False)
    suffix=b"".join(new[name] for name in ADDED)
    need(candidate.endswith(suffix),"entire fixed native helper suffix")
    parent=candidate[:-len(suffix)]
    actual=old_project.bodies(parent)
    prior=old_project.bodies(old_project.kernel_bytes(),aggregate=False)
    need(len(actual)==1017,"all original1017 function slots")
    for name in sorted(CHANGED):
        need(actual[name]==new[name],"complete declared successor function body")
        parent=old_project.replace(parent,new[name],prior[name])
    need(sha(parent)==PARENT and construct(parent,kernel_bytes())==candidate,
         "whole parent identity and independently reconstructed candidate")
    return parent


def apply_extension(parent):
    candidate=construct(parent,kernel_bytes())
    need(sha(candidate)==contract()["source_sha256"],"entire sealed1020 native source")
    return candidate


def verify_parent(parent,candidate):
    need(apply_extension(parent)==candidate and recover_parent(candidate)==parent,
         "both complete source directions")
    old,actual=bodies(parent),bodies(candidate)
    return dict(schema="heptatorch.softplus-cpu-f32.source-proof.v1",status="PASS_SOURCE_ONLY",
        parent_source_sha256=PARENT,source_sha256=sha(candidate),functions=FUNCTIONS,
        changed_functions=sorted(CHANGED),added_functions=list(ADDED),original_functions_unchanged=1013,
        changed_original_function_sha256={name:sha(old[name]) for name in sorted(CHANGED)},
        complete_parent_byte_inverse=True,complete_original_function_order_preserved=True,
        original_scalar_exp_and_log_bodies_unchanged=True,
        original_vector_negative_exp_and_phase_bodies_unchanged=True,
        backward_iterator_operand_order=["incoming_gradient","saved_input"],
        vector_body_width=16,scalar_tail_preserved=True,zero_classification_rule_unchanged=True,
        historical_failed_matrix_reclassified=False,numerical_qualification_transferred=False,
        native_execution_performed=False,full_pytorch_rewrite_complete=False)


def project(fixed858):
    need(sha(fixed858)==FIXED858,"complete original fixed858 source")
    return apply_extension(base().project(fixed858))


def verify_complete(fixed858,candidate):
    parent=recover_parent(candidate)
    inherited=base().verify_complete(fixed858,parent)
    need(inherited["complete_source_inverse_chain_verified"],"whole858 through1017 source chain")
    proof=verify_parent(parent,candidate)
    proof.update(inherited1017_source_proof=inherited,complete_source_inverse_chain_verified=True)
    return proof


def verify_source(candidate,bind):
    watched=verify_inputs()
    for path,raw in watched.items():
        need(bind(path,sha(raw))==raw,"complete physically bound source closure")
    parent=recover_parent(candidate)
    proof=verify_parent(parent,candidate)
    canonical800,inherited=base().verify_source(parent,bind)
    need(inherited["whole_actual_to_original800_source_chain_verified"]
         and inherited["source_sha256"]==PARENT,"entire1017 to original800 inverse")
    for path,raw in watched.items():
        need(read(path)==bind(path,sha(raw))==raw,"all original and new source bytes unchanged")
    proof.update(inherited1017_source_proof=inherited,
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
        "--runtime",str(a.output/"aggregate.hepta"),"--name","native-softplus-cpu-f32",
        "--prefix","softpluscpu1020","--output",str(a.output/"source")],check=True)
    need(all(read(path)==raw for path,raw in watched.items()),"all projection inputs unchanged")
    print(json.dumps(dict(status=proof["status"],source_sha256=sha(candidate),functions=FUNCTIONS)),flush=True)


if __name__=="__main__":main()
