#!/usr/bin/env python3
"""Carry complete component matrices onto the exact integrated HIA image.

Only source/build admission, executable identity and report destinations change.
The complete numerical functions and every input row remain the original bytes.
The generated workers verify this derivation again before starting the oracle.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = "a377d2eaf48f0955835f3e0af5d1dda5f59f2d6c3d659c791285a515450d4e69"
SOURCE = "97fb2d9369920ee6f44755f1f1c5b819e1d8bd71a1c7531e39a60d07028f7105"
COMPONENTS = {'softplus': {'folder': 'softplus_cpu_f32', 'worker': '9575403eca19d13f0459731ffb9200da9ec8ec6c5291b9a33f80746f648ac26a', 'project': 'e262028e3ad5aa888c46b46ad14f0db1dd425c0ac9725d5fde8558e58a173a11', 'source': '241bdef757c0a1c7785c841ec648190a4d8f779bbb18f13231c55051b71234dc', 'image': '9d688285bd8f60b52870f136253be18bdc5b034ba9c5dc1a35de02c5348f26a2', 'functions': 1020, 'cases': 2984, 'backwards': 2216, 'schema': 'heptatorch.softplus-cpu-f32.strict-main-matrix.v1'}, 'silu': {'folder': 'silu_fma_f32', 'worker': '1145abc9e643f67564e9767dc5ce8ebcfe93a279794aaca22e7a1e1e5e41af8e', 'project': 'e7aa0e39b2b6f7e92f8d247864f537f4c1ffad448ac91f5ef26a8690b51ea690', 'source': 'a40ce0d133c76ef6c6bab7ed619dedb757504d06930380eb773382eabc0f6dc2', 'image': '060fa9aabc0f5ea2ffc3c993bcd3c1a5d4ff14acf913db81fd24eb780501e3d9', 'functions': 1015, 'cases': 820, 'backwards': 772, 'schema': 'heptatorch.silu-fma-f32.strict-main-matrix.v1'}, 'logsigmoid': {'folder': 'logsigmoid_f32', 'worker': 'c8c7fd8d1e1dcc4085d387999a69d674ac0880f4c4cea86c87a586e4061f5c60', 'project': '09b799588944625382d0559aeca705d316bd15ae82f032dbbf85a7dbadddb25a', 'source': 'f57a127a2dea80fbb9877dde2a5d7db9d04e7482c5bb33572ed63ca050091864', 'image': 'c3cf04c1670c1de8babe8e0a6b0bf2be2a16ce56fdd635987d4a6591d1af3527', 'functions': 1029, 'cases': 2376, 'backwards': 1192, 'schema': 'heptatorch.logsigmoid-cpu-f32.strict-main-matrix.v1'}}
NUMERICAL_FUNCTIONS = ("compare", "observe", "check_result", "execute")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("integrated matrix derivation: " + message)


def original(component):
    row = COMPONENTS[component]
    path = HERE.parent / row["folder"] / "qualify_main.py"
    raw = path.read_bytes()
    need(sha(raw) == row["worker"], "entire frozen original worker")
    return path, raw


def definitions(source):
    parsed = ast.parse(source)
    return {node.name: ast.get_source_segment(source, node)
            for node in parsed.body if isinstance(node, ast.FunctionDef)}


def generate(component, image):
    need(component in COMPONENTS, "registered complete component")
    need(len(image) == 64 and all(c in "0123456789abcdef" for c in image),
         "complete new native image identity")
    need(sha((HERE / "project.py").read_bytes()) == PROJECT,
         "entire integrated source inverse")
    locked = json.loads((HERE / "source-contract.json").read_bytes())
    need(locked["source_sha256"] == SOURCE and locked["functions"] == 1036,
         "one exact integrated source")
    row = COMPONENTS[component]
    path, raw = original(component)
    source = raw.decode()
    derivation_sha = sha(Path(__file__).read_bytes())
    worker = "qualify_" + component + ".py"
    edits = [
        ('HERE = Path(__file__).resolve().parent\nROOT = HERE.parents[2]',
         'ADMISSION = Path(__file__).resolve().parent\n'
         'HERE = ADMISSION.parent / ' + repr(row["folder"]) + '\nROOT = HERE.parents[2]'),
        ('PROJECT = "' + row["project"] + '"', 'PROJECT = "' + PROJECT + '"'),
        ('SOURCE = "' + row["source"] + '"', 'SOURCE = "' + SOURCE + '"'),
        ('IMAGE = "' + row["image"] + '"', 'IMAGE = "' + image + '"'),
        ('project = load(HERE / "project.py",', 'project = load(ADMISSION / "project.py",'),
        ('profile["functions"] == ' + str(row["functions"]), 'profile["functions"] == 1036'),
        ('"actual' + str(row["functions"]) + ' image, both complete cold builds and whole original800 inverse"',
         '"actual1036 image, both complete cold builds and whole original800 inverse"'),
        ('functions=' + str(row["functions"]) + ',cases=', 'functions=1036,cases='),
        ('cases=' + str(row["cases"]) + ', functions=' + str(row["functions"]) + ')',
         'cases=' + str(row["cases"]) + ', functions=1036)'),
        ('schema="' + row["schema"] + '"',
         'schema="heptatorch.integrated-logsigmoid-f32.' + component + '.strict-main-matrix.v1"'),
        ('    bind(HERE / "qualify_main.py", args.expected_qualifier_sha256)',
         '    bind(ADMISSION / ' + repr(worker) + ', args.expected_qualifier_sha256)\n'
         '    derivation = load(ADMISSION / "derive_main.py",\n'
         '                      "integrated_' + component + '_complete_derivation",\n'
         '                      ' + repr(derivation_sha) + ')\n'
         '    derivation.verify_generated(ADMISSION / ' + repr(worker) + ', ' + repr(component) + ', IMAGE)\n'
         '    bind(ADMISSION / "derive_main.py", ' + repr(derivation_sha) + ')\n'
         '    bind(HERE / "qualify_main.py", ' + repr(row["worker"]) + ')'),
    ]
    for before, after in edits:
        need(source.count(before) == 1, "one exact declared source edit: " + before)
        source = source.replace(before, after, 1)
    original_functions, actual_functions = definitions(raw.decode()), definitions(source)
    for name in NUMERICAL_FUNCTIONS:
        need(original_functions[name] == actual_functions[name],
             "whole original numerical/ownership function: " + name)
    inverse = source
    for before, after in reversed(edits):
        need(inverse.count(after) == 1, "one complete inverse site")
        inverse = inverse.replace(after, before, 1)
    need(inverse.encode() == raw, "complete original worker byte inverse")
    report = dict(component=component, original_path=path.relative_to(HERE.parents[2]).as_posix(),
                  original_sha256=sha(raw), derived_sha256=sha(source.encode()),
                  cases=row["cases"], first_backwards=row["backwards"],
                  source_sha256=SOURCE, native_sha256=image, functions=1036,
                  edits=len(edits), complete_original_byte_inverse=True,
                  numerical_functions_byte_identical=list(NUMERICAL_FUNCTIONS),
                  case_matrix_changed=False, tolerances_changed=False,
                  historical_PASS_transferred=False)
    return source.encode(), report


def verify_generated(path, component, image):
    raw, report = generate(component, image)
    need(Path(path).resolve(strict=True) == HERE / ("qualify_" + component + ".py"),
         "one actual generated worker path")
    need(Path(path).read_bytes() == raw, "complete actual worker derivation")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-sha256", required=True)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    reports = []
    for component in COMPONENTS:
        raw, report = generate(component, args.native_sha256)
        path = HERE / ("qualify_" + component + ".py")
        if args.check_only:
            verify_generated(path, component, args.native_sha256)
        else:
            need(not path.exists(), "fresh derived worker destination")
            path.write_bytes(raw)
        reports.append(report)
    result = dict(schema="heptatorch.integrated-logsigmoid-f32.matrix-derivation.v1",
                  status="PASS_COMPLETE_WORKER_SOURCE_DERIVATIONS_ONLY",
                  derivation_sha256=sha(Path(__file__).read_bytes()), components=reports,
                  native_executed=False, Torch_executed=False,
                  full_pytorch_rewrite_complete=False)
    if not args.check_only:
        (HERE / "main-derivation.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
