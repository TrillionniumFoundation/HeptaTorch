"""Prepare the complete original logical_not population and its fixed 244 additions.

This program never imports Torch, starts a child, or grants numerical admission.
All old algorithms are kept as full sources with complete reversible edits.
"""
import ast
import copy
import hashlib
import importlib.util
import json
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
OLD = WORK / "r54-smallint-classify-v1/original-repo"
CLASSIFY = WORK / "r54-smallint-classify-v1/comparison"
LOGICAL = WORK / "precision-logical-not-v1"
OUT = HERE / "route-v2"
H = "/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1"
REMOTE = H + "/r54-logical-not-comparison-controls-v1"
ANCHOR = {"bytes": 2227036, "sha256": "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"}


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def function(source, name):
    lines = source.splitlines(keepends=True)
    nodes = [n for n in ast.walk(ast.parse(source)) if isinstance(n, ast.FunctionDef) and n.name == name]
    need(len(nodes) == 1, "unique complete function: " + name)
    n = nodes[0]
    return textwrap.dedent("".join(lines[n.lineno - 1:n.end_lineno]))


def derive(name, before, edits, relations):
    work = before
    steps = []
    for old, new in edits:
        need(work.count(old) == 1 and old != new, "one exact complete source site: " + name)
        offset = work.index(old)
        after = work[:offset] + new + work[offset + len(old):]
        steps.append(dict(offset=offset, removed=old, inserted=new,
                          before=pin(work.encode()), after=pin(after.encode())))
        need(after[:offset] + old + after[offset + len(new):] == work, "single whole inverse")
        work = after
    inverse = work
    for step in reversed(steps):
        off, old, new = step["offset"], step["removed"], step["inserted"]
        need(pin(inverse.encode()) == step["after"] and inverse[off:off + len(new)] == new, "exact inverse suffix")
        inverse = inverse[:off] + old + inverse[off + len(new):]
        need(pin(inverse.encode()) == step["before"], "entire intermediate inverse")
    need(inverse == before, "all original bytes restore")
    relations[name] = dict(before=dict(pin(before.encode()), whole_utf8=before),
                           after=dict(pin(work.encode()), whole_utf8=work), steps=steps)
    return work


def wrapper(original_path, expression, before, after, edits, suffix):
    return '''"""Complete fixed original function, with explicit full reversible specialization."""
import ast
import hashlib
import importlib.util
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value
def function(source, name):
    lines = source.splitlines(keepends=True)
    nodes = [n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == name]
    if len(nodes) != 1:
        raise ValueError("one complete original function")
    n = nodes[0]
    return "".join(lines[n.lineno - 1:n.end_lineno])
original = module(ROOT / ''' + repr(original_path) + ''', "logical_not_original_complete_module")
source = ''' + expression + "\nBEFORE = " + repr(pin(before.encode())) + "\nAFTER = " + repr(pin(after.encode())) + "\nEDITS = " + repr(edits) + '''
if len(source.encode()) != BEFORE["bytes"] or hashlib.sha256(source.encode()).hexdigest() != BEFORE["sha256"]:
    raise ValueError("whole exact original body")
initial = source
for old, new in EDITS:
    if source.count(old) != 1:
        raise ValueError("exact full-body specialization")
    source = source.replace(old, new)
inverse = source
for old, new in reversed(EDITS):
    if inverse.count(new) != 1:
        raise ValueError("exact complete inverse site")
    inverse = inverse.replace(new, old)
if inverse != initial or len(source.encode()) != AFTER["bytes"] or hashlib.sha256(source.encode()).hexdigest() != AFTER["sha256"]:
    raise ValueError("every byte of original restores")
DERIVATION = dict(whole_before=BEFORE, whole_after=AFTER, edits=EDITS, complete_original_inverse=True)
''' + suffix


def main():
    need(not OUT.exists(), "fresh local preparation output")
    originals = {str(p.relative_to(OLD)): p.read_bytes() for p in sorted(OLD.rglob("*"))
                 if p.is_file() and "__pycache__" not in p.parts}
    need(len(originals) == 66 and sum(map(len, originals.values())) == 467399, "all original 66 complete files")
    producer = (HERE / "original/producer-derivations.json").read_bytes()
    need(len(producer) == 19583 and hashlib.sha1(b"blob " + str(len(producer)).encode() + b"\0" + producer).hexdigest()
         == "6099dea455e8bbb2c543f7757bc2526fb25dec75", "complete original logical producer derivations")
    originals["tests/rankn_logical_not_v2/producer-derivations.json"] = producer
    old_ref_path = OLD / "tests/rankn_logical_not_v2/reference.py"
    original_ref = load(old_ref_path, "logical_original_reference_source_only")
    old_main = function(original_ref.scope["source"], "main")
    need(pin(old_main.encode()) == dict(bytes=5308, sha256="747d43ff863f7b98a775ecffdaa683b427484f22ad1353cf3c787fc33621fa1b"), "exact original main")
    old_cases = load(OLD / "tests/rankn_logical_not_v2/cases.py", "logical_original_731_cases")
    original_plan_raw = (LOGICAL / "checks/ORIGINAL731_CASES.json").read_bytes()
    added_raw = (LOGICAL / "checks/ADDITIONAL244_CASES.json").read_bytes()
    need(pin(original_plan_raw) == dict(bytes=2316706, sha256="06ca765fff90375f3558c0c958a7431c2b43001814a51975eb48cb63a9ea924d"), "complete frozen original 731")
    need(pin(added_raw) == dict(bytes=170244, sha256="e819d809aa7b30099dad92a6b64a80f858814f2bf38974d6d5f8b7ce7b368cc5"), "complete frozen additional 244")
    legacy = old_cases.cases()
    need(legacy == json.loads(original_plan_raw) and len(legacy) == sum(len(r["actions"]) for r in legacy) == 731,
         "every original complete recipe and its exact order unchanged")
    need(old_cases.digest(legacy) == "0fa5c79e34c654feba9ebb4ed1162a66529ad31e7bc14f6f55b4b5e99bd586c1", "original canonical population")
    old_ready = json.loads((WORK / "numeric-recovery-v2/reference-base/REFERENCE_REQUESTS.ready.json").read_bytes())
    role = old_ready["roles"][0]
    need(all(old_ready["roles"][1][k] == role[k] for k in ("python", "wheel", "pip_install")), "one genuine existing environment")
    env = dict(schema="r54.logical-not.fixed-genuine-environment-inputs.v1", python=role["python"], wheel=role["wheel"],
               pip_install=role["pip_install"], actual_environment_report=dict(path=H + "/r54-smallint-classify-reference-environment-v3/REPORT.json",
               bytes=9288, sha256="9cd02547a0d98e5be077d4d05b1efee93b7f47caf462dcc981ef7da234e48962"),
               actual_environment_job="1a2c6478f1a-49c7-20008", reference_qualification=None, native_qualification=None)
    env_raw = enc(env)
    files = dict(originals)
    relations = {}
    legacy_dir = "tests/rankn_logical_not_v2/"
    added_dir = "tests/r54_logical_not_smallint_v1/"
    install = originals["tests/rankn_typed_classify_v1/installation.py"]
    install_reader = originals["tests/rankn_typed_classify_v1/installation_readback.py"]
    need(pin(install)["sha256"] == "cb82f282286595f14235cc27ac2e1dbb08b888f2dd8800ddf401b6c90691a865", "unchanged complete installation collector")
    environment_source = '''"""Exact existing genuine environment inputs, checked before and after new calls."""
import hashlib
import json
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
EXPECTED = ''' + repr(env) + '''
EXPECTED_FILE = ''' + repr(pin(env_raw)) + '''
def need(ok, message):
    if not ok:
        raise ValueError(message)
def before(installation):
    raw = (HERE / "REFERENCE_ENVIRONMENT.json").read_bytes()
    need(dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest()) == EXPECTED_FILE,
         "complete exact declared environment input bytes")
    value = json.loads(raw)
    need(value == EXPECTED and value["reference_qualification"] is None and value["native_qualification"] is None,
         "only genuine environment identity, without numerical qualification")
    need(Path(sys.executable).resolve(strict=True) == Path(value["python"]["path"]), "actual interpreter is the fixed fresh prefix")
    physical = {}
    for key in ("python", "wheel", "pip_install"):
        wanted = value[key]
        row, _ = installation.stable(Path(wanted["path"]))
        need({k: row[k] for k in ("path", "bytes", "sha256")} == wanted, "whole exact physical environment input: " + key)
        physical[key] = row
    return dict(inputs=value, physical=physical, source_bytes=raw)
def after(state, installation):
    current = before(installation)
    need(current == state, "all complete environment inputs and physical identities unchanged across new numerical calls")
    return dict(status="PASS_FIXED_ENVIRONMENT_INPUTS_BEFORE_AFTER", inputs=state["inputs"], physical=state["physical"],
                complete_full_before_after_equal=True, previous_numerical_qualification_inherited=False)
'''
    hook_edits = [
        ('        before = pin.loaded_members(torch, members)\n',
         '        before = pin.loaded_members(torch, members)\n'
         '        installation = module(HERE / "installation.py", "logical_not_complete_installation")\n'
         '        environment = module(HERE / "environment.py", "logical_not_exact_environment")\n'
         '        environment_state = environment.before(installation)\n'
         '        installation_state = installation.begin(ROOT, args.output, torch, Path(environment_state["inputs"]["wheel"]["path"]), Path(environment_state["inputs"]["pip_install"]["path"]))\n'),
        ('        after = pin.loaded_members(torch, members)\n',
         '        after = pin.loaded_members(torch, members)\n'
         '        installation_proof = installation.finish(installation_state, torch)\n'
         '        environment_proof = environment.after(environment_state, installation)\n'),
        ('            full_wheel_and_installation_custody=False, native_executed=False, torch_executed=True,\n',
         '            full_wheel_and_installation_custody=False, native_executed=False, torch_executed=True,\n'
         '            complete_immutable_installation=installation_proof, genuine_environment_inputs=environment_proof,\n'),
    ]
    installed_main = derive("original731_complete_main_installation_hooks", old_main, hook_edits, relations)
    hook = '''\n# Physical installation checks surround the unmodified complete original operator loop.
import ast
_core = scope["source"]
_node = next(n for n in ast.parse(_core).body if isinstance(n, ast.FunctionDef) and n.name == "main")
_original_main = "".join(_core.splitlines(keepends=True)[_node.lineno - 1:_node.end_lineno])
if hashlib.sha256(_original_main.encode()).hexdigest() != ''' + repr(pin(old_main.encode())["sha256"]) + ''':
    raise ValueError("whole original logical_not main")
INSTALLATION_EDITS = ''' + repr(hook_edits) + '''
_installation_main = _original_main
for old, new in INSTALLATION_EDITS:
    if _installation_main.count(old) != 1:
        raise ValueError("one exact additive installation site")
    _installation_main = _installation_main.replace(old, new)
_inverse = _installation_main
for old, new in reversed(INSTALLATION_EDITS):
    if _inverse.count(new) != 1:
        raise ValueError("one exact original inverse site")
    _inverse = _inverse.replace(new, old)
if _inverse != _original_main or hashlib.sha256(_installation_main.encode()).hexdigest() != ''' + repr(pin(installed_main.encode())["sha256"]) + ''':
    raise ValueError("complete original main restores")
_globals = main.__globals__
_collect, _collect_noad = _globals["collect"], _globals["collect_noad"]
exec(compile(_installation_main, str(HERE / "derived-complete-installation-main.py"), "exec"), _globals)
if _globals["collect"] is not _collect or _globals["collect_noad"] is not _collect_noad:
    raise ValueError("all original numerical collection functions remain identical")
main = _globals["main"]
DERIVATION["complete_installation_main"] = dict(before_sha256=hashlib.sha256(_original_main.encode()).hexdigest(),
    after_sha256=hashlib.sha256(_installation_main.encode()).hexdigest(), complete_original_inverse=True,
    original_operator_functions_unchanged=True, edits=INSTALLATION_EDITS)
'''
    original_reference = originals[legacy_dir + "reference.py"].decode()
    reference = derive("original731_reference_full_wrapper", original_reference,
                       [('\nif __name__ == "__main__":\n    main()\n', hook + '\nif __name__ == "__main__":\n    main()\n')], relations)
    files[legacy_dir + "reference.py"] = reference.encode()
    for directory in (legacy_dir, added_dir):
        files[directory + "installation.py"] = install
        files[directory + "installation_readback.py"] = install_reader
        files[directory + "environment.py"] = environment_source.encode()
        files[directory + "REFERENCE_ENVIRONMENT.json"] = env_raw
        files[directory + "collect_reference.py"] = originals[legacy_dir + "collect_reference.py"]
    # Preserve the two original reader code objects: the producer argv remains
    # [-I, -B, exact reference.py, --output, exact output] with no extra flags.
    supervisor_before = originals["tests/rankn_typed_classify_v1/supervise_reference.py"].decode()
    for directory, number, label in ((legacy_dir, 731, "original"), (added_dir, 244, "additional")):
        edits = [
            ('"""Bound the first complete 731-by-three actual capture without sampling it."""',
             '"""Bound the complete ' + label + ' ' + str(number) + ' logical_not calls without sampling."""'),
            ('reference_calls=2193, reference_cases=731, sampling=False)',
             'reference_calls=' + str(number) + ', reference_cases=' + str(number) + ', sampling=False)'),
            ('cases=731, calls=2193, native_executed=False)',
             'cases=' + str(number) + ', calls=' + str(number) + ', native_executed=False)'),
            ('    process_root.mkdir(parents=True, exist_ok=False)\n',
             '    declared = json.loads((HERE / "REFERENCE_ENVIRONMENT.json").read_bytes())\n'
             '    if (str(args.python.absolute()), str(args.wheel.absolute()), str(args.pip_install.absolute())) != tuple(declared[k]["path"] for k in ("python", "wheel", "pip_install")):\n'
             '        raise ValueError("all three explicit fixed environment launch paths")\n'
             '    process_root.mkdir(parents=True, exist_ok=False)\n'),
            ('            "--python", str(args.python.absolute()), "--wheel", str(args.wheel.absolute()),\n'
             '            "--pip-install", str(args.pip_install.absolute()), "--output", str(output),\n',
             '            "--python", str(args.python.absolute()), "--output", str(output),\n'),
        ]
        files[directory + "supervise_reference.py"] = derive(label + "_supervisor", supervisor_before, edits, relations).encode()
    snapshot = function((CLASSIFY / "fixtures.py").read_text(), "snapshot")
    # The existing complete small-integer snapshot function is reused verbatim.
    cases_source = '''"""Exactly the 244 previously frozen inputs; Torch alone supplies expected results."""
import copy
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location("logical_not_original_cases", HERE.parent / "rankn_logical_not_v2/cases.py")
original = importlib.util.module_from_spec(spec)
spec.loader.exec_module(original)
SMALL_DTYPES = {9: "uint8", 10: "int8", 11: "int16", 12: "int32"}
SMALL_WIDTHS = {9: 1, 10: 1, 11: 2, 12: 4}
DTYPES = dict(original.DTYPES, **{})
DTYPES.update(SMALL_DTYPES)
WIDTHS = dict(original.WIDTHS)
WIDTHS.update(SMALL_WIDTHS)
ACTIONS = {1: "logical_not"}
digest = original.digest
source, custom, make = original.source, original.custom, original.make
def need(value, message):
    if not value:
        raise ValueError(message)
''' + snapshot + '''\ndef frozen():
    raw = (HERE / "ADDITIONAL244_CASES.json").read_bytes()
    need(len(raw) == 170244 and hashlib.sha256(raw).hexdigest() == "e819d809aa7b30099dad92a6b64a80f858814f2bf38974d6d5f8b7ce7b368cc5", "all original frozen 244 recipe bytes")
    value = json.loads(raw)
    need(len(value) == 244 and len({r["id"] for r in value}) == 244, "complete distinct frozen population")
    need(all(set(r) == {"id", "actions", "recipe"} and r["actions"] == [1] and r["recipe"]["dtype"] in SMALL_DTYPES for r in value), "closed frozen integer unary domain")
    return value
def cases():
    original_rows = frozen()
    rows = [dict(id=r["id"], actions=copy.deepcopy(r["actions"]), group="logical-not-small-integer-native",
                 tensors=[copy.deepcopy(r["recipe"]), copy.deepcopy(r["recipe"])], same_input=True) for r in original_rows]
    restored = [dict(id=r["id"], actions=r["actions"], recipe=r["tensors"][0]) for r in rows]
    need(restored == original_rows and all(r["tensors"][0] == r["tensors"][1] for r in rows), "complete lossless unary-to-two-slot carrier relation")
    need(sum(len(r["actions"]) for r in rows) == 244, "exact original 244 logical_not calls")
    for r in rows:
        snapshot(r["tensors"][0])
    return rows
'''
    files[added_dir + "cases.py"] = cases_source.encode()
    files[added_dir + "ADDITIONAL244_CASES.json"] = added_raw
    add_edits = [
        ('fixed["schema"] == "heptatorch.rankn-logical-not.input-lock.v1"', 'fixed["schema"] == "heptatorch.r54.logical-not-smallint.input-lock.v1"'),
        ('and len(rows) == fixed["cases"] == 731', 'and len(rows) == fixed["cases"] == 244'),
        ('and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 731', 'and sum(len(row["actions"]) for row in rows) == fixed["calls"] == 244'),
        ('schema="heptatorch.rankn-logical-not.reference.v1"', 'schema="heptatorch.r54.logical-not-smallint.reference.v1"'),
    ]
    added_main = derive("additional244_complete_reference_main", installed_main, add_edits, relations)
    files[added_dir + "reference.py"] = wrapper(legacy_dir + "reference.py", "original._installation_main", installed_main, added_main, add_edits,
        '''scope = dict(original.main.__globals__)
scope.update(HERE=HERE, ROOT=ROOT, __name__="logical_not_additional244_reference")
collect, collect_noad = scope["collect"], scope["collect_noad"]
exec(compile(source, str(HERE / "derived-reference-main.py"), "exec"), scope)
if scope["collect"] is not collect or scope["collect_noad"] is not collect_noad:
    raise ValueError("all original actual collector functions retained")
main = scope["main"]
if __name__ == "__main__":
    main()
''').encode()
    old_run = load(OLD / (legacy_dir + "run.py"), "logical_original_native_reader")
    reader_before = function(old_run.source, "read_reference")
    reader_edits = [
        ('report["schema"] == "heptatorch.rankn-logical-not.reference.v1"', 'report["schema"] == "heptatorch.r54.logical-not-smallint.reference.v1"'),
        ('fixed["schema"] == "heptatorch.rankn-logical-not.input-lock.v1"', 'fixed["schema"] == "heptatorch.r54.logical-not-smallint.input-lock.v1"'),
        ('{"tests/rankn_logical_not_v2/" + name', '{"tests/r54_logical_not_smallint_v1/" + name'),
        ('and report["calls"] == fixed["calls"] == 731 and len(samples) == 731', 'and report["calls"] == fixed["calls"] == 244 and len(samples) == 244'),
        ('and report["success_calls"] == fixed["success_calls"] == 731', 'and report["success_calls"] == fixed["success_calls"] == 244'),
    ]
    reader_after = derive("additional244_complete_reference_reader", reader_before, reader_edits, relations)
    files[added_dir + "reference_readback.py"] = wrapper(legacy_dir + "run.py", 'function(original.source, "read_reference")', reader_before, reader_after, reader_edits,
        '''cases = module(HERE / "cases.py", "logical_not_additional244_reader_cases")
scope = dict(original.read_reference.__globals__)
scope.update(HERE=HERE, ROOT=ROOT, cases=cases)
exec(compile(source, str(HERE / "derived-reference-readback.py"), "exec"), scope)
read_reference = scope["read_reference"]
''').encode()
    # All code is materialized locally only after complete reversible derivation.
    OUT.mkdir(parents=True)
    repository = OUT / "repository"
    for name, raw in sorted(files.items()):
        target = repository / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(raw)
    added_module = load(repository / (added_dir + "cases.py"), "logical_frozen_additional244_complete")
    added = added_module.cases()
    need(len(added) == 244 and sum(len(r["actions"]) for r in added) == 244, "entire new carrier population")
    need({r["recipe"]["dtype"] for r in json.loads(added_raw)} == {9, 10, 11, 12}, "all four added dtypes")
    original_lock_raw = originals[legacy_dir + "inputs-lock.json"]
    original_lock = json.loads(original_lock_raw)
    for directory, number, rows in ((legacy_dir, 731, legacy), (added_dir, 244, added)):
        lock = copy.deepcopy(original_lock)
        if directory == added_dir:
            lock.update(schema="heptatorch.r54.logical-not-smallint.input-lock.v1", cases=244, calls=244, success_calls=244,
                        original_gradient_fixtures=0, unary_noad_fixtures=244)
            lock["inherited_sources"].update({legacy_dir + n: pin(files[legacy_dir + n])["sha256"] for n in ("cases.py", "reference.py", "run.py")})
            lock["inherited_sources"][added_dir + "ADDITIONAL244_CASES.json"] = pin(added_raw)["sha256"]
        lock["cases_source_sha256"] = pin(files[directory + "cases.py"])["sha256"]
        lock["cases_sha256"] = old_cases.digest(rows)
        for n in ("installation.py", "environment.py", "REFERENCE_ENVIRONMENT.json"):
            lock["inherited_sources"][directory + n] = pin(files[directory + n])["sha256"]
        lock["inherited_sources"]["tests/pinned_reference_custody.py"] = pin(files["tests/pinned_reference_custody.py"])["sha256"]
        lock["inherited_sources"]["compatibility/pytorch-official-wheel-members.json"] = ANCHOR["sha256"]
        files[directory + "inputs-lock.json"] = enc(lock)
        derive(("original731" if number == 731 else "additional244") + "_complete_input_lock", original_lock_raw.decode(),
               [(original_lock_raw.decode(), enc(lock).decode())], relations)
        (repository / directory / "inputs-lock.json").write_bytes(enc(lock))
    files[added_dir + "producer-derivations.json"] = enc(dict(schema="r54.logical-not244.complete-source-derivations.v1",
        previous_numerical_qualification_inherited=False, original731_cases=731, original731_calls=731,
        additional244_cases=244, additional244_calls=244, original_raw244=pin(added_raw),
        original_core_files={n: pin(b) for n, b in sorted(originals.items())},
        original_reference_main=pin(old_main.encode()), installation_main=pin(installed_main.encode()),
        additional_reference_main=pin(added_main.encode()), additional_reader=pin(reader_after.encode()),
        expected_output_values_embedded=False, actual_torch_required=True))
    (repository / added_dir / "producer-derivations.json").write_bytes(files[added_dir + "producer-derivations.json"])
    # Frozen input/output descriptors are declarations only. The true installer
    # must completely read the existing official manifest at this exact row.
    remote_copies = {"compatibility/pytorch-official-wheel-members.json": dict(path=H + "/r54-smallint-classify-comparison-controls-v1/repository/compatibility/pytorch-official-wheel-members.json", **ANCHOR)}
    syntax = {}
    for name, raw in files.items():
        need((repository / name).read_bytes() == raw, "complete local readback")
        if name.endswith(".py"):
            ast.parse(raw, filename=name)
            compile(raw, name, "exec")
            syntax[name] = pin(raw)
    reference_current = load(repository / (legacy_dir + "reference.py"), "logical_current_reference_not_executed")
    added_reference = load(repository / (added_dir + "reference.py"), "logical_additional_reference_not_executed")
    def code_shape(fn):
        import marshal, types
        def normalize(code):
            constants = tuple(normalize(x) if isinstance(x, types.CodeType) else x for x in code.co_consts)
            return code.replace(co_filename="<complete-original-body>", co_consts=constants)
        return hashlib.sha256(marshal.dumps(normalize(fn.__code__))).hexdigest()
    need(reference_current._original_main == old_main and reference_current._installation_main == installed_main, "whole original main identity")
    need(code_shape(reference_current.main.__globals__["collect"]) == code_shape(original_ref.main.__globals__["collect"]), "complete actual collector code unchanged")
    need(code_shape(reference_current.main.__globals__["collect_noad"]) == code_shape(original_ref.main.__globals__["collect_noad"]), "complete noAD collector code unchanged")
    need(added_reference.main.__globals__["collect"] is added_reference.collect and added_reference.main.__globals__["collect_noad"] is added_reference.collect_noad,
         "additional route retains original collector function objects")
    for name in ("run.py", "native.py", "controls.py", "gradient.py", "observer.py", "cases.py", "collect_reference.py"):
        need(files[legacy_dir + name] == originals[legacy_dir + name], "entire original logical gate preserved: " + name)
    for name in ("file_identity", "inputs", "resource"):
        for directory in (legacy_dir, added_dir):
            need(function(files[directory + "supervise_reference.py"].decode(), name) == function(supervisor_before, name), "complete supervisor helper retained")
    need(function(files[added_dir + "cases.py"].decode(), "snapshot") == snapshot, "complete four-dtype snapshot body retained")
    manifest = {n: dict(path=REMOTE + "/repository/" + n, **pin(raw)) for n, raw in sorted(files.items())}
    manifest.update({n: dict(path=REMOTE + "/repository/" + n, **ANCHOR) for n in remote_copies})
    requests = dict(schema="r54.logical-not.actual-reference-requests.v1", fixed_Torch_version="2.15.0+cpu",
                    fixed_Torch_git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", actual_reference_qualification=None, roles=[])
    for role_name, number, directory in (("original731", 731, legacy_dir), ("additional244", 244, added_dir)):
        requests["roles"].append(dict(role=role_name, cases=number, calls=number, entry=manifest[directory + "supervise_reference.py"],
            output=H + "/r54-logical-not-reference-" + role_name + "-v1", process_output=H + "/r54-logical-not-reference-" + role_name + "-process-v1",
            python=None, wheel=None, pip_install=None, external_host_launch=None, ready=False,
            original_inner_timeout_seconds=600, original_supervisor_timeout_seconds=610, original_output_cap_bytes=12582912,
            original_free_floor_bytes=402653184, original_MemAvailable_floor_bytes=2147483648))
    report = dict(schema="r54.logical-not.complete-reference-source-preparation.v1", status="PASS_LOCAL_COMPLETE_SOURCE_PREPARATION_ONLY",
        all_original67_files={n: pin(raw) for n, raw in sorted(originals.items())}, complete_local_files={n: pin(raw) for n, raw in sorted(files.items())},
        remote_complete_copies=remote_copies, complete_remote_outputs=manifest, complete_local_python_AST=syntax,
        original_cases=731, original_calls=731, original_gradient_cases=93, original_noad_cases=638,
        original_cases_raw=pin(original_plan_raw), original_cases_canonical_sha256=old_cases.digest(legacy),
        added_cases=244, added_calls=244, additional_frozen_raw=pin(added_raw), additional_carrier_sha256=old_cases.digest(added),
        full_original731_all_objects_equal=True, full244_lossless_carrier_relation=True,
        original_reader_and_collector_argv_unchanged=True, original_logical_native_gate_unchanged=True,
        complete_old_collector_functions_unchanged=True, complete_physical_installation_functions_unchanged=True,
        whole_source_relations=len(relations), whole_source_edits=sum(len(r["steps"]) for r in relations.values()),
        local_Torch_executed=False, local_native_executed=False, actual_reference_qualification=None, actual_native_qualification=None,
        missing_local_official_manifest_is_exact_remote_copy=True)
    outputs = {
        "COMPLETE_SOURCE_RELATIONS.json": enc(relations),
        "SOURCE_PREPARATION_REPORT.json": enc(report),
        "REFERENCE_REQUESTS.unbound.json": enc(requests),
        "REMOTE_COPY_INPUTS.json": enc(remote_copies),
        "ORIGINAL731_FIXED_INPUT.json": original_plan_raw,
        "ADDITIONAL244_PROJECTED_INPUT.json": enc(added),
        "ORIGINAL67_INPUTS.json": enc({n: pin(raw) for n, raw in sorted(originals.items())}),
    }
    for name, raw in outputs.items():
        (OUT / name).write_bytes(raw)
    print(json.dumps(dict(status=report["status"], files=len(files), remote_copies=len(remote_copies), python_AST=len(syntax),
        original_cases=731, original_calls=731, added_cases=244, added_calls=244, source_relations=len(relations),
        report=pin(outputs["SOURCE_PREPARATION_REPORT.json"]), Torch_executed=False, native_executed=False), sort_keys=True))


if __name__ == "__main__":
    main()
