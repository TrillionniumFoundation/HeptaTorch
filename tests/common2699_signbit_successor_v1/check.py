#!/usr/bin/env python3
"""Check complete source inverses and exact synthetic protocol-boundary refusals only."""
import argparse
import ast
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import binding as b
import derive


def functions(raw):
    return {n.name: b.span(raw, n.name) for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef)}


class SyntheticWire:
    @staticmethod
    def packet(commands):
        return [list(c) + [0] * (8 - len(c)) for c in commands]


class SyntheticObserver:
    """Source-control fixture only: no tensor values, HIA, child or Owner is fabricated as evidence."""
    wire = SyntheticWire()
    def __init__(self, statuses=None, reserved_status=7, stale_status=1):
        self.statuses = statuses or {125: 1, 127: 10}
        self.reserved_status, self.stale_status = reserved_status, stale_status
        self.released = False;self.checks = [];self.requests = []
    def check(self, label, actual, expected):
        self.checks.append(dict(label=label, actual=actual, expected=expected))
        b.need(actual == expected, label)
    def begin(self):return 8, b"synthetic-only"
    def setup(self, spec):return 9, [9]
    def tensor(self, token):return {"synthetic-source": token}, None
    def one(self, opcode, token):
        b.need(opcode == 41 and token == 9, "only the unchanged packet fixture release")
        self.released = True
    def end(self, generator, rng):
        b.need(generator == 8 and rng == b"synthetic-only", "same opaque fixture RNG witness")
    def issue(self, packet):
        self.requests.append(packet)
        if len(packet) == 2:return 7, [], None, None
        op, token, *reserved = packet[0]
        if op in self.statuses:status = self.statuses[op]
        elif self.released:status = self.stale_status
        elif any(reserved):status = self.reserved_status
        elif token in (0, 1, 8):status = 1
        else:raise ValueError("unexpected synthetic packet: " + repr(packet))
        return status, [], None, None


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args();out = a.output.resolve();out.mkdir(parents=True, exist_ok=False)
    b.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "isolated source assertions")
    before = b.source_census()
    # Execute the original module import, including its historical manifest
    # read. This grants no build or numerical qualification.
    profile_path = b.ROOT / 'tools/current_runtime/qualification.py'
    profile_raw = b.original('tools/current_runtime/qualification.py')
    qualification = b.s.module(profile_raw, profile_path, 'signbit97_actual_profile_import')
    manifest_raw = b.original('tools/current_runtime/source/manifest.json')
    manifest = json.loads(manifest_raw)
    b.need(qualification.PROFILE_BYTES == manifest_raw and qualification.PROFILE == manifest
           and qualification.SOURCE == b.image.base.ANCESTOR
           and qualification.FUNCTIONS == manifest['runtime']['functions'] == 800,
           'complete actual historical profile import without substituting any manifest')
    derived = []
    original_native = b.original("tests/signbit/native.py")
    original_run = b.original("tests/signbit/run.py")
    for profile in ("original", "original127", "successor"):
        raw, proof = derive.native(profile)
        changes = [name for name, body in functions(raw).items() if body != functions(original_native)[name]]
        b.need(changes == ([] if profile == "original" else ["packet_controls"]),
               "only the explicitly named complete packet-control function can differ")
        name = profile + "-native"
        (out / (name + ".py")).write_bytes(raw);b.dump(out / (name + "-inverse.json"), proof)
        derived.append(dict(name=name, proof=proof, changed_functions=changes))
    for profile, retained in (("original", False), ("original", True), ("successor", False)):
        raw, proof = derive.runner(profile, retained)
        changes = sorted(name for name, body in functions(raw).items() if body != functions(original_run)[name])
        b.need(changes == (["profile", "qualify"] if retained or profile == "successor" else ["profile"]),
               "entire original main/reference collection and all native scheduling bytes remain unchanged")
        name = profile + ("-retained-pure" if retained else "") + "-run"
        (out / (name + ".py")).write_bytes(raw);b.dump(out / (name + "-inverse.json"), proof)
        derived.append(dict(name=name, proof=proof, changed_functions=changes))
    import custody as actual_custody
    custody_body, custody_proof = actual_custody.derive()
    (out / "complete-original-custody-actual-entry.py").write_bytes(custody_body)
    b.dump(out / "complete-original-custody-actual-entry-inverse.json", custody_proof)
    derived.append(dict(name="complete-original-custody-actual-entry", proof=custody_proof))
    reference_body, reference_proof = derive.runner("original", reference_only=True)
    reference_changes = sorted(name for name, body in functions(reference_body).items()
                               if body != functions(original_run)[name])
    b.need(reference_changes == ["main", "profile"],
           "only the explicit pre-native reference-only stop and actual profile change")
    (out / "complete-original97-reference-only.py").write_bytes(reference_body)
    b.dump(out / "complete-original97-reference-only-inverse.json", reference_proof)
    derived.append(dict(name="complete-original97-reference-only", proof=reference_proof,
                        changed_functions=reference_changes, numerical_qualification_granted=False))
    controls = []
    for name, profile, fixture, expected_error in (
        ("original-125-keeps-expected4", "original", {}, "unassigned opcode remains rejected"),
        ("original-127-keeps-expected4", "original127", {}, "unassigned opcode remains rejected"),
        ("explicit-successor-completes-all13", "successor", {}, None),
        ("old125-status4-is-not-current-success", "successor", {"statuses": {125: 4, 127: 10}},
         "assigned convolution route preserves its exact malformed-request status"),
        ("old127-status4-is-not-current-success", "successor", {"statuses": {125: 1, 127: 4}},
         "assigned convolution route preserves its exact malformed-request status"),
        ("reserved-domain-still-strict", "successor", {"reserved_status": 0}, "signbit reserved word rejected"),
        ("stale-domain-still-strict", "successor", {"stale_status": 0}, "signbit stale public handle rejected"),
    ):
        gate, proof = derive.load(None, profile)
        observer = SyntheticObserver(**fixture);result = error = None
        try:result = gate.native.packet_controls(observer, {"spec": {}})
        except ValueError as caught:error = str(caught)
        b.need(error == expected_error, "exact synthetic boundary control: " + name)
        if result is not None:
            b.need(result["controls"] == 13 and observer.checks[-1]["actual"] == 13,
                   "all original packet recipes remain in the successor")
        controls.append(dict(name=name, outcome="PASS_SOURCE_CONTROL", expected_error=expected_error,
                             actual_error=error, complete_requests=observer.requests, complete_assertions=observer.checks,
                             result=result, native_executed=False))
    b.need(b.source_census() == before, "every full source remains unchanged")
    report = dict(schema="heptatorch.common2699.signbit97.source-preflight.v1",
        status="PASS_COMPLETE_SOURCE_INVERSES_AND_SYNTHETIC_PROTOCOL_CONTROLS_ONLY",
        source_sha256=b.SOURCE, native_sha256=b.IMAGE, actual_native_executed=False, Torch_executed=False,
        numerical_qualification_granted=False, whole_derivations=derived, context=b.CONTEXT_DERIVATION,
        complete_source_inputs=before, controls=controls,
        original_profile_import_executed=True,
        historical800_manifest_dependency=b.identity(manifest_raw),
        historical800_runtime_qualification_granted=False,
        future_actual_scope=dict(original_cases=97, successor_cases=97, native_children=213,
            original_expected4_failures_retained=[125,127], actual_current_statuses_still_unobserved=True))
    b.dump(out / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "actual_native_executed", "numerical_qualification_granted")}))


if __name__ == "__main__":
    main()
