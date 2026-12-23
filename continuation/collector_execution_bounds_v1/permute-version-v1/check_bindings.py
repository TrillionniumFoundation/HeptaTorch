"""Admit the exact three unchanged collector entrypoints; SOURCE only."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import shlex
import stat
import sys
import traceback
import types

SCHEMA = "heptatorch.permute-collector-bounds.source-bindings.v1"
INPUT_SCHEMA = "heptatorch.permute-collector-bounds.binding-inputs.v1"
DONOR_MODULE = "_heptatorch_outer_original_process_d4341ebe"
FIELDS = ("bytes", "sha256", "blob_sha")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest())


def whole(path, expected=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical complete source")
    before = path.stat()
    need(stat.S_ISREG(before.st_mode) and before.st_size <= 1048576, "bounded regular source")
    raw = path.read_bytes()
    after = path.stat()
    names = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(all(getattr(before, key) == getattr(after, key) for key in names)
         and len(raw) == before.st_size, "whole stable source read")
    if expected is not None:
        need(identity(raw) == {key: expected[key] for key in FIELDS}, "all three source identities")
    return raw


def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")
    need(len(raw) <= 1048576, "complete bounded SOURCE report")
    temporary = path.with_name("." + path.name + ".new")
    with temporary.open("xb", buffering=0) as stream:
        need(stream.write(raw) == len(raw), "complete SOURCE report write")
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    need(whole(path) == raw, "complete SOURCE report readback")


def error_value(error):
    return dict(type=type(error).__name__, message=str(error),
        traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def module(raw, path):
    name = "_permute_bounds_actual_source_wrapper"
    need(name not in sys.modules, "fresh SOURCE wrapper module")
    result = types.ModuleType(name)
    result.__file__ = str(path)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def one_option(command, flag):
    need(command.count(flag) == 1, "exactly one original option " + flag)
    index = command.index(flag)
    need(index + 1 < len(command), "complete original option " + flag)
    return command[index + 1]


def set_option(command, flag, value):
    need(command.count(flag) == 1, "one binding option " + flag)
    command[command.index(flag) + 1] = value


def step(text, identifier):
    chunks = text.split("      - name:")
    found = [chunk for chunk in chunks if "\n        id: " + identifier + "\n" in chunk]
    need(len(found) == 1, "one actual workflow step " + identifier)
    return found[0]


def shell_command(text, start):
    need(text.count(start) == 1, "one exact actual command prefix")
    rows = text[text.index(start):].splitlines()
    command = []
    for row in rows:
        stripped = row.strip()
        if stripped.endswith("\\"):
            command.append(stripped[:-1])
        else:
            command.append(stripped)
            break
    return shlex.split(" ".join(command))


def original_population(raw):
    tree = ast.parse(raw)
    funcs = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "collect"]
    need(len(funcs) == 1, "one original complete collect function")
    calls = [node for node in ast.walk(funcs[0]) if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute) and node.func.attr == "execute"
        and isinstance(node.func.value, ast.Name) and node.func.value.id == "supervisor"]
    need(len(calls) == 1 and len(calls[0].args) >= 3
         and type(ast.literal_eval(calls[0].args[2])) is int
         and ast.literal_eval(calls[0].args[2]) == 600, "unchanged original600s child call")
    loops = [node for node in ast.walk(funcs[0]) if isinstance(node, ast.For)
             and any(child is calls[0] for child in ast.walk(node))]
    need(len(loops) == 1, "one original literal supervised population")
    population = ast.literal_eval(loops[0].iter)
    need(type(population) is tuple and len(population) in (2, 3), "original two or three child population")
    return population


def compile_workflow_python(raw, path):
    rows = raw.decode("utf-8").splitlines()
    results = []
    index = 0
    while index < len(rows):
        row = rows[index]
        if "<<'PY'" in row or "<<'PROOF_SOURCE'" in row:
            label = "PROOF_SOURCE" if "<<'PROOF_SOURCE'" in row else "PY"
            start = index
            index += 1
            body = []
            while index < len(rows) and rows[index] != "          " + label:
                need(rows[index].startswith("          ") or rows[index] == "",
                     "complete workflow Python block indentation")
                body.append(rows[index][10:] if rows[index] else "")
                index += 1
            need(index < len(rows), "complete workflow Python block end")
            code = "\n".join(body) + "\n"
            compile(code, path + ":" + str(start + 1), "exec", dont_inherit=True, optimize=0)
            results.append(dict(start_line=start + 1, label=label, identity=identity(code.encode())))
        index += 1
    need(results, "actual workflow Python bodies compiled")
    return results


def main():
    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
         and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and __debug__ and not sys.flags.optimize, "actual isolated CPython3.12 -I -S -B")
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--input-sha256", required=True)
    args = parser.parse_args()
    root, out = args.repository.absolute(), args.output.absolute()
    need(root.resolve(strict=True) == root and root.is_dir(), "actual canonical repository")
    need(out.parent.resolve(strict=True) == out.parent and not out.exists()
         and not out.is_symlink(), "fresh bounded SOURCE output")
    out.mkdir()
    report = dict(schema=SCHEMA, status="ENTERED", complete_sources=[], controls=[],
        actual_CPython=True, actual_controlled_child_processes=False,
        actual_original_collector_execution=False, actual_native=False, actual_Torch=False,
        full_PyTorch_qualification=False, original_case_or_guard_changes=False)
    primary = None
    save(out / "source-bindings-report.json", report)
    try:
        raw = whole(args.input)
        need(identity(raw)["sha256"] == args.input_sha256 and root in args.input.absolute().parents,
             "complete fixed SOURCE input")
        I = json.loads(raw)
        need(I["schema"] == INPUT_SCHEMA, "binding input schema")
        need(len(I["profiles"]) == 3 and [p["key"] for p in I["profiles"]] ==
             ["main54", "native16", "reference16"], "exact three original entrypoints")
        input_pin = dict(path=args.input.absolute().relative_to(root).as_posix(), **identity(raw))
        pins = [input_pin] + I["files"]
        need(len({p["path"] for p in pins}) == len(pins), "unique whole source population")
        sources = {}
        for pin in pins:
            body = whole(root / pin["path"], pin)
            if pin["path"].endswith(".py"):
                compile(body, pin["path"], "exec", dont_inherit=True, optimize=0)
            target = out / "source-files" / pin["path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb", buffering=0) as stream:
                need(stream.write(body) == len(body), "complete SOURCE copy")
                os.fsync(stream.fileno())
            need(whole(target, pin) == body, "whole SOURCE copy readback")
            report["complete_sources"].append(pin)
            sources[pin["path"]] = body
        need(whole(Path(__file__).resolve(strict=True), I["program"]) ==
             sources[I["program"]["path"]], "exact fixed SOURCE checker")
        original = sources[I["ancestor_wrapper"]["path"]]
        derived = sources[I["wrapper"]["path"]]
        rebuilt = original.decode("utf-8")
        for edit in I["wrapper_literal_edits"]:
            need(rebuilt.count(edit["before"]) == 1, "one complete wrapper forward literal")
            rebuilt = rebuilt.replace(edit["before"], edit["after"])
        need(rebuilt.encode("utf-8") == derived, "whole wrapper forward derivation")
        inverse = rebuilt
        for edit in reversed(I["wrapper_literal_edits"]):
            need(inverse.count(edit["after"]) == 1, "one complete wrapper inverse literal")
            inverse = inverse.replace(edit["after"], edit["before"])
        need(inverse.encode("utf-8") == original, "whole wrapper inverse derivation")
        def definitions(body):
            value = body.decode("utf-8")
            return {node.name: ast.get_source_segment(value, node) for node in ast.parse(value).body
                    if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
        old_defs, new_defs = definitions(original), definitions(derived)
        need(old_defs.keys() == new_defs.keys(), "same complete wrapper declaration population")
        unchanged = [name for name in old_defs if name != "load_context"]
        need(all(old_defs[name] == new_defs[name] for name in unchanged),
             "all process cleanup capture and sealing bodies unchanged")
        report["complete_unchanged_wrapper_declarations"] = unchanged
        fixed = json.loads(sources[I["runtime_input"]["path"]])
        need(fixed["wrapper"] == I["wrapper"] and fixed["limits"] ==
             dict(execution_seconds=3600, cleanup_seconds=30, seal_seconds=60),
             "exact fixed wrapper and original outer limits")
        workflow_path = root / I["workflow_path"]
        workflow_raw = whole(workflow_path)
        workflow = workflow_raw.decode("utf-8")
        report["actual_workflow"] = dict(path=I["workflow_path"], **identity(workflow_raw))
        report["complete_compiled_workflow_python"] = compile_workflow_python(workflow_raw, I["workflow_path"])
        need([row["identity"] for row in report["complete_compiled_workflow_python"]] ==
             I["complete_workflow_python_identities"], "all complete actual workflow Python bodies")
        compare_step = step(workflow, I["comparison"]["step_id"])
        need("\n        timeout-minutes: 10\n" in compare_step and " | tee " not in compare_step
             and "steps.permute_collector_bounds_source.outcome == 'success'" in compare_step,
             "bounded unchanged comparator step after SOURCE admission")
        compare_command = shell_command(compare_step,
            "          timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B ")
        need(compare_command[:4] == ["timeout", "--signal=TERM", "--kill-after=30s", "300s"],
             "original comparator TERM and KILL wall-clock bounds")
        redirected = next((index for index, value in enumerate(compare_command)
                           if value.startswith(">")), len(compare_command))
        need(compare_command[4:redirected] == I["comparison"]["original_argv"],
             "entire unchanged original comparison argv")
        need(compare_command[redirected:] == [
            ">$VERSION_PERMUTE_SCOPE/seed-alias-pressure/comparison-supervision/comparison.stdout",
            "2>$VERSION_PERMUTE_SCOPE/seed-alias-pressure/comparison-supervision/comparison.stderr"],
             "both complete regular comparator streams")
        for identifier, scope in (("permute_version_actual", "$VERSION_PERMUTE_SCOPE/main54-supervision/post-validation"),
                                  ("permute_version_pressure_native", "$VERSION_PERMUTE_SCOPE/native16-source-copy")):
            body = step(workflow, identifier)
            need("timeout --signal=TERM --kill-after=30s 300s python3.12 -I -S -B -" in body
                 and '>"' + scope + '.stdout"' in body and '2>"' + scope + '.stderr"' in body,
                 "bounded original post-validation or source-copy body and complete streams")
        target = out / "source-files" / I["workflow_path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb", buffering=0) as stream:
            need(stream.write(workflow_raw) == len(workflow_raw), "whole actual workflow copy")
            os.fsync(stream.fileno())
        need(whole(target) == workflow_raw == whole(workflow_path), "actual workflow stable full copy")
        M = module(derived, root / I["wrapper"]["path"])
        scope = out / "binding-scopes"
        scope.mkdir()
        for profile in I["profiles"]:
            key = profile["key"]
            candidates = [row for row in fixed["collectors"] if row["key"] == key]
            need(len(candidates) == 1, "one fixed selected profile")
            selected = candidates[0]
            population = original_population(sources[selected["driver"]["path"]])
            timeouts = [600] * len(population)
            need(selected["child_timeouts_seconds"] == timeouts == profile["child_timeouts_seconds"],
                 "timeout receipt metadata matches complete original literal population")
            body = step(workflow, profile["step_id"])
            need("\n        timeout-minutes: 75\n" in body
                 and "steps.permute_collector_bounds_source.outcome == 'success'" in body
                 and " | tee " not in body, "bounded actual step with SOURCE admission and regular files")
            command = shell_command(body, "          python3.12 -I -S -B " + I["wrapper"]["path"] + " \\")
            need(command.count("--") == 1, "one exact original argv separator")
            cut = command.index("--")
            outer, original_argv = command[:cut], command[cut + 1:]
            need(original_argv == profile["original_argv"], "entire original collector argv unchanged")
            need(one_option(outer, "--repository") == "$GITHUB_WORKSPACE/.frontend"
                 and one_option(outer, "--cwd") == "$GITHUB_WORKSPACE/.frontend"
                 and one_option(outer, "--input") == I["runtime_input"]["path"]
                 and one_option(outer, "--input-sha256") == I["runtime_input"]["sha256"]
                 and one_option(outer, "--output") == profile["outer_output"],
                 "all explicit bounded wrapper invocation bindings")
            actual = list(original_argv)
            actual[0] = sys.executable
            set_option(actual, "--repository", str(root))
            case_scope = scope / key
            case_scope.mkdir()
            set_option(actual, "--output", str(case_scope / "original"))
            if selected["fixture_path_argument"] is not None:
                set_option(actual, selected["fixture_path_argument"], str(root / selected["fixture"]["path"]))
            call = types.SimpleNamespace(repository=root, cwd=root,
                input=root / I["runtime_input"]["path"],
                input_sha256=I["runtime_input"]["sha256"], output=case_scope / "outer",
                command=["--"] + actual)
            need(DONOR_MODULE not in sys.modules, "no previous original supervisor registration")
            try:
                process, argv, cwd, output, value, context, copies = M.load_context(call)
                need(argv == actual and cwd == root and output == call.output
                     and value == fixed and context["selected_collector"] == selected
                     and context["original_child_timeouts_seconds"] == timeouts
                     and context["original_argv"] == actual
                     and process.ProcessTree.__module__ == DONOR_MODULE,
                     "actual wrapper admission and truthful complete child metadata")
                need(len(copies) == 3 and all(raw == whole(fact["path"], fact["identity"])
                     for name, raw, fact in copies), "whole wrapper input and original supervisor copies")
                report["controls"].append(dict(key=key, kind="actual-load-context",
                    status="PASS", complete_original_population=population,
                    original_child_timeouts_seconds=context["original_child_timeouts_seconds"],
                    complete_context=context))
            finally:
                sys.modules.pop(DONOR_MODULE, None)
            wrong = list(actual)
            set_option(wrong, selected["fixture_argument"], "0" * 64)
            call.command = ["--"] + wrong
            try:
                M.load_context(call)
            except ValueError as error:
                need(str(error) == "unchanged complete original fixture identity",
                     "precise wrong original fixture hash refusal")
                report["controls"].append(dict(key=key, kind="wrong-fixture-sha256",
                    status="PASS", complete_error=error_value(error)))
            else:
                raise AssertionError("wrong original fixture hash was admitted")
            need(DONOR_MODULE not in sys.modules and not call.output.exists()
                 and not (case_scope / "original").exists(),
                 "SOURCE admission never launches an original collector or creates its outputs")
        need(len(report["controls"]) == 6 and all(row["status"] == "PASS" for row in report["controls"]),
             "all six necessary actual binding controls")
        report["status"] = "PASS_ACTUAL_PERMUTE_COLLECTOR_BINDINGS_SOURCE_ONLY"
        report["passed"] = 6
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_ACTUAL_PERMUTE_COLLECTOR_BINDINGS_SOURCE"
        report["complete_primary"] = error_value(error)
    finally:
        need("torch" not in sys.modules and "heptatorch" not in sys.modules,
             "no numerical engine imported by SOURCE admission")
        save(out / "source-bindings-report.json", report)
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
