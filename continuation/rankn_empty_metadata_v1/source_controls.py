"""Actual complete-client metadata parsers under explicitly synthetic SOURCE transport."""
import math
import struct
import threading
import types
import weakref

TARGET = "heptatorch/_rankn.py"
I63 = 1 << 63
U64 = 1 << 64


def need(ok, message):
    if not ok:
        raise ValueError(message)


def descriptor(code=2, shape=(0,), strides=None, offset=0, elements=0):
    if strides is None:
        strides = (1,) * len(shape)
    return dict(code=code, shape=list(shape), strides=list(strides), count=math.prod(shape),
                offset=offset, elements=elements, version=1, rank=len(shape),
                storage=17, version_id=19, current_version=0, requires=0, view=0,
                base=0, geometry_hold=0, geometry_bytes=0,
                typed_code=code, typed_width={0: 4, 1: 1, 2: 8, 4: 8, 7: 8, 8: 16}[code],
                incarnation=23, leaf=1, typed_view=0)


def records_plan():
    rows = []
    shapes = ((0,), (2, 0, 3), (1, 1, 0, 2, 1), (1,) * 63 + (0,))
    for code in (0, 1, 2, 4, 7, 8):
        for shape in shapes:
            for offset, elements in ((0, 0), (2, 2), (5, 2)):
                for physical in (False, True):
                    rows.append(dict(case="empty-%d-rank%d-offset%d-physical%d" %
                                      (code, len(shape), offset, physical),
                                     value=descriptor(code, shape, offset=offset, elements=elements),
                                     physical=physical, values=physical,
                                     before="error" if offset > elements else "success",
                                     after="success", command_count_error=1))
        for name, shape, strides, offset, elements in (
                ("scalar", (), (), 1, 2),
                ("dense", (2,), (1,), 0, 2),
                ("strided", (2, 2), (3, 1), 1, 6)):
            for physical in (False, True):
                rows.append(dict(case="nonempty-%d-%s-physical%d" % (code, name, physical),
                                 value=descriptor(code, shape, strides, offset, elements),
                                 physical=physical, values=False,
                                 before="success", after="success", command_count_error=1))
    for name, shape in (("zero-first-large-prefix", (0, 262144, 262144, 262144, 262144)),
                        ("zero-after-u64-fit-prefix", (262144, 262144, 262144, 0))):
        rows.append(dict(case=name, value=descriptor(shape=shape), physical=True, values=False,
                         before="success", after="success", command_count_error=1))

    def bad(name, changes, *, before="error", typed=False):
        value = descriptor()
        value.update(changes)
        rows.append(dict(case=name, value=value, physical=True, values=False,
                         before=before, after="error", command_count_error=2 if typed else 1))
    bad("incomplete-primary", dict(meta_payload_hex="00" * 111))
    bad("unaligned-primary", dict(meta_payload_hex="00" * 113))
    bad("wrong-primary-handle", dict(meta_value=1))
    bad("unsupported-dtype", dict(code=3))
    bad("unsupported-version", dict(version=2))
    bad("rank65", dict(rank=65))
    bad("rank-payload-extent", dict(rank=2))
    bad("numel-shape-mismatch", dict(count=1))
    bad("nonempty-count-bound", dict(shape=[262144, 65], strides=[65, 1], rank=2,
                                     count=262144 * 65, elements=262144 * 65))
    bad("retained-empty-dimension-bound", dict(shape=[0, 262145], strides=[1, 1], rank=2))
    bad("stride-signbit", dict(strides=[I63]))
    bad("zero-storage-id", dict(storage=0))
    bad("zero-version-id", dict(version_id=0))
    bad("invalid-requires", dict(requires=2))
    bad("invalid-view", dict(view=2))
    bad("nonempty-offset-past-storage", dict(shape=[1], count=1, offset=3, elements=2))
    bad("nonempty-offset-at-storage", dict(shape=[1], count=1, offset=2, elements=2))
    bad("nonempty-extent-at-storage", dict(shape=[2], count=2, strides=[2], elements=2))
    bad("nonempty-zero-storage-extent", dict(shape=[1], count=1))
    bad("empty-offset-signbit", dict(offset=I63, elements=I63), before="success")
    bad("empty-offset-signbit-past-small-storage", dict(offset=I63, elements=2))
    bad("empty-storage-signbit", dict(elements=I63), before="success")
    bad("empty-both-u64max", dict(offset=U64 - 1, elements=U64 - 1), before="success")
    bad("empty-prefix-overflow-before-zero",
        dict(shape=[262144, 262144, 262144, 262144, 0], strides=[1] * 5, rank=5),
        before="success")
    bad("incomplete-typed", dict(typed_payload_hex="00" * 39), typed=True)
    bad("wrong-typed-response-value", dict(typed_value=0), typed=True)
    bad("wrong-typed-code", dict(typed_code=0), typed=True)
    bad("wrong-typed-width", dict(typed_width=7), typed=True)
    bad("zero-incarnation", dict(incarnation=0), typed=True)
    bad("invalid-leaf", dict(leaf=3), typed=True)
    bad("mismatched-typed-view", dict(typed_view=1), typed=True)
    bad("invalid-integer-no-grad-view", dict(requires=1, view=1, leaf=2, typed_view=1), typed=True)
    need(len(rows) == 214 and len({r["case"] for r in rows}) == 214, "complete fixed metadata SOURCE plan")
    return rows


def exercise(parent, raw14, tag, *, repaired):
    records = []
    with parent.import_client(raw14, "/source-only-empty-metadata-client14", tag) as package:
        for row in records_plan():
            d = row["value"]
            words = [d[key] for key in ("version", "code", "rank", "count", "offset", "elements",
                                        "storage", "version_id", "current_version", "requires",
                                        "view", "base", "geometry_hold", "geometry_bytes")]
            words += d["shape"] + d["strides"]
            typed_words = [d[key] for key in ("typed_code", "typed_width", "incarnation", "leaf", "typed_view")]
            payload = bytes.fromhex(d["meta_payload_hex"]) if "meta_payload_hex" in d \
                      else struct.pack("<" + str(len(words)) + "Q", *words)
            typed_payload = bytes.fromhex(d["typed_payload_hex"]) if "typed_payload_hex" in d \
                            else struct.pack("<5Q", *typed_words)
            handle = (1 << 32) | (1 << 24) | 1
            class Native:
                closed = False
                def __init__(self):
                    self.commands = []
                def command(self, opcode, *fields):
                    self.commands.append((opcode, *fields))
                    if opcode == 147 and fields == (1, 2, handle):
                        return package.Response(opcode, d.get("meta_value", handle), payload)
                    if opcode == 96 and fields in ((handle, 2), (handle, 6)):
                        return package.Response(opcode, d.get("typed_value", d["code"]), typed_payload)
                    if opcode == 147 and fields == (1, 3, handle):
                        need(d["count"] == 0, "SOURCE never computes numeric Tensor values")
                        return package.Response(opcode, handle, b"")
                    raise ValueError("unexpected metadata SOURCE command")
            owner = package.TensorSession.__new__(package.TensorSession)
            owner.native = Native()
            owner._gate = threading.RLock()
            owner._tensors = weakref.WeakValueDictionary()
            owner._grad_nodes = weakref.WeakValueDictionary()
            owner._requires_partial_backward = False
            value = owner._wrap(package.Response(0, handle, b""), rankn=True)
            expected = row["after" if repaired else "before"]
            parsed = None
            try:
                parsed = value.metadata() if row["physical"] else value._metadata_native(physical=False)
            except package.ProtocolError as error:
                need(expected == "error" and type(error) is package.ProtocolError,
                     "unexpected metadata refusal " + row["case"])
                need(len(owner.native.commands) == row["command_count_error"],
                     "exact primary/typed metadata refusal boundary " + row["case"])
                record = dict(case=row["case"], status="error", error_type=type(error).__name__,
                              error_message=str(error))
            else:
                need(expected == "success", "missing metadata refusal " + row["case"])
                dtype = package.DType(d["code"])
                need(parsed.shape == tuple(d["shape"]) and parsed.strides == tuple(d["strides"])
                     and parsed.numel == d["count"] and parsed.dtype is dtype
                     and parsed.storage_offset_bytes == d["offset"] * dtype.itemsize
                     and parsed.storage_bytes == d["elements"] * dtype.itemsize,
                     "complete decoded native metadata geometry " + row["case"])
                query = 6 if row["physical"] else 2
                need(owner.native.commands == [(147, 1, 2, handle), (96, handle, query)],
                     "actual metadata command profiles " + row["case"])
                if row["values"]:
                    need(d["count"] == 0 and value.to_bytes() == b"", "empty logical values contain no fabricated data")
                    def empty_list(shape):
                        return [empty_list(shape[1:]) for _ in range(shape[0])] if shape else None
                    need(value.tolist() == empty_list(d["shape"]),
                         "actual public empty nested list shape " + row["case"])
                    need(owner.native.commands == [
                        (147, 1, 2, handle), (96, handle, 6),
                        (147, 1, 2, handle), (96, handle, 6), (147, 1, 3, handle),
                        (147, 1, 2, handle), (96, handle, 6), (147, 1, 3, handle)],
                        "complete empty metadata/bytes/list sequence")
                record = dict(case=row["case"], status="success",
                              geometry=dict(dtype=d["code"], shape=d["shape"], strides=d["strides"],
                                            numel=d["count"], offset_bytes=d["offset"] * dtype.itemsize,
                                            storage_bytes=d["elements"] * dtype.itemsize))
            record.update(commands=[list(command) for command in owner.native.commands],
                          source_metadata_payload_hex=payload.hex(),
                          source_typed_payload_hex=typed_payload.hex(),
                          synthetic_SOURCE_transport=True)
            records.append(record)
    return dict(status="PASS_COMPLETE_EMPTY_METADATA_SOURCE_OBSERVATIONS", repaired=repaired,
                controls=len(records), cases=records, actual_HIA=False, actual_Torch=False,
                native_numeric_qualification=False, synthetic_transport_only_for_SOURCE=True)


def verify(parent, before14, after14, delta):
    need(set(before14) == set(after14) == set(delta["before"]) == set(delta["after"])
         and len(before14) == 14, "complete before and after metadata client14")
    for name in before14:
        need(parent.identity(before14[name]) == delta["before"][name]
             and parent.identity(after14[name]) == delta["after"][name], "entire original/current metadata module")
        compile(before14[name], name, "exec", dont_inherit=True, optimize=0)
        compile(after14[name], name, "exec", dont_inherit=True, optimize=0)
    old, new = parent.existing_bodies(before14), parent.existing_bodies(after14)
    need(set(old) == set(new)
         and [key for key in old if old[key] != new[key]] == [(TARGET, "metadata")],
         "one existing complete metadata callable and no other callable changes")
    need([name for name in before14 if before14[name] != after14[name]] == [TARGET],
         "one changed file and thirteen complete original files")
    before = exercise(parent, before14, "empty_geometry_original", repaired=False)
    after = exercise(parent, after14, "empty_geometry_candidate", repaired=True)
    changed = [a["case"] for a, b in zip(before["cases"], after["cases"]) if a != b]
    expected_changes = [row["case"] for row in records_plan() if row["before"] != row["after"]]
    need(changed == expected_changes and len(changed) == 52,
         "only48 repaired empty offset observations and four malformed geometry refusals change")
    mutants = (
        ("unconditional-empty-offset", "or (count and offset > elements)", "or offset > elements"),
        ("offset-signed-bound-removed", "or offset >= 1 << 63 or elements >= 1 << 63",
         "or False or elements >= 1 << 63"),
        ("storage-signed-bound-removed", "or offset >= 1 << 63 or elements >= 1 << 63",
         "or offset >= 1 << 63 or False"),
        ("prefix-overflow-bound-removed", "if prefix_count and size > ((1 << 64) - 1) // prefix_count:",
         "if False:"),
        ("nonempty-address-bound-removed",
         "if count and offset + sum((size - 1) * step for size, step in zip(shape, strides)) >= elements:",
         "if False:"),
    )
    rejected = []
    for index, (name, original, replacement) in enumerate(mutants):
        original, replacement = original.encode(), replacement.encode()
        need(after14[TARGET].count(original) == 1, "one exact metadata mutation site")
        changed14 = dict(after14)
        changed14[TARGET] = changed14[TARGET].replace(original, replacement, 1)
        compile(changed14[TARGET], TARGET, "exec", dont_inherit=True, optimize=0)
        try:
            exercise(parent, changed14, "empty_geometry_mutant_" + str(index), repaired=True)
        except ValueError as error:
            need(str(error), "actual metadata regression mutation failure")
            rejected.append(dict(case=name, error_type=type(error).__name__, message=str(error)))
        else:
            raise ValueError("metadata regression escaped: " + name)
    need(len(rejected) == 5, "all five targeted metadata regressions refused")
    return dict(schema="heptatorch.rankn-empty-metadata.source-controls.v1",
                status="PASS_COMPLETE_EMPTY_METADATA_SOURCE_ONLY",
                original=before, candidate=after, changed_observations=changed,
                exact_changed_observations=52, original_and_candidate_controls_each=214,
                all_other_observations_identical=True, all13_other_files_identical=True,
                complete_original_metadata_body_inverse=True,
                rejected_mutations=rejected, all5_mutations_rejected=True,
                actual_HIA=False, actual_Torch=False, native_numeric_qualification=False,
                full_PyTorch_qualification=False)
