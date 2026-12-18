"""Whole-source custody for the final3485 original-resource37 bridge."""
import ast
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
BASIS_REPOSITORY = HERE / "basis/repository"
SOURCE = "8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
INPUTS_SHA = "5e5d903f04f46b2758969fa4ef38e82d8c9fd6360e4e452f7c60c81483161cc6"
MODULES = ("common.py", "lookup_domain.py", "record_domain.py", "resource37.py")
LEGACY = "tools/current_runtime/successor_image16_v1/"
BRIDGE = "tools/current_runtime/f64_factory3485_original35_materializer_v1/dispatch_bridge.py"
FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")


def need(ok, message):
    if not ok:
        raise ValueError("final3485 original-resource37: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def read(path, expected=None, bind=None):
    path = Path(path).absolute()
    before = path.lstat()
    need(path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "one canonical single regular input: " + str(path))
    raw = path.read_bytes() if bind is None else bind(path, expected)
    after = path.lstat()
    need(type(raw) is bytes and len(raw) == after.st_size
         and all(getattr(before, k) == getattr(after, k) for k in FIELDS),
         "entire stable physical input")
    need(expected is None or sha(raw) == expected, "whole fixed input: " + str(path))
    return raw


def configuration():
    value = json.loads(read(HERE / "inputs.json", INPUTS_SHA))
    need(value["schema"] == "heptatorch.final3485.resource37-source-inputs.v1"
         and value["source"] == dict(bytes=11582508, sha256=SOURCE)
         and value["canonical"] == dict(bytes=2664217, sha256=CANONICAL)
         and value["basis_revision"] == "0eed51343a919fdf15775ef25a3b4135dfda0519",
         "whole explicit current and original source subjects")
    return value


def load(path, raw, role):
    module = types.ModuleType(role)
    module.__file__ = str(path)
    sys.modules[role] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(read(path) == raw, "whole imported source unchanged")
    return module


def basis(relative, bind=None):
    config = configuration()
    need(relative in config["basis_files"], "declared whole original dependency")
    path = BASIS_REPOSITORY / relative
    expected = config["basis_files"][relative]
    raw = read(path, expected["sha256"], bind)
    need(len(raw) == expected["bytes"]
         and hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
             == expected["git_sha"], "whole original Git object")
    return load(path, raw, "_resource37_original_" + relative.replace("/", "_").replace(".", "_"))


def current(relative, bind=None):
    config = configuration()
    need(relative in config["current_dependencies"], "declared whole current dependency")
    expected = config["current_dependencies"][relative]
    path = REPOSITORY / relative
    raw = read(path, expected["sha256"], bind)
    need(len(raw) == expected["bytes"], "whole current dependency length")
    return load(path, raw, "_resource37_current_" + relative.replace("/", "_").replace(".", "_"))


def local(name):
    need(name in MODULES and name != "common.py", "explicit local bridge module")
    path = HERE / name
    return load(path, read(path), "_resource37_" + name.replace(".", "_"))


def audit(bind=None):
    config = configuration()
    item = config["audit_dependency"]
    need(type(item) is dict and set(item) == {"path", "bytes", "sha256"}
         and config["audit_source_proof_complete"] is True,
         "complete final audit adapter is not yet frozen and admitted")
    path = REPOSITORY / item["path"]
    raw = read(path, item["sha256"], bind)
    need(len(raw) == item["bytes"], "whole final audit module")
    module = load(path, raw, "_resource37_complete_current_audit")
    need(all(callable(getattr(module, n, None)) for n in
             ("prove", "resource_half_audit_path", "source_paths", "certify_owner_domain")),
         "all original audit and full Owner interfaces")
    return module


def source_paths(include_audit=True):
    config = configuration()
    paths = [HERE / name for name in MODULES] + [HERE / "inputs.json"]
    paths += [BASIS_REPOSITORY / name for name in config["basis_files"]]
    paths += [REPOSITORY / name for name in config["current_dependencies"]]
    if include_audit:
        paths += audit().source_paths()
    need(len(paths) == len(set(paths)), "complete dependency closure contains no aliased paths")
    return paths


def dependencies(bind=None, include_audit=True):
    config = configuration()
    fixed = {BASIS_REPOSITORY / n: r for n, r in config["basis_files"].items()}
    fixed.update({REPOSITORY / n: r for n, r in config["current_dependencies"].items()})
    result = {}
    for path in source_paths(include_audit):
        expected = fixed.get(path)
        raw = read(path, None if expected is None else expected["sha256"], bind)
        if expected is not None:
            need(len(raw) == expected["bytes"], "every complete dependency length")
        value = path.lstat()
        result[str(path)] = dict(**identity(raw),
            physical={k: getattr(value, k) for k in FIELDS})
    return result


def subjects(source, canonical):
    config = configuration()
    need(type(source) is bytes and identity(source) == config["source"]
         and type(canonical) is bytes and identity(canonical) == config["canonical"],
         "both complete actual and canonical source files")
    parser = basis(LEGACY + "resource_record_domain.py")
    actual, old = parser.functions(source), parser.functions(canonical)
    need(len(actual) == 3485 and len(old) == 800, "all actual and historical declarations")
    for raw, bodies in ((source, actual), (canonical, old)):
        need(raw == raw.split(b"\n", 1)[0] + b"\n" + b"".join(bodies.values()),
             "every byte and definition order accounted for")
    return actual, old


def definition(raw, name):
    text = raw.decode()
    nodes = [x for x in ast.parse(raw).body
             if isinstance(x, ast.FunctionDef) and x.name == name]
    need(len(nodes) == 1, "one complete original definition: " + name)
    lines = text.splitlines(keepends=True)
    node = nodes[0]
    need(not node.decorator_list, "no omitted original decorators")
    return "".join(lines[node.lineno - 1:node.end_lineno]).encode()


def execute_original_definition(relative, name, namespace):
    module = basis(relative)
    raw = read(module.__file__)
    body = definition(raw, name)
    space = dict(module.__dict__)
    space.update(namespace)
    exec(compile(body, str(module.__file__) + ":whole-definition", "exec",
                 dont_inherit=True, optimize=0), space)
    need(definition(raw, name) == body, "the entire original definition was preserved")
    return space[name], dict(original_path=relative, complete_original_definition=identity(body),
        original_definition_bytes_changed=False, explicit_source_profile=SOURCE)
