"""Exact original800 to Bool2044 source relation; no runtime credit."""
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LINEAGE = {"bytes":1333210,"sha256":"1f8b15ee4f24e124b707242afbe2eaf1b92ab4b7f04674aebe09335646be8990","git_blob_sha1":"584973704b45edb7ee424d4847caa636962a8a01"}
BEFORE = {"bytes": 2664217, "sha256": "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c", "git_blob_sha1": "1263828eb4e0b614e995380fb894c18be3c9e4ff"}
AFTER = {"bytes": 6413558, "sha256": "7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a", "git_blob_sha1": "932e2c1da47df1707e1fc9b56612204fa9a395a7"}
FUNCTION = re.compile(rb"^(fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]* entry\([A-Za-z_][A-Za-z_0-9]*\)\n.*?^end\n)", re.M | re.S)
HEADER = re.compile(rb"fn [A-Za-z_][A-Za-z_0-9]*\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\([A-Za-z_][A-Za-z_0-9]*\)")
OWNER_INITIALIZERS = ["init_state", "state_header", "so_state_init", "so_state_header"]


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
                git_blob_sha1=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest())


def checked(path, expected, bind):
    raw = bind(Path(path), expected["sha256"])
    need(pin(raw) == {key: expected[key] for key in ("bytes", "sha256", "git_blob_sha1")},
         "complete frozen source identity: " + str(path))
    return raw


def functions(raw):
    matches = list(FUNCTION.finditer(raw))
    need(matches, "nonempty complete HIA function population")
    prefix = raw[:matches[0].start()]
    names = [m[2].decode("ascii") for m in matches]
    bodies = {m[2].decode("ascii"): m[1] for m in matches}
    need(len(bodies) == len(names) and prefix + b"".join(bodies[n] for n in names) == raw,
         "unique ordered bodies account for every aggregate byte")
    return prefix, names, bodies


def declaration(body):
    match = HEADER.fullmatch(body.split(b"\n", 1)[0])
    need(match is not None, "entire typed function declaration")
    parameters = match[1].split(b",") if match[1] else []
    need(all(re.fullmatch(rb"[A-Za-z_][A-Za-z_0-9]*:[A-Za-z_][A-Za-z_0-9]*", p) for p in parameters),
         "exact typed arguments")
    return dict(parameters=[p.split(b":")[1].decode() for p in parameters],
                results=match[2].decode().split(",") if match[2] else [],
                effects=sorted(match[3].decode().split(",")) if match[3] else [])


def verify(candidate, bind):
    """The complete legacy body is a source ancestor, never the executed image."""
    table = json.loads(checked(HERE / "source-lineage.json", LINEAGE, bind))
    old = checked(ROOT / "tools/current_runtime/source/runtime.hepta", BEFORE, bind)
    frozen_new = checked(ROOT / "tools/current_runtime/transpose_copy168_bool2044_v1/aggregate.hepta", AFTER, bind)
    need(candidate == frozen_new and pin(candidate) == AFTER, "same complete admitted successor source")
    old_prefix, old_order, old_bodies = functions(old)
    new_prefix, new_order, new_bodies = functions(candidate)
    need(table["schema"] == "heptatorch.successor2044.inherited800-source-lineage.v1"
         and table["before_order"] == old_order and table["after_order"] == new_order
         and len(old_order) == 800 and len(new_order) == 2044
         and set(old_order) <= set(new_order), "exact whole original and successor populations")
    need(table["before_prefix"] == pin(old_prefix) and table["after_prefix"] == pin(new_prefix),
         "entire source prefixes remain explicit")
    originals = table["original_functions"]
    need([row["name"] for row in originals] == old_order, "one row for every original body in order")
    unchanged, changed = [], []
    for row in originals:
        name = row["name"]
        a, b = old_bodies[name], new_bodies[name]
        need(row["before"] == pin(a) and row["after"] == pin(b)
             and row["declaration"] == declaration(a) == declaration(b),
             "whole original/new body and typed ABI: " + name)
        same = a == b
        need(type(row["unchanged"]) is bool and row["unchanged"] is same,
             "exact unchanged/changed distinction: " + name)
        (unchanged if same else changed).append(name)
    added = [n for n in new_order if n not in old_bodies]
    need([row["name"] for row in table["added_functions"]] == added, "complete actual added-body set/order")
    for row in table["added_functions"]:
        need(row["pin"] == pin(new_bodies[row["name"]])
             and row["declaration"] == declaration(new_bodies[row["name"]]), "entire added body and declaration")
    counts = dict(original=800, unchanged=725, changed=75, added=1244, removed=0)
    need(table["counts"] == counts and len(unchanged) == 725 and len(changed) == 75
         and len(added) == 1244, "complete explicit source delta")
    reconstructed_old = old_prefix + b"".join(
        new_bodies[n] if n in unchanged else old_bodies[n] for n in old_order)
    reconstructed_new = new_prefix + b"".join(
        old_bodies[n] if n in unchanged else new_bodies[n] for n in new_order)
    need(reconstructed_old == old and reconstructed_new == candidate,
         "entire byte-exact original inverse and successor forward composition")
    need(table["owner_initialization_bodies_unchanged"] == OWNER_INITIALIZERS
         and all(old_bodies[n] == new_bodies[n] for n in OWNER_INITIALIZERS),
         "complete original tensor/Owner initializer and header validators unchanged")
    result = dict(schema=table["schema"], status="PASS_SOURCE_RELATION_ONLY",
                  before=pin(old), after=pin(candidate), counts=counts,
                  complete_two_way_source_bytes=True, original_typed_declarations_equal=800,
                  unchanged_owner_initializers=OWNER_INITIALIZERS,
                  changed_original_functions=changed,
                  public_API_count_claimed=False, changed_body_semantics_proven=False,
                  old_numeric_qualification_transferred=False, native_executed=False)
    return result, new_bodies
