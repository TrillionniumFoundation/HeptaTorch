"""Recheck ordinary HIA source/object build records without running native tools."""
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
REPO = HERE / "repository"
LIVE = REPO / "tools/current_runtime"
SUBJECT = "/data/heptatorch-ng6-sub3398-shared-h-cold-r153-v2"
SOURCE = "8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d"
IMAGE = "feed4de3dc2072c1a2b739df7e6eba9a6a244ced5b608f971186a54768fe3819"


def need(value, message):
    if not value:
        raise ValueError("complete current tensor build reader: " + message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def load(path, name, bind):
    raw = bind(path)
    module = types.ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(bind(path) == raw, "complete reader unchanged during import")
    return module


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and __debug__,
         "unoptimized isolated interpreter")
    request_raw = (HERE / "request.json").read_bytes()
    request = json.loads(request_raw)
    need(request["schema"] == "heptatorch.actual3398-original-cold-reader-request.r153.v1"
         and request["subject"] == SUBJECT and request["source_sha256"] == SOURCE
         and request["native_sha256"] == IMAGE and request["native_execution"] is False,
         "complete fixed read-only build request")
    before = {name: pin((HERE / name).read_bytes()) for name in request["inputs"]}
    need(before == request["inputs"], "every frozen complete reader input")
    observed = {}
    def bind(path, expected=None):
        path = Path(path).absolute()
        need(path.resolve(strict=True) == path and not path.is_symlink(),
             "canonical regular complete artifact")
        need(path.is_relative_to(HERE) or path.is_relative_to(Path(SUBJECT)),
             "only the frozen reader and its named existing HIA build inputs")
        with path.open("rb") as stream:
            first = os.fstat(stream.fileno())
            need(stat.S_ISREG(first.st_mode), "regular complete artifact")
            raw = stream.read()
            last = os.fstat(stream.fileno())
        identity = lambda st: (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns, stat.S_IMODE(st.st_mode))
        need(identity(first) == identity(last) and len(raw) == first.st_size,
             "entire artifact unchanged during read")
        current = dict(pin(raw), mode=stat.S_IMODE(first.st_mode))
        need(expected is None or current["sha256"] == expected, "every original explicit artifact digest")
        if path.is_relative_to(HERE):
            relative = str(path.relative_to(HERE))
            need(relative in request["inputs"] and pin(raw) == request["inputs"][relative],
                 "every local reader input frozen before execution")
        previous = observed.get(str(path))
        need(previous is None or previous == current, "whole previously bound artifact unchanged")
        observed[str(path)] = current
        return raw

    derivations = {}
    for name in ("qualification.py", "successor_admission/cold_binding.py"):
        current = bind(LIVE / name)
        previous = bind(HERE / "basis-a38" / name)
        journal = json.loads(bind(HERE / "derivations" / (name.replace("/", "--") + ".json")))
        need(pin(current) == journal["derived"] and pin(previous) == journal["original"]
             and len(journal["edits"]) == 1, "one complete physical-path derivation")
        edit = journal["edits"][0]
        a, b = edit["before"].encode(), edit["after"].encode()
        need(edit["count"] == 1 and previous.count(a) == current.count(b) == 1
             and previous.replace(a, b, 1) == current and current.replace(b, a, 1) == previous,
             "whole original source inverse and complete forward roundtrip")
        def bodies(raw):
            tree = ast.parse(raw)
            text = raw.decode()
            return {node.name: ast.get_source_segment(text, node)
                    for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}
        need(bodies(current) == bodies(previous) and bodies(current),
             "every entire original function body unchanged")
        derivations[name] = dict(journal=journal, unchanged_whole_functions=sorted(bodies(current)),
                                 whole_inverse_exact=True, whole_forward_roundtrip_exact=True)
    fixed_raw = bind(LIVE / "successor_admission/cold-identity.json")
    fixed = json.loads(fixed_raw)
    previous_raw = bind(HERE / "basis-a38/successor_admission/cold-identity.json")
    journal = json.loads(bind(HERE / "derivations/cold-identity.json"))
    need(pin(fixed_raw) == journal["derived"] and pin(previous_raw) == journal["original"],
         "whole old and current identity descriptor")
    recovered = json.loads(fixed_raw)
    for name, edit in journal["changed_fields"].items():
        need(recovered[name] == edit["after"], "complete current descriptor field")
        recovered[name] = edit["before"]
    need((json.dumps(recovered, indent=2) + "\n").encode() == previous_raw,
         "entire original identity descriptor restored")
    replay = json.loads(previous_raw)
    for name, edit in journal["changed_fields"].items():
        need(replay[name] == edit["before"], "complete previous descriptor field")
        replay[name] = edit["after"]
    need((json.dumps(replay, indent=2) + "\n").encode() == fixed_raw,
         "entire current identity descriptor reconstructed")
    need(fixed["source_sha256"] == SOURCE and fixed["native_sha256"] == IMAGE
         and fixed["functions"] == 3398 and fixed["units"] == 29
         and fixed["source_only_admission"] is True
         and fixed["numerical_qualification_transferred"] is False,
         "all whole current identities and original scope retained")
    metadata = {}
    for name, expected in request["whole_metadata"].items():
        raw = bind(HERE / "metadata" / name)
        need(pin(raw) == expected, "whole published successful build metadata")
        metadata[name] = json.loads(raw)
    manifest_path = Path(SUBJECT) / "paired/partition/manifest.json"
    manifest_raw = bind(manifest_path, request["whole_metadata"]["manifest.json"]["sha256"])
    need(manifest_raw == bind(HERE / "metadata/manifest.json"), "actual complete successful source manifest")
    manifest = json.loads(manifest_raw)
    first = metadata["native-first-build.json"]
    need(first["source_sha256"] == SOURCE and first["native_sha256"] == IMAGE
         and fixed["build_sha256"] == request["whole_metadata"]["native-first-build.json"]["sha256"]
         and fixed["manifest_sha256"] == pin(manifest_raw)["sha256"]
         and fixed["object_order"] == [u["name"] for u in first["units"]]
         and fixed["object_order"] == [u["name"] for u in manifest["units"]]
         and fixed["object_sha256"] == {u["name"]:u["object_sha256"] for u in first["units"]}
         and len(fixed["object_order"]) == 29, "complete identity descriptor generated only from actual records")
    reader = load(LIVE / "qualification.py", "whole_original_tensor_cold_reader", bind)
    admitted, products_by_build = {}, {}
    products = metadata["products.json"]
    need(len(products) == 94, "every one of the original complete paired products")
    for label in ("native-first", "native-second"):
        root = Path(SUBJECT) / "paired" / label
        receipt_raw = bind(root / "build.json", request["whole_metadata"][label+"-build.json"]["sha256"])
        need(receipt_raw == bind(HERE / "metadata" / (label+"-build.json")),
             "entire actual successful cold receipt")
        admitted[label] = reader.admit_build(root, bind, pin(receipt_raw)["sha256"])
        actual_products = {}
        for relative, expected in products.items():
            path = Path(relative)
            need(not path.is_absolute() and ".." not in path.parts, "original relative product path")
            raw = bind(root / path, expected["sha256"])
            row = observed[str(root / path)]
            need(row == expected and pin(raw)["bytes"] == expected["bytes"],
                 "complete actual paired product bytes and mode")
            actual_products[relative] = row
        products_by_build[label] = actual_products
    need(products_by_build["native-first"] == products_by_build["native-second"] == products,
         "all94 existing products and modes identical")
    for path, expected in list(observed.items()):
        raw = bind(Path(path), expected["sha256"])
        need(pin(raw)["bytes"] == expected["bytes"], "entire bound artifact unchanged after replay")
    after = {name: pin((HERE / name).read_bytes()) for name in request["inputs"]}
    need(after == before and (HERE / "request.json").read_bytes() == request_raw,
         "all frozen reader inputs unchanged")
    result = dict(schema="heptatorch.actual3398-original-cold-reader-execution.r153.v1",
                  status="PASS_COMPLETE_ORIGINAL_COLD_READER_ON_BOTH_EXISTING_BUILDS",
                  source_sha256=SOURCE, native_sha256=IMAGE, functions=3398, units=29,
                  original_reader_whole_derivations=derivations, complete_identity_inverse=journal,
                  complete_actual_builds=admitted, complete94_products=products_by_build,
                  all_bound_inputs=observed, frozen_inputs_before=before, frozen_inputs_after=after,
                  all_inputs_unchanged=True, compiler_executed=False, linker_executed=False,
                  native_executable_executed=False, Torch_executed=False,
                  numerical_qualification_transferred=False, original33_qualified=False,
                  original35_qualified=False, full_pytorch_rewrite_complete=False)
    out = HERE / "actual"
    out.mkdir(exist_ok=False)
    raw = encoded(result)
    (out / "report.json").write_bytes(raw)
    print(json.dumps(dict(status=result["status"], functions=3398, units=29,
                          builds=len(admitted), products_per_build=94, report=pin(raw)), sort_keys=True), flush=True)


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        out = HERE / "actual"
        out.mkdir(exist_ok=True)
        failure = dict(status="FAIL_CURRENT_COLD_READER_RETAINED", traceback=traceback.format_exc(),
                       source_sha256=SOURCE, native_sha256=IMAGE, compiler_executed=False,
                       linker_executed=False, native_executable_executed=False, Torch_executed=False)
        (out / "failure.json").write_bytes(encoded(failure))
        raise
