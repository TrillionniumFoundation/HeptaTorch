#!/usr/bin/env python3
"""Execute the complete original33 source predicates after a genuine cold pair.

Only source admission is qualified here. The complete original source preparer,
the mandatory public192 context consumer, and original 20 GiB floor are retained.
F64/reference/numerical/family execution remains a distinct subsequent chain.
"""
import argparse
import ast
import gzip
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import textwrap
import traceback
import types
import urllib.parse
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCK = "8579db0feed7aea43311af2fe5114b3603cc3940dfad68fa05ff0bb1a6362f63"
PREFIX_START = '            supervisor = load(seed / "tests/current_runtime_process.py", inputs,\n'
PREFIX_END = '            prepared = output / "prepared"\n'


def need(ok, message):
    if not ok:
        raise ValueError("complete original33 hosted source: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def load(path, raw, name):
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def pin_file(path, expected):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1 and stat.S_IMODE(before.st_mode) == expected["mode"],
         "ordinary independent fixed source and exact mode")
    raw = path.read_bytes()
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")
    need(all(getattr(before,k) == getattr(after,k) for k in fields)
         and len(raw) == expected["bytes"] and sha(raw) == expected["sha256"],
         "complete unchanged fixed source")
    if "git_sha1" in expected:
        need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
             == expected["git_sha1"], "complete original Git object")
    return raw


def extract_cold_prefix(common, original, output):
    """Execute a fully inverted, verbatim-indented prefix of the original runner."""
    text = original.decode("ascii")
    need(text.count(PREFIX_START) == text.count(PREFIX_END) == 1,
         "unique complete original cold-prefix boundaries")
    start, end = text.index(PREFIX_START), text.index(PREFIX_END)
    need(start < end, "original source order")
    body = text[start:end]
    lines = body.splitlines(keepends=True)
    need(all(not line.strip() or line.startswith(" " * 12) for line in lines),
         "complete original prefix indentation")
    relocated = "".join(line[8:] if line.strip() else line for line in lines)
    original_again = "".join(" " * 8 + line if line.strip() else line
                             for line in relocated.splitlines(keepends=True))
    need(original_again == body, "every original prefix byte recovered by indentation inverse")
    header = "def build_pair(repo, output, lock, inputs, seed, manifest, build_repo, records):\n"
    footer = "    return supervisor, admitted_path, admitted_raw\n"
    projected = (header + relocated + footer).encode()
    tree = ast.parse(projected)
    need(len(tree.body) == 1 and isinstance(tree.body[0], ast.FunctionDef)
         and tree.body[0].name == "build_pair", "one explicitly extracted original prefix function")
    namespace = dict(common.__dict__)
    exec(compile(projected, str(output / "complete-cold-prefix.py"), "exec",
                 dont_inherit=True, optimize=0), namespace)
    common.write(output / "complete-cold-prefix.py", projected)
    common.save(output / "complete-cold-prefix-inverse.json", dict(
        schema="heptatorch.original33.original-cold-prefix-inverse.v1",
        complete_original_runner_sha256=sha(original), selected_original_bytes=len(body.encode()),
        selected_original_sha256=sha(body.encode()), actual_prefix_bytes=len(projected),
        actual_prefix_sha256=sha(projected), source_start=start, source_end=end,
        whole_selected_prefix_inverse_exact=True, all_original_cold_assertions_preserved=True,
        original_later_numerical_tail_executed=False, native_execution_qualification_transferred=False))
    return namespace["build_pair"]


def fetch_wheel(row, directory, common, inputs):
    directory.mkdir()
    path = directory / "pytorch-reference-wheel.whl"
    temporary = directory / "download.part"
    parsed = urllib.parse.urlparse(row["url"])
    need(parsed.scheme == "https" and parsed.hostname == "download-r2.pytorch.org"
         and not parsed.username and not parsed.password and not parsed.fragment
         and row["bytes"] == 209530490
         and row["sha256"] == "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3",
         "one exact public official wheel and complete original byte identity")
    request = urllib.request.Request(row["url"], headers={"User-Agent":"HeptaTorch-original33-fixed-wheel/1"})
    common.save(directory / "request.json", dict(url=row["url"],expected_bytes=row["bytes"],
        expected_sha256=row["sha256"],Torch_executed=False,installed=False))
    digest, size = hashlib.sha256(), 0
    with urllib.request.urlopen(request, timeout=60) as response, temporary.open("xb") as target:
        actual_url = response.geturl()
        need(urllib.parse.urlparse(actual_url).scheme == "https", "TLS preserved for every actual redirect")
        advertised = response.headers.get("Content-Length")
        if advertised is not None:
            need(int(advertised) == row["bytes"], "whole advertised original wheel length")
        while block := response.read(1 << 20):
            size += len(block)
            need(size <= row["bytes"], "no extra bytes after the fixed original wheel")
            digest.update(block)
            target.write(block)
        need(size == row["bytes"] and digest.hexdigest() == row["sha256"],
             "all actual downloaded official wheel bytes")
        response_status = response.status
        need(response_status == 200, "complete successful official response")
    temporary.chmod(0o644)
    temporary.rename(path)
    expected = dict(bytes=row["bytes"],sha256=row["sha256"],mode=0o644)
    inputs.bind(path, expected)
    common.save(directory / "receipt.json", dict(
        status="PASS_COMPLETE_FIXED_WHEEL_DOWNLOAD_ONLY", url=row["url"],actual_url=actual_url,
        response_status=response_status,bytes=size,sha256=digest.hexdigest(),installed=False,
        Torch_executed=False,reference_qualification_transferred=False))
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo",type=Path,default=ROOT)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--check-inputs",action="store_true")
    args=parser.parse_args()
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and sys.version_info[:2] == (3,12),
         "original assertion-enabled CPython3.12 -I -S -B orchestration")
    repository=args.repo.resolve(strict=True)
    output=args.output.absolute()
    need(output.resolve() == output and not output.exists() and output.parent.is_dir()
         and not output.is_relative_to(repository) and not repository.is_relative_to(output),
         "fresh independent physical output")
    output.mkdir()
    lock_raw=(HERE/"inputs.json").read_bytes()
    need(sha(lock_raw) == LOCK, "complete new source33 input contract")
    lock=json.loads(lock_raw)
    need(lock["schema"] == "heptatorch.original33.image16.hosted.fixed-inputs.v1"
         and lock["original_source_gates"] == 33
         and lock["original_numerical_groups"] == 35 and lock["original_numerical_cases"] == 16365
         and lock["original_floor_bytes"] == 20*(1<<30) and lock["separate_reserve_bytes"] == 2*(1<<30)
         and len(lock["addons"]) == 32, "unchanged original domains and all32 explicit additions")
    original_path=repository/lock["original_ci_helpers"]["run"]["path"]
    original=pin_file(original_path,lock["original_ci_helpers"]["run"])
    common=load(original_path,original,"source33_unchanged_original7_ci_primitives")
    inputs=common.Inputs()
    records=[]
    report=dict(schema="heptatorch.original33.fresh-image16-hosted.v1",status="RUNNING",
        source_sha256=lock["source_sha256"],native_sha256=lock["native_sha256"],
        original_source_gates=33,original_numerical_groups=35,original_numerical_cases=16365,
        native_application_executed=False,Torch_executed=False,original7_qualified=False,
        full_original35_qualified=False,full_pytorch_rewrite_complete=False,
        family_observation_pending=True,mandatory_F64_execution_pending=True,
        native_tool_processes=0,compiler_rebuilt=False,bootstrap_bridge_rebuilt=False,
        historical_numerical_qualification_transferred=False,
        check_inputs_only=args.check_inputs,stages=records,
        github_commit=os.environ.get("GITHUB_SHA"),github_run_id=os.environ.get("GITHUB_RUN_ID"),
        github_run_attempt=os.environ.get("GITHUB_RUN_ATTEMPT"))
    error=None
    try:
        inputs.bind(Path(__file__).resolve())
        inputs.bind(HERE/"inputs.json")
        inputs.bind(repository/".github/workflows/hia-original33-image16.yml")
        inputs.bind(Path(sys.executable).resolve(strict=True))
        for expected in lock["original_ci_helpers"].values():
            inputs.bind(repository/expected["path"],expected)
        old_lock_raw=inputs.bind(repository/lock["original_ci_helpers"]["inputs"]["path"],
                                 lock["original_ci_helpers"]["inputs"])
        old_lock=json.loads(old_lock_raw)
        need(sha(old_lock_raw) == common.LOCK_SHA and old_lock["original_free_space_floor_bytes"] == common.FLOOR
             and old_lock["separate_execution_reserve_bytes"] == common.RESERVE,
             "every complete original cold-build input and resource assertion")
        seed,manifest,seed_proof=common.restore_seed(repository,output,old_lock,inputs)
        build_repo=common.copy_repository(repository,seed,output,old_lock,inputs)
        addons=output/"source33-addons"
        addons.mkdir()
        for target,row in sorted(lock["addons"].items()):
            raw=inputs.bind(repository/common.relative(row["source"]),row)
            if target.endswith(".py"):
                ast.parse(raw,filename=target)
            common.write(addons/common.relative(target),raw,row["mode"])
            inputs.bind(addons/target,row)
        producer_path=repository/lock["preparer"]["path"]
        producer=inputs.bind(producer_path,lock["preparer"])
        ast.parse(producer,filename=str(producer_path))
        build_pair=extract_cold_prefix(common,original,output)
        if args.check_inputs:
            inputs.recheck()
            report.update(status="PASS_COMPLETE_FIXED558_ADDONS32_AND_BUILD_INPUTS_SOURCE_ONLY",
                fixed_seed_files=558,source33_addon_files=32,all_inputs_unchanged=True)
        else:
            report["resources_before_cold"]=common.resources(output)
            report["native_tool_processes"]=None
            common.save(output/"report.json",report)
            supervisor,admitted_path,admitted_raw=build_pair(repository,output,old_lock,inputs,
                                                           seed,manifest,build_repo,records)
            report["native_tool_processes"]=114
            wheel=fetch_wheel(lock["official_wheel"],output/"official-wheel",common,inputs)
            report["resources_before_source33"]=common.resources(output)
            source_output=output/"source33"
            argv=[sys.executable,"-I","-S","-B",str(producer_path),
                "--seed-repository",str(seed),"--seed-manifest",str(manifest),
                "--admission",str(admitted_path),"--expected-admission-sha256",sha(admitted_raw),
                "--addons-repository",str(addons),"--official-wheel",str(wheel),
                "--output",str(source_output)]
            common.stage(supervisor,inputs,output,records,"05-complete-original33-and-public192-context",
                         argv,7200,repository)
            original33_raw=inputs.bind(source_output/"original33/report.json")
            original33=json.loads(original33_raw)
            need(original33["status"] == "PASS_SOURCE_ADMISSION_ONLY" and len(original33["stages"]) == 33
                 and all(row["status"] == "PASS_SOURCE_ADMISSION_ONLY" for row in original33["stages"])
                 and original33["failures"] == [] and original33["source_sha256"] == lock["source_sha256"]
                 and original33["native_sha256"] == lock["native_sha256"]
                 and original33["original_group_count"] == 35 and original33["original_case_count"] == 16365
                 and original33["mandatory_f64_cases"] == 1124 and original33["mandatory_f64_sessions"] == 1175,
                 "all original33 predicates with the complete original full35 and F64 denominators")
            compressed=inputs.bind(source_output/"complete-report.json.gz")
            complete_raw=gzip.decompress(compressed)
            complete=json.loads(complete_raw)
            need(complete["status"] == "PASS_COMPLETE33_CONDITIONAL_SOURCE_AND_PUBLIC192_CONTEXT_ONLY"
                 and complete["all_original33_predicates_executed"] is True
                 and complete["original_stage31_context_fully_consumed_separately"] is True
                 and complete["all_inputs_unchanged"] is True
                 and complete["full_original35_qualified"] is False
                 and complete["independent_family_trace"] == "PENDING",
                 "source-only qualification retains every pending actual execution domain")
            context_compressed=inputs.bind(source_output/"complete-public192-context.json.gz")
            context_raw=gzip.decompress(context_compressed)
            context=json.loads(context_raw)
            need(context["status"] == "PASS_ENTERED_COMPLETE_ORIGINAL_PUBLIC192_SOURCE_CONTEXT_ONLY"
                 and context["original_context_entered"] is True and context["original_context_exited"] is True
                 and context["all_nine_sources_unchanged"] is True
                 and context["native_executed"] is False and context["numerical_cases_qualified"] == 0,
                 "the supplemental original public192 context entered and exited in full")
            inputs.recheck()
            report.update(status="PASS_COMPLETE_FRESH2831_ORIGINAL33_AND_PUBLIC192_SOURCE_ONLY",
                all_original33_passed=True,all_inputs_unchanged=True,
                complete_source_report=dict(path=str(source_output/"complete-report.json.gz"),
                    gzip_bytes=len(compressed),gzip_sha256=sha(compressed),
                    expanded_bytes=len(complete_raw),expanded_sha256=sha(complete_raw)),
                original33_report=dict(path=str(source_output/"original33/report.json"),
                    bytes=len(original33_raw),sha256=sha(original33_raw)),
                complete_public192_context=dict(path=str(source_output/"complete-public192-context.json.gz"),
                    gzip_bytes=len(context_compressed),gzip_sha256=sha(context_compressed),
                    expanded_bytes=len(context_raw),expanded_sha256=sha(context_raw)),
                actual_prepared_root=str(source_output),actual_candidate=str(source_output/"candidate"),
                actual_cold_native_root=str(output/"cold-a/native"),
                actual_full_cold_admission=str(admitted_path),actual_admission_sha256=sha(admitted_raw))
    except BaseException:
        error=traceback.format_exc()
        report.update(status="FAIL_COMPLETE_ORIGINAL33_HOSTED_ATTEMPT_RETAINED",error=error)
    finally:
        report["stages"]=records
        report["inputs"]=inputs.records
        common.save(output/"report.json",report)
        try:
            common.seal(output,inputs)
        except BaseException:
            error=error or traceback.format_exc()
            report.update(status="FAIL_COMPLETE_ORIGINAL33_HOSTED_ATTEMPT_RETAINED",
                          preservation_error=traceback.format_exc())
            common.save(output/"report.json",report)
    print(json.dumps({name:report[name] for name in ("status","original_source_gates",
        "native_application_executed","Torch_executed","full_original35_qualified")},sort_keys=True))
    if error:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
