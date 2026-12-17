#!/usr/bin/env python3
"""Explicitly derive constructor admission while retaining the original reader."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
EDITS = (
    ("scope",
     "All27 original constructor/helper/ViewInfo bodies remain byte-identical to the\nphysically recovered canonical800 source. The original three reverse edits are\nexecuted by an explicitly derived, physically bound source-only entry.",
     "Twenty-four complete constructor/helper bodies remain byte-identical to the\nrecovered canonical800 source. Three changed bodies have an explicit original35\nsource-domain proof. The original three reverse edits still execute unchanged\non recovered canonical800 bytes before actual constructor pins are returned."),
    ("actual-source-domain",
     "    selected = helper.semantic_domain(actual, historical, published_pins,\n                                      constructor_names, published, data)\n",
     "    domain_path = HERE / \"constructor_domain.py\"\n"
     "    domain = load(domain_path, inputs.bind(domain_path), \"successor_actual_constructor_domain\")\n"
     "    pins_path = HERE / \"constructor-domain-pins.json\"\n"
     "    inputs.bind(pins_path, domain.PINS_SHA)\n"
     "    partition_path = repository / \"tools/current_runtime/successor_image16_v1/fe_partition.py\"\n"
     "    guard_path = repository / \"tools/current_runtime/successor_image16_v1/bounded_guard.py\"\n"
     "    inputs.bind(partition_path, domain.PARTITION_SHA)\n"
     "    inputs.bind(guard_path, \"573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6\")\n"
     "    selected, actual_domain = domain.semantic_domain(\n"
     "        actual, historical, published_pins, constructor_names, published, data,\n"
     "        pins_path=pins_path, partition_path=partition_path, guard_path=guard_path)\n"),
    ("historical-proof-return-remains-historical",
     "         and pins == {name:sha(actual[name]) for name in constructor_names},\n"
     "         \"all three complete source inverses yield the actual successor constructor pins\")\n",
     "         and pins == {name:sha(historical[name]) for name in constructor_names},\n"
     "         \"all three unchanged source inverses yield the recovered canonical constructor pins\")\n"
     "    historical_constructor_pins = dict(pins)\n"
     "    pins = {name:selected[name] for name in constructor_names}\n"
     "    need(pins == {name:sha(actual[name]) for name in constructor_names},\n"
     "         \"actual constructor pins follow the explicit complete source-domain proof\")\n"),
    ("separate-actual-and-historical-evidence",
     "        complete_actual_source_inverse=inverse, unchanged_actual_and_recovered_body_sha256=selected,\n",
     "        complete_actual_source_inverse=inverse,\n"
     "        unchanged_actual_and_recovered_body_sha256={name:selected[name] for name in selected\n"
     "                                                   if name not in domain.CHANGED},\n"
     "        actual_selected_function_pins=selected,\n"
     "        historical_selected_function_pins={name:sha(historical[name]) for name in selected},\n"
     "        historical_constructor_pins=historical_constructor_pins,\n"
     "        actual_constructor_domain=actual_domain,\n"),
)


def main():
    sha = lambda b: hashlib.sha256(b).hexdigest()
    original = (HERE / "basis-constructor.py").read_bytes()
    # The supplied parent is the entire already-published successor source gate.
    assert len(original) == 9279
    assert hashlib.sha1(b"blob " + str(len(original)).encode() + b"\0" + original).hexdigest() == "3a171f685d08db3362dee45d585c0d0090a1a011"
    current = original
    sites = []
    for label, before, after in EDITS:
        a, b = before.encode(), after.encode()
        assert current.count(a) == 1 and b not in current, label
        at = current.index(a)
        sites.append(dict(label=label, at=at, before=before, after=after,
                          complete_before_sha256=sha(current)))
        current = current[:at] + b + current[at + len(a):]
        sites[-1]["complete_after_sha256"] = sha(current)
    reverse = current
    for row in reversed(sites):
        a, b, at = row["before"].encode(), row["after"].encode(), row["at"]
        assert sha(reverse) == row["complete_after_sha256"] and reverse[at:at+len(b)] == b
        reverse = reverse[:at] + a + reverse[at + len(b):]
        assert sha(reverse) == row["complete_before_sha256"]
    assert reverse == original
    def functions(raw):
        return {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(raw).body
                if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    old, new = functions(original), functions(current)
    assert old.keys() == new.keys()
    assert [n for n in old if old[n] != new[n]] == ["checked_transition"]
    compile(current, str(HERE / "constructor.py"), "exec", dont_inherit=True, optimize=0)
    with (HERE / "constructor.py").open("xb") as f:
        f.write(current)
    proof = dict(schema="heptatorch.actual2831.constructor-admission-whole-inverse.v1",
                 original_bytes=len(original), original_sha256=sha(original),
                 derived_bytes=len(current), derived_sha256=sha(current),
                 edits=sites, complete_original_bytes_recovered=True,
                 changed_functions=["checked_transition"],
                 original_three_reverse_edits_and_source_reader_unchanged=True,
                 original_native_build_and_source_binding_unchanged=True,
                 historical_return_pins_and_actual_return_pins_kept_distinct=True,
                 numerical_qualification_transferred=False)
    with (HERE / "constructor-admission-inverse.json").open("x") as f:
        f.write(json.dumps(proof, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status="PASS_CONSTRUCTOR_ADMISSION_WHOLE_BYTE_INVERSE",
                          derived_sha256=sha(current), bytes=len(current)), sort_keys=True))


if __name__ == "__main__":
    main()
