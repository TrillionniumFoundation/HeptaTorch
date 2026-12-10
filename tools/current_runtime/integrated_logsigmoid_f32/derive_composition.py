#!/usr/bin/env python3
"""Extend the original complete composition observer without changing its math checks."""
import argparse
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "integrated_activation_f32/qualify_composition.py"
ORIGINAL_SHA256 = "0e204b89d09bbf3f6f3b2a3355dd15107a998f10026d02f26f06a37800a1c4c7"
SOURCE = "97fb2d9369920ee6f44755f1f1c5b819e1d8bd71a1c7531e39a60d07028f7105"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError(message)


def definitions(source):
    return {node.name: ast.get_source_segment(source, node)
            for node in ast.parse(source).body if isinstance(node, ast.FunctionDef)}


def generate(image):
    need(len(image) == 64 and all(c in "0123456789abcdef" for c in image), "complete native image SHA")
    original = ORIGINAL.read_bytes()
    need(sha(original) == ORIGINAL_SHA256, "whole original450 composition observer")
    locked = json.loads((HERE / "source-contract.json").read_bytes())
    project = sha((HERE / "project.py").read_bytes())
    need(locked["functions"] == 1036 and locked["source_sha256"] == SOURCE
         and locked["local_inputs"]["project.py"] == project, "actual sealed1036 projector")
    text = original.decode()
    edits = [
        ("43ac7a862950364431fa48dac5147676fdb6288b46a213d805499672dc45b5e4", SOURCE),
        ("39a4f537c6f803f55ead4d2f22d3208d3f76497b4954e200c0205630d580ee62", image),
        ("5211c024026d9940a52169d2291a96f0f8ffbc482ab94b01afd4a3aaea6ac81d",
         sha((HERE / "composition_cases.py").read_bytes())),
        ("ef1eed66c574a5ba55185081c94b3fe208f03891aaf7d1e5e88c702abd2d41be", project),
        ("softshrink=65547, leaky_relu=65541, silu=65548, softplus=65549)",
         "softshrink=65547, leaky_relu=65541, silu=65548, softplus=65549, logsigmoid=65550)"),
        ("softshrink=68, leaky_relu=62, silu=69, softplus=70)",
         "softshrink=68, leaky_relu=62, silu=69, softplus=70, logsigmoid=71)"),
        ('"composition1027_project"', '"composition1036_project"'),
        ('"composition_fixed450_cases"', '"composition_fixed804_cases"'),
        ("len(rows) == 450", "len(rows) == 804"),
        ("all original180 exact inputs plus270 new mixed graph inputs",
         "all450 previous inputs plus354 LogSigmoid compositions; original180 exact predicates retained"),
        ('profile["functions"] == 1027', 'profile["functions"] == 1036'),
        ("actual complete1027 cold pair", "actual complete1036 cold pair"),
        ("completed=len(completed), total=450", "completed=len(completed), total=804"),
        ("completed == list(range(450))", "completed == list(range(804))"),
        ("functions=1027, cases=450, first_backwards=450", "functions=1036, cases=804, first_backwards=804"),
        ("original_exact_compositions=180, new_mixed_compositions=270, ordered_pairs=64, triple_chains=11",
         "original_exact_compositions=180, new_mixed_compositions=624, ordered_pairs=81, triple_chains=29, quadruple_chains=24, preserved_previous_cases=450, logsigmoid_cases=354"),
        ("heptatorch.integrated-activations-f32.composition.strict-main-matrix.v1",
         "heptatorch.integrated-logsigmoid-f32.composition.strict-main-matrix.v1"),
        ('    bind(Path(__file__).resolve(), args.expected_qualifier_sha256)',
         '    bind(Path(__file__).resolve(), args.expected_qualifier_sha256)\n'
         '    derivation = load(HERE / "derive_composition.py", "composition1036_complete_derivation", '
         + repr(sha(Path(__file__).read_bytes())) + ')\n'
         '    derivation.verify_generated(Path(__file__).resolve(), IMAGE)\n'
         '    bind(HERE / "derive_composition.py", ' + repr(sha(Path(__file__).read_bytes())) + ')\n'
         '    bind(HERE.parent / "integrated_activation_f32/qualify_composition.py", ' + repr(ORIGINAL_SHA256) + ')\n'
         '    bind(HERE.parent / "integrated_activation_f32/composition_cases.py", matrix.PARENT_SHA256)'),
    ]
    for before, after in edits:
        need(text.count(before) == 1, "one declared composition derivation: " + before)
        text = text.replace(before, after, 1)
    previous, actual = definitions(original.decode()), definitions(text)
    preserved = ("parameters", "command", "apply_reference", "observe", "checked", "execute")
    need(all(previous[name] == actual[name] for name in preserved),
         "all original command, reference, numerical, layout, gradient and ownership predicates unchanged")
    inverse = text
    for before, after in reversed(edits):
        need(inverse.count(after) == 1, "one complete composition inverse site")
        inverse = inverse.replace(after, before, 1)
    need(inverse.encode() == original, "whole original450 observer byte inverse")
    return text.encode(), dict(status="PASS_COMPOSITION_SOURCE_DERIVATION_ONLY",
        original_sha256=ORIGINAL_SHA256, derived_sha256=sha(text.encode()),
        source_sha256=SOURCE, native_sha256=image, cases=804, preserved_previous_cases=450,
        new_logsigmoid_cases=354, original_exact_cases=180, numerical_functions_unchanged=list(preserved),
        whole_original_byte_inverse=True, numerical_qualification_transferred=False)


def verify_generated(path, image):
    raw, report = generate(image)
    need(path.resolve(strict=True) == HERE / "qualify_composition.py" and path.read_bytes() == raw,
         "entire actual composition worker matches its declared derivation")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native-sha256", required=True)
    args = parser.parse_args()
    raw, report = generate(args.native_sha256)
    with (HERE / "qualify_composition.py").open("xb") as stream:
        stream.write(raw)
    (HERE / "composition-derivation.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report), flush=True)


if __name__ == "__main__":
    main()
