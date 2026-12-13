#!/usr/bin/env python3
"""Consume every original F64 refusal/view/OOM frame and complete Owner."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


class Retained:
    def __init__(self, session, wire, observer):
        self.recorded = session
        self.wire = SimpleNamespace(Payload=wire.Payload, reference=wire.ref)
        self.observer = observer
        self.session = self

    @property
    def frames(self):
        return self.recorded.at

    def call(self, commands, *, label, error=0):
        return self.recorded.call(commands, label, error)

    def owner(self, label):
        row, raw = self.recorded.owner(label)
        return dict(bytes=raw, pointer=row["pointer"], length=row["length"], live=row["live"])


def verify(execution, build_report):
    report = json.loads((execution / "report.json").read_bytes())
    inputs = json.loads((execution / "inputs.json").read_bytes())
    need(report["status"] == "PASS_FLOAT_UNARY_PROTOCOL_VIEW_AND_RESOURCE_CONTROLS"
         and report["native_executed"] is True and report["torch_executed"] is False
         and report["full_pytorch_rewrite_complete"] is False
         and report["resource_recovery_is_same_request"] is False, "literal scoped claims")
    for relative, digest in inputs["sources"].items():
        need(sha((REPO / relative).read_bytes()) == digest, "complete original checker source " + relative)
    binder = module(HERE / "build_binding.py", "f64_control_replay_build")
    bound = binder.bind_build(build_report, build_report.parent / "heptatorch")
    need(report["build"] == inputs["build"], "original selected build")
    for key in bound:
        if key != "report_path":
            need(bound[key] == inputs["build"][key], "complete source/tool/object/image binding")
    checker = module(HERE / "controls.py", "f64_control_original_predicates")
    checker.s.pin_helpers()
    wire = module(HERE.parent / "rankn_shape_views/native_replay.py", "f64_control_independent_wire")
    observer = module(HERE.parent / "rankn_views/observer.py", "f64_control_physical_owner")
    storage = module(HERE.parent / "rankn_views/owner_cas.py", "f64_control_owner_archive")
    cas = storage.Reader(execution / "owner-cas")
    need(len(report["sessions"]) == 2, "one controls child and one resource child")
    counts = []
    for index, name in enumerate(("controls", "resources")):
        session = wire.Session(execution / name, bound, cas, observer, report["sessions"][index])
        run = Retained(session, wire, observer)
        run.call([], label="initialize")
        if name == "controls":
            need(checker.refusals(run) == report["refusal_transactions"] == 76, "all complete refusals")
            need(checker.constructor_boundaries(run) == report["constructor_domain_refusals"] == 6
                 and report["open_constructor_boundaries"] == list(checker.scope.CONSTRUCTION_BOUNDARIES), "all six open constructor boundaries")
            need(checker.retained_views(run) == report["retained_view_unary_calls"] == 30, "all retained-view calls")
        else:
            limits = (execution / name / "child-limits.txt").read_bytes()
            need(sha(limits) == report["resource_limits_sha256"], "complete actual limits identity")
            line = next(row for row in limits.decode().splitlines() if row.startswith("Max address space"))
            need(line.split()[-3:-1] == [str(56 << 20)] * 2, "original 56MiB soft/hard limit")
            need(checker.allocation_failure(run) == report["real_oom_refusals"] == 6
                 and report["small_recovery_unary_calls"] == 6, "three actual OOM and recovery arithmetic calls")
        session.finish()
        counts.append(dict(frames=session.at, owners=session.owner_at, rollback_bytes=session.rollback_bytes))
    need({p.stem for p in (execution / "owner-cas/owners").iterdir()} == cas.used_owners
         and {p.stem for p in (execution / "owner-cas/blocks").iterdir()} == cas.used_blocks,
         "every complete Owner and compressed block consumed")
    return dict(status="PASS_FLOAT_UNARY_CONTROLS_COMPLETE_PHYSICAL_REPLAY", refusal_transactions=76, constructor_domain_refusals=6,
                open_constructor_boundaries=list(checker.scope.CONSTRUCTION_BOUNDARIES),
                retained_view_unary_calls=30, real_oom_refusals=6, small_recovery_unary_calls=6,
                resource_recovery_is_same_request=False, all_original_frames_and_owners_consumed=True,
                sessions=counts, build=bound, report_sha256=sha((execution / "report.json").read_bytes()),
                semantic_checker_shared_with_native_controller=True, native_executed=False,
                torch_executed=False, full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("execution", "build-report", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and not args.output.exists(), "assertions and fresh output required")
    result = verify(args.execution.resolve(), args.build_report.resolve())
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
