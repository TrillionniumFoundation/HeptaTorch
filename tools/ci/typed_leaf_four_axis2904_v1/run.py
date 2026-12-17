#!/usr/bin/env python3
"""Build one actual2904 image and run complete four4, original56 and original816 gates."""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import shutil
import sys
import traceback
import zipfile

CI = "tools/ci/typed_leaf_four_axis2904_v1"
TEST = "tests/typed_leaf_four_axis2895_v1"
BUILDER = "tools/current_runtime/typed_leaf_four_axis2895_v1/build.py"
BINDING = TEST + "/binding.py"
ENVIRONMENT = "tools/ci/typed_leaf_hole2894_v1/environment.py"
PARENT_CAPSULE = "artifacts/current_runtime/typed_leaf_hole2894_v1/parent2849-and-exact-toolchain.tar.xz"
ORIGINAL816 = "artifacts/current_runtime/typed_leaf_four_axis2895_v1/original816-immutable2848-inputs.zip"
SOURCE = "07f82086b6c68b4617fb8a1bdb686331438f8306f71a4542a8bc66abe1e89da6"
NATIVE = "ef8d53ccdbaeb18a9b05e6c181118db970ed6d69d15e6ab17e0c7f763c6e86c9"
ORIGINAL816_ARCHIVE = dict(bytes=854508, sha256="39a2cb281d72af2a1d795ae9914b3894e70498329a7a86942ec6429e75eed738")
ORIGINAL816_MANIFEST = dict(bytes=5190, sha256="de8b87e09e4b79f9509cfe8bb47ca56ac2a71301a003520c8defa68d83733ae1")
POPULATIONS = [("special48",48), ("strided72",72), ("rankn96",96), ("zero_rank72",72),
               ("zero_axis120",120), ("inline_view216",216), ("outer_nan96",96), ("multiplezero96",96)]


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def ident(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def pin(path):
    path = Path(path)
    a = path.stat()
    with path.open("rb") as stream:
        result = dict(bytes=a.st_size, sha256=hashlib.file_digest(stream, "sha256").hexdigest())
    b = path.stat()
    need((a.st_dev,a.st_ino,a.st_size,a.st_mtime_ns,a.st_mode) ==
         (b.st_dev,b.st_ino,b.st_size,b.st_mtime_ns,b.st_mode), "complete stable file read: " + str(path))
    return result


def save(path, value):
    with Path(path).open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def census(repo, pins):
    result = {}
    for name, expected in sorted(pins.items()):
        rel = PurePosixPath(name)
        need(str(rel) == name and not rel.is_absolute() and ".." not in rel.parts and "\\" not in name,
             "canonical fixed repository path")
        path = repo / name
        need(path.is_file() and not path.is_symlink(), "regular exact source file")
        result[name] = pin(path)
        need(result[name] == expected, "whole fixed source: " + name)
    return result


def load(repo, name, pins, label):
    path = repo / name
    need(pin(path) == pins[name], "whole fixed module before import")
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(pin(path) == pins[name], "whole fixed module after import")
    return module


def complete_profile(binding):
    need(binding["functions"] == 2904 and binding["source_sha256"] == SOURCE
         and binding["native_sha256"] == NATIVE and binding["objects"] == 55
         and binding["native_processes"] == 56
         and binding["complete_outer_build"]["inputs"] == 17
         and binding["complete_outer_build"]["all_three_outer_processes_read_completely"],
         "exact55 object,56 native process,17 input,3 outer process actual2904 profile")


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "source-lock", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--source-lock-sha256", required=True)
    parser.add_argument("--reference-prefix", type=Path)
    parser.add_argument("--plan", action="store_true")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and sys.version_info[:2] == (3,12), "assertion-enabled isolated CPython3.12 -I -S -B")
    repo = args.repository.resolve(strict=True)
    lock_path = args.source_lock.resolve(strict=True)
    need(pin(lock_path)["sha256"] == args.source_lock_sha256, "whole explicit source lock")
    lock = json.loads(lock_path.read_bytes())
    need(lock["schema"] == "heptatorch.actual2904.complete876.ci-source-lock.v1"
         and lock["functions"] == 2904 and lock["source_sha256"] == SOURCE
         and lock["native_sha256"] == NATIVE, "complete frozen source and ELF identity")
    pins = lock["files"]
    need(len(pins) == lock["file_count"] and len(pins) >= 120, "complete fixed source census")
    need(Path(__file__).resolve() == repo / CI / "run.py"
         and pin(Path(__file__)) == pins[CI + "/run.py"], "whole actual coordinator source")
    before = census(repo, pins)
    out = args.output.absolute()
    out.mkdir(parents=True, exist_ok=False)
    save(out / "source-inputs-before.json", before)
    shutil.copy2(lock_path, out / "source-lock.json")
    copied = out / "repository"
    copied.mkdir()
    for name in sorted(pins):
        target = copied / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with (repo/name).open("rb") as source, target.open("xb") as dest:
            shutil.copyfileobj(source, dest, 1 << 20)
        target.chmod(0o644)
        need((target.stat().st_dev,target.stat().st_ino) !=
             ((repo/name).stat().st_dev,(repo/name).stat().st_ino), "independent physical source copy")
    need(census(copied, pins) == before, "all complete copied source bytes")
    parsed = 0
    for name in pins:
        if name.endswith(".py"):
            ast.parse((copied/name).read_bytes(), filename=name)
            parsed += 1
    checker = load(copied, CI + "/source_admission.py", pins, "actual2904_complete_source_inverses")
    inverses = checker.verify(copied, pins)
    save(out / "complete-source-inverses.json", inverses)
    builder = load(copied, BUILDER, pins, "actual2904_original_complete_process_capture")
    binding = load(copied, BINDING, pins, "actual2904_original_complete_build_reader")
    terminals = []
    bound_before = None
    bound_after = None
    cold = out / "build/cold"
    basis = out / "original816-basis"
    current = out / "original816-inputs"
    manifest = out / "original816-immutable-manifest.jsonl.gz"
    source_admission = out / "original816-source-admission.json"
    try:
        need(pin(copied/ORIGINAL816) == ORIGINAL816_ARCHIVE, "whole original158 source capsule")
        terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/CI/"restore-original816.py"),
            "--zip",str(copied/ORIGINAL816),"--bytes",str(ORIGINAL816_ARCHIVE["bytes"]),
            "--sha256",ORIGINAL816_ARCHIVE["sha256"],"--output",str(basis)],
            out/"processes/01-complete-original816-restoration",300))
        restored = json.loads((out/"original816-basis-readback.json").read_bytes())
        need(restored["status"] == "PASS_COMPLETE_ORIGINAL_ARCHIVE_AND_PHYSICAL_RESTORATION"
             and restored["files"] == 158 and restored["entries"] == 189
             and restored["original_bytes"] == 61620374
             and restored["whole_original_byte_mode_link_readback"]
             and restored["full_ZIP_gzip_CRC_EOF"], "all original158 files and original189 entries")
        with zipfile.ZipFile(copied/ORIGINAL816) as archive:
            names = [n for n in archive.namelist() if n.endswith(".manifest.jsonl.gz")]
            need(len(names) == 1, "one entire original manifest")
            raw = archive.read(names[0])
            need(ident(raw) == ORIGINAL816_MANIFEST, "fixed complete original manifest and ZIP CRC")
            with manifest.open("xb") as stream:
                stream.write(raw)
        terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/TEST/"original816/prepare-inputs.py"),
            "--basis",str(basis),"--manifest",str(manifest),"--binding",str(copied/BINDING),
            "--output",str(current),"--report",str(source_admission)],
            out/"processes/02-complete-original816-source-inverse",300))
        admission = json.loads(source_admission.read_bytes())
        need(admission["status"] == "PASS_COMPLETE_IMMUTABLE2848_TO2904_ORIGINAL816_SOURCE_ADAPTATION_ONLY"
             and admission["original_files"] == 158 and admission["unchanged_original_files"] == 154
             and admission["independent_copy_inodes"] == 158 and admission["all_original_modes_preserved"]
             and admission["all_original_population_numerical_observer_and_reference_files_unmodified"]
             and admission["changed_files"] == ["binding.py","population-manifest.json","run-all.py","run-population-once.py"],
             "all original predicates preserved through exactly four explicit profile wrappers")
        populations = json.loads((current/"population-manifest.json").read_bytes())
        need([(p["name"],p["cases"]) for p in populations["populations"]] == POPULATIONS
             and populations["cases"] == 816, "complete eight original populations in original order")
        stages = [
            dict(name="one-actual2904-cold",native_builds=1,objects=55,native_processes=56,outer_inputs=17),
            dict(name="fresh-fixed-reference-environment",complete17467_claimed=False),
            dict(name="fresh-four-axis4-reference",cases=4,backward_calls=12,inner_deadline_seconds=900),
            dict(name="actual-four-axis4",cases=4,backward_calls=12,inner_deadline_seconds=900),
            dict(name="complete-original32-and24",cases=56,backward_calls=168,original_inner_deadline_seconds=900),
            dict(name="complete-original816",cases=816,populations=8,original_outer_deadline_seconds=14400)]
        save(out/"plan.json",dict(status="PASS_COMPLETE2904_876_SOURCE_PLAN_ONLY",
            fixed_files=len(pins),python_AST_sources=parsed,stages=stages,
            original816_basis=2848,original_files=158,unchanged_original_files=154,
            source_inverses=inverses,actual_native_executed=False,actual_Torch_executed=False,
            old_unknown19713_restarted=False,prior_numeric_qualification_transferred=False))
        if args.plan:
            print(json.dumps(dict(status="PASS_COMPLETE2904_876_SOURCE_PLAN_ONLY",
                fixed_files=len(pins),original_files=158,unchanged_original_files=154,
                planned_cases=876,planned_cold_builds=1)),flush=True)
            return

        need(args.reference_prefix is not None and not args.reference_prefix.exists(),
             "new independent private reference prefix")
        print(json.dumps(dict(stage="starting",name="one-actual2904-cold")),flush=True)
        terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/CI/"cold.py"),
            "--repository",str(copied),"--capsule",str(copied/PARENT_CAPSULE),
            "--output",str(out/"build")],out/"processes/03-source-chain-and-one-cold",9000))
        cold_report = json.loads((out/"build/report.json").read_bytes())
        need(cold_report["status"] == "PASS_PUBLIC_SOURCE_CHAIN_AND_ONE_ACTUAL2904_COLD_BUILD"
             and cold_report["actual_cold_builds"] == 1 and cold_report["functions"] == 2904
             and cold_report["objects"] == 55 and cold_report["native_processes"] == 56
             and cold_report["source_only_parent_chain"] == [2849,2873,2876,2885,2894,2895]
             and cold_report["whole_original_source_inverses"], "entire independent source chain and actual cold")
        need(pin(cold/"aggregate.hepta") == dict(bytes=9536677,sha256=SOURCE)
             and pin(cold/"native/heptatorch") == dict(bytes=10952704,sha256=NATIVE), "whole actual newly built image")
        bound_before = binding.bind(cold/"build.json",cold/"native/heptatorch")
        complete_profile(bound_before)
        save(out/"complete-build-binding-before-all-populations.json",bound_before)
        terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/ENVIRONMENT),
            "--repository",str(copied),"--prefix",str(args.reference_prefix.absolute()),
            "--output",str(out/"environment")],out/"processes/04-fresh-reference-environment",9000))
        environment = json.loads((out/"environment/report.json").read_bytes())
        need(environment["status"] == "PASS_FRESH_FIXED_REFERENCE_ENVIRONMENT_AND_ACTUAL_IMPORT"
             and environment["actual_Torch_import_executed"]
             and environment["python_identity"]["sha256"] == "e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f"
             and environment["wheel_identity"] == dict(bytes=209530490,sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"),
             "complete actual fixed interpreter and wheel identity")
        terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/"tests/typed_leaf_four_active4_v1/reference.py"),
            "--python",environment["python"],"--wheel",environment["wheel"],
            "--fixture",str(copied/"tests/typed_leaf_four_active4_v1/fixture/four-active4.py"),
            "--basis",str(copied/"tests/typed_leaf_interleave32_v1/fixture/interleaved32.py"),
            "--source-admission",str(copied/"tests/typed_leaf_four_active4_v1/source-admission.json"),
            "--output",str(out/"four-reference")],out/"processes/05-fresh-four-reference",1200))
        reference4 = json.loads((out/"four-reference/qualification.json").read_bytes())
        need(reference4["status"] == "PASS_FRESH_FOUR_ACTIVE4_COMPLETE_THREE_LOADED_TORCH_REFERENCE"
             and reference4["cases"] == 4 and reference4["backward_calls"] == 12
             and reference4["exact_observer_inverse"] and reference4["all_four_helper_pins"]
             and reference4["actual_Torch_executed"], "all four fresh reference cases and original identity predicates")
        terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/TEST/"run-four.py"),
            "--build",str(cold),"--binding",str(copied/BINDING),
            "--fixture",str(copied/"tests/typed_leaf_four_active4_v1/fixture/four-active4.py"),
            "--reference",str(out/"four-reference/actual/report.json"),"--output",str(out/"four-native")],
            out/"processes/06-complete-four-native",1200))
        four = json.loads((out/"four-native/qualification.json").read_bytes())
        need(four["status"] == "PASS_ACTUAL2904_FOUR_ACTIVE4_COMPLETE_NATIVE_PREDICATES"
             and four["cases"] == 4 and four["backward_calls"] == 12 and four["frames"] == 168
             and four["owner_observations"] == 636 and four["all_owner_gzip_crc_and_EOF"]
             and four["original_observer_assertions_preserved"] and four["actual_native_executed"]
             and four["complete_build_binding_before_after_identical"], "complete original four-case native and Owner predicates")
        print(json.dumps(dict(stage="starting",name="complete-original56")),flush=True)
        terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/TEST/"run-inherited56.py"),
            "--repository",str(copied),"--build",str(cold),"--python",environment["python"],
            "--wheel",environment["wheel"],"--output",str(out/"original56")],
            out/"processes/07-complete-original56",5000))
        old56 = json.loads((out/"original56/qualification.json").read_bytes())
        need(old56["status"] == "PASS_ACTUAL2904_COMPLETE_ORIGINAL32_AND24"
             and old56["cases"] == 56 and old56["backward_calls"] == 168
             and old56["frames"] == 2352 and old56["owner_observations"] == 8904
             and old56["whole_original_supervisor_inverses"]
             and old56["all_original_numeric_Version_physical_storage_held_Owner_release_assertions"]
             and old56["complete_source_and_build_before_after"]
             and old56["actual_fresh_pinned_Torch_executed"] and old56["actual_HIA_executed"],
             "all original32 and original24 assertions actually passed on this same image")
        print(json.dumps(dict(stage="starting",name="complete-original816")),flush=True)
        terminals.append(builder.run([sys.executable,"-I","-S","-B",str(copied/TEST/"original816/run.py"),
            "--basis",str(basis),"--manifest",str(manifest),"--binding",str(copied/BINDING),
            "--inputs",str(current),"--admission",str(source_admission),"--build",str(cold),
            "--output",str(out/"original816")],out/"processes/08-complete-original816",15000))
        old816 = json.loads((out/"original816/qualification.json").read_bytes())
        need(old816["status"] == "PASS_ACTUAL2904_ALL816_COMPLETE_ORIGINAL_NATIVE_GATES"
             and old816["cases"] == 816 and old816["populations"] == 8
             and old816["frames"] == 33372 and old816["owner_snapshots"] == 121224
             and old816["native_sha256"] == NATIVE and old816["source_sha256"] == SOURCE
             and old816["full55_object56_native_process17_input3_outer_process_binding_before_after"]
             and old816["exact_154_original_numerical_observer_reference_files_unchanged"]
             and old816["four_profile_wrappers_complete_2848_source_inverses"]
             and old816["all_original_numerical_Version_held_storage_Owner_release_assertions_preserved"]
             and old816["all_unique_Owner_capsules_full_SHA_length_GZIP_CRC_EOF_read"],
             "all eight complete original populations and entire Owner readback on this same new image")
        bound_after = binding.bind(cold/"build.json",cold/"native/heptatorch")
        complete_profile(bound_after)
        save(out/"complete-build-binding-after-all-populations.json",bound_after)
        need(bound_after == bound_before, "all complete cold artifacts unchanged across every population")
        result = dict(status="PASS_ONE_ACTUAL2904_COLD_AND_COMPLETE_FOUR4_ORIGINAL56_ORIGINAL816",
            source_sha256=SOURCE,native_sha256=NATIVE,functions=2904,actual_cold_builds=1,
            objects=55,native_build_processes=56,outer_inputs=17,outer_build_processes=3,
            four_axis_cases=4,original56_cases=56,original816_cases=816,total_native_cases=876,
            frames=35892,owner_observations=130764,
            original816_populations=[dict(name=n,cases=c) for n,c in POPULATIONS],
            fresh_fixed_Torch_reference_cases=60,immutable_original816_references_reused=True,
            all_original_numerical_Version_physical_storage_held_Owner_release_assertions_preserved=True,
            complete_source_inverses_and_all55_object_binding_before_after=True,
            every_unique_Owner_length_SHA256_gzip_CRC_EOF_verified=True,
            original_population_deadlines_and_original816_pidfd_cleanup_predicates_unchanged=True,
            cold_qualification=pin(out/"build/report.json"),four_axis_qualification=pin(out/"four-native/qualification.json"),
            original56_qualification=pin(out/"original56/qualification.json"),
            original816_qualification=pin(out/"original816/qualification.json"),terminals=terminals,
            actual_new_HIA_application_executed=True,actual_fresh_fixed_Torch_executed=True,
            old_unknown19713_restarted=False,old_unknown83086_restarted=False,
            prior_numeric_qualification_transferred=False,complete_fixed_private17467_claimed=False,
            full_pytorch_rewrite_complete=False)
        save(out/"qualification.json",result)
        print(json.dumps({k:result[k] for k in ("status","source_sha256","native_sha256",
            "actual_cold_builds","total_native_cases","frames","owner_observations")},sort_keys=True),flush=True)
    except BaseException:
        save(out/"failure.json",dict(status="FAIL_ACTUAL2904_COMPLETE876_PIPELINE",
            traceback=traceback.format_exc(),complete_returned_terminals=terminals,
            partial_populations_not_promoted=True,old_unknown19713_restarted=False))
        raise
    finally:
        after = census(repo,pins)
        copied_after = census(copied,pins)
        save(out/"source-inputs-after.json",after)
        save(out/"copied-source-inputs-after.json",copied_after)
        need(after == before == copied_after
             and pin(lock_path)["sha256"] == args.source_lock_sha256, "all fixed source inputs unchanged")
        need(checker.verify(copied,pins) == inverses, "all complete source inverses unchanged")
        if bound_before is not None and bound_after is None:
            failure_binding = binding.bind(cold/"build.json",cold/"native/heptatorch")
            save(out/"complete-build-binding-after-failure.json",failure_binding)
            need(failure_binding == bound_before, "all complete original cold artifacts unchanged after failure")


if __name__ == "__main__":
    main()
