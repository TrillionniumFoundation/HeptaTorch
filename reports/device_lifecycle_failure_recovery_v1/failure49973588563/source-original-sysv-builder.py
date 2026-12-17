#!/usr/bin/env python3
"""Build pure-HIA scalar exports with stock native compiler and real C/C++ callers."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import platform
import shutil
import stat
import struct
import subprocess
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TESTS = ROOT / "tests/public_dtype_sysv_v1"
CORE = ROOT / "tools/current_runtime/public_dtype_rules_v1"
PROFILE_SHA = "406427fc04d1464f5ae96af459077b74ef348d5ce61839e944b0907de46b57a2"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(path, value):
    path = Path(path)
    raw = (json.dumps(value, sort_keys=True, allow_nan=False) + "\n").encode()
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_bytes(raw)
    temporary.replace(path)


class Inputs:
    def __init__(self):
        self.rows = {}
    def read(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), "entire ordinary input")
        raw = path.read_bytes()
        after = path.lstat()
        fields = ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
        need(len(raw) == before.st_size and all(getattr(before,key) == getattr(after,key) for key in fields),
             "complete input stable during read")
        fact = dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(after.st_mode))
        need(expected is None or all(fact[key] == value for key,value in expected.items()),
             "whole pinned input identity: " + str(path))
        need(str(path) not in self.rows or self.rows[str(path)] == fact, "whole repeated input unchanged")
        self.rows[str(path)] = fact
        return raw
    def json(self,path):
        return json.loads(self.read(path))
    def recheck(self):
        for path,fact in list(self.rows.items()):
            self.read(path,fact)
        return dict(self.rows)


def module(path,name,inputs,expected=None):
    raw = inputs.read(path,expected)
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(inputs.read(path) == raw,"whole loaded source unchanged")
    return value


def completed_owner(receipt,directory,inputs,expected=0):
    need(receipt["status"] == ("OWNED_PROCESS_COMPLETED" if expected == 0 else "QUALIFICATION_FAILED")
         and type(receipt["returncode"]) is int and receipt["returncode"] == expected
         and receipt["cleanup"]["complete"] is True
         and receipt["exit_observed_before_deadline"] is True
         and receipt["supervisor_returncode"] == (0 if expected == 0 else 1),
         "actual original process owner reached complete expected exit and cleanup")
    actual = inputs.json(directory / "owner.json")
    need(receipt["receipt_sha256"] == sha(inputs.read(directory / "owner.json")),
         "entire literal process-owner receipt retained")
    for key,value in actual.items():
        need(key in receipt and receipt[key] == value,"complete original owner fields preserved: " + key)
    need(inputs.read(directory / "stderr.raw") == b"","empty actual successful/refusal stderr")
    return inputs.read(directory / "stdout.raw")


def seed_receipt(receipt,directory,inputs):
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
         and not receipt.get("execution_error") and not receipt["cleanup_errors"]
         and not receipt["running_descendants_after_cleanup"] and not receipt["terminated_process_groups"],
         "entire original bootstrap process completed with full PID/EOF cleanup")
    need(inputs.json(directory / "runner.json") == receipt,"complete actual bootstrap receipt")
    for name in ("stdout","stderr"):
        inputs.read(directory / ("runner." + name),
                    dict(bytes=receipt[name + "_bytes"],sha256=receipt[name + "_sha256"]))
    need(inputs.read(directory / "runner.stderr") == b"","bootstrap emitted no stderr")


def build(upstream,output):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized native build driver")
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3,12)
         and sys.platform == "linux" and platform.machine() == "x86_64",
         "complete fixed compiler/foreign-caller host ABI")
    upstream,output = upstream.resolve(strict=True),output.absolute()
    need(output == output.resolve(),"canonical new cold output")
    output.mkdir(parents=True,exist_ok=False)
    inputs = Inputs()
    report = dict(schema="heptatorch.public-dtype.scalar-sysv.cold.v1",
                  status="FAIL_COMPLETE_PUBLIC_DTYPE_SCALAR_SYSV_COLD",processes=[],inputs={},
                  native_executed=False,public_API_qualified=False,CPython_frontend_qualified=False,
                  production_shared_linker_qualified=False,full_PyTorch_qualified=False)
    def save():
        report["inputs"] = dict(inputs.rows)
        dump(output / "report.json",report)
    try:
        inputs.read(Path(__file__))
        inputs.read(Path(sys.executable).resolve())
        profile = inputs.json(HERE / "native-contract.json")
        need(sha(inputs.read(HERE / "native-contract.json")) == PROFILE_SHA,
             "exact whole pure-scalar SysV build contract")
        for path,fact in profile["repository_sources"].items():
            inputs.read(ROOT / path,fact)
        for path,fact in profile["upstream_sources"].items():
            inputs.read(upstream / path,fact)
        inputs.read(upstream / "examples/hia_bootstrap/selfhost.hepta",
                    dict(sha256=profile["compiler_source"]))
        git = Path(shutil.which("git")).resolve(strict=True)
        inputs.read(git)
        head = subprocess.check_output([str(git),"-C",str(upstream),"rev-parse","HEAD"],text=True).strip()
        need(head == profile["upstream_commit"],"exact fixed stock scalar compiler repository")
        need(subprocess.run([str(git),"-C",str(upstream),"diff-index","--quiet","HEAD","--"],
                            capture_output=True,check=False).returncode == 0,"unmodified fixed upstream sources")
        cases = module(TESTS / "cases.py","dtype_sysv_cases",inputs)
        elf = module(TESTS / "elf.py","dtype_sysv_elf",inputs)
        transport = module(TESTS / "transport.py","dtype_sysv_transport",inputs)
        process = module(ROOT / "tests/current_runtime_process.py","dtype_sysv_bootstrap_process",inputs)
        sys.path.insert(0,str(upstream))
        from tools import hia_selfhost_contract as contract
        from tools import qualify_hia_selfhost as native
        from tools import hia_selfhost_process_owner as owner
        source_contract = contract.validate_contract()
        need(source_contract["source_identity"]["roles"]["compiler_source"] ==
             "examples/hia_bootstrap/selfhost.hepta","entire original compiler source contract")
        for path,digest in source_contract["source_identity"]["files"].items():
            inputs.read(upstream / path,dict(sha256=digest))
        inputs.read(upstream / contract.CONTRACT_PATH)
        child = upstream / "tools/hia_selfhost_cli_child.py"
        report.update(upstream_commit=head,stock_compiler_sources=source_contract["source_identity"]["files"])
        save()
        seed_directory = output / "seed-process"
        seed_directory.mkdir()
        seed_argv = [sys.executable,"-I","-S","-B",str(ROOT / "tools/current_runtime/rankn_toolchain/bootstrap.py"),
                     "--upstream",str(upstream),"--output",str(output / "seed"),"--seed-only"]
        receipt = process.execute(seed_argv,seed_directory,900,cwd=ROOT)
        seed_receipt(receipt,seed_directory,inputs)
        seed = inputs.json(output / "seed/seed-build.json")
        compiler = output / "seed/native-compiler"
        inputs.read(compiler,dict(sha256=profile["initial_scalar_compiler"]))
        need(seed["status"] == "PASS_NATIVE_INITIAL_COMPILER_BUILD_ONLY"
             and seed["upstream_commit"] == profile["upstream_commit"]
             and seed["compiler_source_sha256"] == profile["compiler_source"]
             and seed["native_compiler_sha256"] == profile["initial_scalar_compiler"]
             and len(seed["B1_B2_B3_sha256"]) == 3 and len(set(seed["B1_B2_B3_sha256"])) == 1
             and seed["B0_requires_Python_and_GNU_ld"] is True,
             "complete actual B0/B1/B2/B3 and standalone stock compiler chain")
        flat_compiler = output / "seed/B3.image.bin"
        inputs.read(flat_compiler,dict(sha256=seed["B1_B2_B3_sha256"][2]))
        report["seed"] = seed
        report["bootstrap_process"] = receipt
        save()

        def execute(label,executable,source,expected=0):
            before_image = inputs.read(executable)
            row,raw = transport.execute(output,label,executable,source,owner=owner,child=child,
                                        inspector=elf.static_executable)
            need(completed_owner(row,output / label,inputs,expected) == raw
                 and row["input_sha256"] == sha(source)
                 and row["executable_sha256"] == sha(before_image)
                 and row["output_sha256"] == sha(raw) and row["output_bytes"] == len(raw),
                 "full native ELF caller, source and output identities agree")
            report["processes"].append(dict(label=label,receipt=row))
            save()
            return raw

        source = inputs.read(CORE / "exports.hepta")
        need(source == b"hia-asm.v1 hepta.hia.program.v8 heptatorch_public_dtype_rules\n"
             b"exports(heptatorch_can_cast,heptatorch_promote_types)\n" +
             inputs.read(CORE / "kernels.hepta"),"entire native exports include every frozen HIA kernel byte")
        raw_object = execute("compile-scalar-exports",compiler,source)
        inventory = elf.scalar_object(raw_object)
        object_path = output / "public-dtype.o"
        object_path.write_bytes(raw_object)
        inputs.read(object_path)
        flat_directory = output / "flat-compilation"
        flat_directory.mkdir()
        second_object,second_receipt = native.compile_stage(flat_directory,"scalar-exports",
            flat_compiler,source,output_extension=".o")
        need(inputs.read(second_object) == raw_object,
             "actual native standalone and native flat compiler produce the entire same scalar object")
        report["scalar_object"] = dict(path=str(object_path),bytes=len(raw_object),sha256=sha(raw_object),
                                      inventory=inventory,flat_compile_receipt=second_receipt)
        save()

        linker_source = inputs.read(upstream / "examples/hia_bootstrap/elf_static_linker.hepta")
        linker_flat = execute("compile-native-static-linker",compiler,linker_source)
        (output / "static-linker.image.bin").write_bytes(linker_flat)
        inputs.read(output / "static-linker.image.bin")
        packer_source = inputs.read(upstream / "examples/hia_bootstrap/native_filter_packer.hepta")
        packer_image,packer_compilation = native.compile_stage(flat_directory,"native-filter-packer",
            flat_compiler,packer_source)
        inputs.read(packer_image)
        packed_frame = b"HIAFLT01" + struct.pack("<Q",len(linker_flat)) + linker_flat
        packed_receipt,packed_output = native.invoke(flat_directory,"pack-native-static-linker",
            packer_image,packed_frame)
        need(packed_receipt["status"] == "returned" and packed_receipt["abi_status"] == 0
             and type(packed_receipt["core_u32"]) is int
             and 176 < packed_receipt["core_u32"] <= len(packed_output)
             and packed_receipt["source_unchanged"] is True
             and packed_receipt["forbidden_compiler_modules_loaded"] == [],
             "actual HIA native filter packer returned complete standalone linker bytes")
        linker_bytes = packed_output[:packed_receipt["core_u32"]]
        linker_inspection = elf.static_executable(linker_bytes)
        linker = output / "hia-elf-static-linker"
        linker.write_bytes(linker_bytes)
        linker.chmod(0o700)
        inputs.read(linker)
        report["native_static_linker"] = dict(path=str(linker),bytes=len(linker_bytes),
            sha256=sha(linker_bytes),inspection=linker_inspection,
            original_complete_source_sha256=sha(linker_source),
            packer_compilation=packer_compilation,native_pack=packed_receipt,
            no_external_linker_after_B0=True)
        save()

        original_exports = b"exports(heptatorch_can_cast,heptatorch_promote_types)"
        controls = [
            ("duplicate-export", source.replace(original_exports,
                b"exports(heptatorch_can_cast,heptatorch_can_cast)",1)),
            ("missing-export", source.replace(original_exports,
                b"exports(heptatorch_can_cast,missing_dtype_function)",1)),
            ("borrowed-export", b"hia-asm.v1 hepta.hia.program.v8 invalid_dtype_export\n"
                b"exports(borrowed)\nfn borrowed(p:readbuf) -> (u64) effects(read,trap) entry(start)\n"
                b"block start(p:readbuf)\n  n:usize = buffer.len(p)\n"
                b"  r:u64 = int.cast(n) {\"mode\":\"wrap\"}\n  ret(r)\nend\n"),
            ("reserved-loader-export", b"hia-asm.v1 hepta.hia.program.v8 invalid_dtype_export\n"
                b"exports(calloc)\nfn calloc() -> (u64) effects() entry(start)\n"
                b"block start()\n  r:u64 = const() {\"value\":0}\n  ret(r)\nend\n")]
        for label,refused in controls:
            need(execute("control-"+label,compiler,refused,2) == b"",
                 "actual stock compiler refuses invalid public scalar ABI before publication")
        report["scalar_ABI_compile_refusals"] = [label for label,_ in controls]
        save()

        source_c = cases.caller()
        (output / "caller.c").write_bytes(source_c)
        (output / "caller.cpp").write_bytes(source_c)
        header = inputs.read(CORE / "heptatorch_dtype.h")
        (output / "heptatorch_dtype.h").write_bytes(header)
        (output / "requests.raw").write_bytes(cases.wire())
        for name in ("caller.c","caller.cpp","heptatorch_dtype.h","requests.raw"):
            inputs.read(output / name)
        callers = []
        for language,command,extension in (("C11","cc","c"),("C++17","c++","cpp")):
            host = shutil.which(command)
            need(host is not None,"independent real foreign compiler available")
            host = Path(host).resolve(strict=True)
            inputs.read(host)
            host_directory = output / ("foreign-"+extension)
            host_directory.mkdir()
            object_file = output / ("caller-"+extension+".o")
            flags = ["-std=c11"] if extension == "c" else ["-std=c++17","-fno-exceptions","-fno-rtti"]
            argv = [str(host),*flags,"-O2","-ffreestanding","-fno-builtin","-fno-stack-protector",
                    "-fno-asynchronous-unwind-tables","-fno-unwind-tables","-fno-pie","-fno-pic",
                    "-mno-red-zone","-c",str(output / ("caller."+extension)),"-o",str(object_file)]
            foreign = owner.run_owned(argv,cwd=str(output),env={"PATH":"/usr/bin:/bin","LANG":"C.UTF-8",
                "LC_ALL":"C.UTF-8","TZ":"UTC"},stdout_path=host_directory / "stdout.raw",
                stderr_path=host_directory / "stderr.raw",receipt_path=host_directory / "owner.json",
                qualification_seconds=120)
            need(completed_owner(foreign,host_directory,inputs) == b"",
                 "whole real foreign C/C++ compilation completed without output or stderr")
            caller_object = inputs.read(object_file)
            entry = cases.ENTRY.encode()
            frame = b"HIALNK01" + struct.pack("<3Q",2,len(entry),0) + entry
            frame += struct.pack("<Q",len(raw_object)) + raw_object
            frame += struct.pack("<Q",len(caller_object)) + caller_object
            executable_raw = execute("native-link-"+extension,linker,frame)
            inspected = elf.static_executable(executable_raw)
            executable = output / ("public-dtype-"+extension)
            executable.write_bytes(executable_raw)
            executable.chmod(0o700)
            inputs.read(executable)
            observed = execute("actual-sysv-"+extension,executable,b"")
            rows = cases.decode(observed)
            need(len(rows) == profile["total_raw_calls_per_caller"],"all actual foreign scalar calls returned")
            callers.append(dict(language=language,source_sha256=sha(source_c),
                foreign_compiler=str(host),foreign_compile=foreign,
                object=dict(path=str(object_file),bytes=len(caller_object),sha256=sha(caller_object)),
                executable=dict(path=str(executable),bytes=len(executable_raw),sha256=sha(executable_raw),
                                inspection=inspected),
                actual_stdout=dict(path=str(output / ("actual-sysv-"+extension) / "stdout.raw"),
                                   bytes=len(observed),sha256=sha(observed)),
                rows=rows,actual_calls=len(rows),valid_calls=4418,invalid_raw_calls=2310))
            report["callers"] = callers
            save()
        need(callers[0]["rows"] == callers[1]["rows"],"every real C and C++ SysV result word identical")
        duplicate = b"HIALNK01" + struct.pack("<3Q",2,len(cases.EXPORTS[0]),0) + cases.EXPORTS[0].encode()
        duplicate += 2*(struct.pack("<Q",len(raw_object))+raw_object)
        need(execute("control-duplicate-global-symbol",linker,duplicate,2) == b"",
             "actual HIA linker rejects duplicate exported definitions without publication")

        need(contract.validate_contract() == source_contract,"all complete stock compiler sources unchanged")
        need(subprocess.run([str(git),"-C",str(upstream),"diff-index","--quiet","HEAD","--"],
                            capture_output=True,check=False).returncode == 0,"fixed upstream remains unchanged")
        retained = []
        for path in sorted(output.rglob("*")):
            if path.is_file() and path != output / "report.json" and not path.name.endswith(".tmp"):
                inputs.read(path)
                retained.append(path.relative_to(output).as_posix())
        report["complete_retained_artifact_paths"] = sorted(retained)
        report.update(status="PASS_COMPLETE_PUBLIC_DTYPE_SCALAR_SYSV_COLD_BUILD_AND_CALLS",
            native_executed=True,all_inputs_unchanged=True,total_actual_calls=13456,
            C_calls=6728,CPP_calls=6728,valid_calls_per_language=4418,
            invalid_raw_calls_per_language=2310,compile_refusals=4,link_refusals=1,
            pure_HIA_scalar_exports=True,true_SysV_object=True,
            native_linking_executed=True,Torch_result_agreement_qualified=False,
            inputs=inputs.recheck())
        save()
        print(json.dumps({key:report[key] for key in
            ("status","total_actual_calls","compile_refusals","link_refusals","true_SysV_object")},sort_keys=True))
        return report
    except BaseException:
        report["traceback"] = traceback.format_exc()
        save()
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args = parser.parse_args()
    build(args.upstream,args.output)


if __name__ == "__main__":
    main()
