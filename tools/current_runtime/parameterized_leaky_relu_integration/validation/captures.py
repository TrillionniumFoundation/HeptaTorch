"""Independent byte and wire replay of captured582 and216 regressions.

No Tensor arithmetic, native execution or Torch execution occurs here. Full
owner snapshots were not recorded by these observers, so their original live
/proc owner assertions are deliberately not advertised as independently replayed.
"""
import itertools
import json
import math
from pathlib import Path
import struct
from common import (need, sha, load, Transport, ReplaySession, index_frames,
                    frame_bytes, gather, counts, oracle_claim)

GENERIC_PIN = "5fd7d8a662cdc2529810b1f072832710a1a14b9cd468cd6ae1895b893775f92e"
BROADCAST_PIN = "a1f472ea2951b3ec3740b9d935fb4ddbb59ba0b319f0ff501a678f028a05b839"
WIRE_PIN = "7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9"
OWNER_CLIENT_PIN = "dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b"
PROD_PIN = "63cccdb9af6dcd5d848850e0ba25c1160c3440d0c004bb0283edbd86c8e396b5"
ROUND_PIN = "e517317bdfbbe668e0278530837fa0e36aaad083d8b9723b781e7f9fa1a5ea24"


def helpers(repository, reader):
    runtime = repository / "tools/current_runtime"
    wirepath = repository / "tests/integer_tensor_review/wire/protocol.py"
    reader.bind(wirepath.with_name("owner_client.py"), OWNER_CLIENT_PIN)
    wire = load(wirepath, "readback_frozen_tensor_wire", reader, WIRE_PIN)
    prod = load(runtime / "opt_in_integral_prod/qualify.py", "readback_frozen_create", reader, PROD_PIN)
    old = load(runtime / "opt_in_round_rne/qualify.py", "readback_frozen_view_request", reader, ROUND_PIN)
    return wire, prod, old


def admission(directory, reader, source_sha, native_sha, schema):
    report = reader.json(directory / "report.json")
    need(report["schema"] == schema and report["status"] == "PASS",
         "the original selected regression completed")
    need(report["source_sha256"] == source_sha and report["native_sha256"] == native_sha,
         "selected regression exact final source/image")
    need(report["all_inputs_unchanged"] is True and report["canonical_credit"] is False
         and report["full_pytorch_rewrite_complete"] is False, "explicit unchanged scoped regression")
    oracle_claim(report)
    need(report["oracle"] == dict(version="2.15.0+cpu",
         git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", cpu="AVX2", threads=1),
         "fixed recorded oracle version/build/CPU/threads")
    counts(report["terminal_counts"])
    for spelling, digest in report["source_inputs"].items():
        reader.digest(spelling, digest)
    return report


def warm(prod, wire, session):
    token = prod.create(wire, session, 1, (), b"\0")
    session.run([(41, token)])


def meta(prod, wire, session, token):
    return prod.meta(wire, session, token)


def read(session, token, number):
    row = session.run([(39, token, 0, number)])[0]
    need(row["value"] == number and len(row["payload"]) == number * 4,
         "complete captured F32 logical read")
    return row["payload"]


def geometry(value, shape, strides, requires, offset=0):
    """F32 view offsets are supplied in elements; native metadata stores bytes."""
    need(value["rank"] == len(shape) and value["numel"] == math.prod(shape)
         and tuple(value["shape"][:len(shape)]) == tuple(shape)
         and tuple(value["strides"][:len(shape)]) == tuple(strides)
         and value["requires_grad"] == requires and value["storage_offset"] == 4 * offset,
         "captured metadata matches exact frozen geometry")


def view_alias(base, view):
    need(view["storage_id"] == base["storage_id"]
         and view["version_id"] == base["version_id"]
         and view["version"] == base["version"], "captured view storage/version alias")


def common_scope():
    return dict(native_executed_by_readback=False, Torch_executed_by_readback=False,
        host_expected_tensor_arithmetic_performed=False,
        every_captured_request_reconstructed=True, every_captured_response_consumed=True,
        every_captured_reference_frame_hashed=True,
        original_eleven_oracle_checks_recorded=True,
        original_eleven_oracle_checks_recomputed_from_complete_raw_custody=False,
        complete_live_owner_predicates_replayed=False,
        limitation="These captures retain wire frames and comparison bytes, not every live /proc owner image; original owner/lifetime assertions remain source-pinned on-site assertions.")


def verify_generic(repository, directory, reader, source_sha, native_sha):
    report = admission(directory, reader, source_sha, native_sha,
                       "heptatorch.strided-view-gradient-qualification.v1")
    need({report[k] for k in ("cases", "backward_cases", "retained_gradient_cases")} == {582}
         and report["expected_frames"] == 4074
         and report["new_leaky_relu_operator_used"] is False, "all frozen582 witnesses")
    frozen = load(repository / "tools/current_runtime/strided_view_grad_accumulation/qualify.py",
                  "readback_original_generic582", reader, GENERIC_PIN)
    matrix = json.loads(json.dumps(frozen.matrix()))
    need(matrix == reader.json(directory / "matrix.json", report["matrix_sha256"]),
         "all original582 geometries, order and literal seed patterns")
    rows = reader.json(directory / "cases.json", report["cases_sha256"])
    index, indexed = index_frames(directory, reader, "frames/index.json")
    reader.digest(directory / "frames/index.json", report["frames_index_sha256"])
    need(len(rows) == 582 and len(index) == len(indexed) == 4074, "exact case/frame census")
    wire, prod, old = helpers(repository, reader)
    transport = Transport(directory / "native", reader, native_sha)
    session = ReplaySession(transport, wire)
    warm(prod, wire, session)
    covered = []
    for case, row in zip(matrix, rows):
        need({key: row[key] for key in case} == case, "original ordered generic case")
        shape, strides, base_shape = case["shape"], case["strides"], case["base_shape"]
        total, xcount = math.prod(shape), math.prod(base_shape)
        raw = struct.pack("<I", 0x3f800000) * xcount
        if case["seed_layout"] == "gap":
            seed_strides, gcount = tuple(2 * s for s in frozen.contiguous(shape)), 2 * total
        elif case["seed_layout"] == "zero":
            seed_strides, gcount = (0,) * len(shape), 1
        elif case["seed_layout"] == "transpose":
            need(len(shape) == 2, "rank2 transpose seed")
            seed_strides, gcount = (1, shape[0]), total
        else:
            need(case["seed_layout"] == "contiguous", "declared seed layout")
            seed_strides, gcount = frozen.contiguous(shape), total
        seed = struct.pack("<" + "I" * gcount, *frozen.words(case["pattern"], gcount))
        need(row["seed_strides"] == list(seed_strides), "recorded exact seed strides")
        suffixes = ("seed-storage", "native-retained-storage", "torch-retained-storage",
                    "native-retained-logical", "torch-retained-logical", "native-root", "torch-root")
        need(set(row["frames"]) == set(suffixes), "all seven captured case frames")
        bits = {name: frame_bytes(directory, row["frames"][name], indexed, reader) for name in suffixes}
        for name in suffixes:
            need(row["frames"][name]["path"] == "frames/" + case["name"] + "-" + name + ".bin",
                 "exact per-case captured frame path")
            covered.append(row["frames"][name])
        need(bits["seed-storage"] == seed, "frozen literal seed bytes, including NaN payloads")

        x = prod.create(wire, session, 0, base_shape, raw, 1)
        v = session.run([old.view_packet(wire, x, shape, strides, 0)])[0]["value"]
        need(v and session.run([(93, v)])[0]["value"] == 1, "retained view request")
        xm, vm = [meta(prod, wire, session, h) for h in (x, v)]
        geometry(xm, base_shape, frozen.contiguous(base_shape), 1)
        geometry(vm, shape, strides, 1)
        view_alias(xm, vm)
        g0 = prod.create(wire, session, 0, (gcount,), seed)
        g = session.run([old.view_packet(wire, g0, shape, seed_strides, 0)])[0]["value"]
        need(g, "actual seed view handle")
        gm = meta(prod, wire, session, g)
        geometry(gm, shape, seed_strides, 0)
        session.run([(41, g0)])
        need(session.run([(29, v, g)])[0]["value"] == 1, "captured view backward succeeded")
        retained = session.run([(91, v)])[0]["value"]
        need(retained, "captured retained gradient handle")
        rm = meta(prod, wire, session, retained)
        logical = read(session, retained, total)
        need(rm["rank"] == len(shape) and rm["shape"][:len(shape)] == shape
             and rm["numel"] == total and rm["storage_bytes"] == len(bits["native-retained-storage"]),
             "retained captured physical storage and shape")
        need(bits["native-retained-storage"] == bits["torch-retained-storage"]
             and logical == bits["native-retained-logical"] == bits["torch-retained-logical"],
             "captured native/Torch retained values are bitwise identical")
        need(gather(bits["native-retained-storage"], shape, rm["strides"][:rm["rank"]],
                    rm["storage_offset"] // 4) == logical, "retained physical/logical layout binding")
        root = session.run([(11, x)])[0]
        need(root["value"] == xcount and root["payload"] == bits["native-root"] == bits["torch-root"]
             and len(root["payload"]) == xcount * 4, "captured native/Torch root bytes including NaN payload")
        need(meta(prod, wire, session, x) == xm and meta(prod, wire, session, v) == vm,
             "unchanged input/view captured metadata")
        need(meta(prod, wire, session, g) == gm, "unchanged captured seed metadata")
        need(read(session, g, total) == gather(seed, shape, seed_strides), "unchanged captured logical seed")
        session.run([(41, handle) for handle in (retained, g, v, x)])
        need(row["input_and_seed_unchanged"] is row["retained_gradient_bitwise_equal"]
             is row["root_gradient_bitwise_equal"] is True, "original on-site case assertions")
        counts(row["terminal_counts"])
    need(index == covered, "every frame index entry belongs to exact582 ordered cases")
    need(session.run([(53,)])[0]["value"] == 1, "original final GC request")
    return dict(status="PASS_CAPTURED_GENERIC582_WIRE_AND_BYTES", cases=len(rows),
                reference_frames=len(index), transport=transport.finish(), **common_scope())


def verify_broadcast(repository, directory, reader, source_sha, native_sha):
    report = admission(directory, reader, source_sha, native_sha,
                       "heptatorch.parameterized-leaky-relu-broadcast-qualification.v1")
    need({report[k] for k in ("cases", "backward_cases", "retained_gradient_cases")} == {216}
         and report["expected_frames"] == 1080
         and report["standard_component_cases_replaced"] is False, "all separate216 witnesses")
    frozen = load(repository / "tools/current_runtime/parameterized_leaky_relu_f32/broadcast_phase/qualify.py",
                  "readback_original_broadcast216", reader, BROADCAST_PIN)
    rows = reader.json(directory / "cases.json", report["cases_sha256"])
    index, indexed = index_frames(directory, reader)
    reader.digest(directory / "expected/index.json", report["expected_index_sha256"])
    need(len(rows) == 216 and len(index) == len(indexed) == 1080, "exact216 case/frame census")
    wire, prod, old = helpers(repository, reader)
    transport = Transport(directory / "native", reader, native_sha)
    session = ReplaySession(transport, wire)
    warm(prod, wire, session)
    covered, number = [], 0
    for n, mode_spec, slope_spec, input_spec, seed_spec in itertools.product(
            (17, 33), frozen.MODES, frozen.SLOPES, frozen.INPUTS, frozen.SEEDS):
        mode, xs, gs = mode_spec
        slope, alpha = slope_spec
        input_family, input_word = input_spec
        seed_family, seed_word = seed_spec
        name = f"n{n}-{mode}-{slope}-{input_family}-{seed_family}"
        row = rows[number]
        number += 1
        expected = dict(name=name, elements=n, mode=mode, input_stride=xs, seed_stride=gs,
                        slope_binary64=f"{alpha:016x}", input_word=f"{input_word:08x}", seed_word=f"{seed_word:08x}")
        need({k: row[k] for k in expected} == expected, "exact original ordered broadcast case")
        xsize, gsize = n if xs else 1, n if gs else 1
        raw, seed = struct.pack("<I", input_word) * xsize, struct.pack("<I", seed_word) * gsize
        def captured(item):
            covered.append(item)
            return frame_bytes(directory, item, indexed, reader)
        def captured_tensor(handle, frames, suffix):
            value = meta(prod, wire, session, handle)
            physical = captured(frames["physical"])
            logical = captured(frames["logical"])
            need(frames["physical"]["path"] == "expected/" + name + suffix + "-physical.bin"
                 and frames["logical"]["path"] == "expected/" + name + suffix + "-logical.bin",
                 "exact broadcast captured tensor names")
            need(value["rank"] == 1 and value["shape"][0] == n and value["numel"] == n
                 and value["storage_bytes"] == len(physical), "captured broadcast tensor geometry")
            need(read(session, handle, n) == logical
                 and value["storage_offset"] % 4 == 0
                 and gather(physical, (n,), value["strides"][:1], value["storage_offset"] // 4) == logical,
                 "captured native logical response equals complete Torch tensor bytes")
            return value
        x = prod.create(wire, session, 0, (xsize,), raw, 1)
        v = session.run([old.view_packet(wire, x, (n,), (xs,), 0)])[0]["value"]
        need(session.run([(93, v)])[0]["value"] == 1, "retain input view")
        xm, vm = [meta(prod, wire, session, h) for h in (x, v)]
        geometry(xm, (xsize,), (1,), 1)
        geometry(vm, (n,), (xs,), 1)
        view_alias(xm, vm)
        y = session.run([(3, 65541, v, alpha)])[0]["value"]
        ym = captured_tensor(y, row["output"], "-output")
        need(ym["requires_grad"] == 1 and ym["version"] == ym["storage_offset"] == 0
             and ym["storage_id"] != xm["storage_id"] and ym["version_id"] != xm["version_id"],
             "captured fresh result storage/version")
        g0 = prod.create(wire, session, 0, (gsize,), seed)
        g = session.run([old.view_packet(wire, g0, (n,), (gs,), 0)])[0]["value"]
        gm = meta(prod, wire, session, g)
        geometry(gm, (n,), (gs,), 0)
        session.run([(41, g0)])
        need(session.run([(29, y, g)])[0]["value"] == 1, "captured broadcast backward")
        answer = session.run([(91, v), (59, v)])
        retained = answer[0]["value"]
        need(retained and answer[1]["value"] == 1, "captured retained gradient flag and handle")
        captured_tensor(retained, row["retained_gradient"], "-retained")
        session.run([(41, retained)])
        root = session.run([(11, x)])[0]
        wanted = captured(row["root_gradient"])
        need(row["root_gradient"]["path"] == "expected/" + name + "-root-gradient.bin"
             and root["value"] == xsize and len(wanted) == xsize * 4 and root["payload"] == wanted,
             "bitwise native/Torch root comparison from complete captured response")
        need(meta(prod, wire, session, x) == xm and meta(prod, wire, session, v) == vm
             and meta(prod, wire, session, g) == gm, "unchanged captured input and seed geometry")
        need(read(session, g, n) == struct.pack("<I", seed_word) * n, "captured seed remains unchanged")
        session.run([(41, handle) for handle in (g, y, v, x)])
        need(row["saved_original_slope_verified"] is row["seed_root_released"]
             is row["input_and_seed_unchanged"] is True, "original on-site owner assertions retained")
        counts(row["terminal_counts"])
    need(index == covered, "complete216 captured frame index matches every case in order")
    need(session.run([(53,)])[0]["value"] == 1, "original final GC request")
    return dict(status="PASS_CAPTURED_BROADCAST216_WIRE_AND_BYTES", cases=number,
                reference_frames=len(index), transport=transport.finish(), **common_scope())
