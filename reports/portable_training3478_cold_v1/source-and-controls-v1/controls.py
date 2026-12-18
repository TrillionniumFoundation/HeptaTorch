#!/usr/bin/env python3
"""Source and explicitly synthetic boundary controls; no compiler or application runs."""
import argparse
import ast
import copy
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
import types

def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module

def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--consumer", type=Path, required=True)
    p.add_argument("--source-package", type=Path, required=True)
    p.add_argument("--prepared", type=Path, required=True)
    p.add_argument("--historical-report", type=Path, required=True)
    p.add_argument("--expected-lock-sha256", required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    assert __debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
    assert a.output.is_absolute() and a.output.parent.resolve(strict=True) == a.output.parent and not a.output.exists()
    a.output.mkdir()
    K = load(a.consumer / "custody.py", "controls_custody")
    lock, input_rows = K.bootstrap(a.consumer, a.expected_lock_sha256)
    source_lock, C, producers = K.source_package(a.source_package)
    attempts = C.source_only_audit()
    adapter = K.load(a.consumer / "builder_adapter.py", "controls_adapter")
    builder = K.load(a.consumer / "build.py", "controls_builder")
    binding = K.load(a.consumer / "binding.py", "controls_binding")
    replay = K.load(a.consumer / "source_binding.py", "controls_replay")
    rows = []
    serial = 0

    def fresh(label):
        nonlocal serial
        serial += 1
        d = a.output / ("%03d-" % serial + label)
        d.mkdir()
        return d

    def positive(label, action, scope="SOURCE_ONLY"):
        result = action()
        rows.append({"name": label, "result": "PASS", "scope": scope, "details": result})
        return result

    def reject(label, action, expected, scope="EXPLICIT_SYNTHETIC_BOUNDARY"):
        try:
            action()
        except (AssertionError, ValueError, FileNotFoundError, FileExistsError, gzip.BadGzipFile, EOFError) as error:
            wanted = expected if type(expected) is tuple else (expected,)
            K.need(any(text in str(error) for text in wanted), ("unexpected rejection", label, type(error).__name__, str(error), wanted))
            rows.append({"name": label, "result": "REJECTED", "scope": scope, "error_type": type(error).__name__, "message": str(error)})
        else:
            raise AssertionError("negative control accepted: " + label)

    def write(path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        return K.save(path, value)

    source = a.prepared / "source"
    original_path = source / "repository/tools/current_runtime/typed_overlap_training3476_v1/build.py"
    original = original_path.read_bytes()
    derived, inverse = adapter.derive(original)
    write(a.output / "original-builder.py", original)
    write(a.output / "derived-builder.py", derived)
    write(a.output / "whole-builder-inverse.json", inverse)
    positive("whole-original-builder-inverse", lambda: {"original": K.pin(original), "derived": K.pin(derived), "edits": len(inverse["stages"]), "six_unchanged_helpers": inverse["unchanged_complete_functions"]})
    reject("altered-original-builder", lambda: adapter.derive(original + b"\n"), "whole fixed original3478 builder", "ACTUAL_FIXED_SOURCE_MUTATION")
    for name in ("need", "pin", "save", "run", "same", "parent_binding"):
        old_node = next(n for n in ast.parse(original).body if isinstance(n, ast.FunctionDef) and n.name == name)
        new_node = next(n for n in ast.parse(derived).body if isinstance(n, ast.FunctionDef) and n.name == name)
        K.need(ast.get_source_segment(original.decode(), old_node) == ast.get_source_segment(derived.decode(), new_node), "whole original helper body " + name)
    old_main = next(n for n in ast.parse(original).body if isinstance(n, ast.FunctionDef) and n.name == "main")
    new_main = next(n for n in ast.parse(derived).body if isinstance(n, ast.FunctionDef) and n.name == "main")
    old_calls = [n for n in ast.walk(old_main) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "run"]
    new_calls = [n for n in ast.walk(new_main) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "run"]
    K.need(len(old_calls) == len(new_calls) == 3 and all(ast.dump(x) == ast.dump(y) for x,y in zip(old_calls,new_calls)), "all original run expressions exactly unchanged")
    args = types.SimpleNamespace(parent=source/"sources/source2962.hepta",left3476=source/"sources/source3476.hepta",base2960=source/"sources/source2960.hepta",training3392=source/"sources/training3392.hepta",compiler=source/"toolchain/compiler",linker_image16=source/"toolchain/linker_image16")
    out = a.output / "unexecuted-cold"
    producer = original_path.parent
    dense = source / "dense-support"
    env = {"flags":[sys.executable,"-I","-S","-B"],"HERE":producer,"args":args,"out":out,"partitioner":dense/"tools/current_runtime/integrated_is_set_to1317_v1","builder":dense/"tools/current_runtime/linker_image16_v1/portable.py","str":str}
    plan = builder.command_plan(a.prepared,a.source_package,out,"a"*64,a.expected_lock_sha256,sys.executable)
    observed = {}
    for name,node in zip(("compose","partition","cold-native"),old_calls):
        values = [eval(compile(ast.Expression(arg),"<whole-fixed-original-command>","eval"),env) for arg in node.args]
        timeout = values[2] if len(values)==3 else 1200
        K.need(K.same(values[0],plan["commands"][name]["argv"]) and timeout == plan["commands"][name]["timeout_seconds"] and values[1] == out/"processes"/name, "whole original argv, output and deadline")
        observed[name] = {"argv":values[0],"directory":str(values[1]),"timeout_seconds":timeout}
    write(a.output/"independent-original-command-evaluation.json",observed)
    positive("independent-original-three-commands",lambda:{"commands":observed,"native_tool_timeout_seconds":120,"no_command_executed":True})

    actual_source = binding.fixed_source_inputs(K,a.prepared)
    positive("complete77-source-before-helper-load",lambda:{"files":len(actual_source["files"]),"bytes":sum(r["bytes"]for r in actual_source["files"].values()),"manifest":actual_source["manifest"]})
    source_rows = C.census(source,C.parse_json((a.prepared/"source-manifest.json").read_bytes())["files"])
    direct = {str(source/r["current_relative"]) for r in source_lock["original33_inputs"].values()}
    K.need(len(direct)==33 and all(name in {r["path"]for r in source_rows.values()}for name in direct),"all original33 source roles")
    positive("all33-distinct-original-roles",lambda:{"roles":len(direct),"source_files":len(source_rows),"historical_physical_binding_transferred":False})

    artifact_reader = K.load(source/"repository/tools/current_runtime/linker_image16_v1/application_reader.py","controls_original_artifact_reader")
    profile = "portable3478_source_derived_cold"
    artifact_reader.PROFILES[profile]={"functions":3478,"units":30,"prefix":"hiaoverlap3478","source":K.SOURCE["sha256"],"linker":K.LINKER}
    original_reader,reader_inverse = artifact_reader.reader(profile)
    K.need(reader_inverse["complete_original_source_inverse"]is True and reader_inverse["selected"]["units"]==30,"whole original reader derived without binding")
    write(a.output/"whole-original-artifact-reader-inverse.json",reader_inverse)
    positive("unchanged-f91c-reader-new-profile-interface",lambda:{"inverse":reader_inverse,"reader_bind_executed":False,"actual_native_artifacts_created":False})
    native_module = K.load(source/"dense-support/tools/current_runtime/linker_image16_v1/portable.py","controls_image16")
    implementation,_,image_inverse = native_module.module()
    K.need(implementation.LIMITS["objects"]==64 and implementation.LIMITS["image_bytes"]==16777216 and implementation.LIMITS["link_bytes"]==33554432,"complete old native limits")
    write(a.output/"complete-original-image16-source-inverse.json",image_inverse)
    positive("whole-native-budget-source-interface",lambda:{"limits":implementation.LIMITS,"native_functions_called":False})

    for initial in (True,False):
        required = (21 if initial else 20)*(1<<30)
        for delta in (-1,0,1):
            value = builder.disk_result(required+delta,initial)
            K.need(value["passed"]is(delta>=0),"exact inclusive original disk floor")
            positive("disk-%s-%+d"%("initial"if initial else"running",delta),lambda v=value:v,"PURE_INTEGER_BOUNDARY")
    for value in (True,21.0,-1):
        reject("disk-free-type-"+repr(value),lambda v=value:builder.disk_result(v,True),"strict actual disk measurement")
    reject("disk-phase-integer",lambda:builder.disk_result(21<<30,1),"strict actual disk measurement")
    measured = builder.disk_result(shutil.disk_usage(a.output).free,True)
    positive("actual-host-disk-measurement-with-no-native-attempt",lambda:measured)
    for raw in (b'{"x":1,"x":2}',b'{"x":NaN}'):
        reject("strict-json-"+str(len(rows)),lambda r=raw:K.parse_json(r),("duplicate JSON key","non-finite JSON constant"))
    K.need(not K.same({"x":True},{"x":1}) and not K.same({"x":1},{"x":1.0}),"strict JSON scalar comparison")
    positive("strict-JSON-scalar-types",lambda:{"bool_int_equal":False,"int_float_equal":False})

    def proof_fixture(label,value=None):
        d=fresh(label);(d/"proofs").mkdir();(d/"generated").mkdir()
        wanted={"counter":1,"decision":True,"full":{"list":[0,1,2],"name":"complete"}}
        observed=copy.deepcopy(wanted if value is None else value)
        packed=gzip.compress(C.json_bytes(observed),mtime=0)
        row=C.save(d/"proofs/test.json.gz",packed)
        original_report={"full_original_reports":{"test":{"compressed":row,"uncompressed":C.pin(C.json_bytes(observed))}}}
        return d,replay.ReadbackOutputs(C,d,original_report),wanted,original_report

    d,R,wanted,report=proof_fixture("whole-proof-positive")
    positive("whole-existing-proof-readback",lambda:R.save_report(d/"proofs/test.json.gz",wanted),"EXPLICIT_SYNTHETIC_PROOF")
    reject("duplicate-proof-population",lambda:R.save_report(d/"proofs/test.json.gz",wanted),"exact original source proof role")
    mutations=[
      ("bool-for-integer",{"counter":True,"decision":True,"full":{"list":[0,1,2],"name":"complete"}}),
      ("integer-for-boolean",{"counter":1,"decision":1,"full":{"list":[0,1,2],"name":"complete"}}),
      ("omitted-nested-field",{"counter":1,"decision":True,"full":{"list":[0,1,2]}}),
      ("extra-field",{"counter":1,"decision":True,"full":{"list":[0,1,2],"name":"complete"},"extra":0}),
      ("ordered-list-changed",{"counter":1,"decision":True,"full":{"list":[2,1,0],"name":"complete"}}),
    ]
    for name,mutated in mutations:
        d,R,wanted,report=proof_fixture(name,mutated)
        reject("full-proof-"+name,lambda d=d,R=R,w=wanted:R.save_report(d/"proofs/test.json.gz",w),"all recomputed source proof fields and scalar types")
    d,R,wanted,report=proof_fixture("mode-change");(d/"proofs/test.json.gz").chmod(0o600)
    reject("proof-mode-change",lambda:R.save_report(d/"proofs/test.json.gz",wanted),"complete input mode")
    d,R,wanted,report=proof_fixture("inode-change")
    old=d/"proofs/test.json.gz";raw=old.read_bytes();old.rename(d/"original-old-inode.gz");write(old,raw)
    reject("same-proof-bytes-new-inode",lambda:R.save_report(old,wanted),"whole source proof and original current physical identity")
    d,R,wanted,report=proof_fixture("hardlink");os.link(d/"proofs/test.json.gz",d/"second-link.gz")
    reject("shared-proof-inode",lambda:R.save_report(d/"proofs/test.json.gz",wanted),"single")
    d,R,wanted,report=proof_fixture("symlink");old=d/"proofs/test.json.gz";old.rename(d/"target.gz");old.symlink_to(d/"target.gz")
    reject("symlink-proof",lambda:R.save_report(old,wanted),"canonical")
    d,R,wanted,report=proof_fixture("bad-crc")
    file=d/"proofs/test.json.gz";raw=file.read_bytes();file.unlink();C.save(file,raw[:-8]+bytes([raw[-8]^1])+raw[-7:])
    report["full_original_reports"]["test"]["compressed"]=C.read(file)[1]
    reject("proof-gzip-crc",lambda:R.save_report(file,wanted),"CRC check failed")
    d,R,wanted,report=proof_fixture("generated-source")
    generated=b"complete explicitly synthetic generated source\n";C.save(d/"generated/unit.hepta",generated)
    positive("whole-existing-generated-source",lambda:R.save(d/"generated/unit.hepta",generated),"EXPLICIT_SYNTHETIC_PROOF")
    reject("generated-source-consumed-twice",lambda:R.save(d/"generated/unit.hepta",generated),"each recomputed output consumed once")
    reject("unrecognized-generated-role",lambda:R.save(d/"other.hepta",generated),"only original source output roles")
    reject("generated-path-escape",lambda:R.save(d/"generated/../proofs/test.json.gz",generated),"canonical")

    argv=["/fixed/python3","-I","-S","-B","/fixed/stage.py","--input","/fixed/input"]
    cwd=Path("/fixed/repository")
    def process_fixture(label,change=None):
        d=fresh(label)
        stdout=b"explicitly synthetic source-stage output\n";stderr=b""
        request={"argv":argv[:],"cwd":str(cwd),"timeout_seconds":1200}
        terminal={"argv":argv[:],"pid":12345,"exit_code":0,"stdout_EOF":True,"stderr_EOF":True,"timed_out":False,"stdout":K.pin(stdout),"stderr":K.pin(stderr),"elapsed_seconds":0.125}
        data={"request":request,"terminal":terminal,"stdout":stdout,"stderr":stderr}
        if change:change(data)
        for name in ("stdout","stderr"):write(d/name,data[name])
        write(d/"request.json",data["request"]);write(d/"terminal.json",data["terminal"])
        return d,data
    d,data=process_fixture("process-positive")
    positive("complete-outer-receipt-readback",lambda:binding.process(K,d,argv,cwd,1200,data["terminal"]),"EXPLICIT_SYNTHETIC_PROCESS_RECEIPT_NO_CHILD")
    changes=[
        ("request-deadline",lambda x:x["request"].update(timeout_seconds=1201),"entire fixed outer command"),
        ("request-cwd",lambda x:x["request"].update(cwd="/different"),"entire fixed outer command"),
        ("pid-boolean",lambda x:x["terminal"].update(pid=True),"complete actual process"),
        ("pid-zero",lambda x:x["terminal"].update(pid=0),"complete actual process"),
        ("exit-boolean",lambda x:x["terminal"].update(exit_code=False),"actual zero process exit"),
        ("exit-float",lambda x:x["terminal"].update(exit_code=0.0),"actual zero process exit"),
        ("exit-nonzero",lambda x:x["terminal"].update(exit_code=2),"actual zero process exit"),
        ("stdout-EOF-integer",lambda x:x["terminal"].update(stdout_EOF=1),"complete actual process"),
        ("stderr-EOF-false",lambda x:x["terminal"].update(stderr_EOF=False),"complete actual process"),
        ("timeout-integer",lambda x:x["terminal"].update(timed_out=0),"complete actual process"),
        ("timeout-true",lambda x:x["terminal"].update(timed_out=True),"complete actual process"),
        ("stdout-bytes-changed",lambda x:x.update(stdout=x["stdout"]+b"x"),"whole fixed file bytes"),
        ("stderr-nonempty",lambda x:(x.update(stderr=b"failure"),x["terminal"].update(stderr=K.pin(b"failure"))),"original empty stderr predicate"),
    ]
    for label,change,expected in changes:
        d,data=process_fixture(label,change)
        reject("process-"+label,lambda d=d,t=data["terminal"]:binding.process(K,d,argv,cwd,1200,t),expected)
    def changed_argv(data):
        wrong=argv[:];wrong[-1]="/different-input"
        data["request"]["argv"]=wrong;data["terminal"]["argv"]=wrong
    d,data=process_fixture("mutually-consistent-wrong-command",changed_argv)
    reject("self-consistent-wrong-command",lambda:binding.process(K,d,argv,cwd,1200,data["terminal"]),"entire fixed outer command")
    d,data=process_fixture("missing-stderr");(d/"stderr").unlink()
    reject("missing-whole-stderr",lambda:binding.process(K,d,argv,cwd,1200,data["terminal"]),"No such file")
    d,data=process_fixture("recorded-terminal-different");recorded=copy.deepcopy(data["terminal"]);recorded["elapsed_seconds"]=0.25
    reject("terminal-vs-whole-report",lambda:binding.process(K,d,argv,cwd,1200,recorded),"entire outer terminal equals report")
    d,data=process_fixture("process-mode");(d/"request.json").chmod(0o600)
    reject("request-file-mode",lambda:binding.process(K,d,argv,cwd,1200,data["terminal"]),"exact file mode")

    def package_copy(label):
        d=fresh(label)
        for name in sorted(K.CODE_FILES|{"inputs.json"}):write(d/name,(a.consumer/name).read_bytes())
        return d
    d=package_copy("consumer-copy")
    positive("whole-consumer-closure-copy",lambda:{"files":len(K.bootstrap(d,a.expected_lock_sha256)[1]),"profile":K.PROFILE})
    d=package_copy("consumer-altered");(d/"binding.py").write_bytes((d/"binding.py").read_bytes()+b"\n")
    reject("consumer-whole-file-pin",lambda:K.bootstrap(d,a.expected_lock_sha256),"whole fixed file bytes")
    d=package_copy("consumer-mode");(d/"custody.py").chmod(0o600)
    reject("consumer-mode-pin",lambda:K.bootstrap(d,a.expected_lock_sha256),"exact file mode")
    d=package_copy("consumer-hardlink");os.link(d/"custody.py",d/"other.py")
    reject("consumer-no-shared-inode",lambda:K.bootstrap(d,a.expected_lock_sha256),"ordinary independent file")
    d=package_copy("consumer-lock-missing-role")
    changed=copy.deepcopy(lock);del changed["files"]["source_binding.py"]
    (d/"inputs.json").write_bytes(K.json_bytes(changed))
    reject("consumer-required-role-after-refreshing-outer-lock",lambda:K.bootstrap(d,K.pin((d/"inputs.json").read_bytes())["sha256"]),"complete consumer and source producer closure")
    d=package_copy("consumer-lock-scope")
    changed=copy.deepcopy(lock);changed["profile"]="HISTORICAL_PARENT_QUALIFIED"
    (d/"inputs.json").write_bytes(K.json_bytes(changed))
    reject("consumer-historical-scope-after-refreshing-lock",lambda:K.bootstrap(d,K.pin((d/"inputs.json").read_bytes())["sha256"]),"separate new cold profile")
    reject("caller-lock-mismatch",lambda:K.bootstrap(a.consumer,"0"*64),"caller-pinned fresh-cold consumer lock","ACTUAL_FIXED_SOURCE_MUTATION")
    historical=fresh("historical-v5-report")
    historical_raw=a.historical_report.read_bytes()
    K.need(K.pin(historical_raw)=={"bytes":146301,"sha256":"68ac2490574e12cfb8132dbc4fd4ae3ffc1fd88c6d41d574aafb19071d40ea92"},"exact published historical v5 report")
    write(historical/"report.json",historical_raw)
    reject("old-v5-physical-identities-cannot-transfer",lambda:replay.verify(a.source_package,historical,K.pin(historical_raw)["sha256"]),"all actual unchanged source producers","ACTUAL_HISTORICAL_REPORT_SCOPE_REJECTION")
    reject("no-native-artifacts-cannot-qualify",lambda:binding.artifact_bind(a.output/"nonexistent-native",a.prepared),"No such file","MISSING_ACTUAL_NATIVE_EVIDENCE")
    K.need(not attempts,"no source/native/Torch execution attempts")
    K.need(K.same(input_rows,K.bootstrap(a.consumer,a.expected_lock_sha256)[1]),"all consumer physical inputs unchanged")
    K.need(K.same(source_rows,C.census(source,C.parse_json((a.prepared/"source-manifest.json").read_bytes())["files"])),"all fixed source physical inputs unchanged")
    result={"schema":"heptatorch.portable3478.cold-consumer-source-controls.v1","status":"PASS_SOURCE_AND_EXPLICIT_BOUNDARY_CONTROLS_ONLY","positive_controls":sum(x["result"]=="PASS"for x in rows),"rejection_controls":sum(x["result"]=="REJECTED"for x in rows),"controls":rows,"consumer_inputs":input_rows,"source_producer_inputs":producers,"complete_source_input_count":77,"complete_direct_role_count":33,"forbidden_execution_attempts":attempts,"compiler_executed":False,"native_application_executed":False,"Torch_executed":False,"actual_processes_represented_by_synthetic_receipts":0,"full_source_admission_recomputed_by_controls":False,"actual_native_cold_binding_qualified":False,"actual_double_cold_qualified":False,"historical_physical_qualification_transferred":False}
    write(a.output/"report.json",result)
    print(json.dumps({key:result[key]for key in("status","positive_controls","rejection_controls","compiler_executed","native_application_executed","Torch_executed")},sort_keys=True),flush=True)
if __name__=="__main__": main()

