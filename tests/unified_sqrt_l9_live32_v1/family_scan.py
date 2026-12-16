"""The complete unchanged original Live32 command-family scan."""
import struct
import archive

def check_requests(history, original_report):
    """Check the entire unchanged population cannot select a typed family."""
    counts, frames, records = {}, 0, 0
    children = original_report["native_children_actual"]
    archive.need(len(children) == 32, "all original thirty-two children")
    for child in children:
        for frame in child["frames"]:
            raw = history.read(archive.ORIGINAL + "/" + frame["directory"] + "/request.bin",
                               dict(sha256=frame["request_sha256"]))
            archive.need(len(raw) >= 48 and raw[:8] == b"HTOWNR01"
                         and struct.unpack_from("<Q", raw, 8)[0] == len(raw) - 16
                         and raw[16:24] == b"HTORCH03", "complete historical transport and frame header")
            count, size, reserved = struct.unpack_from("<3Q", raw, 24)
            archive.need(count == frame["command_count"] and 1 <= count <= 16383
                         and size == len(raw) - 16 and reserved == 0
                         and count <= (len(raw) - 48) // 64,
                         "complete bounded original command array")
            for index in range(count):
                opcode = struct.unpack_from("<Q", raw, 48 + index * 64)[0]
                archive.need(opcode not in (168, 217, 218, 220, 221),
                             "original Live32 population must not select a typed family")
                counts[str(opcode)] = counts.get(str(opcode), 0) + 1
            frames += 1
            records += count
    archive.need(frames == 2132, "complete historical frame census")
    return dict(frames=frames, commands=records, opcodes=counts,
                typed_family_selecting_opcodes_absent=True, owner_family_offset=4088,
                whole_owner_bytes_still_compared=True, native_executed_by_scan=False)
