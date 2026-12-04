"""Run actual native owner-audit refusals for empty offset representation faults."""
from pathlib import Path
import struct


def run(a, q, m, w, decoder, Session):
    rows = []
    for dtype in q.WIDTH:
        session = Session(a.build / "heptatorch", directory=a.output / ("guards-%d" % dtype))
        m["count"].initialize(m["prod"], w, session, decoder, m["life"])
        raw = q.input_raw(dtype)
        root = m["prod"].create(w, session, dtype, (2,), raw)
        counter = decoder(session.owner()["bytes"]).q(120)
        token = session.run([q.packet(w, root, (0, 3), (20, 2), q.HIGH - 1)])[0]["value"]
        expected = {"shape": [0, 3], "strides": [20, 2], "numel": 0, "offset": q.HIGH - 1,
                    "incarnation": counter + 1, "created_version": 0}
        q.check_family(m, w, decoder, session, root, raw, dtype, [2], [(token, expected)])
        original = session.owner()
        memory = decoder(original["bytes"])
        handles = {"root": root, "view": token}

        def address(kind, target, field):
            handle = handles[target]
            if kind == "descriptor":
                index = memory.row(1, handle)[6]
                page = memory.q(4096 + (index >> 8) * 8)
                assert page >> 63 == 1 and field % 8 == 0 and 0 <= field < 672
                return memory.start + (page & (q.HIGH - 1)) + (index & 255) * 672 + field
            assert kind == "row" and field % 8 == 0 and 0 <= field < 64
            return 139264 + 128 + ((handle & 0xffffff) - 1) * 64 + field

        limit = (1 << 30) // q.WIDTH[dtype]
        faults = [
            ("disallowed-child-dtype", [("descriptor", "view", 576, 1)]),
            ("child-root-dtype-mismatch", [("descriptor", "view", 576, 2 if dtype != 2 else 0)]),
            ("root-child-dtype-mismatch", [("descriptor", "root", 576, 0 if dtype else 2)]),
            ("tag-at-ordinary-threshold", [("descriptor", "view", 232, q.HIGH | limit), ("row", "view", 32, q.HIGH | limit)]),
            ("tag-with-zero-offset", [("descriptor", "view", 232, q.HIGH), ("row", "view", 32, q.HIGH)]),
            ("descriptor-row-tag-mismatch", [("descriptor", "view", 232, q.HIGH | (limit + 1))]),
            ("forged-nonempty-shape-zero-count", [("descriptor", "view", 96, 1)]),
            ("nonzero-storage-span", [("row", "view", 40, q.WIDTH[dtype])]),
            ("gradient-flag-on-tag", [("descriptor", "view", 32, 1)]),
            ("operation-history-on-tag", [("descriptor", "view", 40, 44)]),
            ("missing-root-incarnation", [("descriptor", "view", 648, 0)]),
            ("tag-data-pointer-displaced", [("descriptor", "view", 16, memory.node(token)[2] + q.WIDTH[dtype])]),
            ("displaced-retained-root", [("descriptor", "root", 232, q.WIDTH[dtype])]),
            ("missing-root-retention", [("descriptor", "root", 600, 0)]),
        ]
        for label, fault in faults:
            before = session.owner()
            changed = bytearray(before["bytes"])
            details = []
            for kind, target, field, value in fault:
                at = address(kind, target, field)
                old = struct.unpack_from("<Q", changed, at)[0]
                assert old != value
                struct.pack_into("<Q", changed, at, value)
                details.append({"kind": kind, "target": target, "field": field,
                                "owner_offset": at, "original": old, "injected": value})
            with open(f"/proc/{session.pid}/mem", "r+b", buffering=0) as process_memory:
                for item in details:
                    process_memory.seek(before["pointer"] + item["owner_offset"])
                    assert process_memory.read(8) == struct.pack("<Q", item["original"])
                    process_memory.seek(before["pointer"] + item["owner_offset"])
                    assert process_memory.write(struct.pack("<Q", item["injected"])) == 8
            try:
                assert session.owner() == dict(before, bytes=bytes(changed))
                session.error([(53,)], 9)
            finally:
                with open(f"/proc/{session.pid}/mem", "r+b", buffering=0) as process_memory:
                    for item in details:
                        process_memory.seek(before["pointer"] + item["owner_offset"])
                        assert process_memory.read(8) == struct.pack("<Q", item["injected"])
                        process_memory.seek(before["pointer"] + item["owner_offset"])
                        assert process_memory.write(struct.pack("<Q", item["original"])) == 8
            assert session.owner() == before
            q.check_family(m, w, decoder, session, root, raw, dtype, [2], [(token, expected)])
            rows.append({"dtype": dtype, "fault": label, "diagnostic_words": details,
                         "native_audit_status": 9, "all_unlisted_bytes_unchanged": True,
                         "exact_original_owner_restored": True})
        session.run([(41, root), (41, token)])
        q.terminal(m, w, decoder, session)
    return rows
