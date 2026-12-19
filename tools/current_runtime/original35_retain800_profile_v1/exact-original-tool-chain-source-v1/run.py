#!/usr/bin/env python3
"""Run the complete unchanged original tool recipes needed by the original35 gate."""
import hashlib
import json
from pathlib import Path
import shutil
import stat
import sys
import traceback
import types

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(value, message):
    if not value:
        raise ValueError(message)

def read(path):
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "physical regular input")
    raw = path.read_bytes()
    after = path.lstat()
    need((before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns,before.st_ctime_ns,before.st_mode)
         == (after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns,after.st_mode), "stable complete source")
    return raw,dict(path=str(path),bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(before.st_mode))

def recipes(repository, frozen):
    rows = []
    for item in frozen["files"]:
        raw, row = read(repository / item["path"])
        need(row["bytes"] == item["bytes"] and row["sha256"] == item["sha256"] and row["mode"] == item["mode"], "unchanged original recipe: " + item["path"])
        rows.append(row)
    need(len(rows) == 93, "all original tool recipe files")
    return rows

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, "isolated original tool-chain coordinator")
    package = Path(__file__).resolve().parent
    policy = json.loads((package / "policy.json").read_bytes())
    upstream = Path(policy["upstream"]).resolve(strict=True)
    repository = Path(policy["repository"]).resolve(strict=True)
    basis_raw = (package / "basis/recipe-recovery-report.json").read_bytes()
    need(sha(basis_raw) == policy["recipe_recovery_report_sha256"], "whole original recipe report")
    frozen = json.loads(basis_raw)
    need(frozen["status"] == "PASS_COMPLETE_FIXED_RECIPES_AND_ORIGINAL_INPUTS_ONLY"
         and frozen["file_count"] == 93 and frozen["file_bytes"] == 1007446, "full frozen source population")
    before = recipes(repository, frozen)
    supervisor_raw = (package / "basis/current_runtime_process.py").read_bytes()
    need(sha(supervisor_raw) == "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523", "whole unchanged original process supervisor")
    P = types.ModuleType("original_tool_chain_supervisor")
    P.__file__ = str(package / "basis/current_runtime_process.py")
    exec(compile(supervisor_raw,P.__file__,"exec",dont_inherit=True,optimize=0),P.__dict__)
    legacy = Path(policy["legacy_compiler"]).resolve(strict=True)
    legacy_raw,legacy_row = read(legacy)
    need(legacy_row["sha256"] == "87c247e4d1c3c9a449d2947fd4227fdc186d519bffd203a04cafce7861a4ed54", "original exact external bootstrap boundary")
    output = package.parent / "actual-v1"
    output.mkdir()
    report = dict(schema="heptatorch.original35.exact-original-tool-chain.v1",status="RUNNING",
                  recipe_inputs=before,legacy_input=legacy_row,stages=[],
                  original_inner_180_240_90_second_limits_unchanged=True,
                  original_tool_source_and_native_hash_pins_unchanged=True,
                  tensor_application_executed=False,torch_executed=False,numerical_qualification=False)
    def save():
        (output/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n")
    def stage(name,argv):
        root=output/("stage-"+name)
        root.mkdir()
        print(json.dumps(dict(stage=name,state="starting",argv=list(map(str,argv)))),flush=True)
        actual=P.execute(list(map(str,argv)),root,1200,cwd=repository,mirror_stderr=False)
        report["stages"].append(dict(name=name,receipt=actual))
        save()
        need(actual.get("started") is True and actual.get("exit_code")==0
             and actual.get("stdout_EOF") is True and actual.get("stderr_EOF") is True
             and actual.get("stderr_bytes")==0 and not actual.get("timed_out")
             and not actual.get("forced_cleanup") and not actual.get("cleanup_errors")
             and not actual.get("running_descendants_after_cleanup") and not actual.get("execution_error"), "whole original supervised phase: "+name)
        print(json.dumps(dict(stage=name,state="completed",exit_code=0)),flush=True)
    core=[sys.executable,"-I","-S","-B"]
    cap=output/"capacity-source"
    cap_native=output/"capacity-native"
    borrowed=output/"borrowed-source"
    borrowed_native=output/"borrowed-native"
    owned=output/"owned-build"
    sessions=output/"session-build"
    stack=output/"stack-build"
    entropy=output/"entropy-build"
    try:
        bash=shutil.which("bash")
        need(bash is not None,"original Bash recipe interpreter")
        report["bash_input"]=read(Path(bash).resolve(strict=True))[1]
        stage("capacity-author",core+[repository/"tools/compiler-profile/adapt.py","--source-root",upstream,"--output",cap])
        stage("capacity-packer",core+[repository/"tools/compiler-profile/generate_packer.py","--source-root",upstream,"--output",cap])
        stage("capacity-native",[bash,repository/"tools/compiler-profile/rebuild.sh",legacy,cap,cap_native])
        need(sha((cap/"adaptation.json").read_bytes())=="1926437c96c413b891b4c0b61d1555434598a40067855241e0d2a53b1bee1292","original exact capacity authoring receipt")
        common=["--source-root",upstream,"--capacity-adaptation",cap/"adaptation.json","--output",borrowed]
        stage("borrowed-author-compiler",core+[repository/"tools/modules/build_module_compiler.py",*common])
        stage("borrowed-author-linker",core+[repository/"tools/modules/build_module_linker.py",*common])
        source=(cap/"compiler-packer.hepta").read_bytes()
        (borrowed/"compiler-packer.hepta").write_bytes(source)
        need((borrowed/"compiler-packer.hepta").read_bytes()==source,"original unchanged packer transport")
        stage("borrowed-native",[bash,repository/"tools/modules/rebuild.sh",cap_native/"hia-native-compiler",borrowed,borrowed_native])
        stage("owned-native",core+[repository/"tools/owned_modules/rebuild.py","--source-root",upstream,
              "--capacity-adaptation",cap/"adaptation.json","--borrowed-tools",borrowed_native,"--output",owned])
        stage("session-native",core+[repository/"tools/owned_sessions/rebuild.py","--source-root",upstream,
              "--owned-build",owned,"--owned-profile",repository/"tools/owned_modules/profile.json",
              "--borrowed-tools",borrowed_native,"--output",sessions])
        stage("stack-native",core+[repository/"tools/stack_budget/rebuild.py","--source-root",upstream,
              "--owned-build",owned,"--session-build",sessions,"--borrowed-tools",borrowed_native,"--output",stack])
        stage("entropy-native",core+[repository/"tools/current_runtime/entropy_linker/build_tool.py",
              "--upstream",upstream,"--stack-build",stack,"--output",entropy])
        fixed=policy["required_products"]
        products={}
        for relative,expected in fixed.items():
            raw,row=read(output/relative)
            need(row["sha256"]==expected,"unchanged original native tool: "+relative)
            products[relative]=row
        tool_raw,tool_row=read(entropy/"build.json")
        tool=json.loads(tool_raw)
        need(tool["status"]=="PASS_NATIVE_ENTROPY_LINKER_BUILD_ONLY" and tool["all_inputs_unchanged"]
             and tool["compiler_executed"] and tool["tool_linker_executed"]
             and len(tool["processes"])==2 and not tool["tensor_application_executed"]
             and not tool["torch_executed"],"two original entropy bootstrap calls only")
        need(recipes(repository,frozen)==before and read(legacy)[0]==legacy_raw,"all original tool sources and predecessor unchanged")
        report.update(status="PASS_EXACT_ORIGINAL_STACK_AND_ENTROPY_TOOL_BUILD_ONLY",
                      products=products,tool_build_directory=str(entropy),stack_build_directory=str(stack),
                      tool_build_report=tool_row,all_original_recipes_unchanged=True)
    except BaseException:
        report.update(status="FAIL_EXACT_ORIGINAL_TOOL_CHAIN",error=traceback.format_exc())
        raise
    finally:
        save()
        print(json.dumps({key:report.get(key) for key in ("status","tool_build_directory","stack_build_directory","tool_build_report","error")}),flush=True)

if __name__=="__main__":
    main()
