#!/usr/bin/env python3
"""Recheck one exact retained options2317 artifact with a one-line census correction."""
import argparse
import contextlib
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import signal
import stat
import subprocess
import sys
import time
import traceback
import urllib.error
import urllib.parse
import urllib.request
import zipfile

REPOSITORY = "TrillionniumFoundation/HeptaTorch"
PRODUCER_COMMIT = "c6a6097980665be90f488de6877337b1d551add8"
COMPILER_COMMIT = "f33d8da316de8fdf27b504371f1a5310997ff548"
PRODUCER_RUN = 49563756834
PRODUCER_JOB = 152610230512
ARTIFACT_ID = 16894539816
ARTIFACT_NAME = "hia-typed-owned-options-training-49563756834-1"
ARTIFACT_BYTES = 186079739
ARTIFACT_SHA = "e7cf25e888381fe1381426cffd3c9ef9bafe6ad642a3580dd7c7513ec34060a2"
ORIGINAL_ROOT = Path("/home/runner/work/HeptaTorch/HeptaTorch")
ORIGINAL_TEMP = Path("/home/runner/work/_temp/hia-typed-owned-options-training")
ORIGINAL_VERIFIER = "tests/typed_owned_options_training_v1/verify.py"
ORIGINAL_VERIFIER_SHA = "4ea5e25025b654cd44617bc4e244d36a29effb797f033628a33eb5b2dd270eeb"
CORRECTED_VERIFIER_SHA = "4c853d11fa879d67a125b9ba2ff3df464d2d06da7f539c6e320682eeead852e3"
OLD_LINE = "        tree_census[str(directory)] = [str(path.relative_to(directory)) for path in files]\n"
NEW_LINE = "        tree_census[str(directory)] = sorted(str(path.relative_to(directory)) for path in files)\n"
CAS_SHA = "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b"
ROOTS = {"application", "toolchain", "linker32", "linker-image16", "evidence"}
SOURCE_PINS = {
    "tests/typed_owned_sgd_options_v1/run.py": "e71f22e1ea01d8885565dd9942c1d563956d4513365fee1b3bc333d6bad9882b",
    "tests/typed_owned_sgd_options_v1/owner_replay.py": "43b2a243b2bd3c2446b82894ee185c81d7de456dc065894e49be80dfa1e13fa5",
    "tests/typed_owned_sgd_options_v1/owner_replay_mode0.py": "748dab806911bf6f8f34f14ea0ea25259e933d554a76f271f0f0e27bd00febcd",
    "tests/typed_owned_sgd_captured_v1/run.py": "21d34283924777fde54f7a56c2e2b988b26a1b73ad01a29aa648f7377327d7d0",
    "tests/typed_owned_sgd_captured_v1/owner_replay.py": "f73bc0cfcc5726419776203e7c89d4ac77dddc0abf4775772cfbced0d9a55566",
    "tests/typed_owned_momentum_view_v1/run.py": "6475b79a9c30819cee892446164dfd8565befcb4cdcbd9b5e3ed9d36eac17fbf",
    "tests/rankn_views/owner_cas.py": CAS_SHA,
}
SUCCESS_STEPS = (
    "Admit the complete mode-zero and integration driver sources",
    "Build the native HIA compiler and linker",
    "Reconstruct and cold-build the complete typed training application",
    "Install and verify the complete fixed Torch reference environment",
    "Collect all320 original actual Torch options trajectories under supervision",
    "Compare the complete original320 population in captured mode",
    "Compare every whole successful original trajectory in atomic mode zero",
    "Execute unchanged captured96 and genuine momentum-view12 on the same image",
    "Recheck the official wheel members and all private reference imports",
    "Preserve complete builds observations process streams and partial failures",
)
FAILED_STEP = "Require one exact cold image and every complete declared options gate"


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary retained input: " + str(path))
    digest, count = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for data in iter(lambda: stream.read(1 << 20), b""):
            digest.update(data)
            count += len(data)
    return dict(bytes=count, sha256=digest.hexdigest())


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def read(path):
    return json.loads(path.read_bytes())


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def matches(path, pin):
    need(identity(path) == {key: pin[key] for key in ("bytes", "sha256")},
         "complete retained identity: " + str(path))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def api_request(path):
    token = os.environ.get("GITHUB_TOKEN")
    need(bool(token), "read-only Actions token is available")
    return urllib.request.Request(
        "https://api.github.com/repos/" + REPOSITORY + path,
        headers={"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "HeptaTorch-retained-options-readback"})


def api_json(path, output):
    with urllib.request.build_opener(NoRedirect).open(api_request(path), timeout=60) as response:
        raw = response.read()
    output.write_bytes(raw)
    return json.loads(raw)


def download(output):
    run = api_json("/actions/runs/" + str(PRODUCER_RUN), output / "original-run-api.json")
    need(run["id"] == PRODUCER_RUN and run["head_sha"] == PRODUCER_COMMIT
         and run["status"] == "completed" and run["conclusion"] == "failure"
         and run["run_attempt"] == 1 and run["event"] == "push"
         and run["repository"]["full_name"] == REPOSITORY,
         "exact original failed first-attempt producer run")
    jobs = api_json("/actions/runs/" + str(PRODUCER_RUN) + "/attempts/1/jobs?per_page=100",
                    output / "original-jobs-api.json")
    need(jobs["total_count"] == len(jobs["jobs"]) == 1, "complete original producer job inventory")
    job, = jobs["jobs"]
    need(job["id"] == PRODUCER_JOB and job["name"] == "cpu-native"
         and job["status"] == "completed" and job["conclusion"] == "failure", "exact original CPU job")
    steps = {step["name"]: step for step in job["steps"]}
    need(all(steps[name]["status"] == "completed" and steps[name]["conclusion"] == "success"
             for name in SUCCESS_STEPS), "all original numerical, build, custody and upload steps succeeded")
    need(steps[FAILED_STEP]["conclusion"] == "failure", "original final verifier failure remains disclosed")
    artifact = api_json("/actions/artifacts/" + str(ARTIFACT_ID), output / "original-artifact-api.json")
    need(artifact["id"] == ARTIFACT_ID and artifact["name"] == ARTIFACT_NAME
         and artifact["size_in_bytes"] == ARTIFACT_BYTES and not artifact["expired"]
         and artifact["digest"] == "sha256:" + ARTIFACT_SHA
         and artifact["workflow_run"]["id"] == PRODUCER_RUN
         and artifact["workflow_run"]["head_sha"] == PRODUCER_COMMIT,
         "exact retained original artifact metadata")
    request = api_request("/actions/artifacts/" + str(ARTIFACT_ID) + "/zip")
    try:
        response = urllib.request.build_opener(NoRedirect).open(request, timeout=60)
    except urllib.error.HTTPError as error:
        if error.code not in (302, 303, 307, 308):
            raise
        location = error.headers["Location"]
        error.close()
        parsed = urllib.parse.urlsplit(location)
        need(parsed.scheme == "https" and parsed.hostname and not parsed.username and not parsed.password,
             "HTTPS artifact delivery URL")
        # The signed storage request deliberately carries no GitHub token.
        response = urllib.request.urlopen(
            urllib.request.Request(location, headers={"User-Agent": "HeptaTorch-retained-options-readback"}),
            timeout=60)
    archive = output / ("original-artifact-" + str(ARTIFACT_ID) + ".zip")
    count, digest = 0, hashlib.sha256()
    with response, archive.open("xb") as stream:
        for data in iter(lambda: response.read(1 << 20), b""):
            count += len(data)
            need(count <= ARTIFACT_BYTES, "artifact cannot exceed its exact admitted extent")
            digest.update(data)
            stream.write(data)
    need(count == ARTIFACT_BYTES and digest.hexdigest() == ARTIFACT_SHA,
         "entire original artifact ZIP byte count and SHA256")
    return archive


def extract(archive, output):
    need(not ORIGINAL_TEMP.exists(), "fresh original absolute evidence prefix")
    ORIGINAL_TEMP.mkdir(parents=True, exist_ok=False)
    files, names, roots = {}, set(), set()
    with zipfile.ZipFile(archive) as source:
        for item in source.infolist():
            name = item.filename
            relative = PurePosixPath(name.rstrip("/"))
            need(name and "\0" not in name and "\\" not in name and not relative.is_absolute()
                 and relative.parts and all(part not in ("", ".", "..") for part in relative.parts)
                 and relative.as_posix() == name.rstrip("/") and name not in names,
                 "unique ordinary relative artifact member")
            names.add(name)
            need(relative.parts[0] in ROOTS and not (item.flag_bits & 1), "declared unencrypted artifact roots")
            roots.add(relative.parts[0])
            mode = stat.S_IFMT(item.external_attr >> 16)
            need(mode in (0, stat.S_IFDIR if item.is_dir() else stat.S_IFREG),
                 "artifact contains only ordinary directories and files")
            target = ORIGINAL_TEMP.joinpath(*relative.parts)
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            digest, count = hashlib.sha256(), 0
            with source.open(item) as incoming, target.open("xb") as outgoing:
                for data in iter(lambda: incoming.read(1 << 20), b""):
                    digest.update(data)
                    count += len(data)
                    outgoing.write(data)
            need(count == item.file_size, "whole artifact member extent and ZIP CRC checked")
            files[str(relative)] = dict(bytes=count, sha256=digest.hexdigest())
    need(roots == ROOTS and files, "all five original artifact trees retained")
    census = dict(files=files, directories=sorted(
        str(path.relative_to(ORIGINAL_TEMP)) for path in ORIGINAL_TEMP.rglob("*") if path.is_dir()))
    save(output / "original-zip-members.json", census)
    recheck_tree(census)
    return census


def recheck_tree(census):
    paths = list(ORIGINAL_TEMP.rglob("*"))
    need(not any(path.is_symlink() for path in paths), "no restored evidence symlinks")
    need(sorted(str(path.relative_to(ORIGINAL_TEMP)) for path in paths if path.is_file())
         == sorted(census["files"]), "exact complete restored file census")
    need(sorted(str(path.relative_to(ORIGINAL_TEMP)) for path in paths if path.is_dir())
         == census["directories"], "exact complete restored directory census")
    for relative, pin in census["files"].items():
        matches(ORIGINAL_TEMP / relative, pin)


def derive(output):
    original = ORIGINAL_ROOT / ORIGINAL_VERIFIER
    raw = original.read_bytes()
    need(hashlib.sha256(raw).hexdigest() == ORIGINAL_VERIFIER_SHA, "exact original whole verifier")
    body = raw.decode("utf-8")
    need(body.count(OLD_LINE) == 1 and NEW_LINE not in body, "one exact original census assignment")
    corrected = body.replace(OLD_LINE, NEW_LINE, 1)
    need(corrected.replace(NEW_LINE, OLD_LINE, 1) == body
         and hashlib.sha256(corrected.encode()).hexdigest() == CORRECTED_VERIFIER_SHA,
         "complete one-line correction and complete original byte inverse")
    actual = output / "corrected-verifier.py"
    actual.write_text(corrected)
    compile(raw, str(original), "exec", dont_inherit=True, optimize=0)
    compiled = compile(corrected, str(actual), "exec", dont_inherit=True, optimize=0)
    directories = ("options-native320", "options-mode0-native280", "ancestors", "options-reference320")
    ordering = {}
    for name in directories:
        directory = ORIGINAL_TEMP / "evidence" / name
        paths = sorted(path for path in directory.rglob("*") if path.is_file())
        old = [str(path.relative_to(directory)) for path in paths]
        fixed = sorted(old)
        mismatch = next((i for i, pair in enumerate(zip(old, fixed)) if pair[0] != pair[1]), None)
        ordering[name] = dict(files=len(old), old_and_corrected_order_equal=old == fixed,
                              first_different_index=mismatch,
                              first_old=None if mismatch is None else old[mismatch],
                              first_corrected=None if mismatch is None else fixed[mismatch])
    need(any(not row["old_and_corrected_order_equal"] for row in ordering.values()),
         "retained actual file names reproduce the original ordering defect")
    proof = dict(original_path=str(original), original=identity(original),
                 executing_consumer_path=str(actual), executing_consumer=identity(actual),
                 logical_file_context=str(original), compiled_code_filename=str(actual),
                 exact_removed_line=OLD_LINE, exact_added_line=NEW_LINE,
                 complete_original_byte_inverse=True, original_producer_file_overwritten=False,
                 numerical_population_state_lifetime_and_custody_predicates_unchanged=True,
                 retained_file_ordering_reproduction=ordering)
    save(output / "verifier-derivation.json", proof)
    return compiled, proof


def corrected_consumer(compiled, proof, output):
    logical = ORIGINAL_ROOT / ORIGINAL_VERIFIER
    scope = {"__name__": "options_retained_corrected_consumer", "__file__": str(logical), "__package__": None}
    original_argv = sys.argv
    receipt = dict(method="exec compiled corrected consumer in explicit original file context",
                   derived_consumer=proof["executing_consumer"], original_producer=proof["original"],
                   pid=os.getpid(), started=False, completed=False,
                   fresh_native_execution=False, fresh_torch_execution=False)
    try:
        sys.argv = [str(output / "corrected-verifier.py"), "--application", str(ORIGINAL_TEMP / "application"),
                    "--evidence", str(ORIGINAL_TEMP / "evidence"), "--output", str(output / "integration.json")]
        with (output / "corrected-verifier.stdout").open("x") as stdout, (
                output / "corrected-verifier.stderr").open("x") as stderr:
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                receipt["started"] = True
                exec(compiled, scope)
                need(scope["ROOT"] == ORIGINAL_ROOT, "original verifier dependency context preserved")
                scope["main"]()
                receipt["completed"] = True
    finally:
        sys.argv = original_argv
        for name in ("stdout", "stderr"):
            path = output / ("corrected-verifier." + name)
            if path.is_file():
                receipt[name] = identity(path)
        save(output / "corrected-verifier-execution.json", receipt)
    matches(logical, proof["original"])
    matches(output / "corrected-verifier.py", proof["executing_consumer"])
    integration = read(output / "integration.json")
    need(integration["status"] == "PASS_OPTIONS2317_PRIVATE_REFERENCE_AND_NATIVE_GATES",
         "every original aggregate predicate passes after only census normalization")
    return integration


def replay_child(script, records, target):
    target.mkdir(parents=True, exist_ok=False)
    argv = [sys.executable, "-I", "-S", "-B", str(script), "--records", str(records),
            "--repository", str(ORIGINAL_ROOT), "--output", str(target / "report.json"),
            "--negative-control", str(target / "negative-control")]
    receipt = dict(argv=argv, producer=identity(script), started=False, exit_code=None,
                   timed_out=False, timeout_seconds=1800, actual_native_executed=False,
                   actual_torch_executed=False, descendant_new_session_cleanup_claimed=False)
    process, started = None, time.monotonic()
    try:
        with (target / "stdout").open("xb") as stdout, (target / "stderr").open("xb") as stderr:
            process = subprocess.Popen(argv, stdout=stdout, stderr=stderr, start_new_session=True)
            receipt.update(started=True, pid=process.pid)
            try:
                receipt["exit_code"] = process.wait(timeout=1800)
            except subprocess.TimeoutExpired:
                receipt["timed_out"] = True
                raise
        need(receipt["exit_code"] == 0, "complete original physical reader: " + str(target / "stderr"))
        matches(script, receipt["producer"])
    finally:
        if process is not None and process.poll() is None:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            process.wait(timeout=30)
        receipt["elapsed_seconds"] = time.monotonic() - started
        for name in ("stdout", "stderr"):
            if (target / name).is_file():
                receipt[name] = identity(target / name)
        save(target / "process.json", receipt)
    return read(target / "report.json")


def compare_replay(previous, fresh):
    need(previous.keys() == fresh.keys(), "all original physical reader report fields retained")
    for key in previous:
        if key != "negative_control":
            need(previous[key] == fresh[key], "unchanged complete physical replay result: " + key)
    for result in (previous, fresh):
        need(result["status"] == "PASS_COMPLETE_RECORDED_OWNER_READBACK"
             and result["all_selected_case_snapshots_read"] and result["exact_manifest_and_block_census"]
             and result["negative_control"]["original_untouched"]
             and result["negative_control"]["corruption_refused"], "full replay and actual corruption refusal")
    need(previous["negative_control"]["original_block"] == fresh["negative_control"]["original_block"],
         "same actual original block challenged again")
    # Temporary locations and compressor bytes belong to the new corruption
    # attempt; neither is represented as an original producer identity.


def view_readback(output):
    directory = ORIGINAL_TEMP / "evidence/ancestors/view-lifetimes12"
    report = read(directory / "report.json")
    need(report["status"] == "PASS_NATIVE_TYPED_OWNED_MOMENTUM_VIEW_LIFETIME"
         and report["cases_executed"] == len(report["cases"]) == 12
         and report["all_inputs_unchanged"], "original complete momentum-view12 report")
    wanted = {(dtype, rank, count) for dtype in (5, 6) for rank in (5, 64) for count in (0, 1, 33)}
    need({(row["dtype"], row["rank"], row["count"]) for row in report["cases"]} == wanted
         and all(row["all_eight_tables_reclaimed"] for row in report["cases"]), "all twelve original view lifetimes")
    for path, pin in report["inputs"].items():
        matches(path, pin)
    for pin in report["dependencies"].values():
        matches(pin["path"], pin)
    cas = module(ORIGINAL_ROOT / "tests/rankn_views/owner_cas.py", "retained_view_lossless_cas")
    reader = cas.Reader(directory / "owner-cas")
    observations = logical_bytes = 0
    names = {"d%d-r%d-n%d" % triple for triple in wanted}
    need({path.parent.name for path in directory.glob("d*/owners.json")} == names,
         "exact original view snapshot case census")
    for path in sorted(directory.glob("d*/owners.json")):
        rows = read(path)
        need(rows, "each original view case retained physical observations")
        for row in rows:
            raw = reader.get(row["sha256"], row["bytes"])
            need(len(raw) == row["bytes"] and hashlib.sha256(raw).hexdigest() == row["sha256"],
                 "complete original view Owner")
            observations += 1
            logical_bytes += len(raw)
    owners = list((directory / "owner-cas/owners").glob("*.json"))
    blocks = list((directory / "owner-cas/blocks").glob("*.gz"))
    storage = report["owner_storage"]
    need({path.stem for path in owners} == reader.used_owners
         and {path.stem for path in blocks} == reader.used_blocks
         and observations == storage["actual_observations"] == report["all_raw_owner_observations_read_back"]
         and logical_bytes == storage["cumulative_raw_bytes"]
         and len(owners) == storage["unique_owners"] and len(blocks) == storage["unique_blocks"]
         and sum(path.stat().st_size for path in blocks) == storage["stored_compressed_block_bytes"],
         "every view Owner manifest, block, extent and complete replay denominator")
    result = dict(status="PASS_COMPLETE_RETAINED_VIEW12_OWNER_READBACK", cases=12,
                  owner_observations=observations, cumulative_raw_bytes=logical_bytes,
                  unique_owners=len(owners), unique_blocks=len(blocks),
                  native_report=identity(directory / "report.json"), cas_reader=identity(
                      ORIGINAL_ROOT / "tests/rankn_views/owner_cas.py"),
                  actual_native_executed=False, actual_torch_executed=False)
    save(output / "view12-owner-readback.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--consumer-admission", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    output = args.output.absolute()
    need(not output.is_relative_to(ORIGINAL_TEMP) and not output.is_relative_to(ORIGINAL_ROOT),
         "new consumer outputs stay outside both frozen original trees")
    output.mkdir(parents=True, exist_ok=False)
    report = dict(schema="heptatorch.options2317.retained-corrected-readback.v1", status="RUNNING",
                  original_run_id=PRODUCER_RUN, original_run_attempt=1, original_commit=PRODUCER_COMMIT,
                  original_artifact_id=ARTIFACT_ID, original_artifact_sha256=ARTIFACT_SHA,
                  original_run_conclusion="failure", fresh_native_execution=False, fresh_torch_execution=False,
                  original_numerical_execution_claimed_fresh=False, producer_records_rewritten=False,
                  original_reference_installation_present_in_artifact=False,
                  live_reference_installation_reverification_claimed=False,
                  original_inode_or_permission_metadata_restored_claimed=False,
                  public_pytorch_declaration_closure_claimed=False, original35_qualification_claimed=False,
                  repository_default_promoted=False, full_pytorch_rewrite_complete=False)
    started = time.monotonic()
    try:
        need(Path.cwd().resolve() == ORIGINAL_ROOT
             and Path(os.environ["GITHUB_WORKSPACE"]).resolve() == ORIGINAL_ROOT
             and Path(os.environ["RUNNER_TEMP"]).resolve() == ORIGINAL_TEMP.parent,
             "exact original workspace and temporary prefixes; no report path rewriting")
        need(subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ORIGINAL_ROOT, text=True).strip()
             == PRODUCER_COMMIT, "exact original HeptaTorch producer checkout")
        need(subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ORIGINAL_ROOT / ".toolchain/hepta",
                                     text=True).strip() == COMPILER_COMMIT, "exact original compiler-source checkout")
        admission = read(args.consumer_admission)
        need(admission["status"] == "PASS_RETAINED_READER_SOURCE_ADMISSION"
             and admission["consumer_commit"] == os.environ["GITHUB_SHA"], "new consumer source provenance")
        for path, pin in admission["files"].items():
            matches(path, pin)
        need(str(Path(__file__).resolve()) in admission["files"], "this actual consumer was admitted")
        report["consumer_admission"] = identity(args.consumer_admission)
        report["consumer_commit"] = admission["consumer_commit"]
        report["consumer_sources"] = admission["files"]
        source_pins = {}
        for relative, expected in SOURCE_PINS.items():
            path = ORIGINAL_ROOT / relative
            pin = identity(path)
            need(pin["sha256"] == expected, "unchanged whole original physical reader: " + relative)
            source_pins[str(path)] = pin
        archive = download(output)
        report["original_zip"] = identity(archive)
        census = extract(archive, output)
        compiled, proof = derive(output)
        integration = corrected_consumer(compiled, proof, output)
        evidence = ORIGINAL_TEMP / "evidence"
        replays = []
        for label, package, reader, records, old_report in (
            ("mode1-320", "typed_owned_sgd_options_v1", "owner_replay.py",
             evidence / "options-native320", evidence / "options-owner-replay320.json"),
            ("mode0-280", "typed_owned_sgd_options_v1", "owner_replay_mode0.py",
             evidence / "options-mode0-native280", evidence / "options-mode0-owner-replay280.json"),
            ("captured96", "typed_owned_sgd_captured_v1", "owner_replay.py",
             evidence / "ancestors/captured-native96", evidence / "ancestors/captured-owner-replay96.json"),
        ):
            fresh = replay_child(ORIGINAL_ROOT / "tests" / package / reader, records, output / label)
            compare_replay(read(old_report), fresh)
            replays.append(fresh)
        views = view_readback(output)
        captured = module(ORIGINAL_ROOT / "tests/typed_owned_sgd_captured_v1/run.py", "retained_captured_reader")
        fixtures = module(ORIGINAL_ROOT / "tests/typed_owned_sgd_captured_v1/cases.py", "retained_captured_cases")
        samples, rows, reference = captured.read_reference(evidence / "ancestors/captured-reference96", fixtures)
        native96 = read(evidence / "ancestors/captured-native96/report.json")
        need(len(samples) == len(rows) == 96 and native96["actual_reference"] == reference
             and native96["selected_case_ids"] == [sample["id"] for sample in samples]
             and native96["reference_mismatches"] == 0 and native96["all_selected_cases_reclaimed"],
             "original complete captured96 reference binding and numerical outcomes retained")
        recheck_tree(census)
        matches(archive, dict(bytes=ARTIFACT_BYTES, sha256=ARTIFACT_SHA))
        for path, pin in source_pins.items():
            matches(path, pin)
        matches(args.consumer_admission, report["consumer_admission"])
        for path, pin in admission["files"].items():
            matches(path, pin)
        for path, pin in integration["bound_records"].items():
            matches(path, pin)
        report.update(
            status="PASS_RETAINED_OPTIONS2317_CORRECTED_CENSUS_AND_FULL_OWNER_READBACK",
            corrected_verifier=proof, original_integration_result=identity(output / "integration.json"),
            original_all320_and_successful280_predicates_preserved=True,
            original_captured96_and_view12_predicates_preserved=True,
            exact_zip_and_all_restored_members_rechecked=True,
            complete_restored_files=len(census["files"]), complete_restored_directories=len(census["directories"]),
            complete_physical_owner_observations=sum(row["owner_observations"] for row in replays)
                                                + views["owner_observations"],
            complete_physical_owner_logical_bytes=sum(row["cumulative_raw_bytes"] for row in replays)
                                                 + views["cumulative_raw_bytes"],
            unchanged_original_replay_results=True, fresh_private_corruption_refusals=3,
            all_original_reports_and_producer_sources_unchanged=True, consumer_sources_unchanged=True,
            retained_original_reference_custody_predicates_passed=True,
            original_run_failure_superseded_only_for_aggregate_census=True)
    except BaseException as error:
        report.update(status="FAIL_RETAINED_OPTIONS2317_READBACK", error_type=type(error).__name__,
                      error=str(error), traceback=traceback.format_exc())
        traceback.print_exc()
        raise
    finally:
        report["elapsed_seconds"] = time.monotonic() - started
        save(output / "report.json", report)
    print(json.dumps({key: report[key] for key in (
        "status", "original_run_id", "original_artifact_id", "complete_restored_files",
        "complete_physical_owner_observations", "fresh_native_execution", "fresh_torch_execution")},
        sort_keys=True))


if __name__ == "__main__":
    main()
