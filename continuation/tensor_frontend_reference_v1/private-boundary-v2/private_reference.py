"""Derived private boundary v2: original guards with one explicit per-child Torch cache."""
import os
from pathlib import Path
import runpy
import stat
import sys
import common as C

ENVIRONMENT_UPDATES={"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"}


CACHE_NAME="torchinductor-cache"

def _cache_path(output):
    output=Path(output)
    C.need(output.is_absolute() and output.resolve(strict=True)==output and output.is_dir()
           and not output.is_symlink(),"canonical existing private output for explicit Torch cache")
    return output/CACHE_NAME

def _cache_identity(cache):
    cache=Path(cache);info=cache.lstat()
    C.need(cache.resolve(strict=True)==cache and not cache.is_symlink()
           and stat.S_ISDIR(info.st_mode) and stat.S_IMODE(info.st_mode)==0o700
           and info.st_uid==os.getuid(),"same canonical owned0700 private Torch cache directory")
    return dict(path=str(cache),device=info.st_dev,inode=info.st_ino,
                mode=stat.S_IMODE(info.st_mode),uid=info.st_uid)

def explicit_environment_updates(output,*,create=False):
    cache=_cache_path(output)
    if create:
        cache.mkdir(mode=0o700)
        C.need(list(cache.iterdir())==[],"new empty per-child private Torch cache")
    _cache_identity(cache)
    return dict(ENVIRONMENT_UPDATES,TORCHINDUCTOR_CACHE_DIR=str(cache))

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
    updates=explicit_environment_updates(output,create=True)
    os.environ.update(updates)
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
    C.need(receipt["actual_process"]==actual and actual==dict(initial,environment=dict(initial["environment"],**updates)),
           "complete process identity and only explicit environment updates")
    wheel=custody.capture_wheel_entities(env["producer"],folder,actual)
    binding=dict(schema="heptatorch.frontend.explicit-cache.isolated-private-reference-binding.v2",
        explicit_environment_updates=updates,torchinductor_cache_directory=_cache_identity(_cache_path(output)),
        original_private_helper_unchanged=True,derived_private_boundary_version=2,
        initial_process=initial,actual_process=actual,script=custody.identity(script),
        helper=custody.identity(env["producer"]/"tests/pinned_reference_custody.py"),
        original_reference_receipt=C.identity((folder/"reference-inputs.json").read_bytes()),
        original_provenance=prov,flags=["-I","-B"],installed_before_record=C.identity((folder/"installed-before.json").read_bytes()),
        actual_cpu_capability=torch.backends.cpu.get_cpu_capability(),actual_torch_threads=torch.get_num_threads(),
        original_custody_begin_not_used=True,explicit_isolated_child_boundary=True)
    C.save(folder/"binding.json",binding)
    return dict(torch=torch,custody=custody,wheel=wheel,folder=folder,script=Path(script),binding=binding,provenance=prov)

def finish(state):
    actual=state["custody"].actual_process(state["script"])
    C.need(actual==state["binding"]["actual_process"],"complete private child state unchanged through numerical work")
    state["custody"].finish_wheel_entities(state["wheel"],actual)

def read(env,output,process_directory,process,argv,timeout):
    C.check_process(env,process_directory,process,argv,timeout,env["producer"])
    output=Path(output);updates=explicit_environment_updates(output)
    folder=output/"private-reference-custody";inputs=env["inputs"]
    custody=C.module(env,env["producer"]/"tests/pinned_reference_custody.py","half_f64_saved_original_private_custody")
    binding=C.decode(inputs.bind(folder/"binding.json"));actual=binding["actual_process"];initial=binding["initial_process"]
    C.need(binding["schema"]=="heptatorch.frontend.explicit-cache.isolated-private-reference-binding.v2"
           and binding["explicit_environment_updates"]==updates
           and binding["torchinductor_cache_directory"]==_cache_identity(_cache_path(output))
           and binding["original_private_helper_unchanged"] is True
           and type(binding["derived_private_boundary_version"]) is int and binding["derived_private_boundary_version"]==2
           and binding["flags"]==["-I","-B"] and binding["actual_cpu_capability"]=="AVX2"
           and binding["actual_torch_threads"]==1 and actual["pid"]==process["pid"]
           and actual["argv"]==list(map(str,argv)) and actual["cwd"]==str(env["producer"])
           and actual["flags"]==dict(isolated=1,no_site=0,no_user_site=1,ignore_environment=1,dont_write_bytecode=1,optimize=0)
           and initial["environment"]==custody.BASE_ENVIRONMENT
           and actual==dict(initial,environment=dict(initial["environment"],**updates)),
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
    return dict(schema="heptatorch.frontend.explicit-cache.complete-isolated-private-custody-readback.v2",status="PASS",
                explicit_environment_updates=updates,torchinductor_cache_directory=_cache_identity(_cache_path(output)),
                original_private_helper_unchanged=True,derived_private_boundary_version=2,
                actual_process=actual,complete_original_reference=original,complete_installed_wheel=installed,
                original_eleven_checks_unchanged=True,explicit_isolated_boundary=True)
