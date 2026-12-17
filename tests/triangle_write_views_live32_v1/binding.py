#!/usr/bin/env python3
"""Read both actual2350 cold builds for the complete unchanged Live32 runner."""
import json
from pathlib import Path
import re
import subprocess
import sys
import time

import archive

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = '2b48bb6dfd8b71a9f0bb8eea3e2b19c95aed34873c42d9a8db4618193688cf2a'
IMAGE = 'f9e3001839932a2938efe893b2e62e23e7bfc0fcaa99dc8d042f2a80fc26896e'
IMAGE_BYTES = 8925184
PARENT = 'b7115fe28db4ded7c49e9af18fd78dfde6f8aed69c6598d6fa968528bcbe21dc'
CHECKER_SHA = 'cbbf0104cfa9f2474470d5b14d65e82d5c0fb3b382fe89c5ff5d3aa86708b905'
ORIGINAL_BINDING = ROOT / 'tests/legacy_live32_training_v1/binding.py'
ORIGINAL_BINDING_SHA = '9ad5ede8eb544ffcfe4b031e91d8ef128cb0848692e435913d22c579dc15dbd2'
FAMILY_SHA = '95146f601c71cbba1cb1435de2b43111c789ed9ba2a7b203e2ca4a02f2b3b26e'
OUTPUT = None
EXECUTED_FILES = {}
SOURCE_PROOF = None
SOURCE_INPUTS = {}
READS = 0


def configure(output, executed_files, proof, source_inputs):
    global OUTPUT, EXECUTED_FILES, SOURCE_PROOF, SOURCE_INPUTS
    OUTPUT = Path(output).absolute()
    EXECUTED_FILES = dict(executed_files)
    EXECUTED_FILES['original-training2269-adapter.py'] = JOINT_ADAPTER_RAW
    SOURCE_PROOF = dict(proof, complete_training_adapter_inverse=JOINT_ADAPTER_PROOF)
    SOURCE_INPUTS = dict(source_inputs)
    SOURCE_INPUTS.update(JOINT_ADAPTER_INPUTS)
    raw = archive.stable_read(ORIGINAL_BINDING, dict(sha256=ORIGINAL_BINDING_SHA))
    SOURCE_INPUTS[str(ORIGINAL_BINDING)] = archive.identity(raw)


def preserve_derivations(inputs):
    archive.need(OUTPUT is not None and OUTPUT.is_dir(), 'new actual runner output exists')
    for path, pin in SOURCE_INPUTS.items():
        inputs.read(path, pin)
    files = dict(EXECUTED_FILES)
    files['source-inverses.json'] = (json.dumps(SOURCE_PROOF, sort_keys=True, indent=2) + '\n').encode()
    for name, raw in files.items():
        path = OUTPUT / name
        if not path.exists():
            with path.open('xb') as stream:
                stream.write(raw)
        archive.need(inputs.read(path, archive.identity(raw)) == raw,
                     'complete actual executed source and inverse retained')


def bind_current(repository, inputs, build):
    global READS
    archive.need(Path(repository).resolve(strict=True) == ROOT.resolve(strict=True),
                 'explicit independent original producer repository')
    preserve_derivations(inputs)
    checker = Path(JOINT_ARGUMENTS['checker'])
    inputs.read(checker, dict(sha256=CHECKER_SHA))
    paired_path = Path(JOINT_ARGUMENTS['build_report'])
    top = inputs.json(paired_path)
    build = Path(build).resolve(strict=True)
    archive.need(build == (paired_path.parent / 'native-first').resolve(strict=True),
                 'only the exact paired build first image is executable')
    archive.need(READS in (0, 1), 'exactly the original before and after build reads')
    directory = OUTPUT / ('complete-build-before' if READS == 0 else 'complete-build-after')
    READS += 1
    directory.mkdir(exist_ok=False)
    report_path = directory / 'report.json'
    argv = [sys.executable, '-I', '-S', '-B', str(checker), '--build-report', str(paired_path),
            '--source-sha256', SOURCE, '--native-sha256', IMAGE, '--output', str(report_path)]
    started = time.monotonic()
    child = subprocess.run(argv, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=1800, check=False)
    receipt = dict(argv=argv, exit_code=child.returncode, stdout_EOF=True, stderr_EOF=True,
        elapsed_seconds=time.monotonic() - started,
        stdout=archive.identity(child.stdout), stderr=archive.identity(child.stderr))
    for label, raw in [('stdout.bin', child.stdout), ('stderr.bin', child.stderr),
                       ('process.json', (json.dumps(receipt, sort_keys=True, indent=2) + '\n').encode())]:
        with (directory / label).open('xb') as stream:
            stream.write(raw)
        inputs.read(directory / label, archive.identity(raw))
    archive.need(child.returncode == 0 and child.stderr == b'', 'complete source and product reader succeeded')
    checked = inputs.json(report_path)
    archive.need(checked['status'] == 'PASS_COMPLETE_TRIANGLE_WRITE_WITH_VIEWS_BUILD_RECORD_RECHECK'
        and checked['source_sha256'] == SOURCE and checked['native_sha256'] == IMAGE
        and checked['parent_mode'] == 'provided_exact_2330' and checked['parent_result'] is None
        and checked['source_inverse_regenerated'] is True and checked['original_reports_modified'] is False
        and checked['native_executed'] is False and checked['torch_executed'] is False
        and checked['counts'] == dict(coordinator_processes=4, native_processes=86, native_products=266)
        and checked['complete_files_rechecked'] == len(checked['inputs']) > 0
        and checked['complete_reports_rechecked'] == len(checked['reports']) > 0,
        'whole2350 provided-parent cold pair, complete inputs and process census')
    for path, pin in checked['inputs'].items():
        inputs.read(path, pin)
    archive.need(set(checked['reports']) <= set(checked['inputs'])
        and all(checked['reports'][p] == checked['inputs'][p] for p in checked['reports'])
        and str(paired_path) in checked['reports'], 'all complete reports in source/product input map')
    archive.need(top['status'] == 'PASS_TRIANGLE_WRITE_WITH_VIEWS_PAIRED_COLD_BUILD_ONLY'
        and top['parent_mode'] == 'provided_exact_2330' and top['functions'] == 2350
        and top['source']['sha256'] == SOURCE and top['native_sha256'] == IMAGE
        and top['complete_parent_inverse'] is True and top['all_inputs_unchanged'] is True
        and top['complete_products_identical'] is True and top['paired_artifacts'] == 133
        and top['parent']['sha256'] == PARENT and top['parent']['functions'] == 2330
        and set(top['builds']) == {'native-first', 'native-second'},
        'both actual cold builds and exact whole provided2330 parent')
    first, second = top['builds']['native-first'], top['builds']['native-second']
    archive.need(first['artifacts'] == second['artifacts'] and len(first['artifacts']) == 133
        and first['units'] == second['units'] == 42
        and Path(first['path']).resolve(strict=True) == build,
        'all133 products identical across the two independent42-unit cold builds')
    for name, pin in first['artifacts'].items():
        inputs.read(build / name, pin)
    binary = build / 'heptatorch'
    archive.need(first['artifacts']['heptatorch'] == dict(bytes=IMAGE_BYTES, sha256=IMAGE),
                 'exact complete native ELF')
    native = inputs.json(build / 'build.json')
    archive.need(native['status'] == 'PASS_NATIVE_BUILD_ONLY' and native['functions'] == 2350
        and native['complete_core_bodies_matched'] == 2350 and len(native['units']) == 42
        and len(native['processes']) == 43 and native['objects_reused'] is False
        and native['source_sha256'] == SOURCE and native['native_sha256'] == IMAGE,
        'whole actual first native build with fresh objects and complete body matching')
    source = inputs.read(build / 'runtime.hepta', dict(sha256=SOURCE))
    bodies = {m[1].decode(): m[0] for m in re.finditer(rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n', source, re.M)}
    archive.need(len(bodies) == 2350 and archive.identity(bodies['ua_family'])['sha256'] == FAMILY_SHA,
                 'unchanged complete family discriminator without masking any Owner bytes')
    proof = dict(functions=2350, units=42, source_sha256=SOURCE, native_sha256=IMAGE,
        artifacts=first['artifacts'], build_report=archive.identity(inputs.read(build / 'build.json')),
        manifest=archive.identity(inputs.read(build / 'manifest.json')),
        complete_paired_build_recheck=archive.identity(inputs.read(report_path)))
    inverse = dict(schema='heptatorch.live32.joint2350.complete-paired-build-admission.v1',
        complete_build_proof=checked, parent_mode='provided_exact_2330',
        complete_original_runner_inverse=SOURCE_PROOF, historical_parent_cold_builds_reexecuted=False,
        all_actual_bound_build_inputs_rechecked=True,
        numerical_or_owner_comparison_predicates_changed=False,
        previous_image_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    return proof, inverse, binary, top


def check_requests(history, original_report):
    raw = archive.stable_read(ORIGINAL_BINDING, dict(sha256=ORIGINAL_BINDING_SHA))
    original = archive.load(ORIGINAL_BINDING, raw, 'joint2350_original_complete_family_scan')
    return original.check_requests(history, original_report)
