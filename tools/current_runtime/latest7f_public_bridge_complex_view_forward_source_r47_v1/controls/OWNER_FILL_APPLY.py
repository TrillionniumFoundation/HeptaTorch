"""Exact HIA function replacement for an explicitly bound 7f855 composition."""
import hashlib
import re

def pin(text):
    raw = text.encode()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def apply(units, spec):
    assert spec["schema"] == "heptatorch.real344.live-owner-half-admission.patch.v1"
    assert not spec["imports"] and not spec["relocations"] and not spec["new_functions"]
    assert len(spec["functions"]) == 1
    row = spec["functions"][0]
    assert row["name"] == "native_half_cast_fill_audit_r47_v1"
    before, after = row["whole_before"], row["whole_after"]
    assert row["before"] == pin(before) == dict(bytes=5886, sha256="8de6843f0af2ca8c7ac09f902a7c575cefdd6cb987d5512f81ccfc7c57ec7853")
    assert row["after"] == pin(after) == dict(bytes=5782, sha256="3e0f0834f5e279be6d7132d996cf35bdd78769e67c9132d089cec8b93f9efb3e")
    assert spec["expected_parent_index"] == dict(bytes=37315, sha256="7f8557622802f924098f5339b9ac6d6c0826083cea0bd9c01609ea8f8beae238")
    owner = row["owner"]
    assert owner == "tools/current_runtime/source/units/scan3920v1_11.hepta"
    original = units[owner]
    header = r"(?m)^fn " + re.escape(row["name"]) + r"\("
    assert len(re.findall(header, original)) == 1
    assert original.count(before) == 1 and original.count(after) == 0
    updated = original.replace(before, after, 1)
    assert updated.count(after) == 1
    assert updated.replace(after, before, 1) == original
    result = dict(units)
    result[owner] = updated
    assert result.keys() == units.keys()
    assert all(result[name] == text for name, text in units.items() if name != owner)
    return result, dict(schema="heptatorch.real344.live-owner-half-admission.apply.v1",
                        owner=owner, before=pin(original), after=pin(updated),
                        function_before=row["before"], function_after=row["after"],
                        whole_owner_inverse_exact=True, other_units_byte_identical=True)
