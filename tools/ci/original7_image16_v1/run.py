#!/usr/bin/env python3
"""Cold-build one image twice, preserve the full558 seed, and run original7.

No current-runtime qualification is inherited from earlier processes. The
retained compiler and bridge are declared bootstrap inputs. The exact old
image16 linker is rebuilt; its optimized sibling is not selected for cold2831.
All original seven recipes, numerical/Owner predicates, process budgets and
the independent full hardware-family consumer remain in their pinned sources.
"""
import argparse
import ast
import hashlib
import importlib.util
import io
import json
import lzma
import os
from pathlib import Path, PurePosixPath
import platform
import shutil
import stat
import sys
import tarfile
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCK_SHA = "323d8309fc5357452e1e45631cf2778b295cd839c431502ad1f9fb8cf0b3b92c"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
COMPILER = "b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"
LINKER = "63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
CANDIDATE = "02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33"
FLOOR = 20 * (1 << 30)
RESERVE = 2 * (1 << 30)
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(value, message):
    if not value:
        raise ValueError("original7 fresh CI: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(encoded(value))
    path.chmod(0o644)


def relative(value):
    path = PurePosixPath(value)
    need(type(value) is str and value and str(path) == value and not path.is_absolute()
         and ".." not in path.parts and "\\" not in value, "canonical relative path")
    return value


def read(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical input path")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "independent ordinary input")
    raw = path.read_bytes()
    after = path.lstat()
    need(all(getattr(before, k) == getattr(after, k) for k in FIELDS), "stable full input read")
    return raw, dict(bytes=len(raw), sha256=sha(raw), mode=stat.S_IMODE(after.st_mode),
                     physical={k:getattr(after, k) for k in FIELDS})


def pin(raw, expected, label):
    need(type(expected["bytes"]) is int and len(raw) == expected["bytes"]
         and sha(raw) == expected["sha256"], "complete fixed bytes: " + label)
    if "git_sha1" in expected:
        need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
             == expected["git_sha1"], "original Git blob identity: " + label)


def write(path, raw, mode=0o644):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    path.chmod(mode)
    actual, record = read(path)
    need(actual == raw and record["mode"] == mode, "whole copied bytes and mode")
    return record


class Inputs:
    def __init__(self):
        self.records = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        raw, record = read(path)
        if expected is not None:
            pin(raw, expected, str(path))
            need(record["mode"] == expected["mode"], "fixed full source mode")
        key = str(path)
        need(key not in self.records or self.records[key] == record, "bound input unchanged")
        self.records[key] = record
        return raw

    def recheck(self):
        for path, expected in list(self.records.items()):
            self.bind(path)
            need(self.records[path] == expected, "all physical inputs unchanged")
        return True


def load(path, inputs, name):
    raw = inputs.bind(path)
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def restore_seed(repo, output, lock, inputs):
    capsule = lock["fixed_seed"]
    archive = repo / relative(capsule["archive"]["path"])
    compressed = inputs.bind(archive, capsule["archive"])
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=128 * (1 << 20))
    unpacked = decoder.decompress(compressed, max_length=32 * (1 << 20))
    need(decoder.eof and not decoder.unused_data and decoder.check == lzma.CHECK_CRC64,
         "one complete fixed XZ stream, full CRC64 and EOF")
    files = {}
    with tarfile.open(fileobj=io.BytesIO(unpacked), mode="r:") as stream:
        members = stream.getmembers()
        need(len(members) == capsule["archive_members"] == 559, "all559 source capsule members")
        for member in members:
            name = relative(member.name)
            need(member.isfile() and name not in files and member.mode == 0o644,
                 "unique ordinary source member and exact mode")
            raw = stream.extractfile(member).read()
            need(len(raw) == member.size, "complete source member")
            files[name] = raw
    manifest_raw = files["seed-manifest.json"]
    pin(manifest_raw, capsule["manifest"], "whole original v7 source manifest")
    manifest = json.loads(manifest_raw)
    need(manifest["schema"] == "heptatorch.original7.fixed-seed-files.v1"
         and manifest["native_execution_performed"] is False,
         "original fixed seed remains source-only")
    population = manifest["files"]
    need(len(population) == capsule["source_files"] == 558
         and sum(r["bytes"] for r in population.values()) == capsule["source_bytes"] == 10335306
         and manifest["file_count"] == manifest["files_count"] == 558
         and manifest["bytes"] == 10335306
         and set(files) == {"repository/" + relative(p) for p in population} | {"seed-manifest.json"},
         "entire558 source population, without missing or additional files")
    seed = output / "seed-repository"
    seed.mkdir()
    source_rows = {}
    for name, expected in sorted(population.items()):
        raw = files["repository/" + name]
        pin(raw, expected, name)
        need(expected["mode"] == 0o644, "original source mode")
        if name.endswith(".py"):
            ast.parse(raw, filename=name)
        write(seed / name, raw, expected["mode"])
        inputs.bind(seed / name, expected)
        source_rows[name] = expected
    need({p.relative_to(seed).as_posix() for p in seed.rglob("*") if p.is_file()}
         == set(population), "exact restored source tree")
    manifest_path = output / "seed-manifest.json"
    write(manifest_path, manifest_raw)
    inputs.bind(manifest_path, capsule["manifest"])
    proof = dict(schema="heptatorch.original7.fixed558.actual-restoration.v1",
        status="PASS_COMPLETE_FIXED558_SOURCE_ONLY", archive=capsule["archive"],
        manifest=capsule["manifest"], source_files=558, source_bytes=10335306,
        complete_archive_members=559, all_files=source_rows,
        all_source_bytes_modes_and_population_checked=True, all_Python_source_parsed=True,
        complete_XZ_CRC64_EOF_checked=True, native_execution_performed=False,
        original7_qualified=False, historical_numerical_qualification_transferred=False)
    save(output / "fixed558-source-restoration.json", proof)
    return seed, manifest_path, proof


def copy_repository(repo, seed, output, lock, inputs):
    target = output / "build-repository"
    target.mkdir()
    need(not (set(lock["checkout_files"]) & set(lock["seed_build_files"])),
         "disjoint explicit checkout and fixed seed support sources")
    origins = {}
    for origin, table in ((repo, lock["checkout_files"]), (seed, lock["seed_build_files"])):
        for name, expected in sorted(table.items()):
            raw = inputs.bind(origin / relative(name), expected)
            write(target / name, raw, expected["mode"])
            inputs.bind(target / name, expected)
            origins[name] = dict(source=str(origin / name), expected=expected)
    save(output / "complete-build-support-inputs.json", origins)
    return target


def resources(output):
    facts = dict(platform=sys.platform, machine=platform.machine(),
        implementation=sys.implementation.name, python=list(sys.version_info[:3]),
        available_output_bytes=shutil.disk_usage(output).free,
        original_floor_bytes=FLOOR, separate_execution_reserve_bytes=RESERVE)
    cpu = Path("/proc/cpuinfo").read_bytes()
    facts["cpuinfo_sha256"] = sha(cpu)
    facts["avx2"] = b" avx2 " in b" " + cpu.replace(b"\n", b" ") + b" "
    need(facts["platform"] == "linux" and facts["machine"] == "x86_64"
         and facts["implementation"] == "cpython" and sys.version_info[:2] == (3, 12)
         and facts["avx2"], "Linux x86_64 AVX2 and assertion-enabled CPython3.12")
    need(facts["available_output_bytes"] >= FLOOR + RESERVE,
         "retain the original20 GiB floor and separate2 GiB reserve")
    return facts


def stage(supervisor, inputs, output, records, name, argv, timeout, cwd):
    directory = output / "stages" / name
    directory.mkdir(parents=True, exist_ok=False)
    request = dict(argv=argv, cwd=str(cwd), timeout_seconds=timeout)
    save(directory / "request.json", request)
    receipt = supervisor.execute(argv, directory, timeout, cwd=cwd)
    records.append(dict(name=name, request=request, receipt=receipt))
    save(output / "stages.json", records)
    for stream in ("stdout", "stderr"):
        raw = inputs.bind(directory / ("runner." + stream))
        need(len(raw) == receipt[stream + "_bytes"] and sha(raw) == receipt[stream + "_sha256"],
             "entire original supervisor output stream")
    need(encoded(json.loads(inputs.bind(directory / "runner.json"))) == encoded(receipt),
         "complete actual original supervisor receipt")
    need(receipt["started"] is True and type(receipt["exit_code"]) is int and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["stderr_bytes"] == 0 and not receipt.get("timed_out")
         and not receipt.get("forced_cleanup") and not receipt.get("execution_error")
         and not receipt.get("error") and not receipt.get("cleanup_errors")
         and not receipt.get("running_descendants_after_cleanup"),
         "original process succeeded with both EOFs and no forced cleanup: " + name)
    return receipt


def seal(output, inputs):
    outside = {}
    for index, (name, row) in enumerate(sorted(inputs.records.items())):
        path = Path(name)
        if path.is_relative_to(output):
            continue
        raw = inputs.bind(path)
        destination = output / "external-input-copies" / ("%04d" % index) / path.name
        write(destination, raw, row["mode"])
        outside[name] = dict(copy=destination.relative_to(output).as_posix(),
                             original_physical_identity=row)
    save(output / "complete-external-input-copies.json", outside)
    inputs.recheck()
    files = {}
    for path in sorted(output.rglob("*")):
        need(not path.is_symlink(), "no output symlink")
        if path.is_dir():
            continue
        raw, row = read(path)
        files[path.relative_to(output).as_posix()] = dict(bytes=len(raw), sha256=sha(raw), mode=row["mode"])
    save(output / "custody.json", dict(schema="heptatorch.original7.ci.complete-originals.v1",
        file_count=len(files), bytes=sum(x["bytes"] for x in files.values()),
        files=files, exclusions=[], custody_self_excluded_only=True,
        old_physical_execution_not_relabelled=True))


def run(args):
    need(__debug__ and not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode, "Python -I -S -B and every assertion")
    repo = args.repo.resolve(strict=True)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists() and output.parent.is_dir()
         and not output.is_relative_to(repo) and not repo.is_relative_to(output),
         "fresh independent output outside the source repository")
    output.mkdir()
    inputs = Inputs()
    records = []
    report = dict(schema="heptatorch.original7.actual-image16.ci.v1", status="RUNNING",
        source_sha256=SOURCE, native_sha256=IMAGE, cases=7, worker_suites=3,
        stages=records, original7_qualified=False, full_original35_qualified=False,
        full_pytorch_rewrite_complete=False, historical_numerical_qualification_transferred=False,
        compiler_rebuilt=False, bootstrap_bridge_rebuilt=False,
        source_only=args.check_inputs, application_execution_performed=False,
        original_per_worker_budgets_unchanged=True, original_hardware_observer_and_consumer_unchanged=True,
        github_commit=os.environ.get("GITHUB_SHA"), github_run_id=os.environ.get("GITHUB_RUN_ID"),
        github_run_attempt=os.environ.get("GITHUB_RUN_ATTEMPT"))
    error = None
    try:
        inputs.bind(Path(__file__).resolve())
        inputs.bind(repo / ".github/workflows/hia-original7-image16.yml")
        inputs.bind(Path(sys.executable).resolve(strict=True))
        lock_raw = inputs.bind(HERE / "inputs.json")
        need(sha(lock_raw) == LOCK_SHA, "complete fixed CI input contract")
        lock = json.loads(lock_raw)
        need(lock["schema"] == "heptatorch.original7.image16.ci.fixed-inputs.v1"
             and lock["original_free_space_floor_bytes"] == FLOOR
             and lock["separate_execution_reserve_bytes"] == RESERVE,
             "original resource floor is not lowered")
        if not args.check_inputs:
            report["initial_resources"] = resources(output)
        seed, manifest, seed_proof = restore_seed(repo, output, lock, inputs)
        build_repo = copy_repository(repo, seed, output, lock, inputs)
        if args.check_inputs:
            inputs.recheck()
            report.update(status="PASS_COMPLETE_FIXED558_AND_BUILD_INPUTS_SOURCE_ONLY",
                fixed_source_files=558, fixed_source_bytes=10335306,
                all_inputs_unchanged=True, native_tool_processes=0, inputs=inputs.records)
        else:
            supervisor = load(seed / "tests/current_runtime_process.py", inputs,
                              "original7_unchanged_complete_process_supervisor")
            flags = [sys.executable, "-I", "-S", "-B"]
            tools_root = output / "bootstrap-build"
            stage(supervisor, inputs, output, records, "01-fresh-image16-linkers",
                  [*flags, str(build_repo / "tools/ci/linker_lookup_hoist_v1/build_bootstrap.py"),
                   "--repo", str(build_repo), "--bootstrap-capsule",
                   str(build_repo / "tools/ci/linker_lookup_hoist_v1/inputs/bootstrap/bootstrap.tar.xz"),
                   "--expected-native", CANDIDATE, "--output", str(tools_root)], 600, build_repo)
            built = json.loads(inputs.bind(tools_root / "build.json"))
            need(built["status"] == "PASS_NEW_NATIVE_LOOKUP_HOIST_BUILD"
                 and built["actual_native_processes"] == 4
                 and built["all_complete_inputs_unchanged"] is True
                 and built["compiler_rebuilt"] is False and built["bridge_rebuilt"] is False
                 and built["products"]["parent"]["sha256"] == LINKER
                 and built["products"]["candidate"]["sha256"] == CANDIDATE,
                 "four actual tool processes; retained compiler/bridge; exact original parent linker")
            compiler = tools_root / "inputs/stack-module-compiler"
            linker = tools_root / "parent-linker"
            need(sha(inputs.bind(compiler)) == COMPILER and sha(inputs.bind(linker)) == LINKER,
                 "original actual2831 compiler and linker selected explicitly")
            parent = output / "parent2830"
            stage(supervisor, inputs, output, records, "02-restore-whole-parent2830-source",
                  [*flags, str(build_repo / "tests/common2831_generator131_v1/restore_parent.py"),
                   "--output", str(parent)], 900, build_repo)
            cold = []
            for tag in ("a", "b"):
                directory = output / ("cold-" + tag)
                stage(supervisor, inputs, output, records, "03" + tag + "-complete-cold2831",
                      [*flags, str(build_repo / "tools/current_runtime/rankn_strided_sum2831_v1/build.py"),
                       "--parent", str(parent / "aggregate.hepta"), "--compiler", str(compiler),
                       "--linker-image16", str(linker), "--repo-root", str(build_repo),
                       "--output", str(directory)], 2400, build_repo)
                top = json.loads(inputs.bind(directory / "build.json"))
                need(top["status"] == "PASS_COMPLETE_NATIVE_BUILD_ONLY" and top["units"] == 54
                     and top["native_processes"] == 55 and top["source"]["sha256"] == SOURCE
                     and top["native"]["sha256"] == IMAGE,
                     "new complete54-unit cold2831 without qualification transfer")
                cold.append(directory / "native")
            admission = output / "two-cold-admission"
            inverse = build_repo / "tools/current_runtime/successor_image16_v1/source_inverse.py"
            stage(supervisor, inputs, output, records, "04-complete-two-cold-admission",
                  [*flags, str(build_repo / "tools/current_runtime/successor_image16_v1/profile.py"),
                   "--first", str(cold[0]), "--second", str(cold[1]),
                   "--expected-first-build-sha256", sha(inputs.bind(cold[0] / "build.json")),
                   "--expected-second-build-sha256", sha(inputs.bind(cold[1] / "build.json")),
                   "--source-inverse", str(inverse),
                   "--expected-source-inverse-sha256", sha(inputs.bind(inverse)),
                   "--output", str(admission)], 900, build_repo)
            admitted_path = admission / "admission.json"
            admitted_raw = inputs.bind(admitted_path)
            admitted = json.loads(admitted_raw)
            need(admitted["status"] == "PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY"
                 and admitted["complete_original_pair"]["compared_files"] == 168
                 and admitted["native_tool_processes"] == 110
                 and admitted["actual_outer_processes"] == 6
                 and admitted["original_outer_inputs_per_build"] == 14
                 and admitted["all_inputs_unchanged"] is True
                 and admitted["numerical_qualification_transferred"] is False,
                 "full original two-level binder,168 independent artifact pairs and all source inputs")
            prepared = output / "prepared"
            stage(supervisor, inputs, output, records, "05-full-original7-source-preparation",
                  [*flags, str(seed / "tools/current_runtime/successor_image16_v1/prepare_resource7.py"),
                   "--admission", str(admitted_path), "--expected-admission-sha256", sha(admitted_raw),
                   "--seed-manifest", str(manifest),
                   "--expected-seed-manifest-sha256", lock["fixed_seed"]["manifest"]["sha256"],
                   "--output", str(prepared)], 2400, seed)
            preparation = prepared / "preparation.json"
            preparation_raw = inputs.bind(preparation)
            report["execution_resources"] = resources(output)
            original7 = output / "actual-original7"
            report["application_execution_performed"] = None
            save(output / "report.json", report)
            stage(supervisor, inputs, output, records, "06-all-original7-and-complete-family-trace",
                  [*flags, str(build_repo / "tools/current_runtime/successor_image16_v1/run_resource7.py"),
                   "--preparation", str(preparation),
                   "--expected-preparation-sha256", sha(preparation_raw),
                   "--monitor", str(build_repo / "tools/current_runtime/family_word_watchpoint_v5_v1/watchpoint.py"),
                   "--consumer", str(build_repo / "tools/current_runtime/family_word_watchpoint_v5_v1/family_observation.py"),
                   "--profile", str(build_repo / "reports/family_watchpoint2831_v1/actual2831-v4/profile.json"),
                   "--output", str(original7)], 7500, build_repo)
            final_raw = inputs.bind(original7 / "report.json")
            final = json.loads(final_raw)
            need(final["status"] == "PASS_COMPLETE_ORIGINAL7_ACTUAL2831_WITH_OBSERVED_FAMILY"
                 and final["original_resource7_qualified"] is True
                 and final["native_execution_performed"] is True
                 and final["cases"] == 7 and final["worker_suites"] == 3
                 and final["source_sha256"] == SOURCE and final["native_sha256"] == IMAGE
                 and final["full_original35_qualified"] is False,
                 "all original7, independent original35 resource readback and exact hardware trace join")
            inputs.recheck()
            report.update(status="PASS_COMPLETE_FRESH_IMAGE16_ORIGINAL7",
                original7_qualified=True, application_execution_performed=True,
                new_tool_build_processes=4, new_application_cold_builds=2,
                new_application_tool_processes=110, all_inputs_unchanged=True,
                full_original7_report=dict(path=str(original7 / "report.json"),
                    bytes=len(final_raw), sha256=sha(final_raw)),
                inputs=inputs.records)
    except BaseException:
        error = traceback.format_exc()
        report.update(status="FAIL_COMPLETE_ORIGINAL7_CI_ATTEMPT_RETAINED",
                      error=error, original7_qualified=False, inputs=inputs.records)
        actual_report = output / "actual-original7/report.json"
        if actual_report.is_file():
            try:
                report["application_execution_performed"] = json.loads(actual_report.read_bytes()).get(
                    "native_execution_performed")
            except (OSError, ValueError):
                pass
    finally:
        report["stages"] = records
        save(output / "report.json", report)
        try:
            seal(output, inputs)
        except BaseException:
            report.update(status="FAIL_COMPLETE_ORIGINAL7_CI_ATTEMPT_RETAINED",
                          original7_qualified=False, preservation_error=traceback.format_exc())
            error = error or report["preservation_error"]
            save(output / "report.json", report)
    print(json.dumps({key:report[key] for key in ("status", "cases", "worker_suites",
          "application_execution_performed", "original7_qualified", "full_original35_qualified")}, sort_keys=True))
    if error:
        raise SystemExit(1)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--check-inputs", action="store_true",
                        help="Read every source/capsule only; start no compiler, linker, native or Torch.")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
