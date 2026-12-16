#!/usr/bin/env python3
"""Fresh actual Torch raw16 direct-leaf layouts and gradient Versions; no native execution."""
import argparse
import fcntl
import hashlib
import importlib.util
import itertools
import json
import os
from pathlib import Path
import platform
import stat
import struct
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SELF = Path(__file__).resolve()
HELPER = ROOT / "tests/rankn_expand_v1/reference.py"
HELPER_SHA = "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"
PROCESS = ROOT / "tests/current_runtime_process.py"
PROCESS_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
WHEEL = dict(bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
ANCHOR = "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
VERSION = "2.15.0+cpu"
GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
SUCCESS = "PASS_ACTUAL_TORCH_TYPED_TRIANGLE_LAYOUT_OBSERVATION192"
PATHS = ("tests/rankn_expand_v1/reference.py", "tests/current_runtime_process.py",
         "tests/pinned_reference_custody.py", "tests/rankn_triangle_autograd_v1/reference_rows.py",
         "compatibility/pytorch-oracle-lock.json",
         "compatibility/pytorch-official-wheel-members.json",
         "tools/strict_private_reference_v1/prepare.py", "tools/strict_private_reference_v1/dependencies.py",
         "tests/rankn_float_copysign_v1/reference_environment.py",
         "tests/typed_triangle60011_layout_probe_v1/observe.py",
         "tests/typed_triangle60011_layout_probe_v1/source-edits.json",
         "tests/typed_triangle60011_version_probe_v1/observe.py")


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode), "complete ordinary non-symlink input")
    size, state = 0, hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            size += len(block)
            state.update(block)
    after = path.lstat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(size == before.st_size and all(getattr(before, key) == getattr(after, key) for key in fields),
         "entire file identity stable through read")
    return dict(bytes=size, sha256=state.hexdigest())


def dump(path, value):
    with Path(path).open("x") as stream:
        stream.write(canonical(value) + "\n")


def load(path, name, expected):
    raw = Path(path).read_bytes()
    need(sha(raw) == expected, "complete pinned source: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(Path(path).read_bytes() == raw, "complete source unchanged during import")
    return value


class Inputs:
    def __init__(self):
        self.rows = {}

    def read(self, path, expected=None):
        path = Path(path).resolve(strict=True)
        fact = identity(path)
        need(expected is None or all(fact[key] == value for key, value in expected.items()),
             "complete required identity: " + str(path))
        need(str(path) not in self.rows or self.rows[str(path)] == fact, "repeated input unchanged")
        raw = path.read_bytes()
        need(len(raw) == fact["bytes"] and sha(raw) == fact["sha256"] and identity(path) == fact,
             "full returned bytes match complete identity")
        self.rows[str(path)] = fact
        return raw

    def json(self, path):
        return json.loads(self.read(path))

    def recheck(self):
        need(all(identity(path) == fact for path, fact in self.rows.items()), "all complete inputs unchanged")
        return dict(self.rows)


def completed(receipt, directory, inputs):
    directory = Path(directory).resolve(strict=True)
    need(receipt["started"] is True and receipt["exit_code"] == 0
         and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
         and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
         and not receipt.get("execution_error")
         and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"]
         and not receipt["terminated_process_groups"],
         "actual supervised process completed with both EOFs and no cleanup")
    for channel in ("stdout", "stderr"):
        inputs.read(directory / ("runner." + channel),
                    dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]))
    need(inputs.read(directory / "runner.stderr") == b"", "empty successful process stderr")
    need(inputs.json(directory / "runner.json") == receipt, "entire actual supervisor receipt")
    return dict(bytes=len(inputs.read(directory / "runner.json")), sha256=sha(inputs.read(directory / "runner.json")))


def recipes():
    layouts = ("contiguous_exact", "contiguous_offset", "dense_permuted", "dense_permuted_offset",
               "positive_holes", "zero_row", "zero_all", "positive_overlap")
    return [dict(index=index, dtype=dtype, graph=graph, action=action, count=6 if rank == 5 else 33,
                 rank=rank, layout=layout, ieee=rank == 64,
                 original_public_graph_has_identity=graph != "direct",
                 backward_targets=["triangle", "triangle", "compat", "triangle",
                                   "triangle", "compat", "triangle", "triangle"],
                 retain_graph=[True] * 8, clear_after_backward=3)
            for index, (dtype, rank, layout, graph, action) in enumerate(itertools.product(
                (5, 6), (5, 64), layouts, ("direct", "identity", "nested3"), (1, 2)))]





def contiguous(shape):
    result, stride = [0] * len(shape), 1
    for index in range(len(shape) - 1, -1, -1):
        result[index] = stride
        stride *= shape[index]
    return result


def values(dtype, count, shift, ieee):
    finite = [0x3c00, 0xbc00, 0x7bff, 0xfbff, 1, 0x8001, 0, 0x8000] if dtype == 5 else \
             [0x3f80, 0xbf80, 0x7f7f, 0xff7f, 1, 0x8001, 0, 0x8000]
    special = [0x7c01, 0xfe02, 0x7e03, 0xfc00, 0x7c00, 0, 0x8000, 0x7bff] if dtype == 5 else \
              [0x7f81, 0xffc2, 0x7fc3, 0xff80, 0x7f80, 0, 0x8000, 0x7f7f]
    pool = special if ieee else finite
    return [pool[(index + shift) % len(pool)] for index in range(count)]


def descriptor(dtype, shape, words):
    return dict(dtype=dtype, width=2, shape=shape, strides=contiguous(shape),
                offset=0, storage_elements=len(words), physical_hex=struct.pack("<" + "H" * len(words), *words).hex())


def leaf_recipe(recipe):
    rank, count = recipe["rank"], recipe["count"]
    rows, columns = (2, 3) if count == 6 else (3, 11)
    shape = [1] * (rank - 2) + [rows, columns]
    strides = contiguous(shape)
    layout = recipe["layout"]
    offset, extra = 0, 0
    if layout in ("contiguous_offset", "dense_permuted_offset", "positive_holes",
                  "zero_row", "zero_all", "positive_overlap"):
        offset, extra = 3, 5
    if layout in ("dense_permuted", "dense_permuted_offset"):
        strides[-2:] = [1, rows]
    elif layout == "positive_holes":
        strides[-2:] = [2 * columns + 1, 2]
    elif layout == "zero_row":
        strides[-2:] = [0, 1]
    elif layout == "zero_all":
        strides = [0] * rank
    elif layout == "positive_overlap":
        strides[-2:] = [1, 1]
    need(layout in {item["layout"] for item in recipes()}, "exact declared layout")
    storage_elements = offset + 1 + sum((size - 1) * stride for size, stride in zip(shape, strides)) + extra
    words = values(recipe["dtype"], storage_elements, 2, False)
    result = descriptor(recipe["dtype"], shape, words)
    result.update(strides=strides, offset=offset, storage_elements=storage_elements)
    need(len(shape) == rank and rows * columns == count and all(stride >= 0 for stride in strides)
         and 0 < count <= 262144 and storage_elements > offset,
         "whole generated nonnegative-stride raw16 recipe")
    return result


def actual(torch, helper, recipe):
    dtype, count = recipe["dtype"], recipe["count"]
    base_recipe = leaf_recipe(recipe)
    dims = base_dims = base_recipe["shape"]
    base_count = count
    root, external = helper.make_tensor(torch, base_recipe)
    root.requires_grad_(True)
    need(root.is_leaf and root.grad_fn is None and root.grad is None,
         "the actual supplied nonnegative-stride Tensor is the true initial leaf")
    source = root
    explicit = []
    for index in range({"direct": 0, "identity": 1, "nested3": 3}[recipe["graph"]]):
        source = torch.as_strided(source, dims, base_recipe["strides"], base_recipe["offset"])
        explicit.append(source)
    compat = torch.as_strided(root, base_dims, base_recipe["strides"], base_recipe["offset"])
    function = torch.tril if recipe["action"] == 1 else torch.triu
    target = function(source, diagonal=0)
    seed_recipes = [descriptor(dtype, dims, values(dtype, count, shift, recipe["ieee"])) for shift in (0, 4)]
    seed_recipes.append(descriptor(dtype, base_dims, values(dtype, base_count, 1, recipe["ieee"])))
    made = [helper.make_tensor(torch, item) for item in seed_recipes]
    seeds, seed_external = [item[0] for item in made], [item[1] for item in made]
    del made

    def snapshot(value):
        result = helper.snapshot(value, dtype, value)
        result["identity"] = helper.identity(value, value)
        result["identity"]["is_leaf"] = value.is_leaf
        return result

    initial = dict(root=snapshot(root), source=snapshot(source), triangle=snapshot(target),
                   compat=snapshot(compat), explicit_views=[snapshot(value) for value in explicit],
                   seeds=[snapshot(value) for value in seeds])
    gradients, old, new, old_frozen = [], None, None, None
    for index, name in enumerate(recipe["backward_targets"]):
        if index == 4:
            old_frozen = snapshot(old)
            root.grad = None
            need(root.grad is None, "actual clear removes public leaf binding")
        current = compat if name == "compat" else target
        seed = seeds[2] if name == "compat" else seeds[index % 2]
        current.backward(seed, retain_graph=True, create_graph=False)
        gradient = root.grad
        need(gradient is not None, "every actual backward binds a leaf gradient")
        if index == 0:
            old = gradient
        if index == 4:
            new = gradient
            need(new is not old, "actual clear creates a distinct gradient while old remains held")
        need(gradient is (old if index < 4 else new), "same actual gradient object during each accumulation epoch")
        if old_frozen is not None:
            need(snapshot(old) == old_frozen, "old retained gradient never changes after clear")
        gradients.append(dict(index=index, target=name, retain_graph=True, gradient=snapshot(gradient),
                              old_after_clear=None if old_frozen is None else snapshot(old)))
        need(dict(root=snapshot(root), source=snapshot(source), triangle=snapshot(target),
                  compat=snapshot(compat), explicit_views=[snapshot(value) for value in explicit],
                  seeds=[snapshot(value) for value in seeds]) == initial,
             "all public forward and seed bytes, Versions and identities remain unchanged")
    need(bytes(external).hex() == base_recipe["physical_hex"]
         and [bytes(value).hex() for value in seed_external] == [value["physical_hex"] for value in seed_recipes],
         "all actual external backing bytes unchanged")
    return dict(recipe=recipe, input=base_recipe, seed_recipes=seed_recipes, initial=initial,
                backwards=gradients, gradient_versions=[row["gradient"]["version"] for row in gradients],
                first_gradient_version=gradients[0]["gradient"]["version"],
                rebound_gradient_version=gradients[4]["gradient"]["version"],
                direct_graph_was_not_rewritten=recipe["graph"] != "direct" or source is root,
                native_executed=False, actual_torch_executed=True)


def observe(args):
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.no_site,
         "actual private Python -I -B without optimization")
    need(sys.version_info[:2] == (3, 12) and platform.python_implementation() == "CPython"
         and sys.platform == "linux" and platform.machine() == "x86_64", "fixed actual CPython profile")
    output = args.output.absolute()
    need(output == output.resolve(), "canonical new actual output")
    output.mkdir(parents=True, exist_ok=False)
    result = dict(schema="heptatorch.typed-triangle.layout-observation.v1", status="RUNNING",
                  native_executed=False, actual_torch_executed=False, planned_cases=192)
    lock = None
    try:
        helper = load(HELPER, "typed_triangle_actual_storage_helper", HELPER_SHA)
        selected = args.lock.resolve(strict=True)
        lock = selected.open("rb")
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        info = os.fstat(lock.fileno())
        result["lock"] = dict(path=str(selected), device=info.st_dev, inode=info.st_ino,
                            operation="LOCK_EX|LOCK_NB", held_before_torch_import=True)
        result["sources_before"] = {path: identity(ROOT / path) for path in PATHS}
        result["wheel_before"] = identity(args.wheel)
        need(result["wheel_before"] == WHEEL, "entire fixed official wheel")
        anchor_path = ROOT / "compatibility/pytorch-official-wheel-members.json"
        need(identity(anchor_path)["sha256"] == ANCHOR, "complete independent official wheel anchor")
        anchor = json.loads(anchor_path.read_bytes())
        need(len(anchor["members"]) == 13337 and anchor["wheel"]["sha256"] == WHEEL["sha256"],
             "all original official wheel members")
        for name in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
            os.environ[name] = "1"
        os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
        need("torch" not in sys.modules, "actual import follows input admission and private lock")
        import torch
        need(str(torch.__version__) == VERSION and torch.version.git_version == GIT
             and all(getattr(torch.version, name, None) is None for name in ("cuda", "hip", "xpu")),
             "exact original CPU reference build")
        torch.set_num_threads(1)
        torch.set_num_interop_threads(1)
        need(torch.backends.cpu.get_cpu_capability() == "AVX2", "actual fixed AVX2 dispatch")
        before = helper.installed_members(torch, anchor)
        dump(output / "installed-before.json", before)
        library = str(Path(before["root"]) / "torch/lib/libtorch_cpu.so")
        maps = Path("/proc/self/maps").read_text()
        need(library in maps, "verified original libtorch_cpu actually mapped")
        (output / "maps-before.txt").write_text(maps)
        result["process"] = dict(pid=os.getpid(), executable=str(Path(sys.executable).resolve()),
            python=identity(sys.executable), python_version=sys.version, argv=sys.orig_argv,
            prefix=sys.prefix, base_prefix=sys.base_prefix, sys_path=list(sys.path),
            torch_version=str(torch.__version__), torch_git=torch.version.git_version,
            cpu_capability=torch.backends.cpu.get_cpu_capability(),
            threads=torch.get_num_threads(), interop_threads=torch.get_num_interop_threads(),
            flags={name: getattr(sys.flags, name) for name in
                   ("isolated", "ignore_environment", "no_user_site", "dont_write_bytecode", "optimize")})
        result["actual_torch_executed"] = True
        rows = []
        with torch.enable_grad():
            for recipe in recipes():
                result["current_case"] = recipe
                row = actual(torch, helper, recipe)
                rows.append(row)
                print(canonical(dict(actual_case=recipe, gradient_versions=row["gradient_versions"],
                    first_gradient_version=row["first_gradient_version"],
                    rebound_gradient_version=row["rebound_gradient_version"],
                    raw16_gradients=[value["gradient"]["logical_hex"] for value in row["backwards"]],
                    gradient_layouts=[{key: value["gradient"][key] for key in
                        ("shape", "strides", "offset", "storage_bytes", "numel")} for value in row["backwards"]],
                    direct_graph_was_not_rewritten=row["direct_graph_was_not_rewritten"])), flush=True)
        dump(output / "observations.json", rows)
        after = helper.installed_members(torch, anchor)
        need(before == after, "all immutable installed members unchanged")
        dump(output / "installed-after.json", after)
        maps = Path("/proc/self/maps").read_text()
        need(library in maps, "same actual libtorch_cpu remains mapped")
        (output / "maps-after.txt").write_text(maps)
        result["sources_after"] = {path: identity(ROOT / path) for path in PATHS}
        result["wheel_after"] = identity(args.wheel)
        need(result["sources_before"] == result["sources_after"]
             and result["wheel_before"] == result["wheel_after"], "all complete sources and wheel unchanged")
        need(len(rows) == 192 and all(len(row["backwards"]) == 8 for row in rows),
             "entire192 actual graphs and1536 successive backwards")
        result.update(status=SUCCESS, cases=192, backwards=1536, immutable_installed_members=12567,
            observations=identity(output / "observations.json"),
            artifacts={name: identity(output / name) for name in
                       ("installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt")},
            first_gradient_versions=[dict(recipe=row["recipe"], first=row["first_gradient_version"],
                 after_clear=row["rebound_gradient_version"], all_versions=row["gradient_versions"],
                 first_layout={key: row["backwards"][0]["gradient"][key] for key in
                               ("shape", "strides", "offset", "storage_bytes", "numel")}) for row in rows],
            no_expected_gradient_Version_was_assumed=True, native_qualified=False,
            hidden_native_identity_not_inserted_in_public_Torch_graph=True)
        result.pop("current_case", None)
    except BaseException:
        result.update(status="FAIL_ACTUAL_TORCH_TYPED_TRIANGLE_LAYOUT_OBSERVATION",
                      traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", result)
        if lock is not None:
            lock.close()
    print(canonical({key: result[key] for key in ("status", "cases", "backwards", "first_gradient_versions")}), flush=True)


def collect(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized host Python -I -S -B")
    output = args.output.absolute()
    need(output == output.resolve(), "canonical new collection output")
    output.mkdir(parents=True, exist_ok=False)
    execution = output / "execution"
    execution.mkdir()
    python, wheel = args.python.resolve(strict=True), args.wheel.resolve(strict=True)
    prefix = python.parent.parent
    need(python == prefix / "bin/python3.12" and wheel == prefix / "pytorch-reference-wheel.whl",
         "actual copied private interpreter and original wheel")
    lock = prefix / "strict-oracle.lock"
    inputs = Inputs()
    for path in PATHS:
        inputs.read(ROOT / path)
    python_identity = dict(bytes=len(inputs.read(python)), sha256=sha(inputs.read(python)))
    inputs.read(wheel, WHEEL)
    inputs.read(lock)
    supervisor = load(PROCESS, "typed_triangle_version_supervisor", PROCESS_SHA)
    argv = [str(python), "-I", "-B", str(SELF), "observe", "--wheel", str(wheel),
            "--lock", str(lock), "--output", str(output / "observed")]
    receipt = supervisor.execute(argv, execution, 900, cwd=ROOT)
    process_identity = completed(receipt, execution, inputs)
    report = inputs.json(output / "observed/report.json")
    need(report["status"] == SUCCESS and report["cases"] == 192 and report["backwards"] == 1536
         and report["process"]["pid"] == receipt["pid"]
         and report["process"]["argv"] == receipt["argv"] == argv
         and report["process"]["executable"] == str(python)
         and report["process"]["prefix"] == str(prefix)
         and report["process"]["python"] == python_identity, "complete actual observation belongs to fresh supervised process")
    info = lock.stat()
    need(report["lock"] == dict(path=str(lock), device=info.st_dev, inode=info.st_ino,
        operation="LOCK_EX|LOCK_NB", held_before_torch_import=True), "actual producer held private lock before Torch import")
    rows = inputs.json(output / "observed/observations.json")
    need([row["recipe"] for row in rows] == recipes(), "all actual fixed recipes in exact order")
    result = dict(status="PASS_FRESH_SUPERVISED_TYPED_TRIANGLE_LAYOUT_OBSERVATION192",
        process=process_identity, report=identity(output / "observed/report.json"),
        observations=identity(output / "observed/observations.json"), pid=receipt["pid"], argv=argv,
        complete_inputs=inputs.recheck(), actual_torch_executed_by_child=True,
        actual_torch_executed_by_collector=False, native_executed=False, native_qualified=False)
    dump(output / "report.json", result)
    print(canonical(dict(status=result["status"], cases=192, backwards=1536,
                         first_gradient_versions=report["first_gradient_versions"])), flush=True)


def qualify(args):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized host Python -I -S -B")
    evidence = args.evidence.resolve(strict=True)
    collection_dir = evidence / "version-observation"
    observed = collection_dir / "observed"
    inputs = Inputs()
    report = inputs.json(observed / "report.json")
    collection = inputs.json(collection_dir / "report.json")
    receipt = inputs.json(collection_dir / "execution/runner.json")
    process_identity = completed(receipt, collection_dir / "execution", inputs)
    need(collection["status"] == "PASS_FRESH_SUPERVISED_TYPED_TRIANGLE_LAYOUT_OBSERVATION192"
         and collection["process"] == process_identity
         and collection["report"] == identity(observed / "report.json")
         and collection["observations"] == report["observations"] == identity(observed / "observations.json")
         and collection["pid"] == report["process"]["pid"] == receipt["pid"]
         and collection["argv"] == report["process"]["argv"] == receipt["argv"],
         "entire actual producer and complete process receipt agree")
    for path, expected in collection["complete_inputs"].items():
        inputs.read(path, expected)
    need(report["status"] == SUCCESS and report["cases"] == report["planned_cases"] == 192
         and report["backwards"] == 1536 and report["actual_torch_executed"] is True
         and report["native_executed"] is False and report["native_qualified"] is False
         and report["no_expected_gradient_Version_was_assumed"] is True
         and report["hidden_native_identity_not_inserted_in_public_Torch_graph"] is True,
         "actual observation scope without invented native or Version qualification")
    need(set(report["sources_before"]) == set(PATHS)
         and report["sources_before"] == report["sources_after"]
         and report["wheel_before"] == report["wheel_after"] == WHEEL,
         "whole original source and wheel identities unchanged")
    for path, expected in report["sources_before"].items():
        inputs.read(ROOT / path, expected)
    need(set(report["artifacts"]) == {"installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt"},
         "complete retained original installation and actual map observations")
    for name, expected in report["artifacts"].items():
        inputs.read(observed / name, expected)
    installed = inputs.json(observed / "installed-before.json")
    need(installed == inputs.json(observed / "installed-after.json")
         and installed["count"] == report["immutable_installed_members"] == 12567,
         "all actual immutable installed members unchanged")
    anchor_path = ROOT / "compatibility/pytorch-official-wheel-members.json"
    inputs.read(anchor_path, dict(sha256=ANCHOR))
    anchor = inputs.json(anchor_path)
    rewritten = anchor["captured_core_members"]["original-wheel-RECORD"]
    expected = {name: {key: value[key] for key in ("bytes", "sha256")}
                for name, value in anchor["members"].items() if value["kind"] == "file" and name != rewritten}
    need(len(anchor["members"]) == 13337 and len(expected) == 12567
         and installed["members"] == expected and anchor["wheel"]["sha256"] == WHEEL["sha256"],
         "every original immutable member independently equals the official anchor")
    mapped = str(Path(installed["root"]) / "torch/lib/libtorch_cpu.so")
    need(all(mapped in inputs.read(observed / name).decode() for name in ("maps-before.txt", "maps-after.txt")),
         "same verified actual libtorch_cpu mapping before and after")
    process = report["process"]
    need(process["torch_version"] == VERSION and process["torch_git"] == GIT
         and process["cpu_capability"] == "AVX2" and process["threads"] == process["interop_threads"] == 1
         and all(process["flags"][name] == 1 for name in
                 ("isolated", "ignore_environment", "no_user_site", "dont_write_bytecode"))
         and process["flags"]["optimize"] == 0, "actual fixed isolated CPU dispatch profile")
    reader = load(ROOT / "tests/rankn_triangle_autograd_v1/reference_rows.py",
                  "typed_triangle_full_snapshot_reader", "ac102a3659ea180deae055c9a93837ec98fb52024cf144d04eb4004b893bc1df")
    rows = inputs.json(observed / "observations.json")
    need([row["recipe"] for row in rows] == recipes() and len(rows) == 192, "all original actual recipes")
    summaries = []
    for recipe, row in zip(recipes(), rows):
        need(row["actual_torch_executed"] is True and row["native_executed"] is False
             and row["direct_graph_was_not_rewritten"] is True, "actual unmodified public Torch graph")
        initial = row["initial"]
        need(len(initial["explicit_views"]) == {"direct": 0, "identity": 1, "nested3": 3}[recipe["graph"]]
             and len(initial["seeds"]) == 3, "actual declared view depth and seeds")
        all_initial = [initial[name] for name in ("root", "source", "triangle", "compat")]
        all_initial += initial["explicit_views"] + initial["seeds"]
        for value in all_initial:
            reader.validate_snapshot(value)
            need(value["dtype"] == recipe["dtype"], "complete actual half/BFloat16 snapshot")
        need((initial["source"]["identity"]["tensor_impl"] == initial["root"]["identity"]["tensor_impl"])
             == (recipe["graph"] == "direct"), "direct source is the actual leaf; other sources are actual explicit views")
        need(initial["triangle"]["identity"]["storage_impl"] != initial["source"]["identity"]["storage_impl"],
             "actual triangle output owns distinct Storage")
        need(all(row["input"][key] == initial["root"][key] for key in
                 ("dtype", "shape", "strides", "offset", "width", "physical_hex"))
             and all(all(seed[key] == actual_seed[key] for key in
                         ("dtype", "shape", "strides", "offset", "width", "physical_hex"))
                     for seed, actual_seed in zip(row["seed_recipes"], initial["seeds"])),
             "complete actual inputs equal original raw recipes")
        need(row["input"] == leaf_recipe(recipe), "all complete raw layout recipes independently regenerated")
        need(len(row["backwards"]) == 8, "all actual eight backward observations")
        identities = []
        for index, step in enumerate(row["backwards"]):
            need(step["index"] == index and step["target"] == recipe["backward_targets"][index]
                 and step["retain_graph"] is True, "entire original operation order")
            gradient = step["gradient"]
            reader.validate_snapshot(gradient)
            need(gradient["dtype"] == recipe["dtype"] and gradient["shape"] == initial["root"]["shape"]
                 and gradient["offset"] == 0 and gradient["storage_bytes"] == 2 * gradient["numel"]
                 and gradient["identity"]["storage_impl"] != initial["root"]["identity"]["storage_impl"],
                 "complete actual raw16 gradient with independent Storage; layout was observed, not assumed")
            identities.append(gradient["identity"]["tensor_impl"])
            if index >= 4:
                need(step["old_after_clear"] == row["backwards"][3]["gradient"],
                     "every complete retained old gradient observation unchanged after clear")
            else:
                need(step["old_after_clear"] is None, "no synthetic earlier clear")
        need(len(set(identities[:4])) == len(set(identities[4:])) == 1 and identities[0] != identities[4],
             "same actual Tensor within epochs, distinct actual gradient after clear")
        versions = [step["gradient"]["version"] for step in row["backwards"]]
        need(versions == row["gradient_versions"] and versions[0] == row["first_gradient_version"]
             and versions[4] == row["rebound_gradient_version"],
             "reported versions are the literal complete actual snapshot values")
        summaries.append(dict(recipe=recipe, first=versions[0], after_clear=versions[4], all_versions=versions,
            first_layout={key: row["backwards"][0]["gradient"][key] for key in
                          ("shape", "strides", "offset", "storage_bytes", "numel")}))
    need(summaries == report["first_gradient_versions"], "all complete actual Version observations exactly reproduced")

    before = inputs.json(evidence / "private-environment-before.json")
    after = inputs.json(evidence / "private-environment-after.json")
    need(before == after, "entire original private installation report unchanged")
    expected_private = dict(status="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION",
        all_private_inodes_unique=True, all_regular_files=True, all_single_link=True,
        complete_wheel_member_bytes_and_modes_verified=True,
        original_immutable_member_and_installed_mode_predicates_used=True,
        public_installation_not_reused=True, wheel_members=12567,
        original_wheel_anchor_sha256=ANCHOR)
    need(all(after.get(key) == value for key, value in expected_private.items()),
         "complete private interpreter and original immutable wheel members")
    manifest_path = evidence / "private-copy-manifest.json"
    manifest = inputs.json(manifest_path)
    need(identity(manifest_path)["sha256"] == after["copied_manifest_sha256"], "complete copied installation manifest")
    dependencies_before = inputs.json(evidence / "private-dependencies-before.json")
    dependencies_after = inputs.json(evidence / "private-dependencies-after.json")
    need(dependencies_before == dependencies_after, "entire dependencies and actual import unchanged")
    expected_dependencies = dict(status="PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT",
        reference_import_executed=True, torch_git_commit=GIT, torch_version=VERSION,
        torch_numpy_interoperability=True, wheels=11)
    need(all(dependencies_after.get(key) == value for key, value in expected_dependencies.items()),
         "all original dependencies and actual private import")
    plan_path = evidence / "complete-reference-dependencies.json"
    inputs.read(plan_path, dict(sha256=dependencies_after["plan_sha256"]))
    need(process["executable"] == after["python"] == dependencies_after["python"]
         and process["prefix"] == after["prefix"] == dependencies_after["prefix"],
         "all actual observers and supervisors used the same full private interpreter")
    executable_relative = Path(process["executable"]).relative_to(process["prefix"]).as_posix()
    need(executable_relative == "bin/python3.12"
         and all(process["python"][key] == manifest[executable_relative][key] for key in ("bytes", "sha256")),
         "actual executable bytes equal the full private copy")
    need(all(after["wheel"][key] == report["wheel_before"][key] == report["wheel_after"][key]
             for key in ("bytes", "sha256")), "same complete original wheel")
    result = dict(status="PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_TRIANGLE_LAYOUT_OBSERVATION192",
        cases=192, backwards=1536, actual_observations=summaries,
        source_report=identity(observed / "report.json"), observations=identity(observed / "observations.json"),
        process_receipt=process_identity, actual_process=process,
        no_expected_Version_assumed=True, actual_torch_executed_by_reader=False,
        native_executed=False, native_qualified=False, full_pytorch_rewrite_complete=False,
        all_complete_inputs_unchanged=True, inputs=inputs.recheck())
    dump(args.output, result)
    print(canonical({key: result[key] for key in ("status", "cases", "backwards", "actual_observations")}), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("observe", "collect", "qualify"))
    for name in ("python", "wheel", "lock", "evidence"):
        parser.add_argument("--" + name, type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    {"observe": observe, "collect": collect, "qualify": qualify}[args.mode](args)


if __name__ == "__main__":
    main()
