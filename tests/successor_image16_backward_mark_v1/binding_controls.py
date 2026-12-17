"""Full-source/custody rejection controls; no actual backward Owner is claimed."""
import argparse
import copy
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys

BINDING_SHA = "5da8ef1f2473eba537c6123f6a4166dc9de268d20da346cf64c1cc19944f3d14"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def derive(m, original_path, destination):
    basis = m.helpers()
    original = original_path.read_bytes()
    derived, edits = original, []
    for label, before, after in (
        ("source identity", "c436e21c45355891f8423f174a47e7c40fc8e1d6aef9a112043fac8787255d7a", m.SOURCE),
        ("native identity", "0799496559ffdfb051e34bc7a543db238b81d09c970a5cb4a8235151e0335b74", m.IMAGE),
        ("profile name", "wrapped-scalar07b-658", "current800-resource7-backward"),
        ("state tag", "HTVSHP02", "HTSINT02"),
        ("backing tag", "HTOVSHP2", "HTOSIN02"),
    ):
        before, after = before.encode(), after.encode()
        count = derived.count(before)
        assert count > 0
        derived = derived.replace(before, after, count)
        edits.append(dict(label=label, before_hex=before.hex(), after_hex=after.hex(), count=count))
    old, new = basis.definitions(original), basis.definitions(derived)
    changed = [name for name in old if old[name] != new[name]]
    proof = dict(original_path=str(original_path), original_sha256=sha(original), derived_path="owner_view05.py",
        derived_sha256=sha(derived), whole_byte_inverse_exact=True, edits=edits,
        changed_definitions=changed, unchanged_definitions={name:sha(raw) for name,raw in old.items() if name not in changed})
    destination.mkdir(parents=True)
    (destination / "owner_view05.py").write_bytes(derived)
    (destination / "derivation.json").write_bytes(encode(proof))
    return original, derived, proof


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("binding", "actual", "canonical", "output"):
        p.add_argument("--" + name, required=True, type=Path)
    a = p.parse_args()
    assert sha(a.binding.read_bytes()) == BINDING_SHA
    a.output.mkdir(parents=True, exist_ok=False)
    m = load(a.binding, "backward_custody_controls_original_binding")
    basis = m.helpers()
    bind = lambda path: Path(path).read_bytes()
    before = m.source_census(bind, basis)
    actual, canonical = a.actual.read_bytes(), a.canonical.read_bytes()
    negatives, positives = [], []

    def reject(label, action, contains=None):
        try:
            action()
        except (ValueError, AssertionError, KeyError, TypeError, OSError, EOFError) as error:
            message = repr(error) + " :: " + str(error)
            assert contains is None or contains in message, (label, contains, message)
            row = dict(name=label, rejected=True, error=message)
            negatives.append(row)
            return row
        raise AssertionError("invalid source/custody accepted: " + label)

    for original_mode in (0o600, 0o644):
        for derived_mode in (0o600, 0o644):
            label = "%04o-%04o" % (original_mode, derived_mode)
            case = a.output / label
            repository = case / "repository"
            for relative in before:
                source, target = m.ROOT / relative, repository / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(source, target)
            checker = load(repository / m.PREFIX / a.binding.name, "backward_custody_controls_" + label)
            original_path = repository / checker.OWNER_RELATIVE
            original_path.chmod(original_mode)
            original, derived, proof = derive(checker, original_path, case / "derived")
            (case / "derived/owner_view05.py").chmod(derived_mode)
            inverse = checker.owner_inverse(original, derived, proof, checker.helpers())
            owner = checker.load_module(case / "derived/owner_view05.py", derived, "backward_empty_original_Owner_" + label)
            snapshot = owner.decode_owner(b"", 0)
            verification = owner.verify_snapshot(snapshot)
            assert snapshot['length'] == 0 and verification['live_nodes'] == 0
            positives.append(dict(name="complete original empty Owner and whole source inverse " + label,
                complete_original_owner_inverse=inverse, complete_original_empty_snapshot=snapshot,
                complete_original_verification=verification, original_mode=original_mode, derived_mode=derived_mode,
                synthetic_empty_Owner=True, actual_backward_geometry_qualification=False))
            calls = []
            original_loader = checker.load_module

            def observing_loader(path, raw, name):
                result = original_loader(path, raw, name)
                if path.name == "derived-owner.py":
                    for function_name in ("decode_owner", "verify_snapshot"):
                        function = getattr(result, function_name)
                        def observe(*args, _function=function, _name=function_name, **kwargs):
                            value = _function(*args, **kwargs)
                            calls.append(dict(function=_name, complete_original_body_executed=True,
                                              full_return_sha256=sha(encode(value))))
                            return value
                        setattr(result, function_name, observe)
                if path.name == "resource_backward_mark_domain.py":
                    prove = result.prove
                    def observe_prove(*args, **kwargs):
                        value = prove(*args, **kwargs)
                        packed = gzip.compress(encode(value), compresslevel=1, mtime=0)
                        (case / "complete-static-proof.json.gz").write_bytes(packed)
                        calls.append(dict(function="prove", complete_original_body_executed=True,
                                          full_return_sha256=sha(encode(value))))
                        return value
                    result.prove = observe_prove
                return result

            # These observers call the whole original functions with the same
            # arguments and return the exact result. No predicate is replaced.
            checker.load_module = observing_loader
            geometry, arguments = {}, dict(x=0, y=0, seed=0, count=65536)
            rejection = reject("empty Owner must fail actual backward graph " + label, lambda:
                checker.capture(repository, case / "expected-failed-capture", actual, canonical,
                    (repository / checker.OBLIGATIONS_RELATIVE).read_bytes(),
                    (repository / checker.FIXTURE_RELATIVE).read_bytes(), b"", geometry, arguments, bind,
                    original_owner_derivation=proof, owner_directory=case / "derived"),
                "whole raw Owner equals the fully decoded original snapshot")
            assert [r['function'] for r in calls] == ['decode_owner','verify_snapshot','prove']
            directory = case / "expected-failed-capture"
            header = json.loads((directory / "source.json").read_bytes())
            assert header['original_owner_source']['mode'] == original_mode
            assert header['original_derived_owner_source']['mode'] == derived_mode
            assert (directory / "repository" / checker.OWNER_RELATIVE).stat().st_mode & 0o777 == original_mode
            assert (directory / "owner/derived-owner.py").stat().st_mode & 0o777 == derived_mode
            assert not (directory / "manifest.json").exists() and not (directory / "complete-computation.json.gz").exists()
            positives.append(dict(name="all mode-preserved custody and original checks reach graph rejection " + label,
                source_file_count=len(header['source_before']), before=header['source_before'], after=header['source_after'],
                original_calls=calls, rejection=rejection, complete_capture_or_readback_PASS=False))

            changed = copy.deepcopy(header)
            changed['original_derived_owner_source']['mode'] = 0o644 if derived_mode == 0o600 else 0o600
            reject("internal original-derived mode provenance cannot be relabelled " + label,
                   lambda: checker.evaluate(directory, bind, changed), "all original Owner source identities")
            preserved_original = directory / "repository" / checker.OWNER_RELATIVE
            preserved_original.chmod(0o644 if original_mode == 0o600 else 0o600)
            reject("copied original source mode cannot be changed " + label,
                   lambda: checker.evaluate(directory, bind, header), "all copied original/producer bytes and actual modes")
            preserved_original.chmod(original_mode)
            (case / "actual-controls.json").write_bytes(encode(dict(calls=calls, header=header, expected_graph_rejection=rejection)))
            checker.load_module = original_loader

            if label == "0600-0600":
                for test, altered, altered_proof in (
                    ("one complete original verifier predicate edited", derived.replace(b'def verify_snapshot(snapshot):',
                        b'def verify_snapshot(snapshot):\n    return {}',1), copy.deepcopy(proof)),
                    ("backward observer profile replaced by another resource profile", derived.replace(
                        b'current800-resource7-backward',b'current800-resource7-r4'), copy.deepcopy(proof)),
                    ("an original unchanged definition dropped from provenance", derived,
                        dict(proof, unchanged_definitions={k:v for k,v in proof['unchanged_definitions'].items() if k != 'verify_snapshot'})),
                    ("whole inverse truth replaced by integer", derived, dict(proof, whole_byte_inverse_exact=1)),
                    ("one original identity substitution count changed", derived, copy.deepcopy(proof)),
                ):
                    if test == "one original identity substitution count changed":
                        altered_proof['edits'][0]['count'] += 1
                    if altered != derived:
                        altered_proof['derived_sha256'] = sha(altered)
                    reject(test, lambda raw=altered, pv=altered_proof: checker.owner_inverse(original, raw, pv, checker.helpers()))

                reject("capture destination inside bound repository rejected before creation", lambda:
                    checker.capture(repository, repository / "forbidden-evidence", actual, canonical,
                        (repository / checker.OBLIGATIONS_RELATIVE).read_bytes(),
                        (repository / checker.FIXTURE_RELATIVE).read_bytes(), b"", geometry, arguments, bind,
                        original_owner_derivation=proof, owner_directory=case / "derived"), "evidence never enters")
                assert not (repository / "forbidden-evidence").exists()
                reject("original empty Owner is not a full successful capture", lambda:
                    checker.readback(directory, bind), "manifest.json")
                compressed = directory / "owner/raw.owner.gz"
                original_gzip = compressed.read_bytes()
                compressed.write_bytes(original_gzip[:-1])
                reject("truncated complete raw Owner gzip rejected", lambda:
                    checker.evaluate(directory, bind, header))
                compressed.write_bytes(original_gzip)
    after = m.source_census(bind, basis)
    assert before == after
    report = dict(schema="heptatorch.original-backward-owner-binding-source-custody-controls.v1",
        status="PASS_SOURCE_INVERSE_MODE_COPY_AND_FAIL_CLOSED_SYNTHETIC_CONTROLS",
        positive_count=len(positives), negative_count=len(negatives), positives=positives, negatives=negatives,
        actual_backward_Owner_available=False, full_capture_positive_pending_actual_backward=True,
        full_independent_readback_positive_pending_actual_backward=True,
        original_cases=0, native_processes=0, Torch_processes=0,
        complete_original7_qualification=False, input_source_before=before, input_source_after=after)
    (a.output / "report.json").write_bytes(encode(report))
    print(json.dumps({k:report[k] for k in ('status','positive_count','negative_count','original_cases','native_processes')},sort_keys=True))


if __name__ == '__main__':
    main()
