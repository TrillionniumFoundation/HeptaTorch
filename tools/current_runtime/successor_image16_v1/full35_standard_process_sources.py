"""Explicit complete-source adapters around three original standard launchers.

Only the original class constructor's Session call and an explicit module
loader change. All original class methods, numerical cases, Owner predicates,
transport source and finish calls retain their complete byte inverses.
"""
import ast
import hashlib
import json
from pathlib import Path
import sys
import types

IDENTITY_SHA = "2306411c4e320103057032a5c5e912f3991dc935c6b77c6deeca828660985abb"
BASIS_SHA = "e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
TARGETS = {row["path"]: row for row in json.loads("[{\"path\":\"tests/half_logical/native.py\",\"class_name\":\"Live\",\"constructor_bytes\":391,\"constructor_sha256\":\"b90ef266d3ddc525d43355ba9b2b9156c7f626d149bf634f7f95a77e4d2664b3\",\"anchor\":\"        self.s = wire.Session(binary, directory=directory / 'raw')\\n\",\"transport_expression\":\"directory / 'raw'\",\"binary_expression\":\"binary\",\"bind_expression\":\"bind\"},{\"path\":\"tests/logical_reductions/native.py\",\"class_name\":\"Native\",\"constructor_bytes\":227,\"constructor_sha256\":\"3c9f2d6a76fe61292fcecc5278c281d90fa86a9fb5dc6cb393fdf0c77ae22747\",\"anchor\":\"        self.s=wire.Session(args.binary,directory=folder/'raw')\\n\",\"transport_expression\":\"folder / 'raw'\",\"binary_expression\":\"args.binary\",\"bind_expression\":\"None\"},{\"path\":\"tests/public_f64_logical/native.py\",\"class_name\":\"Native\",\"constructor_bytes\":227,\"constructor_sha256\":\"3c9f2d6a76fe61292fcecc5278c281d90fa86a9fb5dc6cb393fdf0c77ae22747\",\"anchor\":\"        self.s=wire.Session(args.binary,directory=folder/'raw')\\n\",\"transport_expression\":\"folder / 'raw'\",\"binary_expression\":\"args.binary\",\"bind_expression\":\"None\"}]")}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("original35 standard launcher source: " + message)


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def source_paths():
    own = Path(__file__).resolve()
    return [own, own.with_name("full35_standard_process_identity.py"),
            own.with_name("resource_process_identity.py")]


def original_constructor(raw, class_name):
    tree = ast.parse(raw)
    classes = [node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == class_name]
    need(len(classes) == 1, "one complete original launcher class")
    constructors = [node for node in classes[0].body
                    if isinstance(node, ast.FunctionDef) and node.name == "__init__"]
    need(len(constructors) == 1 and not constructors[0].decorator_list,
         "one ordinary complete original constructor")
    node = constructors[0]
    return b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])


def derive(raw, relative, rewrite, *, profile, identity_path, capture_root):
    need(relative in TARGETS and isinstance(raw, bytes), "one declared complete original source")
    need(type(profile["functions"]) is int and profile["functions"] == 2831
         and type(profile["units"]) is int and profile["units"] == 54
         and profile["source_sha256"] == SOURCE and profile["native_sha256"] == IMAGE,
         "explicit unchanged complete2831 source and actual image")
    identity_path = Path(identity_path).absolute()
    need(identity_path.resolve(strict=True) == identity_path
         and sha(identity_path.read_bytes()) == IDENTITY_SHA, "the complete actual tested identity producer")
    need(sha(identity_path.with_name("resource_process_identity.py").read_bytes()) == BASIS_SHA,
         "the entire unchanged original7 identity implementation")
    capture_root = Path(capture_root).absolute()
    need(capture_root.resolve() == capture_root and not capture_root.is_symlink(),
         "canonical explicitly declared observation root")
    need(not capture_root.is_relative_to(identity_path.parent)
         and not identity_path.is_relative_to(capture_root),
         "no process capture can modify source inputs")
    target = TARGETS[relative]
    constructor = original_constructor(raw, target["class_name"])
    need(len(constructor) == target["constructor_bytes"]
         and sha(constructor) == target["constructor_sha256"],
         "the complete original constructor before the additional observation")
    need(raw.count(target["anchor"].encode()) == 1
         and constructor.count(target["anchor"].encode()) == 1,
         "one original Session construction with unchanged arguments")
    need(b"_original35_standard_" not in raw, "new explicit loader names do not shadow original code")
    path_import = "from pathlib import Path\n"
    need(raw.count(path_import.encode()) == 1 and b"import hashlib" in raw,
         "original module's complete Path and hashlib imports")
    top = ast.parse(raw).body
    hash_imports = [node for node in top if isinstance(node, ast.Import)
                    and any(alias.name == "hashlib" and alias.asname is None
                            for alias in node.names)]
    path_imports = [node for node in top if isinstance(node, ast.ImportFrom)
                    and node.module == "pathlib" and node.level == 0
                    and len(node.names) == 1 and node.names[0].name == "Path"
                    and node.names[0].asname is None]
    need(len(hash_imports) == len(path_imports) == 1
         and hash_imports[0].end_lineno < path_imports[0].lineno,
         "the original hashlib binding exists before the explicit loader executes")
    loader = (
        "import types as _original35_standard_types\n"
        "_original35_standard_path = Path(" + repr(str(identity_path)) + ")\n"
        "_original35_standard_raw = _original35_standard_path.read_bytes()\n"
        "if hashlib.sha256(_original35_standard_raw).hexdigest() != " + repr(IDENTITY_SHA) + ":\n"
        "    raise ValueError('complete fixed original35 process identity source changed')\n"
        "_original35_standard_identity = _original35_standard_types.ModuleType("
        "'actual_original35_standard_process_identity')\n"
        "_original35_standard_identity.__file__ = str(_original35_standard_path)\n"
        "exec(compile(_original35_standard_raw, str(_original35_standard_path), 'exec', "
        "dont_inherit=True, optimize=0), _original35_standard_identity.__dict__)\n")
    transport = target["transport_expression"]
    capture = ("Path(" + repr(str(capture_root)) + ") / hashlib.sha256("
               "str((" + transport + ").absolute()).encode()).hexdigest()")
    replacement = (
        "        self.s = _original35_standard_identity.construct_session(\n"
        "            wire, " + target["binary_expression"] + ", directory=" + transport + ",\n"
        "            capture_directory=" + capture + ",\n"
        "            expected_image_sha256=" + repr(IMAGE) + ", bind=" + target["bind_expression"] + ")\n")
    edits = [
        dict(label="explicit fixed identity-source execution", before=path_import,
             after=path_import + loader, count=1),
        dict(label="same original Session arguments with independent live-child observation",
             before=target["anchor"], after=replacement, count=1),
    ]
    changed = [target["class_name"], target["class_name"] + ".__init__"]
    derived, proof = rewrite.derive(raw, edits, changed)
    need(proof["whole_file_inverse_exact"] is True
         and proof["changed_definitions"] == sorted(changed),
         "only the whole constructor and enclosing class changed")
    old, new = rewrite.definitions(raw), rewrite.definitions(derived)
    need(old.keys() == new.keys(), "all original definitions retained")
    unchanged = {name: sha(body) for name, body in old.items() if name not in changed}
    need(all(new[name] == old[name] for name in unchanged),
         "every original numerical, Owner, transport and finish method unchanged")
    return derived, dict(proof,
        original_constructor_sha256=target["constructor_sha256"],
        original_constructor_bytes=target["constructor_bytes"],
        actual_identity_implementation=str(identity_path),
        actual_identity_sha256=IDENTITY_SHA, actual_original_identity_basis_sha256=BASIS_SHA,
        process_capture_root=str(capture_root),
        capture_path_relation="SHA256 of UTF-8 canonical original transport directory",
        original_arguments_passed_unchanged=True,
        original_numeric_or_Owner_body_replaced=False,
        original_protocol_or_transport_source_modified=False,
        complete_unchanged_method_sha256=unchanged,
        original_native_execution_performed=False, family_observation_qualified=False,
        original35_qualified=False)


def apply(derived, records, rewrite, *, profile, identity_path, capture_root):
    proofs = {}
    for relative in TARGETS:
        need(relative in derived, "all three original sources are present")
        before = derived[relative]
        entry = records["files"].setdefault(relative, dict(
            original_sha256=sha(before), derived_sha256=sha(before), stages=[]))
        need(entry["derived_sha256"] == sha(before), "complete preceding whole-source derivation")
        after, proof = derive(before, relative, rewrite, profile=profile,
                              identity_path=identity_path, capture_root=capture_root)
        entry["stages"].append(proof)
        entry["derived_sha256"] = sha(after)
        derived[relative] = after
        proofs[relative] = proof
    return dict(schema="heptatorch.original35.standard-launcher-source-derivations.v1",
                status="PASS_THREE_COMPLETE_STANDARD_LAUNCHER_SOURCE_INVERSES_ONLY",
                files=proofs, all_original_numeric_and_Owner_methods_unchanged=True,
                complete_original_constructor_inverses_verified=True,
                capture_population_from_original_readers_required=True,
                actual_native_execution=False, actual_hardware_observation=False,
                original35_qualified=False)


def capture_path(root, original_transport):
    root = Path(root).absolute()
    original_transport = Path(original_transport).absolute()
    need(root.resolve(strict=True) == root and root.is_dir()
         and original_transport.resolve(strict=True) == original_transport
         and original_transport.is_dir(), "canonical actual observation and original transport roots")
    return root / sha(str(original_transport).encode())


def readback_all(root, original_transport_directories, bind):
    """Final whole standard-client population from independent original readers."""
    need(type(original_transport_directories) is list and original_transport_directories,
         "complete original readers supply their nonempty transport population")
    for path in source_paths():
        bind(path)
    identity_path = source_paths()[1]
    raw = bind(identity_path, IDENTITY_SHA)
    module = types.ModuleType("final_original35_complete_standard_identity")
    module.__file__ = str(identity_path)
    sys.modules[module.__name__] = module
    exec(compile(raw, str(identity_path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    root = Path(root).absolute()
    captures = [capture_path(root, path) for path in original_transport_directories]
    need(len(captures) == len(set(captures)), "each entire original transport represented once")
    actual = list(root.iterdir())
    need(set(actual) == set(captures)
         and all(path.is_dir() and not path.is_symlink() for path in actual),
         "every actual standard-client capture belongs to the independent complete original population")
    complete = module.readback_population([str(path) for path in captures],
                                         [str(Path(path).absolute()) for path in original_transport_directories], bind)
    need(complete["complete_native_processes"] == len(captures),
         "all actual standard children and complete original wires")
    return dict(schema="heptatorch.original35.complete-standard-client-source-and-process-join.v1",
                status="PASS_COMPLETE_STANDARD_CLIENT_PROCESS_POPULATION_ONLY",
                process_capture_root=str(root), original_transports=original_transport_directories,
                complete_original_population=complete,
                expected_native_processes=complete["expected_native_processes"],
                whole_original_transport_census_consumed=True,
                numerical_qualification_transferred=False, family_observation_qualified=False,
                original35_qualified=False)
