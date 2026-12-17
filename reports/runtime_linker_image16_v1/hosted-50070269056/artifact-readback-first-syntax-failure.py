"""Full archived-byte readback of the one independent hosted runtime dual cold.

No archived path is relabelled as a fresh physical build. The original producer
records remain intact; this consumer verifies ZIP bytes, their complete custody
join, every native process artifact, and the preserved source derivations.
"""
import base64
import hashlib
import json
from pathlib import Path, PurePosixPath
import stat
import sys
import types
import zipfile

ROOT = Path(__file__).resolve().parent
ARCHIVE = ROOT / "HeptaTorch_RuntimeImage16_IndependentDualCold_50070269056_Original.zip"
ARCHIVE_SHA = "b9a7f0263e77f39b1a1e38128e8207489abfcfe7d07d30c3c28f74c42ccb5642"
HOST_ROOT = "/home/runner/work/_temp/runtime-image16-50070269056-1"
COMMIT = "486a311f1103b744c26552180cc1cc601c64bf86"
NATIVE = "083667843c5ff479e5a282c0fc5053c75257c696291a4c9baf4f2ad0de2bee89"
LABELS = ("01-compile-original-runtime", "02-link-original-runtime", "03-compile-bootstrap",
          "04-link-bootstrap", "05-compile-runtime-image16", "06-link-runtime-image16")
PINS = {
    ".github/workflows/hia-runtime-linker-image16-cold.yml": (2725, "6d3995deded0c547b8fdad3918f37ce4e10c1d298fb23abd7930f8d9428d6ef0"),
    "tools/ci/runtime_linker_image16_cold_v1/run.py": (29892, "904fa8f365209f8bffe48bcf495347c24c6c969c12a9f48e47a3e4b089cba311"),
    "tools/ci/runtime_linker_image16_cold_v1/source_review.py": (12679, "e17d7b196156c097c253bca86efc69645fc1f43162da2fcafd9aede2074e3238"),
    "tools/current_runtime/runtime_linker_image16_v1/build.py": (18624, "122d67f6d630d8a083ed1d70928b2d4ae0c4bc23a092b46afdf9c66c54725c8f"),
    "tools/current_runtime/runtime_linker_image16_v1/source.py": (4326, "57bbcd90b3d05b7a0f157527e6947a0cfeabb17b5f314a15ce78ace47a50ffa6"),
    "tools/current_runtime/runtime_linker_image16_v1/native-lock.json": (587, "75feb61b9c401f183b6e34275e290102aaf65f5d45fa0e1fdaf6b457277ea0a6"),
}


def need(value, message):
    if not value:
        raise ValueError("runtime hosted artifact readback: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def original_name(absolute):
    need(type(absolute) is str and absolute.startswith(HOST_ROOT + "/"),
         "every absolute build artifact belongs to the exact original hosted output root")
    suffix = absolute[len(HOST_ROOT) + 1:]
    need(str(PurePosixPath(suffix)) == suffix and not PurePosixPath(suffix).is_absolute()
         and ".." not in PurePosixPath(suffix).parts, "canonical original artifact projection")
    return suffix


def module(raw, path, name):
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    try:
        exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    finally:
        del sys.modules[name]
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated asserted byte reader")
    start_stat = ARCHIVE.stat()
    need(start_stat.st_size == 22513791, "complete original GitHub artifact byte length")
    with ARCHIVE.open("rb") as stream:
        need(hashlib.file_digest(stream, "sha256").hexdigest() == ARCHIVE_SHA,
             "complete artifact SHA supplied by the original GitHub artifact record")
    with zipfile.ZipFile(ARCHIVE) as archive:
        infos = archive.infolist()
        need(len(infos) == 582 and len({row.filename for row in infos}) == 582,
             "the entire original artifact member population")
        for info in infos:
            name = PurePosixPath(info.filename)
            need(str(name) == info.filename and not name.is_absolute() and ".." not in name.parts
                 and "\\" not in info.filename and not info.is_dir()
                 and stat.S_ISREG(info.external_attr >> 16), "canonical regular ZIP member, no aliases or links")

        def read(name):
            need(name in names, "referenced artifact member is present")
            return archive.read(name)  # ZipExtFile checks the complete CRC at EOF.

        names = {row.filename for row in infos}

        def scan():
            rows = {}
            for info in infos:
                digest, count = hashlib.sha256(), 0
                with archive.open(info) as stream:
                    while chunk := stream.read(1 << 20):
                        digest.update(chunk)
                        count += len(chunk)
                need(count == info.file_size, "complete member byte count and CRC/EOF")
                rows[info.filename] = dict(bytes=count, sha256=digest.hexdigest(),
                    mode=stat.S_IMODE(info.external_attr >> 16), zip_crc32=info.CRC)
            return rows

        scanned = scan()
        need(sum(row["bytes"] for row in scanned.values()) == 52697697, "complete uncompressed artifact population")
        custody = json.loads(read("custody.json"))
        need(custody["schema"] == "heptatorch.runtime-image16.hosted-complete-custody.v1"
             and custody["file_count"] == len(custody["files"]) == 581
             and custody["self_exclusions"] == ["custody.json"]
             and custody["all_files_read_twice"] is True
             and custody["numerical_qualification_transferred"] is False,
             "the complete original hosted custody ledger")
        need(set(custody["files"]) | {"custody.json"} == names, "all and only original ledger files are archived")
        for name, row in custody["files"].items():
            need({key: scanned[name][key] for key in ("bytes", "sha256", "mode")}
                 == {key: row[key] for key in ("bytes", "sha256", "mode")},
                 "every complete original file SHA, length and permission mode")
            physical = row["physical"]
            need(physical["st_size"] == row["bytes"] and physical["st_nlink"] == 1
                 and stat.S_ISREG(physical["st_mode"])
                 and stat.S_IMODE(physical["st_mode"]) == row["mode"],
                 "the original producer recorded an independent ordinary file")
        need(sum(row["bytes"] for row in custody["files"].values()) == custody["complete_bytes"] == 52445594,
             "entire ledger byte count")
        need(set(custody["directories"]) == {str(p) for name in names for p in PurePosixPath(name).parents if str(p) != "."},
             "every implicit original directory and no omitted archive subtree")

        for name, (size, digest) in PINS.items():
            raw = read("producers/" + name)
            need((len(raw), sha(raw)) == (size, digest), "all six complete frozen producers and workflow")
        code = read("producers/tools/ci/runtime_linker_image16_cold_v1/run.py")
        runner = module(code, ROOT / "archived-producer-run.py", "_runtime_archived_producer")
        review = module(read("producers/tools/ci/runtime_linker_image16_cold_v1/source_review.py"),
                        ROOT / "archived-source-review.py", "_runtime_archived_source_review")
        helper = module(read("producers/tools/current_runtime/runtime_linker_image16_v1/source.py"),
                        ROOT / "archived-source-helper.py", "_runtime_archived_source_helper")

        for folder in ("01-original-commit", "02-original-root", "03-validation-tree", "04-history-tree",
                       "blob-" + runner.ARCHIVE_BLOB, "blob-" + runner.MANIFEST_BLOB):
            response_raw = read("downloads/" + folder + "/response.json")
            terminal = json.loads(read("downloads/" + folder + "/terminal.json"))
            request = json.loads(read("downloads/" + folder + "/request.json"))
            need(terminal["status"] == "PASS_COMPLETE_READ" and terminal["complete_HTTP_body"] is True
                 and terminal["response"] == identity(response_raw)
                 and request["method"] == "GET" and request["authorization_value_recorded"] is False,
                 "each complete original fixed read-only Git transport")
        commit = json.loads(read("downloads/01-original-commit/response.json"))
        need(commit["sha"] == runner.COMMIT and commit["tree"]["sha"] == runner.ROOT_TREE,
             "fixed original source commit")
        root_tree = runner.tree(json.loads(read("downloads/02-original-root/response.json")), runner.ROOT_TREE)
        validation_tree = runner.tree(json.loads(read("downloads/03-validation-tree/response.json")), runner.VALIDATION_TREE)
        history_tree = runner.tree(json.loads(read("downloads/04-history-tree/response.json")), runner.HISTORY_TREE)
        need(root_tree["validation"]["sha"] == runner.VALIDATION_TREE
             and validation_tree["differentiable-view-r1-build-history"]["sha"] == runner.HISTORY_TREE,
             "complete recomputed Git tree chain")
        for filename, blob, size, digest in (("complete.tar.xz", runner.ARCHIVE_BLOB, 7078076, runner.ARCHIVE_SHA),
                                          ("manifest.json", runner.MANIFEST_BLOB, 586300, runner.MANIFEST_SHA)):
            obj = json.loads(read("downloads/blob-" + blob + "/response.json"))
            need(obj["sha"] == blob and obj["size"] == size and obj["encoding"] == "base64", "fixed entire Git blob")
            raw = base64.b64decode("".join(obj["content"].split()), validate=True)
            need(raw == read("downloads/" + filename) and len(raw) == size and sha(raw) == digest
                 and runner.git_blob(raw) == blob and history_tree[filename]["sha"] == blob,
                 "API bytes, retained original blob, whole SHA1 and SHA256 agree")

        private = ROOT / "readonly-recovery-inputs"
        private.mkdir(exist_ok=False)
        old_archive = private / "complete.tar.xz"
        old_archive.write_bytes(read("downloads/complete.tar.xz"))
        old_archive.chmod(0o600)
        old_manifest = json.loads(read("downloads/manifest.json"))
        complete_archive, contract_raw = runner.archive_pass(old_archive, old_manifest)
        recovery = json.loads(read("recovery.json"))
        need(recovery["status"] == "PASS_ALL_1468_ARCHIVE_MEMBERS_AND_EXACT_427_SELECTED_INPUTS_ONLY"
             and recovery["selected_inputs"] == 427 and recovery["official_source_count"] == 413
             and recovery["numerical_qualification_transferred"] is False
             and recovery["complete_fixed_2829_tree_restored"] is False,
             "exact finite hosted source restoration scope")
        for key in ("files", "directories", "complete_xz_checksum_and_EOF", "uncompressed_tar"):
            need(complete_archive[key] == recovery["complete_archive"][key], "unchanged full original archive reader result")
        need(len(recovery["source_map"]) == len(recovery["complete_archive"]["selected"]) == 427,
             "every selected input and its original source member")
        for member, target in recovery["source_map"].items():
            wanted = complete_archive["files"][member]
            got = scanned["inputs/" + target]
            need({key: got[key] for key in ("bytes", "sha256", "mode")} == wanted,
                 "all 427 archived inputs are complete exact original members")
            selected = recovery["complete_archive"]["selected"][target]
            need(selected["archive_member"] == member
                 and {key: selected[key] for key in ("bytes", "sha256", "mode")} == wanted,
                 "original input extraction record is exact")

        report = json.loads(read("report.json"))
        need(report["schema"] == "heptatorch.runtime-image16.independent-hosted-dual-cold.v1"
             and report["status"] == "PASS_NEW_HOSTED_TWO_LOCKED_RUNTIME_TOOL_COLD_BUILDS_ONLY",
             "actual independent hosted dual cold completed")
        need(report["environment"]["GITHUB_SHA"] == COMMIT
             and report["environment"]["GITHUB_RUN_ID"] == "50070269056"
             and report["environment"]["GITHUB_RUN_ATTEMPT"] == "1", "the one authorized push execution")
        for key in ("original35_qualified", "native_tensor_executed", "Torch_executed",
                    "historical_or_lost_cloud_qualification_transferred", "full_pytorch_rewrite_complete",
                    "probe_and_reordered_54_object_variants_executed"):
            need(report[key] is False, "no invented tensor or old execution qualification")
        need((report["official_sources"], report["selected_input_count"], report["archive_files"], report["actual_native_tool_processes"])
             == (413, 427, 1468, 12), "entire reported execution population")
        need(report["producer_inputs_before"] == report["producer_inputs_after"]
             and report["all_selected_inputs_before"] == report["all_selected_inputs_after"],
             "whole original physical input identities before and after both builds")
        need(set(report["producer_inputs_before"]) == set(PINS)
             and set(report["all_selected_inputs_before"]) == set(recovery["complete_archive"]["selected"]),
             "all exact producer and selected input rows")
        for relative, row in report["producer_inputs_before"].items():
            need({key: scanned["producers/" + relative][key] for key in ("bytes", "sha256", "mode")}
                 == {key: row[key] for key in ("bytes", "sha256", "mode")}, "all original producer bytes and modes")
        for relative, row in report["all_selected_inputs_before"].items():
            need(row == custody["files"]["inputs/" + relative]
                 and row == {key: value for key, value in recovery["complete_archive"]["selected"][relative].items()
                             if key != "archive_member"}, "all original input physical ledger joins")

        original = read("inputs/stack-build/sources/linker-runtime/source.hepta")
        candidate, admission = helper.transform(original)
        source_review = review.verify(original, candidate)
        need(candidate == read("reviewed-candidate.hepta")
             and admission == json.loads(read("reviewed-source-admission.json"))
             and source_review == report["independent_source_review"]
             == json.loads(read("independent-source-review.json")), "whole 44-function nine-constant inverse replay")

        births, cold_rows = set(), []
        need(len(report["outer_processes"]) == len(report["cold_builds"]) == 2, "exactly two independent cold builds")
        for index, name in enumerate(("cold-a", "cold-b")):
            build = json.loads(read(name + "/build.json"))
            checked = report["cold_builds"][index]
            need(checked["report"] == build and checked["report_identity"] == custody["files"][name + "/build.json"],
                 "entire build report and its original physical receipt")
            need(build["status"] == "PASS_LOCKED_NATIVE_RUNTIME_IMAGE16_BUILD"
                 and build["original_runtime_reproduced"] is True and build["native_identity_locked"] is True
                 and build["complete_inputs_unchanged"] is True and build["official_upstream_file_count"] == 413,
                 "complete original locked cold status")
            for key in ("numerical_qualification_transferred", "original35_qualification", "full_pytorch_rewrite_complete"):
                need(build[key] is False, "individual cold tool-only scope")
            need(len(build["inputs"]) == 429 and len(build["processes"]) == 6
                 and [row["label"] for row in build["processes"]] == list(LABELS), "full individual population")
            for absolute, row in build["inputs"].items():
                relative = original_name(absolute)
                need({key: scanned[relative][key] for key in ("bytes", "sha256", "mode")} == row,
                     "every complete original cold input, including all archived producer/helper/tool bytes")
            expected = {HOST_ROOT + "/inputs/" + relative for relative in report["all_selected_inputs_before"]
                        if not relative.endswith("/startup.json")}
            need(len(expected) == 425 and expected.issubset(build["inputs"]), "every essential restored input consumed")
            need(read(name + "/runtime-without-exports.hepta") == candidate
                 and json.loads(read(name + "/source-admission.json")) == admission,
                 "actual compilation source and complete producer source admission")
            local_processes = []
            for row in build["processes"]:
                process = name + "/processes/" + row["label"]
                need(json.loads(read(process + "/terminal.json")) == row, "whole original native terminal")
                need(row["started"] is True and row["exit_code"] == 0 and row["stdout_EOF"] is True
                     and row["stderr_EOF"] is True and row.get("forced_cleanup") is not True
                     and "error" not in row and row["stderr"]["bytes"] == 0,
                     "each actual native process cleanly terminated with both streams complete")
                for filename, key in (("input.bin", "input"), ("stdout.bin", "stdout"), ("stderr.bin", "stderr"),
                                      ("actual-exe.bin", "actual_proc_exe"), ("birth.proc-stat.bin", "birth")):
                    need(identity(read(process + "/" + filename)) == row[key], "complete process capture: " + filename)
                need(identity(read(original_name(row["argv"][0])))) == row["tool"] == row["actual_proc_exe"],
                     "actual /proc executable equals the entire original pinned tool")
                birth = read(process + "/birth.proc-stat.bin")
                fields = birth[birth.rfind(b")") + 2:].split()
                need(int(birth.split(b" ", 1)[0]) == row["pid"] and int(fields[1]) == row["parent_pid"]
                     and int(fields[19]) == row["start_ticks"], "independent actual process birth identity")
                birth_key = (row["pid"], row["start_ticks"])
                need(birth_key not in births, "all 12 actual tool process identities are distinct")
                births.add(birth_key)
                product = process + ("/tool" if row["label"] in (LABELS[1], LABELS[3], LABELS[5]) else "/object.o")
                need(read(product) == read(process + "/stdout.bin"), "whole native product is the captured output")
                wanted = dict(label=row["label"], terminal=custody["files"][process + "/terminal.json"],
                              product=custody["files"][product], actual_process=list(birth_key))
                local_processes.append(wanted)
            need(checked["all_six_complete_processes"] == local_processes, "all six original completed-reader results")
            native = read(name + "/stack-linker-runtime-image16")
            need(identity(native) == build["native"] == dict(bytes=421888, sha256=NATIVE)
                 and native == read(name + "/processes/" + LABELS[-1] + "/stdout.bin")
                 and checked["native"] == custody["files"][name + "/stack-linker-runtime-image16"],
                 "entire final locked image and original physical output")
            need(read(name + "/processes/02-link-original-runtime/tool")
                 == read("inputs/stack-build/native/stack-linker-runtime"), "whole original runtime tool reproduced first")
            outer = report["outer_processes"][index]
            prefix = "outer-processes/" + name + "/"
            need(json.loads(read(prefix + "terminal.json")) == outer
                 and outer["exit_code"] == 0 and outer["stdout_EOF"] is True
                 and outer["stderr_EOF"] is True and outer["timed_out"] is False
                 and outer["stderr"]["bytes"] == 0, "the complete outer cold builder invocation")
            request = json.loads(read(prefix + "request.json"))
            need(request["argv"] == outer["argv"] and request["cwd"] == HOST_ROOT
                 and request["shell"] is False and request["new_independent_execution"] is True,
                 "original outer command without shell or reused execution")
            for stream in ("stdout", "stderr"):
                need(outer[stream] == custody["files"][prefix + stream + ".bin"], "entire outer stream and original physical ledger")
            cold_rows.append(dict(name=name, report=identity(read(name + "/build.json")),
                inputs=429, processes=len(local_processes), complete_native=identity(native),
                original_physical_output=checked["native"]["physical"], actual_processes=[row["actual_process"] for row in local_processes]))
        need(len(births) == 12 and report["equal_complete_native_images"] is True
             and report["independent_output_inodes"] is True, "entire independent double-cold population")
        a, b = (row["original_physical_output"] for row in cold_rows)
        need((a["st_dev"], a["st_ino"]) != (b["st_dev"], b["st_ino"]), "distinct physical outputs recorded on the original hosted machine")
        need(read("cold-a/stack-linker-runtime-image16") == read("cold-b/stack-linker-runtime-image16"), "whole equal final images")
        for relative in ("bootstrap-authoring.txt", "bootstrap.hepta", "tool-startup-prefix.bin",
                         "tool-startup-authoring.txt", "runtime.hepta", "runtime-without-exports.hepta", "source-admission.json"):
            need(read("cold-a/" + relative) == read("cold-b/" + relative), "all complete common generated sources/startup artifacts")
        for label in LABELS:
            for filename in ("input.bin", "stdout.bin", "stderr.bin", "actual-exe.bin"):
                need(read("cold-a/processes/" + label + "/" + filename)
                     == read("cold-b/processes/" + label + "/" + filename), "all complete native artifacts agree between cold builds")
        need(scan() == scanned, "the complete ZIP member population read twice with SHA/mode/CRC/EOF")
        saved = ROOT / "original-small-reports"
        saved.mkdir(exist_ok=False)
        for name in ("report.json", "custody.json", "recovery.json", "independent-source-review.json", "reviewed-source-admission.json"):
            (saved / name).write_bytes(read(name))
        (saved / "cold-a-build.json").write_bytes(read("cold-a/build.json"))
        (saved / "cold-b-build.json").write_bytes(read("cold-b/build.json"))

    end_stat = ARCHIVE.stat()
    need(all(getattr(start_stat, name) == getattr(end_stat, name)
             for name in ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns")),
         "whole local original ZIP identity unchanged during readback")
    with ARCHIVE.open("rb") as stream:
        need(hashlib.file_digest(stream, "sha256").hexdigest() == ARCHIVE_SHA, "whole ZIP reread after all member checks")
    result = dict(schema="heptatorch.runtime-image16.hosted-dual-cold-complete-archive-readback.v1",
        status="PASS_COMPLETE_HOSTED_DUAL_COLD_RAW_ARCHIVE_READBACK",
        run_id=50070269056, attempt=1, head_commit=COMMIT, job_id=154363639778, artifact_id=17126833196,
        archive=dict(path=str(ARCHIVE), bytes=22513791, sha256=ARCHIVE_SHA),
        complete_zip_members=582, complete_zip_logical_bytes=52697697,
        complete_original_ledger_files=581, complete_original_archive_files=1468,
        selected_source_inputs=427, official_source_files=413, actual_hosted_native_processes=12,
        every_zip_member_read_twice=True, all_member_SHA_mode_CRC_EOF_checked=True,
        cold_builds=cold_rows, complete_source_inverse_recomputed=True,
        native_tool_sha256=NATIVE, independent_hosted_output_identities_preserved=True,
        original_reports_retained_unchanged=True, local_physical_qualification_transferred=False,
        native_processes_executed_during_readback=0, Torch_executed=False,
        original35_qualified=False, full_pytorch_rewrite_complete=False,
        probe_and_reordered_variants_executed_by_this_hosted_run=False,
        archive_member_inventory=scanned, source_reader=identity(Path(__file__).read_bytes()))
    (ROOT / "full-readback.json").write_text(json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("archive_member_inventory", "cold_builds")}, sort_keys=True))


if __name__ == "__main__":
    main()
