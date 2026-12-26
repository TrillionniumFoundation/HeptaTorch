#!/usr/bin/env python3
"""Explicit archive-custody provider for the frozen SOURCE consumers.

The original utility and old SOURCE functions stay separate and unchanged.
A facade supplies only two explicitly succeeded recovery methods. Every
selection read calls the new worker's independent reader. Terminal checks
read real worker/custody receipts and both streams without starting a child.
The old5771 physical restore PASS is never asserted or synthesized.
"""
import hashlib
import os
from pathlib import Path
import stat
import sys
import types

PREFIX = "continuation/main64_recovery_archive_provider_v1"
SCHEMA = "heptatorch.retained-r46.archive-recovery-provider-input.v1"
PROFILE = "main64-retained-archive-recovery-provider-v1"
DRIVER_SCHEMA = "heptatorch.retained-r46.archive-selected-source-driver.v1"
DRIVER_STATUS = "PASS_COMPLETE_SUPERVISED_ARCHIVE_SELECTED_SOURCE_ONLY"
TERMINAL_SCHEMA = "heptatorch.retained-r46.archive-selected-terminals.v1"
WORKER_REPORT_SCHEMA = "heptatorch.retained-r46.archive-selected-output-report.v1"
WORKER_REPORT_STATUS = "PASS_COMPLETE_ARCHIVE_SELECTED_CURRENT_SOURCE_ONLY"
WORKER_READ_STATUS = "PASS_COMPLETE_ARCHIVE_SELECTED_OUTPUT_READBACK"
WORKER_SAVED_STATUS = "PASS_ARCHIVE_SELECTED_OUTPUT_SAVED_REQUIRING_INDEPENDENT_READ"
FIXED = {"original_utility":{"blob_sha":"65b261e0e5d5ca121a974bd6c77d16839705ff46","bytes":82855,"path":"continuation/integrated_root_seed_profile_v1/build.py","sha256":"487ffdbb74325a8b9d0e1085f55f3f23201a7e0102b2c73c5eb27ae9a110ff42"},"original_retained_parent_input":{"blob_sha":"e76afc035407fe730a994985db8dc502dd8d6b36","bytes":141269,"path":"continuation/integrated_root_seed_profile_v1/input.json","sha256":"eaeeb8654392c8baa92a4351ac8118f205db9e08620e3a0d78747069c3990946"},"original_recovery_input":{"blob_sha":"fb88c198b157e29f4fb35192c63645e95b31cae3","bytes":38984,"path":"continuation/retained_r46_hardsigmoid_source_v1/recovery-input.json","sha256":"389dd353a2f8abf675005356958030a6fcfb942d46f7aa4205cb2c8be3d5782d"},"original_driver":{"blob_sha":"f511a09b0d8482f95ff657aa0e14a339e621cbc9","bytes":2334,"path":"continuation/retained_r46_hardsigmoid_source_v1/run_recovery.py","sha256":"db1ae3997d2c3836ff496a99da34ccb481fb1d569c9c0528bc3dea2194178bd6"},"selected_worker_program":{"path":"continuation/main64_recovery_archive_selected_output_v1/recover_selected.py","blob_sha":"f57b85196f7cf8d8d7558ec167fe981c7c993eee","bytes":27058,"sha256":"8053444e5c3426f7ac995769f07aa87125c41529e5405cd31407b64996b2042a"},"selected_worker_input":{"path":"continuation/main64_recovery_archive_selected_output_v1/input.json","blob_sha":"9916de93dd2257fb0aef6fc1be322d761d462775","bytes":4342,"sha256":"ddc5f1d352211bed98aad27a2ff787743d76bd7f3a206e1d575947e497dc932f"},"archive_custody_program":{"blob_sha":"09699a21309518a93072a4fa57166c6c0e001c18","bytes":44197,"path":"continuation/main64_recovery_archive_custody_v1/archive_custody.py","sha256":"7dbdd49f4d510ea29d51ce0b966ee5c3775722b318917b96dbcb9b60668dd178"},"archive_custody_input":{"blob_sha":"0085efc1a066d89b2fa3957923b7ceca5c36f745","bytes":48144,"path":"continuation/main64_recovery_archive_custody_v1/input.json","sha256":"ea66bcfb2dd875a42a58f429f83d2f74674b2f7d582ad29e3eb2609fc5939e0e"},"supervisor":{"blob_sha":"d4341ebeaea9423433f92b1ea19807445a843724","bytes":9586,"path":"continuation/retained_r46_hardsigmoid_source_v1/helpers/current_runtime_process.py","sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}}
LIMITS = dict(outer_retained_seconds=2040, worker_seconds=900, custody_seconds=600,
              file_bytes=64 << 20, tree_bytes=1 << 30, console_bytes=2 << 20)
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
          "st_size", "st_mtime_ns", "st_ctime_ns")


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def first_fixed(path, pin):
    path = Path(path)
    need(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents)),
         "absolute fixed source without symlinks")
    st = path.lstat()
    before = {key: str(getattr(st, key)) for key in FIELDS}
    need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1
         and 0 <= st.st_size == pin["bytes"] <= 64 << 20,
         "one complete bounded fixed source")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as stream:
        need(before == {key: str(getattr(os.fstat(stream.fileno()), key)) for key in FIELDS},
             "fixed source unchanged at open")
        raw = stream.read((64 << 20) + 1)
        after = {key: str(getattr(os.fstat(stream.fileno()), key)) for key in FIELDS}
    need(before == after == {key: str(getattr(path.lstat(), key)) for key in FIELDS}
         and identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
         "whole initial fixed bytes, three identities and nine physical fields")
    return raw


def module(raw, path, name):
    value = types.ModuleType(name)
    value.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    return value


def bind_provider(repository, retained_root, input_path, input_sha256, utility=None, custody=None):
    need(__debug__ and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
         and not sys.flags.optimize, "original CPython3.12 -I -S -B contract")
    repository, retained_root = (Path(os.path.abspath(x)) for x in (repository, retained_root))
    need(repository.is_dir() and retained_root.is_dir()
         and repository != retained_root
         and repository not in retained_root.parents and retained_root not in repository.parents
         and Path.cwd() == repository, "actual independent repository and retained roots")
    if utility is None:
        pin = FIXED["original_utility"]
        utility = module(first_fixed(repository / pin["path"], pin),
                         repository / pin["path"], "archive_provider_original_utility")
    need(type(utility) is types.ModuleType
         and Path(utility.__file__).resolve(strict=True) == repository / FIXED["original_utility"]["path"],
         "original whole utility module is explicitly separate from its facade")
    P = utility
    P.no_links(repository)
    P.no_links(retained_root)
    if custody is None:
        custody = P.Custody()
    pin = FIXED["original_utility"]
    custody.read(repository / pin["path"], pin, 64 << 20)
    input_path = Path(os.path.abspath(input_path))
    need(input_path == repository / PREFIX / "input.json" and type(input_sha256) is str,
         "fixed independent provider input path")
    raw = custody.read(input_path, limit=4 << 20)
    need(P.identity(raw)["sha256"] == input_sha256, "complete external provider input SHA")
    I = P.decode(raw)
    need(set(I) == {"schema", "profile", "program", "driver", "fixed", "files",
                    "file_count", "python_count", "full_file_bytes", "limits", "qualification"}
         and I["schema"] == SCHEMA and I["profile"] == PROFILE
         and P.same(I["fixed"], FIXED) and P.same(I["limits"], LIMITS),
         "exact source-only provider fields and fixed authorities")
    need(P.same(I["qualification"], dict(actual_execution=False, archive_decoded=False,
        selected_output86_verified=False, driver_connected=False, provider_connected=False,
        current_SOURCE_verified=False, native_execution=False, numerical_qualification=False,
        old5771_physical_contract_claimed=False, qualification_transferred=False)),
        "input declares no actual qualification")
    need(I["program"]["path"] == PREFIX + "/archive_recovery_provider.py"
         and I["driver"]["path"] == PREFIX + "/run_recovery.py"
         and Path(__file__).resolve(strict=True) == repository / I["program"]["path"],
         "whole executing provider and explicit independent driver paths")
    worker_I = P.decode(custody.read(repository / FIXED["selected_worker_input"]["path"],
                                     FIXED["selected_worker_input"], 4 << 20))
    need(worker_I["schema"] == "heptatorch.retained-r46.archive-selected-output-input.v1"
         and P.same(worker_I["program"], FIXED["selected_worker_program"])
         and P.same(worker_I["original_recovery_input"], FIXED["original_recovery_input"])
         and P.same(worker_I["custody_program"], FIXED["archive_custody_program"])
         and P.same(worker_I["custody_input"], FIXED["archive_custody_input"])
         and P.same(worker_I["limits"], LIMITS)
         and worker_I["output_relative"] == "recovery/recovered",
         "actual selected-worker input, all limits and count-root output layout")
    expected = {}
    for pin in (*worker_I["files"], *FIXED.values(), I["program"], I["driver"]):
        prior = expected.get(pin["path"])
        need(prior is None or P.same(prior, pin), "one complete identity per runtime path")
        expected[pin["path"]] = pin
    need([pin["path"] for pin in I["files"]] == sorted(expected)
         and all(P.same(pin, expected[pin["path"]]) for pin in I["files"])
         and len(I["files"]) == I["file_count"]
         and sum(pin["bytes"] for pin in I["files"]) == I["full_file_bytes"],
         "complete worker, fixed helper and explicit provider/driver runtime union")
    bodies, compiled = {}, 0
    for pin in I["files"]:
        path = P.relative(repository, pin["path"])
        raw = custody.read(path, pin, 64 << 20)
        bodies[pin["path"]] = raw
        if pin["path"].endswith(".py"):
            compile(raw, str(path), "exec", dont_inherit=True, optimize=0)
            compiled += 1
    need(compiled == I["python_count"], "every complete runtime Python compiled")
    parent = P.decode(bodies[FIXED["original_retained_parent_input"]["path"]])
    original = P.decode(bodies[FIXED["original_recovery_input"]["path"]])
    need(P.same(parent["fixed"]["recovery_input"], FIXED["original_recovery_input"])
         and P.same(parent["fixed"]["recovery_driver"], FIXED["original_driver"])
         and P.same(parent["original_source70"], original["source70"])
         and len(original["source70"]) == 70 and len(original["hardsigmoid_client14"]) == 14,
         "unchanged original selected source and parent input domains")
    pin = FIXED["selected_worker_program"]
    K = module(bodies[pin["path"]], repository / pin["path"], "archive_selected_fixed_worker")
    need(K.INPUT_SCHEMA == worker_I["schema"] and K.REPORT_SCHEMA == WORKER_REPORT_SCHEMA
         and K.READ_STATUS == WORKER_READ_STATUS and K.SAVED_STATUS == WORKER_SAVED_STATUS
         and K.WORKER_SECONDS == 900 and K.FILE_LIMIT == 64 << 20 and K.TREE_LIMIT == 1 << 30,
         "real selected-worker source API and unchanged caps")
    pin = FIXED["supervisor"]
    S = module(bodies[pin["path"]], repository / pin["path"], "archive_provider_original_supervisor")
    custody.stable()
    return RecoveryProvider(P, S, K, repository, retained_root, I, input_path,
                            worker_I, parent, original, bodies, custody)


class RecoveryProvider:
    def __init__(self, P, S, K, repository, retained_root, I, input_path,
                 worker_I, parent, original, bodies, custody):
        self.original_utility = P
        self._S, self._K = S, K
        self.repository, self.retained_root = repository, retained_root
        self.input, self.input_path = I, input_path
        self.worker_input, self.parent_input, self.original_input = worker_I, parent, original
        self._bodies, self._custody = bodies, custody

    def __getattr__(self, name):
        return getattr(self.original_utility, name)

    def _count_root(self, recovery_scope):
        P = self.original_utility
        scope = P.normalized_root(recovery_scope)
        root = P.normalized_root(scope.parent)
        P.need(scope.name == "recovery" and scope.is_dir() and root.is_dir()
               and scope == root / "recovery"
               and all(root != p and root not in p.parents and p not in root.parents
                       for p in (self.repository, self.retained_root)),
               "old recovery scope maps only to its actual independent build count-root")
        return root

    def _parent(self, repository, I, bodies):
        P = self.original_utility
        P.need(repository == self.repository and P.same(I, self.parent_input)
               and bodies[FIXED["original_recovery_input"]["path"]]
                   == self._bodies[FIXED["original_recovery_input"]["path"]],
               "unchanged complete original parent/input, not an in-place rewritten authority")

    def _physical_fact(self, custody, value, path, expected=None, archive=False):
        P = self.original_utility
        keys = {"path", "identity", "physical"}
        if archive:
            keys.add("git_blob_locator_available")
        P.need(type(value) is dict and set(value) == keys
               and (not archive or value["git_blob_locator_available"] is False)
               and value["path"] == str(path) and set(value["physical"]) == set(FIELDS),
               "exact actual selected-worker fact shape and physical path")
        raw = custody.read(path, value["identity"], 64 << 20)
        P.need(P.same(custody.files[str(path)]["stat"], value["physical"])
               and (expected is None or P.same(P.identity(raw), expected)),
               "complete bytes and all nine current physical fields")
        return raw

    def worker_argv(self, count_root, interpreter):
        pin, inp = FIXED["selected_worker_program"], FIXED["selected_worker_input"]
        return [interpreter, "-I", "-S", "-B", str(self.repository / pin["path"]), "run",
                "--repository", str(self.repository), "--retained-root", str(self.retained_root),
                "--count-root", str(count_root), "--input", str(self.repository / inp["path"]),
                "--input-sha256", inp["sha256"]]

    def custody_argv(self, count_root, interpreter):
        pin, inp = FIXED["archive_custody_program"], FIXED["archive_custody_input"]
        return [interpreter, "-I", "-S", "-B", str(self.repository / pin["path"]), "run",
                "--repository", str(self.repository), "--retained-root", str(self.retained_root),
                "--count-root", str(count_root), "--input", str(self.repository / inp["path"]),
                "--input-sha256", inp["sha256"]]

    def _report(self, custody, count_root):
        P = self.original_utility
        path = count_root / "recovery/recovered/report.json"
        raw = custody.read(path, limit=64 << 20)
        value = P.decode(raw)
        P.need(value["schema"] == WORKER_REPORT_SCHEMA and value["status"] == WORKER_REPORT_STATUS
               and value["profile"] == self._K.PROFILE and value["same_count_root"] == str(count_root)
               and value["selected_file_count"] == value["selected_original_file_count"]
                   == value["current_output_file_count"] == 86
               and value["source70_count"] == 70 and value["hardsigmoid_client14_count"] == 14
               and value["retained_toolchain_count"] == 2
               and value["all_selected_bytes_and_physical_facts_rechecked"] is True
               and value["selected_original_and_current_outputs_complete"] is True,
               "explicit archive-selected source-only report, never the old restore schema")
        for key in ("actual_original_restore_executed", "old5771_physical_contract_claimed",
                    "original_restore_PASS_reused", "actual_HIA_compilation", "actual_HIA_execution",
                    "retained_HIA_image_executed", "historical_numerical_qualification_transferred",
                    "full_PyTorch_complete", "future_driver_provider_Q_connected",
                    "old_process_receipt_claimed"):
            P.need(value[key] is False, "unchanged worker boundary: " + key)
        expected_limits = {key: LIMITS[key] for key in LIMITS if key != "console_bytes"}
        P.need(P.same(value["original_limits"], expected_limits), "unchanged worker/runtime budgets")
        self._physical_fact(custody, value["input"],
                            self.repository / FIXED["selected_worker_input"]["path"],
                            {key: FIXED["selected_worker_input"][key]
                             for key in ("blob_sha", "bytes", "sha256")})
        return raw, value

    def _independent_selected_read(self, custody, count_root):
        P, K = self.original_utility, self._K
        inp = FIXED["selected_worker_input"]
        result = K.read_selected(str(self.repository), str(self.retained_root),
                                 str(count_root), str(self.repository / inp["path"]), inp["sha256"])
        P.need(result["status"] == WORKER_READ_STATUS and result["profile"] == K.PROFILE
               and result["independent_read_completed"] is True
               and result["independent_read_required"] is False
               and result["actual_HIA_or_native_qualification"] is False
               and result["output"] == str(count_root / "recovery/recovered")
               and type(result["output_tree_bytes"]) is int
               and 0 <= result["output_tree_bytes"] <= 1 << 30,
               "complete current independently recomputed selected86 and archive custody read")
        raw, value = self._report(custody, count_root)
        report_path = count_root / "recovery/recovered/report.json"
        P.need(raw == K.enc(result["report"]["value"]) and P.same(value, result["report"]["value"]),
               "complete stored worker report equals fresh independent result")
        self._physical_fact(custody, result["report"]["fact"], report_path)
        summary_path = count_root / "recovery/recovered/summary.json"
        summary = self._physical_fact(custody, result["summary"]["fact"], summary_path)
        P.need(summary == K.enc(result["summary"]["value"]),
               "complete stored selected summary equals independent result")
        return result

    def recovery_selection(self, repository, I, custody, recovery_scope, bodies):
        self._parent(repository, I, bodies)
        P = self.original_utility
        count_root = self._count_root(recovery_scope)
        result = self._independent_selected_read(custody, count_root)
        normalized_root, fixed_value, decode, need = P.normalized_root, P.fixed_value, P.decode, P.need
        whole_tree, identity, same, selected_facts = P.whole_tree, P.identity, P.same, P.selected_facts
        recovery_scope = normalized_root(recovery_scope)
        recovered = recovery_scope / "recovered"
        RI = fixed_value(I, bodies, "recovery_input")
        report_path = recovered / "report.json"
        report_raw = custody.read(report_path, limit=64 << 20)
        report = decode(report_raw)
        need(report["schema"] == WORKER_REPORT_SCHEMA and report["status"] == WORKER_REPORT_STATUS
             and same(report, result["report"]["value"]),
             "complete actual archive-selected report already independently rechecked")
        source = whole_tree(custody, recovered / RI["source_output_directory"], I["original_source70"])
        whole_tree(custody, recovered / RI["client_output_directory"], RI["hardsigmoid_client14"])
        expected = {str(recovered / RI["source_output_directory"] / name): pin
                    for name, pin in I["original_source70"].items()}
        expected.update({str(recovered / RI["client_output_directory"] / name): pin
                         for name, pin in RI["hardsigmoid_client14"].items()})
        for role, pin in RI["toolchain"].items():
            path = recovered / RI["toolchain_output_directory"] / pin["file"]
            custody.read(path, pin, 1 << 20)
            expected[str(path)] = pin
        rows = report["selected_rows"]
        need(type(rows) is list and len(rows) == 86
             and {row["current_source_fact"]["path"] for row in rows} == set(expected),
             "all86 complete selected recovery facts")
        for row in rows:
            fact = row["current_source_fact"]
            path = Path(fact["path"])
            raw = custody.read(path, expected[str(path)])
            need(identity(raw) == fact["identity"]
                 and same(custody.files[str(path)]["stat"], fact["physical"]),
                 "original selected bytes and all nine physical fields still equal")
        need(same(RI["source70"], I["original_source70"])
             and RI["toolchain"]["compiler"]["sha256"] == I["compiler"]["sha256"]
             and RI["toolchain"]["linker"]["sha256"] == I["linker"]["sha256"],
             "complete retained source and unchanged toolchain contracts")
        return source, dict(path=str(report_path), **identity(report_raw)), selected_facts(custody, expected)

    def _custody_process(self, custody, S, count_root, interpreter, report):
        P = self.original_utility
        directory = count_root / "recovery/recovered/custody-process"
        observed = P.observed_terminal(custody, S, directory,
                                      self.custody_argv(count_root, interpreter), 600)
        value = report["archive_custody_process"]
        P.need(set(value) == {"fact", "value", "streams", "stopped_exact_PID_incarnations"}
               and value["stopped_exact_PID_incarnations"] is True
               and P.same(value["value"], observed["value"])
               and set(value["streams"]) == {"stdout", "stderr"},
               "complete actual custody child receipt, not an old restore-process receipt")
        self._physical_fact(custody, value["fact"], directory / "runner.json")
        for stream in ("stdout", "stderr"):
            self._physical_fact(custody, value["streams"][stream], directory / ("runner." + stream))
        readback = report["archive_custody_readback"]
        P.need(readback["status"] == "PASS_COMPLETE_ARCHIVE_CUSTODY_READBACK"
               and readback["profile"] == "main64-retained-archive-custody-v1"
               and readback["independent_read_completed"] is True
               and readback["independent_read_required"] is False
               and readback["selected_output86_created_or_verified"] is False
               and readback["original5771_physical_file_contract_claimed"] is False
               and readback["SOURCE_or_native_or_numerical_qualification"] is False,
               "complete separately named independent archive custody readback")
        archive = readback["report"]["value"]
        archive_path = count_root / "recovery/recovered/original-restore/REPORT.json"
        archive_raw = self._physical_fact(
            custody, readback["report"]["fact"], archive_path, archive=True)
        P.need(archive_raw == P.encode(archive) and P.same(P.decode(archive_raw), archive)
               and archive["schema"] == "heptatorch.retained-r46.archive-backed-custody.v1"
               and archive["status"] == "PASS_COMPLETE_ARCHIVE_LOGICAL_AND_SELECTED_ORIGINAL_CUSTODY_ONLY"
               and archive["authority"]["count_root"] == str(count_root)
               and archive["original_5771_independent_physical_contract_satisfied"] is False
               and archive["old_restore_report_status_reused"] is False
               and archive["previous_qualification_transferred"] is False,
               "whole custody report identity without old5771 physical qualification")
        packet = dict(status="PASS_ARCHIVE_CUSTODY_SAVED_REQUIRING_INDEPENDENT_READ",
            profile=readback["profile"], report=readback["report"]["fact"],
            independent_read_completed=False, independent_read_required=True,
            selected_output86_created_or_verified=False,
            output_tree_bytes=readback["output_tree_bytes"])
        stdout = custody.read(directory / "runner.stdout", limit=64 << 20)
        P.need(stdout == P.encode(packet),
               "entire actual custody CLI stdout, including its original trailing newline")
        return observed, readback["report"]["fact"], stdout

    def _driver_summary(self, count_root, complete, selected):
        return dict(schema=DRIVER_SCHEMA, status=DRIVER_STATUS, profile=PROFILE,
            provider_input=dict(path=str(self.input_path),
                **self.original_utility.identity(self._custody.read(self.input_path, limit=4 << 20))),
            selected_worker_program=FIXED["selected_worker_program"],
            selected_worker_input=FIXED["selected_worker_input"],
            count_root=str(count_root), recovery_scope=str(count_root / "recovery"),
            complete_selected_worker_supervisor=complete,
            independently_read_selected_report=selected["report"]["fact"],
            independently_read_selected_summary=selected["summary"]["fact"],
            independent_selected_read_status=WORKER_READ_STATUS,
            independent_selected_read_completed=True,
            independently_read_output_tree_bytes=selected["output_tree_bytes"],
            old5771_physical_contract_claimed=False, old_restore_PASS_reused=False,
            actual_HIA_execution=False, numerical_qualification=False,
            qualification_transferred=False)

    def _saved_packet(self, selected):
        return dict(status=WORKER_SAVED_STATUS, profile=self._K.PROFILE,
            report=selected["report"]["fact"], summary=selected["summary"]["fact"],
            independent_read_completed=False, independent_read_required=True,
            output_tree_bytes=selected["output_tree_bytes"])

    def run_driver(self, recovery_scope):
        P, S = self.original_utility, self._S
        count_root = self._count_root(recovery_scope)
        recovery = count_root / "recovery"
        need(not (recovery / "driver").exists() and not (recovery / "recovered").exists(),
             "fresh driver and selected-output paths inside the existing count-root")
        directory = recovery / "driver"
        directory.mkdir(mode=0o700)
        interpreter = str(Path(sys.executable).resolve(strict=True))
        command = self.worker_argv(count_root, interpreter)
        receipt = S.execute(command, directory, 900, cwd=self.repository, mirror_stderr=False)
        complete = P.observed_terminal(self._custody, S, directory, command, 900)
        P.need(P.same(complete["value"], receipt), "whole returned and saved real worker receipt")
        selected = self._independent_selected_read(self._custody, count_root)
        _, _, custody_stdout = self._custody_process(
            self._custody, S, count_root, interpreter, selected["report"]["value"])
        P.need(self._custody.read(directory / "runner.stdout", limit=64 << 20)
                   == custody_stdout + self._K.enc(self._saved_packet(selected)),
               "entire mirrored custody packet followed by entire worker packet; no stdout is discarded")
        value = self._driver_summary(count_root, complete, selected)
        path = recovery / "driver-readback.json"
        P.put_report(path, value)
        P.need(P.same(P.decode(self._custody.read(path, limit=64 << 20)), value),
               "complete independent driver summary write/read")
        self._custody.stable()
        return dict(path=str(path), **P.identity(self._custody.read(path, limit=64 << 20)))

    def recovery_terminals(self, repository, I, custody, output, interpreter, retained_root, bodies, S):
        self._parent(repository, I, bodies)
        P = self.original_utility
        count_root = self._count_root(output / "recovery")
        P.need(count_root == output and retained_root == self.retained_root,
               "same actual count-root and original retained checkout")
        directory = count_root / "recovery/driver"
        driver = P.observed_terminal(custody, S, directory,
                                     self.worker_argv(count_root, interpreter), 900)
        raw, report = self._report(custody, count_root)
        archive_process, archive_fact, custody_stdout = self._custody_process(
            custody, S, count_root, interpreter, report)
        stdout = custody.read(directory / "runner.stdout", limit=64 << 20)
        P.need(stdout.startswith(custody_stdout),
               "exact complete custody stdout prefix in its original worker stream")
        packet = P.decode(stdout[len(custody_stdout):])
        P.need(type(packet["output_tree_bytes"]) is int
               and 0 <= packet["output_tree_bytes"] <= 1 << 30,
               "reported selected-output tree size retains original1GiB bound")
        selected = dict(report=dict(fact=self._fact(custody,
            count_root / "recovery/recovered/report.json")),
            summary=dict(fact=self._fact(custody, count_root / "recovery/recovered/summary.json")),
            output_tree_bytes=packet["output_tree_bytes"])
        P.need(stdout == custody_stdout + self._K.enc(self._saved_packet(selected)),
               "both complete original CLI packets and fresh physical report/summary identities")
        path = count_root / "recovery/driver-readback.json"
        summary_raw = custody.read(path, limit=64 << 20)
        summary = P.decode(summary_raw)
        expected = self._driver_summary(count_root, driver, selected)
        P.need(P.same(summary, expected), "complete actual independent driver summary unchanged")
        custody.stable()
        return dict(schema=TERMINAL_SCHEMA, driver=driver,
            archive_custody_process=archive_process, archive_custody_report=archive_fact,
            complete_driver_readback=dict(path=str(path), **P.identity(summary_raw)),
            original_recovery_report=dict(path=str(count_root / "recovery/recovered/report.json"),
                                          **P.identity(raw)),
            original_external_retained_inputs_not_relabelled_as_current_installed_files=True,
            old_restore_process_required=False, old_restore_PASS_reused=False,
            old5771_physical_contract_claimed=False, qualification_transferred=False)

    def _fact(self, custody, path):
        P = self.original_utility
        raw = custody.read(path, limit=64 << 20)
        return dict(path=str(path), identity=P.identity(raw),
                    physical=custody.files[str(path)]["stat"])


def rebind_original_cold(original_materializer_binding, provider):
    """Return a new tuple; never mutate the original module or any frozen JSON input."""
    need(type(provider) is RecoveryProvider and len(original_materializer_binding) == 5,
         "explicit provider and complete five-slot original materializer binding")
    old = original_materializer_binding[2]
    need(len(old) == 15 and old[0] == provider.repository
         and old[1] == provider.retained_root and old[2] is provider.original_utility,
         "the facade replaces only the actual old15-slot utility object")
    changed = (*old[:2], provider, *old[3:])
    return (*original_materializer_binding[:2], changed, *original_materializer_binding[3:])
