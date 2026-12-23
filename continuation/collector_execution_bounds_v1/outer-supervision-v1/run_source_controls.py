"""Actual bounded SOURCE controls for the outer collector primitive; no Tensor engine."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import signal
import sys
import time
import types

PREFIX = "continuation/collector_execution_bounds_v1/outer-supervision-v1"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def ident(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def whole(path, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and path.is_file() and not path.is_symlink(),
         "canonical fixed SOURCE file")
    raw = path.read_bytes()
    value = ident(raw)
    if expected is not None:
        need(value == {key: expected[key] for key in value}, "complete SOURCE identity")
    return raw


def module(raw, path, name):
    need(name not in sys.modules, "fresh SOURCE module")
    value = types.ModuleType(name)
    value.__file__ = str(path)
    sys.modules[name] = value
    exec(compile(raw, str(path), "exec"), value.__dict__)
    return value


class NoLiveConsole:
    @property
    def buffer(self):
        return self
    def write(self, value):
        raise AssertionError("outer primitive attempted live console output")
    def flush(self):
        raise AssertionError("outer primitive attempted live console flush")


def main():
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site
         and sys.flags.dont_write_bytecode and __debug__, "actual CPython3.12 -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.repository.absolute()
    input_path = root / PREFIX / "fixed-input.json"
    input_raw = whole(input_path)
    need(ident(input_raw)["sha256"] == args.input_sha256, "fixed runtime input SHA256")
    I = json.loads(input_raw)
    raw = whole(root / I["wrapper"]["path"], I["wrapper"])
    M = module(raw, root / I["wrapper"]["path"], "_actual_outer_source_controls")
    donor = whole(root / I["original_process"]["path"], I["original_process"])
    process = M.original_process(donor, root / I["original_process"]["path"])
    out = args.output.absolute()
    need(out.parent.resolve(strict=True) == out.parent and not out.exists()
         and not out.is_symlink(), "fresh actual SOURCE controls output")
    out.mkdir()
    (out / "programs").mkdir()
    report = dict(schema="heptatorch.collector.outer-supervision.source-controls.v1",
        status="ENTERED", complete_fixed_input=I, input_identity=ident(input_raw),
        controls=[], actual_CPython=True, actual_controlled_child_processes=True,
        actual_original_collector_execution=False, actual_native=False, actual_Torch=False,
        full_PyTorch_qualification=False, original_case_counts_changed=False)
    primary = None

    def save():
        M.atomic_small(out / "source-controls-report.json", report)

    def check(name, action):
        row = dict(name=name, status="ENTERED", complete_observation=None)
        report["controls"].append(row)
        save()
        try:
            row["complete_observation"] = action()
            row["status"] = "PASS"
        except BaseException as error:
            row["status"] = "FAIL"
            row["complete_error"] = M.error_value(error)
            raise
        finally:
            save()

    def child(name, code, seconds=5):
        path = out / "programs" / (name + ".py")
        with path.open("xb", buffering=0) as stream:
            value = code.encode()
            need(stream.write(value) == len(value), "complete actual controlled script")
            os.fsync(stream.fileno())
        need(whole(path) == value, "whole actual controlled script readback")
        before_stdout, before_stderr = sys.stdout, sys.stderr
        try:
            sys.stdout = sys.stderr = NoLiveConsole()
            result = M.run_process([sys.executable, "-I", "-S", "-B", str(path)],
                out, out / name, process, seconds, 5, phase="source-controlled-" + name)
        finally:
            sys.stdout, sys.stderr = before_stdout, before_stderr
        return result

    def no_running(receipt):
        need(receipt["running_descendants_after_cleanup"] == []
             and receipt["complete_original_cleanup_errors"] == []
             and receipt["complete_cleanup_errors"] == []
             and receipt["stream_writer_tree_quiescent"] is True,
             "actual exact owned process tree is quiescent")

    try:
        def fixed_source():
            need(I["schema"] == M.INPUT_SCHEMA and I["limits"] == M.LIMITS
                 and I["original_process"] == M.DONOR, "fixed actual runtime contract")
            tree = ast.parse(raw)
            calls = [node for node in ast.walk(tree) if isinstance(node, ast.Call)]
            need(not any(isinstance(node.func, ast.Name) and node.func.id == "print"
                         for node in calls), "no wrapper live print")
            need("stdout=subprocess.PIPE" not in raw.decode()
                 and "stderr=subprocess.PIPE" not in raw.decode(),
                 "no wrapper stream pipe")
            names = {node.name for node in ast.parse(donor).body
                     if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
            need({"process_row", "process_table", "ProcessTree", "execute"} <= names,
                 "all original whole-module declarations preserved")
            need(process.ProcessTree.__module__ == "_heptatorch_outer_original_process_d4341ebe",
                 "actual original module class is used")
            for row in I["collectors"]:
                whole(root / row["driver"]["path"], row["driver"])
                whole(root / row["fixture"]["path"], row["fixture"])
            return dict(wrapper=I["wrapper"], original_process=I["original_process"],
                        complete_collector_population=I["collectors"])
        check("fixed-original-source-and-no-live-console", fixed_source)

        def ordinary():
            old = os.environ.get("HEPTATORCH_OUTER_SOURCE_CONTROL")
            os.environ["HEPTATORCH_OUTER_SOURCE_CONTROL"] = "inherited-original-environment"
            try:
                r = child("ordinary", "import os\n"
                    "assert os.environ['HEPTATORCH_OUTER_SOURCE_CONTROL']=='inherited-original-environment'\n"
                    "os.write(1,b'\\x00original\\xff\\n')\nos.write(2,b'original-stderr\\n')\n")
            finally:
                if old is None:
                    os.environ.pop("HEPTATORCH_OUTER_SOURCE_CONTROL", None)
                else:
                    os.environ["HEPTATORCH_OUTER_SOURCE_CONTROL"] = old
            no_running(r)
            need(r["status"] == "ORIGINAL_PROCESS_COMPLETED" and r["exit_code"] == 0
                 and r["forced_cleanup"] is False and r["timed_out"] is False,
                 "actual normal return")
            need((out/"ordinary"/"collector.stdout").read_bytes() == b"\x00original\xff\n"
                 and (out/"ordinary"/"collector.stderr").read_bytes() == b"original-stderr\n",
                 "both complete original binary streams preserved")
            return r
        check("actual-binary-streams-environment-and-no-console", ordinary)

        def nonzero():
            r = child("nonzero", "import os\nfrom pathlib import Path\n"
                "p=Path('nonzero-progress.json')\n"
                "with p.open('xb',buffering=0) as f:\n"
                " f.write(b'{\"entered\":true}\\n');os.fsync(f.fileno())\n"
                "os.write(1,b'partial-stdout\\n')\nos.write(2,b'original-failure\\n')\nos._exit(7)\n")
            no_running(r)
            need(r["status"] == "FAIL_ORIGINAL_PROCESS" and r["exit_code"] == 7
                 and not r["timed_out"] and not r["forced_cleanup"], "original failure preserved")
            need((out/"nonzero-progress.json").read_bytes() == b'{"entered":true}\n'
                 and (out/"nonzero"/"collector.stderr").read_bytes() == b"original-failure\n",
                 "complete progress and stderr retained after failure")
            return r
        check("actual-nonzero-with-original-progress", nonzero)

        def timed():
            r = child("timed", "import os,time\nfrom pathlib import Path\n"
                "with Path('timed-progress.json').open('xb',buffering=0) as f:\n"
                " f.write(b'{\"entered\":true}\\n');os.fsync(f.fileno())\n"
                "os.write(1,b'before-stall\\n')\ntime.sleep(60)\n", seconds=1.5)
            no_running(r)
            need(r["status"] == "FAIL_ORIGINAL_PROCESS" and r["timed_out"]
                 and r["forced_cleanup"] and r["exit_code"] != 0,
                 "actual parent deadline and exact cleanup")
            need((out/"timed-progress.json").read_bytes() == b'{"entered":true}\n'
                 and (out/"timed"/"collector.stdout").read_bytes() == b"before-stall\n",
                 "original partial output remains intact")
            return r
        check("actual-deadline-preserves-progress", timed)

        def orphan():
            r = child("orphan", "import os,subprocess,sys\n"
                "p=subprocess.Popen([sys.executable,'-I','-S','-B','-c',"
                "'import time;time.sleep(60)'],start_new_session=True)\n"
                "os.write(1,(str(p.pid)+'\\n').encode())\nos._exit(0)\n")
            no_running(r)
            pid = int((out/"orphan"/"collector.stdout").read_text())
            need(r["exit_code"] == 0 and r["status"] == "FAIL_ORIGINAL_PROCESS"
                 and r["forced_cleanup"], "leaked nested process prevents success")
            need(any(row["pid"] == pid for row in r["complete_adopted_descendants"]),
                 "actual setsid orphan kernel adoption recorded")
            need(not (Path("/proc")/str(pid)).exists(),
                 "actual adopted child reaped after exact pidfd cleanup")
            return r
        check("actual-fast-parent-and-nested-session-orphan", orphan)

        def initialization_failures():
            original_init = process.ProcessTree.__init__
            constructor_calls = []
            def partial_initializer(self, pid):
                constructor_calls.append(pid)
                self.root = pid
                self.__dict__.pop("known", None)
                raise RuntimeError("controlled incomplete ProcessTree initialization")
            process.ProcessTree.__init__ = partial_initializer
            try:
                first = child("constructor-failure", "import time\ntime.sleep(60)\n")
            finally:
                process.ProcessTree.__init__ = original_init
            no_running(first)
            need(len(constructor_calls) == 1 and first["started"]
                 and first["complete_initialization_cleanup_fallback"]
                 and first["forced_cleanup"] and first["status"] == "FAIL_ORIGINAL_PROCESS"
                 and "controlled incomplete ProcessTree initialization" in first["complete_primary"]["message"]
                 and not (Path("/proc")/str(first["pid"])).exists(),
                 "actual partial constructor failure preserves error and cleans its owned child")
            original_popen = M.subprocess.Popen
            unreturned_children = []
            def spawn_then_fail(*values, **keywords):
                child_process = original_popen(*values, **keywords)
                unreturned_children.append(child_process)
                raise RuntimeError("controlled Popen return-assignment interruption")
            M.subprocess.Popen = spawn_then_fail
            try:
                second = child("unreturned-spawn", "import time\ntime.sleep(60)\n")
            finally:
                M.subprocess.Popen = original_popen
            no_running(second)
            need(len(unreturned_children) == 1 and not second["started"]
                 and second["launch_attempted"]
                 and second["complete_initialization_cleanup_fallback"]
                 and second["forced_cleanup"] and second["status"] == "FAIL_ORIGINAL_PROCESS"
                 and "controlled Popen return-assignment interruption" in second["complete_primary"]["message"],
                 "unreturned actual spawn remains failure and is found through kernel parentage")
            pid = unreturned_children[0].pid
            need(any(row["pid"] == pid for row in second["complete_adopted_descendants"])
                 and not (Path("/proc")/str(pid)).exists(),
                 "actual unreturned spawn reaped under exact original pidfd methods")
            # It has already been reaped by the fallback. Do not infer an exit
            # status from the discarded Popen object's subsequent poll.
            unreturned_children[0].poll()
            return dict(complete_constructor_failure=first,
                        complete_unreturned_spawn_failure=second, actual_unreturned_pid=pid)
        check("actual-initialization-and-unreturned-spawn-cleanup", initialization_failures)

        def fresh_only():
            path = out / "preexisting"
            path.mkdir()
            (path/"sentinel").write_bytes(b"untouched\n")
            r = M.run_process([sys.executable,"-I","-S","-B","-c","raise AssertionError('not run')"],
                out, path, process, 1, 1, phase="source-controlled-existing")
            need(not r["started"] and r["status"] == "FAIL_ORIGINAL_PROCESS"
                 and sorted(p.name for p in path.iterdir()) == ["sentinel"]
                 and (path/"sentinel").read_bytes() == b"untouched\n",
                 "reject preexisting output without modifying it")
            return r
        check("fresh-output-refusal-is-nondestructive", fresh_only)

        def real_seal():
            r = M.seal_output(out/"ordinary", process, I["wrapper"], 15)
            need(r["status"] == "COMPLETE_ORIGINAL_RAW_STREAMS", "actual quiet complete seal")
            facts = r["complete_manifest"]["value"]["complete_streams"]
            need(facts["stdout"]["identity"] == ident(b"\x00original\xff\n")
                 and facts["stderr"]["identity"] == ident(b"original-stderr\n"),
                 "three full identities of both original raw streams")
            need(r["complete_process"]["exit_code"] == 0
                 and not r["complete_process"]["forced_cleanup"], "quiet seal actual clean process")
            return r
        check("actual-separate-quiet-stream-seal", real_seal)

        def large_stream():
            r = child("large", "import os\n"
                "block=bytes(range(256))*4096\n"
                "for ignored in range(2):\n"
                " view=memoryview(block)\n"
                " while view:\n"
                "  count=os.write(1,view);view=view[count:]\n")
            no_running(r)
            need(r["status"] == "ORIGINAL_PROCESS_COMPLETED", "large direct file output completed")
            seal = M.seal_output(out/"large", process, I["wrapper"], 15)
            need(seal["status"] == "COMPLETE_ORIGINAL_RAW_STREAMS", "complete chunked large stream seal")
            expected = bytes(range(256))*8192
            observed = seal["complete_manifest"]["value"]["complete_streams"]
            need(observed["stdout"]["identity"] == ident(expected)
                 and observed["stderr"]["identity"] == ident(b""),
                 "no truncation and complete empty stderr identity")
            return dict(complete_process=r, complete_seal=seal)
        check("actual-two-megabyte-stream-and-empty-stderr", large_stream)

        def changed_stream():
            path = out/"changed.bin"
            path.write_bytes(b"before\n")
            before = M.physical(path.lstat())
            path.write_bytes(b"after-and-different\n")
            try:
                M.stream_fact(path, before)
            except ValueError as error:
                need("same single-link raw stream" in str(error), "precise original identity refusal")
                return dict(complete_error=M.error_value(error), complete_raw_identity=ident(path.read_bytes()))
            raise AssertionError("changed stream unexpectedly accepted")
        check("changed-stream-identity-is-rejected", changed_stream)

        def symlink_stream():
            target = out/"external-original.bin"
            target.write_bytes(b"unchanged-target\n")
            link = out/"stream-link"
            link.symlink_to(target)
            try:
                M.stream_fact(link, M.physical(target.lstat()))
            except ValueError as error:
                need(target.read_bytes() == b"unchanged-target\n", "symlink target not modified")
                return dict(complete_error=M.error_value(error), target_identity=ident(target.read_bytes()))
            raise AssertionError("symlink stream unexpectedly accepted")
        check("symlink-stream-is-rejected", symlink_stream)

        def bad_request():
            path = out/"bad-request.json"
            path.write_bytes(b'{}\n')
            try:
                M.seal_worker(path, "0"*64)
            except ValueError as error:
                need("exact complete seal request" in str(error), "exact wrong-request-hash refusal")
                return dict(complete_error=M.error_value(error), original_request=ident(path.read_bytes()))
            raise AssertionError("wrong seal request unexpectedly accepted")
        check("seal-request-full-hash-is-enforced", bad_request)

        def bad_cli():
            argv = [sys.executable,"-I","-S","-B",str(root/I["wrapper"]["path"]),
                "--repository",str(root),"--input",str(input_path),"--input-sha256","0"*64,
                "--cwd",str(root),"--output",str(out/"never-started-production"),"--",
                sys.executable,"-I","-S","-B",str(root/I["collectors"][0]["driver"]["path"]),
                "collect","--repository",str(root),"--fixture-sha256","0"*64,
                "--output",str(out/"never-started-original")]
            r = M.run_process(argv, out, out/"bad-cli", process, 5, 5,
                              phase="source-controlled-invalid-cli")
            no_running(r)
            need(r["exit_code"] != 0 and r["status"] == "FAIL_ORIGINAL_PROCESS"
                 and not (out/"never-started-original").exists()
                 and (out/"never-started-production"/"outer-top-level-error.json").is_file(),
                 "real production CLI rejects before original collector starts")
            error=json.loads((out/"never-started-production"/"outer-top-level-error.json").read_bytes())
            need("exact fixed outer input SHA256" in error["complete_error"]["message"],
                 "complete actual preflight error durably preserved")
            return dict(complete_process=r, complete_preflight_error=error)
        check("actual-production-cli-rejects-wrong-fixed-input", bad_cli)

        need(len(report["controls"]) == 13
             and all(row["status"] == "PASS" for row in report["controls"]),
             "all thirteen actual SOURCE controls")
        report["status"] = "PASS_ACTUAL_BOUNDED_PROCESS_SOURCE_CONTROLS_ONLY"
        report["passed"] = 13
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_ACTUAL_BOUNDED_PROCESS_SOURCE_CONTROLS"
        report["complete_primary"] = M.error_value(error)
    finally:
        need("torch" not in sys.modules and "heptatorch" not in sys.modules,
             "no Tensor engine in SOURCE control process")
        save()
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
