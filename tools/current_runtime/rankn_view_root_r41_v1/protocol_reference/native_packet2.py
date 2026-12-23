#!/usr/bin/env python3
"""Two explicit successors of the original Half/BF16 direct-view refusals.

The original negative controller is retained. This supplementary gate binds the
unchanged requests, independent Torch observations, all84 descriptors, all8 live
owner inventories, public revocation, and complete recorded transport replay.
It does not admit the default source profile or reinterpret old failures.
"""
import argparse
import hashlib
import importlib
import json
from pathlib import Path
import stat
import struct
import sys
import traceback
import types

IMAGE = "d50f69524d9217e791082347bc155174f070a09e04dd69a1806aa95f8b79017a"
SOURCE = "9895a14325a580929cc72416e346b2d9899af3a06f5003c170bc2cce1beb8324"
REFERENCE = "113009309f6ffa75138376709f9886587f27d5c351864afa18952b5027df131c"
INDEX = "7fddc1f64fda395978a835b120300a995fc75a39727b9974ffa69047addb0e28"
ORIGINAL = {
    "tests/f64_view/native.py": "8c2c49b9c12369e4cddfce12feb7ec9a0525208c9a9421174e0be831572ee0cb",
    "tests/numeric_predicates/native.py": "c0e9d1ba6f0dac5499f091333611a5bea0fb6f4a25e74faa39f35486fd404d2d",
    "tests/half_logical/native.py": "9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f",
    "tests/f64_half_controls/native.py": "6076b895a3d2dda2c47cc17339db63bb05a664e65df993e26c92024706255bf9",
}
FIELDS = ("dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
          "storage_offset", "version", "requires_grad", "is_leaf", "is_view",
          "history_present", "retains_grad")


def need(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def physical(path):
    s = path.lstat()
    need(stat.S_ISREG(s.st_mode) and s.st_nlink == 1, "regular single-link input")
    return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_uid, s.st_gid,
            s.st_size, s.st_mtime_ns, s.st_ctime_ns]


class Inputs:
    def __init__(self):
        self.rows = {}

    def bind(self, path, expected=None):
        path = Path(path).absolute()
        before = physical(path)
        raw = path.read_bytes()
        need(before == physical(path), "input identity through read")
        need(expected is None or sha(raw) == expected, "fixed input SHA: " + str(path))
        row = dict(bytes=len(raw), sha256=sha(raw), physical9=before)
        if str(path) in self.rows:
            need(self.rows[str(path)] == row, "input unchanged on repeat read")
        self.rows[str(path)] = row
        return raw

    def recheck(self):
        for spelling, row in list(self.rows.items()):
            self.bind(Path(spelling), row["sha256"])


def project(observation):
    # Only lossless representation conversion; numerical bytes come from Torch.
    return dict({k: observation[k] for k in FIELDS},
                logical=bytes.fromhex(observation["logical_hex"]),
                storage=bytes.fromhex(observation["storage_hex"]))


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    path.write_bytes(raw)
    return dict(bytes=len(raw), sha256=sha(raw))


def original_modules(consumer, inputs):
    for relative, expected in ORIGINAL.items():
        inputs.bind(consumer / relative, expected)
    sys.path.insert(0, str(consumer / "tests"))
    native = importlib.import_module("f64_view.native")
    support = importlib.import_module("f64_half_controls.native")
    need(Path(native.__file__).resolve() == consumer / "tests/f64_view/native.py",
         "actual original observer module")
    for module in list(sys.modules.values()):
        spelling = getattr(module, "__file__", None)
        if not spelling:
            continue
        path = Path(spelling).absolute()
        if path.is_file() and path.is_relative_to(consumer) and path.suffix == ".py":
            inputs.bind(path)
    return native, support


def execute_case(binary, output, row, wire, inputs, native, support, replay=False):
    saved = dict(name=row["id"], status="FAIL")
    session = observer = None
    live = []
    generator = rng = None
    try:
        session = (native.Replay if replay else native.Live)(
            binary, wire, output / row["id"], inputs.bind)
        observer = native.Observer(session, wire, {"blob": lambda b: b})
        n = observer
        generator, rng = n.begin()
        # The frozen support checker requires an already materialized descriptor page.
        # Reproduce the original19 F64 anchor before the unchanged Half request.
        anchor = n.create(4, [2], bytes.fromhex("000000000000f03f0000000000000080"))
        live.append(anchor)
        initial = n.s.owner()
        initial_memory = native.Memory(initial["bytes"])
        counter = initial_memory.q(120)
        case, observed = row["case"], row["observation"]
        dtype = case["native_dtype"]
        need(dtype in (5, 6) and case["input_hex"] == "0000"
             and case["shape"] == case["strides"] == [1] and case["offset"] == 0
             and case["original_negative_expected_status"] == 7,
             "unchanged original Half/BF16 control input")
        factory = bytes.fromhex(case["factory_request_hex"])
        cfg = struct.pack("<8Q", 1, 0, 1, 0, 0, 0, 160, 2)
        n.check("complete original factory request bytes", factory,
                wire.packet([(97, dtype, wire.Payload(cfg + bytes(2)))]))
        status, records, _, _ = n.issue(factory)
        n.check("original typed factory accepted", status, 0)
        n.check("one exact factory response opcode", [r["opcode"] for r in records], [97])
        n.check("factory payload empty", records[0]["payload"], b"")
        root = records[0]["value"]
        live.append(root)
        m = native.Memory(n.s.owner()["bytes"])
        root_row, root_node = m.row(1, root), m.node(root)
        root_index, root_incarnation = root_row[6], root_node[40]
        storage, version = root_node[27:29]
        geometry = m.row(2, storage)[2:5]
        n.check("new root incarnation advances once", root_incarnation, counter + 1)
        known = {"root": dict(handle=root, index=root_index, incarnation=root_incarnation)}
        base_support = {kind: native.live_rows(m, kind) for kind in range(1, 9)}
        base_support[1].pop(root)
        base_support[2].pop(storage)
        base_support[3].pop(version)
        checks = []

        def owner_stage(label, public_names, active_names, tensors):
            n.check("audit before any metadata refresh: " + label, n.one(53)["value"], 1)
            for name, value in tensors.items():
                n.check("independent Torch complete tensor: " + label + "/" + name,
                        n.tensor(known[name]["handle"])[0], project(value))
            current = native.Memory(n.s.owner()["bytes"])
            expected_rows = {kind: dict(rows) for kind, rows in base_support.items()}
            for page_index in range((current.q(8) + 255) // 256):
                page = current.q(4096 + page_index * 8)
                buffer = current.q(6144 + page_index * 8)
                n.check("descriptor page address is relative", page >> 63, 1)
                page_storage = current.row(6, buffer)[2]
                expected_rows[2][page_storage] = (
                    page_storage >> 32, 1, page & ((1 << 63) - 1), 172032, 172032, 1, 1, 0)
                expected_rows[6][buffer] = (buffer >> 32, 1, page_storage, 1, 0, 0, 0, 0)
            active = len(active_names)
            if active:
                n.check("a surviving view retains its actual root", "root" in active_names, True)
                expected_rows[2][storage] = (storage >> 32, 1, *geometry, active, 1, 0)
                expected_rows[3][version] = (version >> 32, 1, 0, active, 0, 0, 0, 0)
            children = int("view" in active_names)
            for name, item in known.items():
                node = native.indexed_node(current, item["index"])
                n.check("native lifetime: " + label + "/" + name,
                        node[38] > 0 and node[40] == item["incarnation"], name in active_names)
                if name not in active_names:
                    continue
                expected = [0] * 84
                expected[0:3] = [1, 1, (1 << 63) + geometry[0]]
                expected[8] = root_index
                expected[12] = expected[16] = 1
                expected[24:31] = [item["handle"], int(name in public_names),
                                   children if name == "root" else 0, storage, version, 0, 1]
                expected[38], expected[40], expected[72] = 1, item["incarnation"], dtype
                if name == "root":
                    expected[75] = children
                else:
                    expected[51] = 1
                    expected[80:84] = [root_index, root_incarnation, 0, 1]
                n.check("all84 ownership descriptor words: " + label + "/" + name,
                        list(node), expected)
                token = item["handle"]
                expected_rows[1][token] = (token >> 32, 1, storage, version, 0, 2, item["index"], 0)
            for kind in range(1, 9):
                n.check("all live rows of owner table%d: %s" % (kind, label),
                        native.live_rows(current, kind), expected_rows[kind])
            model = types.SimpleNamespace(known=known)
            _, proof = support.support_unchanged(n, initial, model, label)
            checks.append(dict(stage=label, all84=True, all8=True, support=proof))

        owner_stage("factory", {"root"}, {"root"}, {"root": observed["input"]})
        configuration = native.view_config(dict(shape=[1], strides=[1], offset=0))
        n.check("all80 original view config bytes", configuration, bytes.fromhex(case["view_config_hex"]))
        request = native.view_packet(wire, root, dict(shape=[1], strides=[1], offset=0))
        exact = (b"HTORCH03" + struct.pack("<3Q", 1, 176, 0)
                 + struct.pack("<8Q", 111, root, 96, 80, 0, 0, 0, 0) + configuration)
        n.check("all176 original view request bytes", request, exact)
        status, records, _, _ = n.issue(request)
        n.check("same formerly refused request has actual Torch acceptance", status, 0)
        n.check("one exact original view response", [r["opcode"] for r in records], [111])
        n.check("view payload empty", records[0]["payload"], b"")
        view = records[0]["value"]
        live.append(view)
        m = native.Memory(n.s.owner()["bytes"])
        view_row, view_node = m.row(1, view), m.node(view)
        known["view"] = dict(handle=view, index=view_row[6], incarnation=view_node[40])
        n.check("view consumes the next incarnation", view_node[40], root_incarnation + 1)
        n.check("view shares original Storage and Version", list(view_node[27:29]), [storage, version])
        n.check("independent Torch storage and version equality",
                [observed["shares_parent_storage"], observed["same_observed_version_as_parent"]], [True, True])
        owner_stage("view", {"root", "view"}, {"root", "view"},
                    {"root": observed["input"], "view": observed["view_before_parent_reference_drop"]})
        n.one(41, root)
        live.remove(root)
        maps = n.s.maps()
        status, records, before, after = n.issue(request)
        n.check("released public parent capability is rejected while view survives", status, 1)
        n.check("revoked parent publishes no capability", records, [])
        n.check("revoked parent preserves complete owner bytes", after, before)
        n.check("revoked parent preserves all mappings", n.s.maps(), maps)
        owner_stage("parent-released", {"view"}, {"root", "view"},
                    {"view": observed["view_after_parent_reference_drop"]})
        n.check("Torch parent wrapper is still retained by the live view",
                row["details"]["parent_weak_reference_while_view_is_live"]["parent_wrapper_still_alive"], [True])
        n.one(41, view)
        live.remove(view)
        owner_stage("family-released", set(), set(), {})
        final = native.Memory(n.s.owner()["bytes"])
        n.check("root has no live or retained references",
                [native.indexed_node(final, root_index)[i] for i in (38, 75)], [0, 0])
        status, records, before, after = n.issue(native.view_packet(wire, view, dict(shape=[1], strides=[1], offset=0)))
        n.check("released view capability is stale", status, 1)
        n.check("stale view publishes no result", records, [])
        n.check("stale view preserves the entire owner", after, before)
        n.one(41, anchor)
        live.remove(anchor)
        n.end(generator, rng)
        generator = None
        n.check("complete descriptor-only final owner", native.descriptor_only_contract(
            n.s.owner()["bytes"], root_index, storage, version), True)
        saved.update(status="PASS", original_expected_status=7, actual_status=0,
                     original_request_unchanged=True, factory_request_hex=factory.hex(),
                     view_request_hex=request.hex(), root_public_revoked_while_view_live=True,
                     family_cleanup=True, owner_stages=checks, original_negative_control_counted_as_pass=False)
    except BaseException:
        saved["error"] = traceback.format_exc()
    finally:
        if observer is not None:
            errors = []
            for token in reversed(live):
                try:
                    observer.one(41, token)
                except BaseException:
                    errors.append(traceback.format_exc())
            if generator is not None:
                try:
                    observer.end(generator, rng)
                except BaseException:
                    errors.append(traceback.format_exc())
            if errors:
                saved.update(status="FAIL", cleanup_errors=errors)
            saved["checks"] = observer.checks
        if session is not None:
            try:
                saved["finish"] = session.finish()
            except BaseException:
                saved.update(status="FAIL", finish_error=traceback.format_exc())
    if not replay:
        save(output / row["id"] / "observation.json", saved)
    return saved


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--consumer", type=Path, required=True)
    ap.add_argument("--native", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    consumer, native = args.consumer.resolve(strict=True), args.native.resolve(strict=True)
    output = args.output.absolute()
    output.mkdir(parents=True, exist_ok=False)
    here = Path(__file__).resolve().parent
    inputs = Inputs()
    inputs.bind(Path(__file__).resolve())
    inputs.bind(native / "heptatorch", IMAGE)
    inputs.bind(native / "runtime.hepta", SOURCE)
    index = json.loads(inputs.bind(here / "HALF_BF16_PACKET2_SOURCE_INPUTS.json", INDEX))
    for relative, want in index["files"].items():
        raw = inputs.bind(here / relative, want["sha256"])
        need(len(raw) == want["bytes"], "entire frozen packet2 reference input")
    rows = json.loads(inputs.bind(here / "torch-reference.json", REFERENCE))
    need(len(rows) == 2 and [r["case"]["native_dtype"] for r in rows] == [5, 6], "complete unchanged population2")
    original, support = original_modules(consumer, inputs)
    wire = original.load_wire(consumer, inputs.bind)
    report = dict(schema="heptatorch.original-half-bf16-packet2.native-positive.v1",
                  status="RUNNING", image_sha256=IMAGE, source_sha256=SOURCE, cases=2,
                  reference_sha256=REFERENCE, source_inputs_sha256=INDEX, results=[],
                  original_negative_controls_unchanged=True, old_refusals_counted_as_pass=False,
                  default_source_admission=False, original35_qualified=False,
                  Torch_reference_previously_executed=True, Torch_executed_by_this_controller=False)
    for row in rows:
        result = execute_case(native / "heptatorch", output, row, wire, inputs, original, support)
        replay = execute_case(native / "heptatorch", output, row, wire, inputs, original, support, True)
        exact = replay == result
        report["results"].append(dict(observation=result, replay=replay, exact_dictionary_replay=exact))
    inputs.recheck()
    passed = sum(x["observation"]["status"] == "PASS" and x["exact_dictionary_replay"] for x in report["results"])
    report.update(status="PASS_NATIVE_PACKET2" if passed == 2 else "FAILURES_PRESERVED",
                  passed=passed, failed=2-passed, all_inputs_unchanged=True, inputs=inputs.rows)
    pin = save(output / "report.json", report)
    print(json.dumps(dict(status=report["status"], cases=2, passed=passed, report=pin)), flush=True)
    return 0 if passed == 2 else 2


if __name__ == "__main__":
    raise SystemExit(main())
