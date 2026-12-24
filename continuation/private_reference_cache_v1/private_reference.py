"""Original wheel/provenance functions with an explicit isolated -I -B child boundary."""
import os
from pathlib import Path
import runpy
import stat
import sys
import common as C

ENVIRONMENT_UPDATES={"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"}

CACHE_NAME="private-torchinductor-cache"
CACHE_DECLARATION="cache-declaration.json"
CACHE_SCHEMA="heptatorch.private-reference.explicit-output-cache.v1"

def cache_same(left,right):
    if type(left) is not type(right):return False
    if type(left) is dict:
        return set(left)==set(right) and all(cache_same(left[key],right[key]) for key in left)
    if type(left) is list:
        return len(left)==len(right) and all(cache_same(a,b) for a,b in zip(left,right))
    return left==right

def environment_updates(output):
    """Derive all five permitted updates from the explicit child output, never the environment."""
    output=Path(output)
    C.need(output.is_absolute() and output.anchor=="/" and ".." not in output.parts,
           "explicit absolute child output for private cache")
    return dict(ENVIRONMENT_UPDATES,TORCHINDUCTOR_CACHE_DIR=str(output/CACHE_NAME))

def canonical_output(output):
    output=Path(output)
    environment_updates(output)
    before=output.lstat()
    C.need(stat.S_ISDIR(before.st_mode) and not stat.S_ISLNK(before.st_mode)
           and output.resolve(strict=True)==output and before.st_uid==os.getuid()
           and not (stat.S_IMODE(before.st_mode)&0o022),
           "canonical owned child output before private cache creation")
    after=output.lstat()
    C.need((before.st_dev,before.st_ino,before.st_mode,before.st_uid,before.st_gid)==
           (after.st_dev,after.st_ino,after.st_mode,after.st_uid,after.st_gid),
           "child output directory identity remains unchanged")
    return output

def cache_identity(output):
    output=canonical_output(output);path=Path(environment_updates(output)["TORCHINDUCTOR_CACHE_DIR"])
    before=path.lstat()
    C.need(path.parent==output and path.resolve(strict=True)==path
           and stat.S_ISDIR(before.st_mode) and not stat.S_ISLNK(before.st_mode)
           and stat.S_IMODE(before.st_mode)==0o700 and before.st_uid==os.getuid(),
           "one canonical owned mode0700 private cache beneath this output")
    after=path.lstat()
    names=("st_dev","st_ino","st_mode","st_uid","st_gid")
    C.need(tuple(getattr(before,name) for name in names)==tuple(getattr(after,name) for name in names),
           "private cache directory identity remains unchanged")
    return dict(path=str(path),**{name:str(getattr(after,name)) for name in names})

def prepare_cache(output,initial):
    output=canonical_output(output);path=Path(environment_updates(output)["TORCHINDUCTOR_CACHE_DIR"])
    C.need(not path.exists() and not path.is_symlink(),"fresh private cache never reuses a prior directory")
    path.mkdir(mode=0o700)
    declaration=dict(schema=CACHE_SCHEMA,created_before_Torch_import=True,
        initial_process=initial,environment_updates=environment_updates(output),directory=cache_identity(output))
    target=output/"private-reference-custody"/CACHE_DECLARATION
    C.save(target,declaration)
    raw=target.read_bytes()
    C.need(cache_same(C.decode(raw),declaration),"complete pre-import private cache declaration readback")
    return declaration,C.identity(raw)

def verify_cache_declaration(output,initial,raw,pin):
    C.need(cache_same(C.identity(raw),pin),"complete unchanged pre-import private cache declaration")
    value=C.decode(raw)
    expected=dict(schema=CACHE_SCHEMA,created_before_Torch_import=True,
        initial_process=initial,environment_updates=environment_updates(output),directory=cache_identity(output))
    C.need(cache_same(value,expected),"exact declared output cache, initial process, and all five explicit updates")
    return value

def begin(env,output,script):
    C.environment(torch=True);output=Path(output);folder=output/"private-reference-custody";folder.mkdir()
    custody=C.module(env,env["producer"]/"tests/pinned_reference_custody.py","half_f64_original_private_custody")
    initial=custody.actual_process(script)
    C.need(initial["cwd"]==str(env["producer"]) and initial["environment"]==custody.BASE_ENVIRONMENT
           and initial["flags"]==dict(isolated=1,no_site=0,no_user_site=1,ignore_environment=1,
                                     dont_write_bytecode=1,optimize=0),"exact original isolated child environment and flags")
    env["inputs"].bind(Path(sys.executable).resolve(strict=True))
    for path in custody.source_files(env["producer"]):env["inputs"].bind(path)
    env["inputs"].bind(env["producer"]/"build/pytorch-install.json")
    env["inputs"].bind(env["producer"]/"build/pytorch-reference-support-install.json")
    cache,cache_pin=prepare_cache(output,initial)
    os.environ.update(environment_updates(output))
    capture=custody.begin_torch_capture(folder);original=sys.argv
    try:
        sys.argv=[str(env["producer"]/"tests/pytorch_oracle.py"),str(output/"NO_NATIVE_ORACLE"),
                  str(output/"oracle-error.json"),str(env["producer"]/"compatibility/pytorch-oracle-lock.json")]
        fixed=runpy.run_path(str(env["producer"]/"tests/pytorch_oracle.py"),run_name="half_current_fixed_Torch_source_only")
    finally:
        sys.argv=original;custody.finish_torch_capture(capture)
    torch,prov=fixed["torch"],fixed["PROVENANCE"]
    C.need(fixed["ROWS"]==[] and prov["status"]=="PASS"
           and set(prov["checks"])==set(custody.CHECK_NAMES) and len(prov["checks"])==11
           and all(type(v) is bool and v for v in prov["checks"].values()),"all original fixed eleven Torch predicates")
    C.need(torch.backends.cpu.get_cpu_capability()=="AVX2" and torch.get_num_threads()==1,
           "actual unchanged AVX2/single-thread reference")
    receipt=custody.record_reference(env["producer"],folder,torch,prov,False)
    actual=custody.actual_process(script)
    C.need(receipt["actual_process"]==actual and actual==dict(initial,environment=dict(initial["environment"],**environment_updates(output))),
           "complete process identity and only explicit environment updates")
    wheel=custody.capture_wheel_entities(env["producer"],folder,actual)
    binding=dict(schema="heptatorch.half-f64.isolated-private-reference-binding.v1",
        initial_process=initial,actual_process=actual,script=custody.identity(script),
        helper=custody.identity(env["producer"]/"tests/pinned_reference_custody.py"),
        original_reference_receipt=C.identity((folder/"reference-inputs.json").read_bytes()),
        original_provenance=prov,flags=["-I","-B"],installed_before_record=C.identity((folder/"installed-before.json").read_bytes()),
        actual_cpu_capability=torch.backends.cpu.get_cpu_capability(),actual_torch_threads=torch.get_num_threads(),
        original_custody_begin_not_used=True,explicit_isolated_child_boundary=True,
        private_cache_declaration=cache_pin,private_cache_directory=cache["directory"])
    C.save(folder/"binding.json",binding)
    return dict(torch=torch,custody=custody,wheel=wheel,folder=folder,script=Path(script),binding=binding,provenance=prov,
                output=output)

def finish(state):
    actual=state["custody"].actual_process(state["script"])
    C.need(actual==state["binding"]["actual_process"],"complete private child state unchanged through numerical work")
    declaration=verify_cache_declaration(state["output"],state["binding"]["initial_process"],
        (state["folder"]/CACHE_DECLARATION).read_bytes(),state["binding"]["private_cache_declaration"])
    C.need(declaration["directory"]==state["binding"]["private_cache_directory"],
           "same private cache directory through numerical work")
    state["custody"].finish_wheel_entities(state["wheel"],actual)

def read(env,output,process_directory,process,argv,timeout):
    C.check_process(env,process_directory,process,argv,timeout,env["producer"])
    folder=Path(output)/"private-reference-custody";inputs=env["inputs"]
    custody=C.module(env,env["producer"]/"tests/pinned_reference_custody.py","half_f64_saved_original_private_custody")
    binding=C.decode(inputs.bind(folder/"binding.json"));actual=binding["actual_process"];initial=binding["initial_process"]
    cache=verify_cache_declaration(output,initial,inputs.bind(folder/CACHE_DECLARATION),binding["private_cache_declaration"])
    C.need(cache["directory"]==binding["private_cache_directory"],"same declared private output cache at stopped readback")
    C.need(binding["schema"]=="heptatorch.half-f64.isolated-private-reference-binding.v1"
           and binding["flags"]==["-I","-B"] and binding["actual_cpu_capability"]=="AVX2"
           and binding["actual_torch_threads"]==1 and actual["pid"]==process["pid"]
           and actual["argv"]==list(map(str,argv)) and actual["cwd"]==str(env["producer"])
           and actual["flags"]==dict(isolated=1,no_site=0,no_user_site=1,ignore_environment=1,dont_write_bytecode=1,optimize=0)
           and initial["environment"]==custody.BASE_ENVIRONMENT
           and actual==dict(initial,environment=dict(initial["environment"],**environment_updates(output))),
           "whole independently supervised isolated private process")
    C.need(actual["python"]==custody.identity(argv[0]) and binding["script"]==actual["script"]
           and binding["script"]==custody.identity(argv[3])
           and binding["helper"]==custody.identity(env["producer"]/"tests/pinned_reference_custody.py"),
           "same complete interpreter/script/custody bytes and physical identities")
    inputs.bind(Path(argv[0]),actual["python"]["sha256"]);inputs.bind(Path(argv[3]),actual["script"]["sha256"])
    C.need(C.identity(inputs.bind(folder/"reference-inputs.json"))==binding["original_reference_receipt"]
           and C.identity(inputs.bind(folder/"installed-before.json"))==binding["installed_before_record"],
           "complete original source/provenance records")
    def raw(role,pin=None):
        if role.startswith("pytorch76/"):path=folder/role[len("pytorch76/"):]
        elif role.startswith("inputs/repository/"):path=env["G"].relative(env["producer"],role[len("inputs/repository/"):])
        elif role=="inputs/runtime/python.bin":path=folder/"reference-inputs/python.bin"
        else:raise ValueError("unknown original private custody role "+role)
        return inputs.bind(path,pin)
    original=custody.read_reference(raw,dict(oracle_provenance=binding["original_provenance"],allow_unverified_local=False),
        dict(local_observed_oracle=False,paths=dict(repository=str(env["producer"]))),actual)
    installed=custody.read_wheel_entities(env["producer"],folder,inputs.bind,actual)
    C.need(original["full_installation_provenance_verified"] is True
           and installed["all_actual_installed_inputs_unchanged"] is True,"whole unchanged independent reference")
    return dict(schema="heptatorch.half-f64.complete-isolated-private-custody-readback.v1",status="PASS",
                actual_process=actual,complete_original_reference=original,complete_installed_wheel=installed,
                original_eleven_checks_unchanged=True,explicit_isolated_boundary=True,
                complete_private_cache_declaration=cache,private_cache_declaration=binding["private_cache_declaration"])
