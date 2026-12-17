#!/usr/bin/env python3
"""Full300 actual reference with the unchanged original clone/backward observer."""
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ORIGINAL = HERE / "probe_reference.py"
ORIGINAL_SHA = "a2043de2ebe8a64b6aab8c13a7e26792c51075d2771f764c6b9320c55699485c"
INSTALLATION = ROOT / "tests/rankn_typed_classify_v1/installation.py"
INSTALLATION_SHA = "cb82f282286595f14235cc27ac2e1dbb08b888f2dd8800ddf401b6c90691a865"
EDITS = (
    ('    need(value["output_free_bytes"] >= 512 * (1 << 20), "actual output filesystem 512 MiB reserve")\n'
     '    return value\n\n\ndef sources(old):',
     '    need(value["output_free_bytes"] >= 256 * (1 << 20), "independent reference filesystem256MiB reserve")\n'
     '    value["allocated_bytes"] = sum(path.stat().st_blocks * 512 for path in output.rglob("*") if path.is_file())\n'
     '    value["memory_available_bytes"] = next(int(line.split()[1]) * 1024 for line in\n'
     '        Path("/proc/meminfo").read_text().splitlines() if line.startswith("MemAvailable:"))\n'
     '    need(value["allocated_bytes"] <= 24 * (1 << 20), "full300 reference24MiB allocated output cap")\n'
     '    need(value["memory_available_bytes"] >= 1 << 30, "full300 low-memory reference1GiB reserve")\n'
     '    return value\n\n\ndef sources(old):'),
    ('for name in ("probe_reference.py", "probe_inputs.py"):',
     'for name in ("reference.py", "probe_reference.py", "cases.py", "inputs-lock.json"):'),
    ('    return result\n\n\ndef child(output):',
     '    for name in ("tests/rankn_typed_classify_v1/installation.py", "tests/pinned_reference_custody.py",\n'
     '                 "compatibility/pytorch-official-wheel-members.json"):\n'
     '        result[name] = sha((ROOT / name).read_bytes())\n'
     '    return result\n\n\ndef child(output, wheel, pip_report):'),
    ('cases = load(HERE / "probe_inputs.py", "overlap_fixed_probe_inputs")',
     'cases = load(HERE / "cases.py", "overlap_fixed_complete300_inputs")'),
    ('    pins, rows = sources(old), cases.cases()\n',
     '    pins, rows = sources(old), cases.cases()\n'
     '    fixed_population = json.loads((HERE / "inputs-lock.json").read_bytes())\n'
     '    need(len(rows) == 300 and cases.digest(rows) == fixed_population["cases_sha256"],\n'
     '         "entire frozen300 input population before actual execution")\n'),
    ('    completed = []\n', '    completed = actual_calls = 0\n'),
    ('        loaded_before = pin.loaded_members(torch, fixed)\n',
     '        loaded_before = pin.loaded_members(torch, fixed)\n'
     '        installation = load(ROOT / "tests/rankn_typed_classify_v1/installation.py",\n'
     '                            "overlap_complete_original_immutable_installation_reader")\n'
     '        installation_state = installation.begin(ROOT, output, torch, wheel, pip_report)\n'),
    ('                completed.append(actual)\n',
     '                completed += 1\n'
     '                actual_calls += actual["calls"]\n'),
    ('        loaded_after = pin.loaded_members(torch, fixed)\n',
     '        loaded_after = pin.loaded_members(torch, fixed)\n'
     '        installation_proof = installation.finish(installation_state, torch)\n'),
    ('    need(loaded_before == loaded_after and pins == sources(old), "complete actual loaded members and sources unchanged")\n',
     '    need(loaded_before == loaded_after and pins == sources(old), "complete actual loaded members and sources unchanged")\n'
     '    need(completed == len(rows) == 300 and actual_calls == 1500,\n'
     '         "all300 literal clones and1200 actual backward calls completed")\n'),
    ('schema="heptatorch.clone-leaf-overlap.probe-reference.v1"',
     'schema="heptatorch.clone-leaf-overlap.complete-reference.v1"'),
    ('status="PASS_ACTUAL_PINNED_TORCH_PREIMPLEMENTATION_PROBE"',
     'status="PASS_COMPLETE300_ACTUAL_PINNED_TORCH_REFERENCE"'),
    ('calls=sum(row["calls"] for row in completed),', 'calls=actual_calls,'),
    ('        full_wheel_and_installation_custody=False, entire_original_observe_function_reused=True)',
     '        full_wheel_and_installation_custody=False, entire_original_observe_function_reused=True,\n'
     '        complete_immutable_installation=installation_proof,\n'
     '        complete_original_probe_collector_inverse=DERIVATION, coverage=cases.coverage(rows))'),
    ('    parser.add_argument("--child", action="store_true")\n',
     '    parser.add_argument("--child", action="store_true")\n'
     '    parser.add_argument("--wheel", type=Path, required=True)\n'
     '    parser.add_argument("--pip-install", type=Path, required=True)\n'),
    ('            child(output)\n', '            child(output, args.wheel, args.pip_install)\n'),
    ('argv = [str(args.python.absolute()), "-I", "-B", str(Path(__file__).resolve()), "--child", "--output", str(output)]',
     'argv = [str(args.python.absolute()), "-I", "-B", str(Path(__file__).resolve()), "--child", "--output", str(output),\n'
     '            "--wheel", str(args.wheel.absolute()), "--pip-install", str(args.pip_install.absolute())]'),
    ('env=environment, check=False, timeout=120)', 'env=environment, check=False, timeout=900)'),
    ('    save(output / "preflight.json", resources(output))\n',
     '    preflight = resources(output)\n'
     '    preflight.update(profile="clone-overlap-reference-low-memory-v1", startup_required_bytes=280*(1 << 20),\n'
     '                     memory_startup_required_bytes=1536*(1 << 20), memory_reserve_bytes=1 << 30,\n'
     '                     output_cap_bytes=24*(1 << 20), native_resource_profile_unchanged=True)\n'
     '    save(output / "preflight.json", preflight)\n'
     '    need(preflight["output_free_bytes"] >= preflight["startup_required_bytes"],\n'
     '         "reference startup covers256MiB reserve plus24MiB output cap")\n'
     '    need(preflight["memory_available_bytes"] >= preflight["memory_startup_required_bytes"],\n'
     '         "independent low-memory reference1.5GiB startup requirement")\n'),
    ('<= 8 * (1 << 20),\n         "small actual reference output remains within eight MiB")',
     '<= 24 * (1 << 20),\n         "complete actual300 reference output remains within24MiB")'),
)


def derive():
    raw = ORIGINAL.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ORIGINAL_SHA:
        raise ValueError("whole frozen eight-case preimplementation collector")
    if hashlib.sha256(INSTALLATION.read_bytes()).hexdigest() != INSTALLATION_SHA:
        raise ValueError("complete original immutable official installation reader")
    source, edits = raw.decode(), []
    for before, after in EDITS:
        if source.count(before) != 1 or after in source:
            raise ValueError(("unambiguous complete300 collector specialization", before))
        source = source.replace(before, after)
        edits.append(dict(before=before, after=after, occurrences=1))
    inverse = source
    for before, after in reversed(EDITS):
        if inverse.count(after) != 1:
            raise ValueError("every whole collector inverse site")
        inverse = inverse.replace(after, before)
    if inverse.encode() != raw:
        raise ValueError("complete original collector including every original observe call restores")
    return source, dict(original_path=str(ORIGINAL.relative_to(ROOT)), original_sha256=ORIGINAL_SHA,
        derived_sha256=hashlib.sha256(source.encode()).hexdigest(), complete_original_collector_inverse=True,
        complete_original_observe_function_unchanged=True, cases=300, actual_calls_required=1500,
        complete_installation_reader_sha256=hashlib.sha256(INSTALLATION.read_bytes()).hexdigest(), edits=edits)


source, DERIVATION = derive()
scope = dict(__name__="overlap_complete300_original_collector", __file__=str(Path(__file__).resolve()),
             DERIVATION=DERIVATION)
exec(compile(source, str(HERE / "derived-complete-reference.py"), "exec"), scope)
child, sources, main = scope["child"], scope["sources"], scope["main"]
if __name__ == "__main__":
    main()
