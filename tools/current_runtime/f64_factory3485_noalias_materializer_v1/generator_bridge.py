"""Adapt only the original Generator current_source call to the fixed full reader.

This module is a source generator.  It does not admit a cold build, execute any
Generator process, or supply an example profile.  The generated call obtains
its complete profile from the original injected current_admission module.
"""
import ast
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RELATIVE = "tests/current_runtime_generator_binding.py"
RUNTIME_RELATIVE = "tools/current_runtime/f64_factory3485_noalias_profile_v1/runtime_binding.py"
PROFILE_RELATIVE = "tools/current_runtime/f64_factory3485_noalias_profile_v1/profile.py"
RUNTIME_SHA = "b86a380ad2686c1b62e54abe9f22e958f7da5611129d4394dd7518d1cd4b1e24"
PROFILE_SHA = "8e841c8885195b65ad7b7bb73879ae792015eb65ef8b1b087872c3a9e27fe607"
REWRITE_SHA = "0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
BEFORE = "    runtime, units, summary = builder.check_sources(manifest, source, bind)\n"
AFTER = (
    '    partition_path = repository / "' + RUNTIME_RELATIVE + '"\n'
    '    actual_partition = loaded(partition_path,\n'
    '        read(partition_path, inputs, "' + RUNTIME_SHA + '"),\n'
    '        "final3485_generator_complete_source_partition")\n'
    '    runtime, units, summary = actual_partition.check_sources(\n'
    '        manifest, source, bind, profile=current_admission.profile(bind))\n'
)
LOADER = (
    'import importlib.util as _successor_importlib\n'
    '_successor_path = Path(__file__).resolve().parents[1] / '
    '"tools/current_runtime/successor_admission/runtime.py"\n'
    '_successor_spec = _successor_importlib.spec_from_file_location('
    '"canonical_current_admission", _successor_path)\n'
    'current_admission = _successor_importlib.module_from_spec(_successor_spec)\n'
    '_successor_spec.loader.exec_module(current_admission)\n'
)
ORIGINAL_BUILDER = (
    "    path = repository / 'tools/current_runtime/build.py'\n"
    "    builder = loaded(path, read(path, inputs, BUILDER), 'generator131_actual736_builder')\n"
    "    bind = (lambda path, expected=None: read(path, inputs, expected))\n"
)
ORIGINAL_ACTUAL_INPUT = (
    "    bind = lambda path, expected=None: read(path, inputs, expected)\n"
    "    actual = current_admission.profile(bind)\n"
    "    source = Path(actual['source_manifest']).parent\n"
    "    manifest_raw = read(Path(actual['source_manifest']), inputs, actual['manifest_sha256'])\n"
)


def need(ok, message):
    if not ok:
        raise ValueError("final3485 original Generator source bridge: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def source_paths():
    return [Path(__file__).resolve(), ROOT / PROFILE_RELATIVE, ROOT / RUNTIME_RELATIVE]


def function(raw, name):
    matches = [node for node in ast.parse(raw).body
               if isinstance(node, ast.FunctionDef) and node.name == name]
    need(len(matches) == 1, "one complete definition: " + name)
    return matches[0], ast.get_source_segment(raw.decode(), matches[0])


def reader_contract(bind):
    """Bind the two complete fixed sources, without executing their readers."""
    need(callable(bind), "the original complete physical input reader")
    own = bind(Path(__file__).resolve())
    runtime = bind(ROOT / RUNTIME_RELATIVE, RUNTIME_SHA)
    profile = bind(ROOT / PROFILE_RELATIVE, PROFILE_SHA)
    need(type(own) is bytes and type(runtime) is bytes and type(profile) is bytes
         and len(runtime) == 9814 and sha(runtime) == RUNTIME_SHA
         and len(profile) == 31627 and sha(profile) == PROFILE_SHA,
         "both entire fixed reader implementations")
    node, body = function(runtime, "check_sources")
    args = node.args
    need(not args.posonlyargs and [a.arg for a in args.args] == ["manifest", "source_root", "bind"]
         and not args.vararg and not args.kwarg and not args.defaults
         and [a.arg for a in args.kwonlyargs] == ["profile"] and args.kw_defaults == [None],
         "the exact complete-reader API with required explicit profile")
    need(body.count("P, inputs, builds, proof = verify(profile, bind)") == 1
         and body.count("parser.check_sources(manifest, original.parent, inputs.bind)") == 1
         and body.count('all(builds[0][key] == value for key, value in summary.items())') == 1,
         "fixed entire parser and every actual producer summary field")
    return dict(runtime=dict(path=RUNTIME_RELATIVE, bytes=len(runtime), sha256=RUNTIME_SHA),
                profile=dict(path=PROFILE_RELATIVE, bytes=len(profile), sha256=PROFILE_SHA),
                complete_check_sources_sha256=sha(body.encode()),
                source_contract_only=True, complete_cold_reader_executed=False,
                synthetic_profile_used_as_admission=False, native_executed=False)


def validate_input(raw, rewrite):
    need(type(raw) is bytes and callable(getattr(rewrite, "derive", None)),
         "whole generated source bytes and the original inverse implementation")
    text = raw.decode()
    need(text.count(LOADER) == 1, "whole original injected actual current_admission loader")
    tree = ast.parse(raw)
    names = ("current_admission", "_successor_path", "_successor_spec")
    for name in names:
        writes = [n for n in ast.walk(tree) if isinstance(n, ast.Name)
                  and isinstance(n.ctx, ast.Store) and n.id == name]
        arguments = [n for n in ast.walk(tree) if isinstance(n, ast.arg) and n.arg == name]
        need(len(writes) == 1 and not arguments,
             "the original actual loader cannot be rebound or shadowed: " + name)
    imports = [n for n in tree.body if isinstance(n, ast.Import)
               and any(a.name == "importlib.util" and a.asname == "_successor_importlib" for a in n.names)]
    need(len(imports) == 1, "one explicit original loader import")
    node, body = function(raw, "current_source")
    need([a.arg for a in node.args.args] == ["repository", "inputs"]
         and not node.args.posonlyargs and not node.args.kwonlyargs
         and not node.args.vararg and not node.args.kwarg and not node.args.defaults,
         "the entire original current_source API")
    need(text.count(BEFORE) == body.count(BEFORE.rstrip("\n")) == 1 and AFTER not in text,
         "one original complete builder call and no earlier bridge")
    need(body.count(ORIGINAL_BUILDER.rstrip("\n")) == 1
         and body.count(ORIGINAL_ACTUAL_INPUT.rstrip("\n")) == 1,
         "the original whole builder binding and actual manifest/profile selection")
    need(body.index(ORIGINAL_ACTUAL_INPUT.rstrip("\n")) < body.index(ORIGINAL_BUILDER.rstrip("\n"))
         < body.index(BEFORE.rstrip("\n")),
         "the original read/bind order remains before the new source reader")
    need("manifest['runtime']['functions'] == 3485" in body
         and "len(names) == len(set(names)) == 30" in body
         and "summary['functions'] == 3485" in body
         and "summary['complete_core_bodies_matched'] == 3485 and summary['units_planned'] == 30" in body,
         "the complete actual final3485/30 source population")
    return node, body


def derive(raw, rewrite):
    """One whole-line inverse after the unchanged original metadata stages."""
    validate_input(raw, rewrite)
    rows = [dict(label="complete final3485 Generator reader with the real current profile",
                 before=BEFORE, after=AFTER, count=1)]
    derived, inverse = rewrite.derive(raw, rows, ["current_source"])
    need(inverse["whole_file_inverse_exact"] is True
         and inverse["changed_definitions"] == ["current_source"],
         "the original complete whole-file inverse and one declared definition")
    old, new = rewrite.definitions(raw), rewrite.definitions(derived)
    need(old.keys() == new.keys()
         and all(old[name] == new[name] for name in old if name != "current_source"),
         "every original helper, reconstruction and numerical caller is byte exact")
    _, changed = function(derived, "current_source")
    need(changed.count(ORIGINAL_BUILDER.rstrip("\n")) == 1
         and changed.count(ORIGINAL_ACTUAL_INPUT.rstrip("\n")) == 1
         and derived.count(LOADER.encode()) == 1
         and changed.count("profile=current_admission.profile(bind)") == 1,
         "the real complete profile is passed explicitly and the old builder remains bound")
    inverse.update(
        original_relative_path=RELATIVE,
        original_builder_binding_preserved=True,
        original_current_admission_loader_preserved=True,
        complete_runtime_reader_sha256=RUNTIME_SHA,
        complete_profile_implementation_sha256=PROFILE_SHA,
        explicit_profile_argument="current_admission.profile(bind)",
        original_six_Generator_processes_modified=False,
        original33_source_gates_modified=False,
        original206_or221_population_modified=False,
        original35_or_F64_numerical_predicates_modified=False,
        actual_cold_profile_admitted=False, synthetic_profile_used_as_admission=False,
        original206_materializer_executed=False,
        native_executed=False, Torch_executed=False,
        full_original35_qualified=False,
    )
    return derived, inverse
