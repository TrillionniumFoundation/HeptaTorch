#!/usr/bin/env python3
"""Execute real fixed client imports and exact canonical-module/alias refusals."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

PREFIX = "continuation/client14_canonical_import_v1/"


def bootstrap(repository, input_path, input_sha256):
    root, path = Path(repository).absolute(), Path(input_path).absolute()
    if not (__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode):
        raise ValueError("actual isolated CPython3.12 -I -S -B")
    if path != root / PREFIX / "import-input.json":
        raise ValueError("fixed complete import SOURCE input")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != input_sha256:
        raise ValueError("caller-bound whole import SOURCE input")
    I = json.loads(raw)
    pin = I["common"]
    file = root / pin["path"]
    body = file.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                  bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    if actual != {key: pin[key] for key in actual}:
        raise ValueError("complete original custody utility")
    A = types.ModuleType("fixed_import_source_custody")
    A.__file__ = str(file)
    exec(compile(body, str(file), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    A.no_links(root)
    A.need(root.resolve(strict=True) == root and root.is_dir(), "canonical current SOURCE root")
    A.need(A.same(A.decode(custody.read(path)), I)
           and I["schema"] == "heptatorch.client14-canonical-import.input.v1",
           "strict complete input and schema")
    for pin in I["files"]:
        source = custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
        if pin["path"].endswith(".py"):
            compile(source, pin["path"], "exec", dont_inherit=True, optimize=0)
    A.need(Path(__file__).absolute() == root / I["program"]["path"], "fixed current entry")
    custody.read(Path(__file__).absolute(), I["program"], 1 << 20)
    return A, custody, root, I


def load_fixed(A, custody, root, pin, tag):
    path = A.relative(root, pin["path"])
    return A.load_module(custody.read(path, pin, 1 << 20), path, tag)


def run_controls(A, custody, root, I):
    old = load_fixed(A, custody, root, I["original"], "fixed_original_client14_import")
    new = load_fixed(A, custody, root, I["candidate"], "fixed_corrected_client14_import")
    originals = {name: custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
                 for name, pin in I["original_client14"].items()}
    final = {name: custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
             for name, pin in I["candidate_client14"].items()}
    A.need(set(originals) == set(final) == set(old.BEFORE) == set(new.AFTER)
           and len(final) == 14, "all complete original and candidate client sources")
    A.need({name: A.identity(value) for name, value in originals.items()} == old.BEFORE
           and {name: A.identity(value) for name, value in final.items()} == new.AFTER,
           "whole unchanged fourteen-module byte identities")
    records = []
    def remaining(tag):
        return sorted(name for name in sys.modules
                      if name == tag or name.startswith(tag + "."))
    for label, bodies in (("original", originals), ("candidate", final)):
        tag = "hia_original_alias_failure_" + label
        before_finders = tuple(sys.meta_path)
        try:
            with old.import_client(bodies, root, tag):
                raise ValueError("original loader unexpectedly entered body")
        except ValueError as error:
            A.need(str(error) == "exactly all14 client modules imported",
                   "exact observed original guard failure reproduced")
            records.append(dict(control="original-guard-" + label, kind="original-refusal",
                                expected_rejection=True, error_type=type(error).__name__,
                                error_message=str(error)))
        else:
            raise ValueError("original module-alias failure was not reproduced")
        A.need(not remaining(tag) and tuple(sys.meta_path) == before_finders,
               "original failure removes its complete package and finder")

    def mapping(tag):
        return {tag if name == "heptatorch/__init__.py"
                else tag + "." + name[len("heptatorch/"):-3].replace("/", "."):
                (name, final[name], name == "heptatorch/__init__.py")
                for name in final}

    for label, bodies in (("original", originals), ("candidate", final)):
        tag = "hia_corrected_full_import_" + label
        before_finders = tuple(sys.meta_path)
        with new.import_client(bodies, root, tag) as package:
            proof = new.verify_imported_client_modules(mapping(tag), package, tag)
            A.need(proof["canonical_module_count"] == 14 and proof["alias_count"] == 1
                   and proof["registry_name_count"] == 15
                   and sys.modules[tag + ".nn.functional"] is sys.modules[tag + "._functional"]
                   and package.nn.functional is sys.modules[tag + "._functional"],
                   "complete fourteen real modules and sole original alias")
            records.append(dict(control="complete-import-" + label, kind="positive",
                                expected_rejection=False, complete_registry=proof))
        A.need(not remaining(tag) and tuple(sys.meta_path) == before_finders,
               "successful complete import removes every canonical and alias name")

    tag = "hia_exact_alias_refusals"
    before_finders = tuple(sys.meta_path)
    with new.import_client(final, root, tag) as package:
        names = mapping(tag)
        alias = tag + ".nn.functional"
        hooks = tag + "._hooks"
        functional = sys.modules[tag + "._functional"]
        baseline = {name: sys.modules[name] for name in remaining(tag)}
        original_functional = package.nn.functional
        scenarios = (
            "missing-original-alias", "wrong-alias-canonical-object", "wrong-alias-new-object",
            "wrong-nn-functional-attribute", "missing-canonical-module", "extra-same-object-alias",
            "extra-undeclared-module", "wrong-canonical-name", "duplicate-canonical-object",
            "wrong-package-object", "missing-mapping-entry", "extra-mapping-entry",
            "same-count-wrong-mapping", "wrong-canonical-module-type",
        )
        for label in scenarios:
            selected = dict(names)
            selected_package = package
            selected_name = baseline[hooks].__name__
            try:
                if label == "missing-original-alias":
                    del sys.modules[alias]
                elif label == "wrong-alias-canonical-object":
                    sys.modules[alias] = sys.modules[hooks]
                elif label == "wrong-alias-new-object":
                    sys.modules[alias] = types.ModuleType(alias)
                elif label == "wrong-nn-functional-attribute":
                    package.nn.functional = sys.modules[hooks]
                elif label == "missing-canonical-module":
                    del sys.modules[hooks]
                elif label == "extra-same-object-alias":
                    sys.modules[tag + ".nn.extra_alias"] = functional
                elif label == "extra-undeclared-module":
                    sys.modules[tag + ".hidden"] = types.ModuleType(tag + ".hidden")
                elif label == "wrong-canonical-name":
                    sys.modules[hooks].__name__ = tag + ".renamed_hooks"
                elif label == "duplicate-canonical-object":
                    sys.modules[hooks] = functional
                elif label == "wrong-package-object":
                    selected_package = types.ModuleType(tag)
                elif label == "missing-mapping-entry":
                    del selected[hooks]
                elif label == "extra-mapping-entry":
                    selected[alias] = ("not-a-source-module", b"", False)
                elif label == "same-count-wrong-mapping":
                    selected[alias] = selected.pop(hooks)
                elif label == "wrong-canonical-module-type":
                    sys.modules[hooks] = types.SimpleNamespace(__name__=hooks)
                else:
                    raise ValueError("unreachable fixed refusal scenario")
                try:
                    new.verify_imported_client_modules(selected, selected_package, tag)
                except ValueError as error:
                    A.need(str(error), "actual final validator refusal")
                    records.append(dict(control=label, kind="negative", expected_rejection=True,
                                        error_type=type(error).__name__, error_message=str(error)))
                else:
                    raise ValueError("import registry refusal escaped: " + label)
            finally:
                baseline[hooks].__name__ = selected_name
                package.nn.functional = original_functional
                for name in tuple(remaining(tag)):
                    if name not in baseline:
                        del sys.modules[name]
                for name, module in baseline.items():
                    sys.modules[name] = module
            A.need(new.verify_imported_client_modules(names, package, tag)["registry_name_count"] == 15,
                   "every rejected mutation restores the complete original canonical registry")
    A.need(not remaining(tag) and tuple(sys.meta_path) == before_finders,
           "all refusal controls remove complete package and finder")
    routes = new.verify_public_routes(originals, final)
    A.need(routes["all_controls"] == 396 and routes["successful_route_controls"] == 70
           and routes["all7_targeted_mutations_rejected"] is True
           and len(routes["targeted_mutations"]) == 7,
           "all original public routes and all seven actual mutations rerun")
    A.need(len(records) == 18 and len({row["control"] for row in records}) == 18
           and sum(row["kind"] == "positive" for row in records) == 2
           and sum(row["kind"] == "original-refusal" for row in records) == 2
           and sum(row["kind"] == "negative" for row in records) == 14,
           "complete eighteen actual import boundary controls")
    custody.stable()
    return dict(schema="heptatorch.client14-canonical-import.actual-source.v1",
                status="PASS_COMPLETE_CLIENT14_CANONICAL_IMPORT_SOURCE_ONLY",
                actual_CPython=True, actual_HIA=False, actual_Torch=False,
                native_numeric_qualification=False, full_PyTorch_qualification=False,
                total=18, positive=2, original_refusals=2, negative=14,
                controls=records, canonical_source_module_count=14,
                original_alias_count=1, total_registry_names=15,
                complete_original_routes=routes,
                original_loader=I["original"], candidate_loader=I["candidate"],
                complete_client14=I["candidate_client14"],
                complete_input_custody=A.decode(A.encode(custody.files)))


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, root, I = bootstrap(args.repository, args.input, args.input_sha256)
    output = Path(args.output).absolute()
    A.no_links(output.parent)
    A.need(output.parent.is_dir() and not output.exists() and not output.is_symlink()
           and root != output and root not in output.parents and output not in root.parents,
           "fresh separate complete import SOURCE output")
    output.mkdir(mode=0o700)
    report = dict(schema="heptatorch.client14-canonical-import.actual-source.v1",
                  status="ENTERED_ONCE", actual_CPython=True, actual_HIA=False,
                  actual_Torch=False, native_numeric_qualification=False,
                  full_PyTorch_qualification=False)
    failure = None
    try:
        report = run_controls(A, custody, root, I)
    except BaseException as error:
        failure = error
        report.update(status="FAIL_CLIENT14_CANONICAL_IMPORT_SOURCE",
                      primary=dict(type=type(error).__name__, message=str(error),
                                   traceback=traceback.format_exc()),
                      complete_input_custody=A.decode(A.encode(custody.files)))
    pin = A.put(output / "report.json", A.encode(report))
    print(json.dumps(dict(status=report["status"], report=pin, actual_HIA=False,
                          actual_Torch=False, native_numeric_qualification=False),
                     sort_keys=True, allow_nan=False), flush=True)
    if failure is not None:
        raise failure
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
