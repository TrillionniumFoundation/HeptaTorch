"""Keep the original probe body and copy its byte-identical native getr locally."""
import ast
import hashlib
import json
from pathlib import Path
import re

ORIGINAL_PROBE = "d9fe0187c86792d8ddfbbd1c85d5916ce8c88eb46e9698bc8760ea4d4bf66111"
DERIVED_PROBE = "07025161c3d37991452a4a98c8f4ffa5692d1945e7fd70d1d09ca14115cfc6ea"
GETR = "7e4863c2e35534f8ab804488135ced2541b1798e3332ef3e10568cbf000b350a"
RUNTIME = "5d582fd8071689102005a5e6bf3da3d7c0f80538e23956238986bacf8d937379"
RNG03 = "7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"
DECL = b"fn getr(s:readbuf,at:u64) -> (u64) effects(read,write,trap) external()\n"
NEXT_DECL = b"fn cg_putw(o:mutbuf,at:u64,value:u64) -> (u64) effects(read,write,trap) external()\n"
FN = re.compile(rb"^fn (\w+)\([^\n]* entry\(\w+\)\n[\s\S]*?^end\n", re.M)
BASIS = "probe-local-basis/"
PROOF = "probe-local-source-inverse.json"
CHANGED = ("run.py", "probe.hia", "adaptation.json")
ORIGINAL_RUN_LINE = "        elif name=='probe.hia':restored=re.sub(rb'\\bcg_putw\\b',b'putw',raw)\n"

def need(ok, why):
    if not ok:
        raise ValueError("original Generator probe localization: " + why)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def identity(raw):
    return dict(bytes=len(raw), sha256=sha(raw))

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()

def definitions(raw):
    matches = list(FN.finditer(raw))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches), "complete unique definitions")
    return result

def original_getr(runtime, units):
    need(sha(runtime) == RUNTIME and len(definitions(runtime)) == 3950
         and len(units) == 42, "whole actual application source and all42 units")
    body = definitions(runtime)["getr"]
    need(identity(body) == dict(bytes=758, sha256=GETR)
         and b'"function":' not in body, "entire original getr with no dependent calls")
    owners = [(entry["name"], raw, parsed) for entry, raw, parsed in units
              if "getr" in definitions(raw)]
    expected_owners = {"rng03": RNG03,
        "f32_f64_fill_joint_partition_r40_v1_extra_1":
        "21a326b247b8420595e255f086e789e8b37ec5b5798a4ef49e946dfc76bf8e9e"}
    need(len(owners) == 2 and {name: sha(raw) for name, raw, parsed in owners} == expected_owners
         and all(definitions(raw)["getr"] == body for name, raw, parsed in owners)
         and [name for name, raw, parsed in owners if "getr" in parsed["exports"]] ==
             ["f32_f64_fill_joint_partition_r40_v1_extra_1"],
         "complete global callee and existing byte-identical private definition")
    return body

def derive_probe(original, getr):
    need(sha(original) == ORIGINAL_PROBE and len(original) == 2659,
         "entire original renamed qualification probe")
    need(sha(getr) == GETR and len(getr) == 758
         and b'"function":' not in getr, "same complete zero-callee getr")
    need(original.count(DECL) == 1 and original.count(NEXT_DECL) == 1
         and original.count(b'{"function":"getr"}') == 4,
         "one exact external declaration and four unchanged call sites")
    need(getr.splitlines()[0] ==
         b"fn getr(v0:readbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)",
         "complete original parameter, result, and effect ABI")
    before = definitions(original)
    need(list(before) == ["probe"] and original.splitlines()[1] == b"exports(probe)",
         "original sole exported probe definition")
    result = original.replace(DECL, b"", 1) + getr
    after = definitions(result)
    need(list(after) == ["probe", "getr"] and after["probe"] == before["probe"]
         and after["getr"] == getr and result.splitlines()[1] == b"exports(probe)",
         "whole original probe body and exact nonexported callee")
    inverse = result[:-len(getr)].replace(NEXT_DECL, DECL + NEXT_DECL, 1)
    need(inverse == original and sha(result) == DERIVED_PROBE and len(result) == 3346,
         "complete source inverse and fixed derived source")
    return result

def restore_probe(candidate, getr):
    need(sha(candidate) == DERIVED_PROBE and candidate.endswith(getr)
         and sha(getr) == GETR and len(getr) == 758, "whole executed probe and local callee")
    prefix = candidate[:-len(getr)]
    need(DECL not in prefix and prefix.count(NEXT_DECL) == 1, "exact inverse declaration anchor")
    original = prefix.replace(NEXT_DECL, DECL + NEXT_DECL, 1)
    need(derive_probe(original, getr) == candidate, "entire original probe round trip")
    return original

def function_source(raw, name):
    rows = [x for x in ast.parse(raw).body if isinstance(x, ast.FunctionDef) and x.name == name]
    need(len(rows) == 1, "one complete original Python function")
    lines = raw.decode().splitlines(keepends=True)
    return "".join(lines[rows[0].lineno - 1:rows[0].end_lineno])

def source_edits(before, after, replacements):
    text = before.decode()
    for row in replacements:
        need(row["count"] == 1 and text.count(row["before"]) == 1, "one complete source anchor")
        text = text.replace(row["before"], row["after"], 1)
    need(text.encode() == after, "entire source forward")
    for row in reversed(replacements):
        need(text.count(row["after"]) == 1, "one complete source inverse anchor")
        text = text.replace(row["after"], row["before"], 1)
    need(text.encode() == before, "every original source byte restored")
    return dict(original=identity(before), derived=identity(after),
                replacements=replacements, whole_file_inverse_exact=True)

def portable(files, modes, manifest, runtime, units):
    need(manifest["schema"] == "heptatorch.generator3950-original-qualification-source.v1"
         and manifest["original_cases_and_controls_unchanged"] is True,
         "same already admitted actual3950 package")
    need(set(files) == set(modes) and manifest["files"] ==
         {name: dict(**identity(raw), mode=modes[name]) for name, raw in sorted(files.items())},
         "every complete predecessor file and mode")
    need(PROOF not in files and "probe_local.py" not in files
         and not any(name.startswith(BASIS) for name in files), "fresh localization overlay")
    result, result_modes, changes = dict(files), dict(modes), {}
    helper = Path(__file__).resolve().read_bytes()
    helper_sha = sha(helper)
    getr = original_getr(runtime, units)
    result["probe.hia"] = derive_probe(files["probe.hia"], getr)
    changes["probe.hia"] = source_edits(files["probe.hia"], result["probe.hia"], [
        dict(before=files["probe.hia"].decode(), after=result["probe.hia"].decode(), count=1)])
    need(re.sub(rb"\bcg_putw\b", b"putw", restore_probe(result["probe.hia"], getr))
         == files["frozen/probe.hia"], "complete earliest frozen original probe retained")
    before_function = function_source(files["run.py"], "package")
    need(before_function.count(ORIGINAL_RUN_LINE) == 1, "exact original probe inverse branch")
    replacement = "        elif name=='probe.hia':\n            local_path=HERE/'probe_local.py'\n            local_raw=inputs.bind(local_path,LOCAL_SHA_VALUE)\n            local_reader=loaded_module(local_path,local_raw,'generator131_complete_probe_source_inverse')\n            local_getr=inputs.bind(HERE/'probe-local-getr.hepta',GETR_SHA_VALUE)\n            restored=re.sub(rb'\\bcg_putw\\b',b'putw',local_reader.restore_probe(raw,local_getr))\n"
    replacement = replacement.replace("LOCAL_SHA_VALUE", repr(helper_sha)).replace("GETR_SHA_VALUE", repr(GETR))
    after_function = before_function.replace(ORIGINAL_RUN_LINE, replacement, 1)
    result["run.py"] = files["run.py"].replace(before_function.encode(), after_function.encode(), 1)
    changes["run.py"] = source_edits(files["run.py"], result["run.py"], [
        dict(before=before_function, after=after_function, count=1)])
    bodies = lambda raw: {n.name: ast.dump(n, include_attributes=False)
        for n in ast.parse(raw).body if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    old_bodies, new_bodies = bodies(files["run.py"]), bodies(result["run.py"])
    need(old_bodies.keys() == new_bodies.keys()
         and [n for n in old_bodies if old_bodies[n] != new_bodies[n]] == ["package"],
         "all original case, runtime, observer and deadline functions unchanged")
    adaptation = json.loads(files["adaptation.json"])
    entry = adaptation["files"]["probe.hia"]
    need(entry["derived_sha256"] == ORIGINAL_PROBE,
         "same fully inverted original probe adaptation")
    entry["derived_sha256"] = DERIVED_PROBE
    entry["probe_local_getr_inverse"] = dict(original_probe_sha256=ORIGINAL_PROBE,
        actual_getr_sha256=GETR, actual_source_sha256=RUNTIME,
        actual_global_unit_sha256='21a326b247b8420595e255f086e789e8b37ec5b5798a4ef49e946dfc76bf8e9e',
        existing_private_unit_sha256=RNG03,
        original_probe_body_byte_identical=True, entire_original_probe_restored=True,
        application_objects_or_limits_changed=False)
    result["adaptation.json"] = encoded(adaptation)
    changes["adaptation.json"] = source_edits(files["adaptation.json"], result["adaptation.json"], [
        dict(before=files["adaptation.json"].decode(), after=result["adaptation.json"].decode(), count=1)])
    for name in CHANGED:
        result[BASIS + name] = files[name]
        result_modes[BASIS + name] = modes[name]
    parent = encoded(manifest)
    result[BASIS + "package-manifest.json"] = parent
    result_modes[BASIS + "package-manifest.json"] = 0o644
    result["probe_local.py"], result_modes["probe_local.py"] = helper, 0o644
    result["probe-local-getr.hepta"], result_modes["probe-local-getr.hepta"] = getr, 0o644
    proof = dict(schema="heptatorch.generator131.probe-local-source-inverse.r40.v1",
        predecessor_manifest=identity(parent), changes=changes,
        helper=identity(helper), actual_getr=identity(getr),
        actual_aggregate_sha256=RUNTIME,
        actual_global_unit_sha256='21a326b247b8420595e255f086e789e8b37ec5b5798a4ef49e946dfc76bf8e9e',
        existing_private_unit_sha256=RNG03,
        original_probe=identity(files["probe.hia"]), derived_probe=identity(result["probe.hia"]),
        whole_original_probe_body_byte_identical=True,
        entire_original_getr_body_and_abi_byte_identical=True,
        original_exports_unchanged=["probe"], local_definition_not_exported=True,
        original_all42_application_objects_unchanged=True, all14_limits_unchanged=True,
        original_case_bodies_comparisons_and_refusals_unchanged=True,
        complete_source_inverse_exact=True, native_executed=False,
        original131_qualification_transferred=False)
    result[PROOF], result_modes[PROOF] = encoded(proof), 0o644
    new_manifest = dict(manifest, probe_local_source_inverse_sha256=sha(result[PROOF]),
        files={name: dict(**identity(raw), mode=result_modes[name])
               for name, raw in sorted(result.items())})
    expected_added = {BASIS + name for name in CHANGED} | {
        BASIS + "package-manifest.json", "probe_local.py", "probe-local-getr.hepta", PROOF}
    need(set(result) - set(files) == expected_added, "only complete predecessors and proof helpers added")
    return result, result_modes, new_manifest

def restore_portable(files, modes, manifest, runtime, units):
    need(set(files) == set(modes) and manifest["files"] ==
         {name: dict(**identity(raw), mode=modes[name]) for name, raw in sorted(files.items())},
         "every complete resulting file and mode")
    proof = json.loads(files[PROOF])
    need(sha(files[PROOF]) == manifest["probe_local_source_inverse_sha256"]
         and set(proof["changes"]) == set(CHANGED), "entire explicit localization proof")
    parent_raw = files[BASIS + "package-manifest.json"]
    need(identity(parent_raw) == proof["predecessor_manifest"], "whole predecessor manifest")
    parent = json.loads(parent_raw)
    original = {name: files[BASIS + name] if name in CHANGED else files[name]
                for name in parent["files"]}
    original_modes = {name: row["mode"] for name, row in parent["files"].items()}
    for name in CHANGED:
        change = proof["changes"][name]
        need(identity(original[name]) == change["original"]
             and identity(files[name]) == change["derived"], "complete before and after")
        inverse = files[name].decode()
        for row in reversed(change["replacements"]):
            need(row["count"] == 1 and inverse.count(row["after"]) == 1, "one complete inverse edit")
            inverse = inverse.replace(row["after"], row["before"], 1)
        need(inverse.encode() == original[name], "every original file byte recovered")
    need((files, modes, manifest) == portable(original, original_modes, parent, runtime, units),
         "independent complete forward reconstruction")
    return original, original_modes, parent
