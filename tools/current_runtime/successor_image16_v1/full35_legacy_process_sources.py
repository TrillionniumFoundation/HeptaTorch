"""Whole-source process-identity adapters for original current35 and live32.

The original numerical launchers, class methods, Owner predicates and cleanup
remain complete inverse subjects. Only an explicit identity loader and the
post-install / post-cleanup observation hooks are added. No numerical run is
performed by this producer.
"""
import ast
import hashlib
import json
from pathlib import Path

IDENTITY_SHA = "fc82a263324992c3a34f4444ffce820c8ff49793b559891133b9acf48c43f3ce"
PACKET_SHA = "aba3fb3b0b179d79508ce19f74f8395bba9773743e496b71d69060a656e59e24"
BASIS_SHA = "e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b"
REWRITE_SHA = "0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
SOURCE = "b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE = "adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
CURRENT = "tests/tensor_to_frozen35_accounting/run_frozen35_accounted.py"
LIVE = "tests/current_runtime_live32.py"
FIXED_CAPTURE_SHA = "d736aa026f10ca5db6cbb887eab328412b1befb3c5788fce5269b128b3dae7f0"
TARGETS = {
    CURRENT: (11356, "45b635448e7c4d2db48cbc3a9b31e722eaf3ec93be7e252ef0c51c740d04d949"),
    LIVE: (18271, "7d71c31636a86f6123ae20c78d14bb6efc1a952d65bb30b7dfe063e67d2d05c6"),
}
PREFIX = "_original35_legacy_"


def need(value, message):
    if not value:
        raise ValueError("original35 legacy launcher source: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def source_paths():
    own = Path(__file__).resolve()
    return [own, own.with_name("full35_legacy_process_identity.py"),
            own.with_name("full35_packet_process_identity.py"),
            own.with_name("resource_process_identity.py")]


def same_json(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(same_json(a[k], b[k]) for k in a)
    if isinstance(a, (tuple, list)):
        return len(a) == len(b) and all(same_json(x, y) for x, y in zip(a, b))
    return a == b


def source_record(path):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink() and path.is_file(),
         "canonical regular complete source")
    before = path.stat()
    raw = path.read_bytes()
    after = path.stat()
    fields = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    need(tuple(getattr(before, k) for k in fields) == tuple(getattr(after, k) for k in fields),
         "source stable during complete read")
    return raw, dict(path=str(path), bytes=len(raw), sha256=sha(raw),
                     mode=after.st_mode & 511)


def loader(identity_path):
    return (
        "import types as _original35_legacy_types\n"
        "_original35_legacy_path = Path(" + repr(str(identity_path)) + ")\n"
        "_original35_legacy_raw = _original35_legacy_path.read_bytes()\n"
        "if hashlib.sha256(_original35_legacy_raw).hexdigest() != " + repr(IDENTITY_SHA) + ":\n"
        "    raise ValueError('complete original35 legacy identity source changed')\n"
        "_original35_legacy_identity = _original35_legacy_types.ModuleType('original35_legacy_identity')\n"
        "_original35_legacy_identity.__file__ = str(_original35_legacy_path)\n"
        "exec(compile(_original35_legacy_raw, str(_original35_legacy_path), 'exec', "
        "dont_inherit=True, optimize=0), _original35_legacy_identity.__dict__)\n"
        "if _original35_legacy_path.read_bytes() != _original35_legacy_raw:\n"
        "    raise ValueError('legacy identity source changed during complete loading')\n"
    )


def current_rows(identity_path, capture_root):
    old_install = (
        "    def install(scope, definitions, owned_program, base_program, executable, trace_directory=None):\n"
        "        return observer.install(original_install, scope, definitions, owned_program, base_program,\n"
        "                                executable, trace_directory, profile, output / \"owners\")\n"
    )
    new_install = (
        "    _original35_legacy_binding = None\n"
        "    def install(scope, definitions, owned_program, base_program, executable, trace_directory=None):\n"
        "        nonlocal _original35_legacy_binding\n"
        "        _original35_legacy_result = observer.install(original_install, scope, definitions, owned_program, base_program,\n"
        "                                executable, trace_directory, profile, output / \"owners\")\n"
        "        if \"--prepare-only\" not in original_args:\n"
        "            if _original35_legacy_binding is not None:\n"
        "                raise ValueError('one original current35 observer installation required')\n"
        "            _original35_legacy_binding = _original35_legacy_identity.bind_current35(\n"
        "                scope, observer_module=observer, trace_directory=trace_directory,\n"
        "                capture_directory=Path(" + repr(str(capture_root / "current35")) + ") / hashlib.sha256(str(output).encode()).hexdigest(),\n"
        "                binary=executable, expected_image_sha256=" + repr(IMAGE) + ",\n"
        "                source_paths={\n"
        "                    'bridge': original_paths['bridge.py'],\n"
        "                    'lifecycle': original_paths['lifecycle.py'],\n"
        "                    'owned': original_paths['pytorch_owned_tensor_oracle.py'],\n"
        "                    'session': original_paths['pytorch_session_oracle.py'],\n"
        "                    'support': original_paths['pytorch_oracle.py'],\n"
        "                    'legacy': observer.LEGACY,\n"
        "                    'entry': original_paths['pytorch_tensor_objects_oracle.py'],\n"
        "                    'observer': Path(observer.__file__).resolve(),\n"
        "                    'launcher': Path(__file__).resolve()})\n"
        "        return _original35_legacy_result\n"
    )
    old_report = '        args.observer_report.resolve().write_text(json.dumps(report, indent=2) + "\\n")\n'
    new_report = old_report + (
        "        if _original35_legacy_binding is not None and not success:\n"
        "            _original35_legacy_binding.abort(caught if caught is not None else report['status'])\n"
    )
    before_print = '    print(json.dumps({"observer_status": report["status"],\n'
    after_print = (
        "    if not prepared and success:\n"
        "        if _original35_legacy_binding is None:\n"
        "            raise ValueError('original current35 succeeded without independent process identities')\n"
        "        _original35_legacy_binding.finish(inner_report, args.observer_report.resolve())\n"
    ) + before_print
    return [
        ("load the complete pinned legacy identity reader", "import time\n", "import time\n" + loader(identity_path)),
        ("bind after the unchanged original observer installation", old_install, new_install),
        ("retain failed original cleanup and refuse incomplete identity populations", old_report, new_report),
        ("join identities only after all original cleanup and final reports", before_print, after_print),
    ]


def live_generated_rows(identity_path, capture_root):
    before = "    custody, audit, original = {}, None, None\n"
    initialized = before + "    _original35_legacy_binding = None\n"
    install = "            scope['os'] = OSTap(scope['os'], audit)\n"
    installed = install + (
        "            _original35_legacy_binding = _original35_legacy_identity.bind_live32(\n"
        "                scope, audit=audit, capture_basis=HERE / 'run.py',\n"
        "                capture_directory=Path(" + repr(str(capture_root / "live32")) + ") / hashlib.sha256(str(args.output).encode()).hexdigest(),\n"
        "                binary=args.binary, expected_image_sha256=" + repr(IMAGE) + ")\n"
    )
    returned = "    return exit_code\n"
    finalized = (
        "    if _original35_legacy_binding is not None:\n"
        "        if exit_code == 0 and not args.prepare_only:\n"
        "            _original35_legacy_binding.finish(args.output / 'original-report.json', args.output / 'report.json')\n"
        "        else:\n"
        "            _original35_legacy_binding.abort(report.get('error') or report['status'])\n"
        "    elif exit_code == 0 and not args.prepare_only:\n"
        "        raise ValueError('original live32 succeeded without independent process identities')\n"
    ) + returned
    return [
        ("load the complete pinned legacy identity reader", "import types\n", "import types\n" + loader(identity_path)),
        ("initialize an external identity binding without changing original variables", before, initialized),
        ("bind after both original Native and OSTap installations", install, installed),
        ("join identities after the complete original finally and normal close", returned, finalized),
    ]


def live_rows(identity_path, capture_root):
    before = "    return transform(raw,edits,('admission_module','owner_module'))\n"
    rows = live_generated_rows(identity_path, capture_root)
    after = ("    edits.extend(" + repr(rows) + ")\n"
             "    return transform(raw,edits,('admission_module','owner_module','main'))\n")
    return [("explicit additional generated-run stage with complete original inverse", before, after)]


def derive(raw, relative, rewrite, *, profile, identity_path, capture_root):
    need(type(raw) is bytes and relative in TARGETS, "one declared whole original launcher")
    need((len(raw), sha(raw)) == TARGETS[relative], "the full fixed actual2831 launcher before observation")
    need(PREFIX.encode() not in raw, "new loader names do not shadow original names")
    need(type(profile.get("functions")) is int and profile["functions"] == 2831
         and type(profile.get("units")) is int and profile["units"] == 54
         and profile.get("source_sha256") == SOURCE and profile.get("native_sha256") == IMAGE,
         "the exact current2831 source/image profile")
    rewrite_raw, rewrite_record = source_record(rewrite.__file__)
    need(sha(rewrite_raw) == REWRITE_SHA, "the entire unchanged original source-inverse reader")
    identity_path = Path(identity_path).absolute()
    inputs = {}
    for name, expected in (("full35_legacy_process_identity.py", IDENTITY_SHA),
                           ("full35_packet_process_identity.py", PACKET_SHA),
                           ("resource_process_identity.py", BASIS_SHA)):
        path = identity_path.with_name(name)
        content, record = source_record(path)
        need(sha(content) == expected, "complete fixed identity reader " + name)
        inputs[str(path)] = record
    need(identity_path.name == "full35_legacy_process_identity.py", "one explicit actual identity entry")
    capture_root = Path(capture_root).absolute()
    need(capture_root.resolve(strict=False) == capture_root and not capture_root.is_symlink(),
         "canonical externally frozen capture root")
    need(not capture_root.is_relative_to(identity_path.parent)
         and not identity_path.is_relative_to(capture_root),
         "capture population cannot modify source inputs")
    top = ast.parse(raw).body
    rows = current_rows(identity_path, capture_root) if relative == CURRENT else live_rows(identity_path, capture_root)
    if relative == CURRENT:
        imports = {alias.name: node for node in top if isinstance(node, ast.Import)
                   for alias in node.names if alias.asname is None}
        need(all(x in imports for x in ("hashlib", "time"))
             and imports["hashlib"].end_lineno < imports["time"].lineno,
             "original hashing import precedes the new loader")
    changes = [dict(label=label, before=before, after=after, count=1) for label, before, after in rows]
    allowed = ["main", "main.install"] if relative == CURRENT else ["runner_source"]
    derived, proof = rewrite.derive(raw, changes, allowed)
    need(proof["whole_file_inverse_exact"] is True and proof["original_sha256"] == sha(raw)
         and proof["derived_sha256"] == sha(derived), "complete independently computed source inverse")
    proof["legacy_process_identity"] = dict(
        schema="heptatorch.original35.legacy-process-source.v1", target=relative,
        fixed_profile=dict(profile), identity_source_inputs=inputs,
        source_inverse_reader=rewrite_record, capture_root=str(capture_root),
        capture_subdirectory="current35" if relative == CURRENT else "live32",
        capture_key="SHA256 of original absolute output path",
        original_case_population=35 if relative == CURRENT else 32,
        original_class_methods_unchanged=True, original_numerical_and_Owner_assertions_unchanged=True,
        original_cleanup_and_close_unchanged=True, original_success_reports_not_relabelled=True,
        source_only=True, native_execution_performed=False, original_numerical_qualification=False)
    if relative == LIVE:
        proof["legacy_process_identity"]["generated_runner"] = dict(
            original_package_run_bytes=30229, original_package_run_sha256=FIXED_CAPTURE_SHA,
            original_subject_already_bound_by_original_runner_source=True,
            original_transform_and_whole_file_inverse_retained=True,
            additional_declared_changed_definition="main",
            original_admission_and_owner_profile_edits_retained=True,
            edits=[dict(label=a, before=b, after=c, count=1)
                   for a, b, c in live_generated_rows(identity_path, capture_root)])
    need(all(same_json(source_record(path)[1], row) for path, row in inputs.items())
         and same_json(source_record(rewrite.__file__)[1], rewrite_record),
         "all complete production inputs unchanged after derivation")
    return derived, proof
