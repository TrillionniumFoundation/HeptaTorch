"""Transparent current-image binding for unchanged finite owned-SGD predicates."""
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import time
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = HERE / "original"
MANIFEST_SHA = "a5e8d1b39512459aa84576422ae5497716c69c943d7ba2ab5112021de37764fe"
BUILD_READER_SHA = "e9f701389222e79d4eca3a2b142ec18339a02e94933496f2aff806867308dc18"
MEMBER_READER_SHA = "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd"
WHEEL = dict(bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
ANCHOR_SHA = "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
TORCH_VERSION = "2.15.0+cpu"
TORCH_GIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
SELECTED = list(range(1, 14)) + [15, 18, 19]


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


class Inputs:
    def __init__(self):
        self.records = {}

    def read(self, path, expected=None):
        path = Path(path).absolute()
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and not path.is_symlink(), "ordinary input: " + str(path))
        raw = path.read_bytes()
        after = path.lstat()
        fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
        need(fields(before) == fields(after) and len(raw) == after.st_size, "stable complete input: " + str(path))
        pin = identity(raw)
        if isinstance(expected, str):
            expected = dict(sha256=expected)
        if expected is not None:
            need(all(pin[key] == value for key, value in expected.items() if key in pin), "fixed input: " + str(path))
        key = str(path)
        entry = dict(pin, metadata=fields(after))
        need(key not in self.records or self.records[key] == entry, "input changed: " + key)
        self.records[key] = entry
        return raw

    bind = read

    def json(self, path, expected=None):
        return json.loads(self.read(path, expected))

    def recheck(self):
        for path, pin in list(self.records.items()):
            self.read(path, pin)


def module(path, name, inputs, expected=None):
    raw = inputs.read(path, expected)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result


def frozen(inputs):
    manifest = inputs.json(HERE / "source-manifest.json", MANIFEST_SHA)
    need(manifest["file_count"] == len(manifest["files"]) == 22, "complete frozen predicate population")
    found = {str(p.relative_to(ORIGINAL)) for p in ORIGINAL.rglob("*") if p.is_file() or p.is_symlink()}
    need(found == set(manifest["files"]), "exact frozen source census")
    for name, pin in manifest["files"].items():
        raw = inputs.read(ORIGINAL / name, pin)
        need(hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() == pin["git_blob_sha1"],
             "complete original Git blob: " + name)
    sys.path.insert(0, str(ORIGINAL))
    old_common = module(ORIGINAL / "common.py", "common", inputs)
    specification = old_common.plan()
    need(specification["independent_groups"]["original_owned_sgd16"]["selected_indices"] == SELECTED,
         "exact original16 population")
    return manifest, specification


def bind_build(inputs, binary, source_sha, native_sha):
    reader = module(ROOT / "tests/unified_autograd_recorded_v1/run.py", "sgd_current_build_reader",
                    inputs, BUILD_READER_SHA)
    binding = reader.bind_build(inputs, binary, source_sha, native_sha)
    source = inputs.read(binary.parent / "runtime.hepta")
    bodies = {m.group(1).decode(): m.group(0) for m in re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n.*?^end\n", source, re.M | re.S)}
    roles = inputs.json(ORIGINAL / "owner-role-source.json")["roles"]
    for name, pin in roles.items():
        current = bodies[name]
        if name == "tensor_row_release":
            need(identity(current)["sha256"] == "00c43b8f8d5c878c7a28988f60ddc0491794f23d019fdfdd3adbf17f5ac94767",
                 "explicit unified release router")
            current = bodies["ua2019_tensor_row_release"].replace(b"fn ua2019_tensor_row_release(", b"fn tensor_row_release(", 1)
        need(identity(current) == {key: pin[key] for key in ("bytes", "sha256")}, "unchanged original release role: " + name)
    need(identity(bodies["ua_family"])["sha256"] == "95146f601c71cbba1cb1435de2b43111c789ed9ba2a7b203e2ca4a02f2b3b26e",
         "exact unified family discriminator")
    binding.update(original2044_build_admission_executed=False, unchanged_owner_role_bodies=12,
                   base_release_alias_matches_original=True, typed_optimizer_support_claimed=False)
    return binding


def replay_adapter(inputs, native_sha):
    """Change the historic image binding only; all replay predicates stay intact."""
    path = ORIGINAL / "replay_record.py"
    raw = inputs.read(path)
    tree = ast.parse(raw, filename=str(path))
    changed = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id == "IMAGE":
            changed.append(node.lineno)
            node.id = "SELECTED_NEW_NATIVE_SHA256"
    need(len(changed) == 1, "one explicit original image comparison rebind")
    result = types.ModuleType("sgd_current_record_replay")
    result.__file__ = str(path)
    result.SELECTED_NEW_NATIVE_SHA256 = native_sha
    exec(compile(tree, str(path), "exec", dont_inherit=True, optimize=0), result.__dict__)
    return result, dict(original_source=identity(raw), replaced_load="IMAGE", replacement="SELECTED_NEW_NATIVE_SHA256",
                        replacements=changed, selected_new_native_sha256=native_sha,
                        numerical_metadata_owner_predicates_modified=False)


def original_comparison(inputs):
    path = ORIGINAL / "compare_schedule5.py"
    raw = inputs.read(path)
    tree = ast.parse(raw, filename=str(path))
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "execute"]
    need(len(functions) == 1, "one whole original numerical traversal")
    namespace = dict(need=need, traceback=traceback)
    exec(compile(ast.Module(body=functions, type_ignores=[]), str(path), "exec", dont_inherit=True, optimize=0), namespace)
    return namespace["execute"], dict(source=identity(raw), function="execute", entire_original_function_unchanged=True)


def actual_torch(inputs, wheel):
    need(sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.dont_write_bytecode,
         "isolated CPython3.12 actual reference")
    helper = module(ROOT / "tests/rankn_expand_v1/reference.py", "sgd_member_custody", inputs, MEMBER_READER_SHA)
    need(identity(inputs.read(wheel)) == WHEEL, "complete fixed official CPU Torch wheel")
    anchor = inputs.json(ROOT / "compatibility/pytorch-official-wheel-members.json", ANCHOR_SHA)
    os.environ["ATEN_CPU_CAPABILITY"] = "avx2"
    import torch
    need(str(torch.__version__) == TORCH_VERSION and torch.version.git_version == TORCH_GIT,
         "actual pinned Torch version and build commit")
    need(all(getattr(torch.version, name, None) is None for name in ("cuda", "hip", "xpu")), "CPU-only Torch")
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    need(torch.backends.cpu.get_cpu_capability() == "AVX2", "fixed actual CPU dispatch")
    before = helper.installed_members(torch, anchor)
    need(before["count"] == 12567, "all immutable official Torch members")
    return torch, helper, anchor, before


def supervise(python, script, arguments, output):
    # Keep the invocation symlink so a venv retains its correct sys.prefix.
    python = Path(python).expanduser().absolute()
    output = Path(output).absolute()
    need(python.is_file() and not output.exists(), "actual interpreter and fresh child output")
    output.parent.mkdir(parents=True, exist_ok=True)
    argv = [str(python), "-I", "-B", str(script), *map(str, arguments), "--output", str(output)]
    env = dict(os.environ, ATEN_CPU_CAPABILITY="avx2", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
    producer = identity(Path(script).read_bytes())
    start = time.monotonic()
    receipt = dict(argv=argv, producer=producer, started=False, exit_code=None, stdout_EOF=False,
                   stderr_EOF=False, timed_out=False, timeout_seconds=900)
    stdout = stderr = b""
    try:
        process = subprocess.run(argv, capture_output=True, env=env, timeout=900)
        stdout, stderr = process.stdout, process.stderr
        receipt.update(started=True, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
    except subprocess.TimeoutExpired as error:
        stdout, stderr = error.stdout or b"", error.stderr or b""
        receipt.update(started=True, timed_out=True, error=repr(error))
        raise
    finally:
        output.mkdir(exist_ok=True)
        (output / "capture.stdout").write_bytes(stdout)
        (output / "capture.stderr").write_bytes(stderr)
        receipt.update(elapsed_seconds=time.monotonic()-start, stdout=identity(stdout), stderr=identity(stderr))
        dump(output / "capture-process.json", receipt)
    need(identity(Path(script).read_bytes()) == producer, "child producer unchanged")
    need(receipt["exit_code"] == 0, "actual Torch child failed: " + str(output / "capture.stderr"))
    return receipt
