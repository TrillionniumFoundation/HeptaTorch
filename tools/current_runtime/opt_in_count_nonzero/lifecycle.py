"""Observe actual native owner objects and valid internal descriptors."""
import hashlib
import lzma


def counts(owner, decoder):
    memory = decoder(owner["bytes"])
    highwater = memory.q(8)
    assert 1 <= highwater <= 65536
    live, dtypes, pages = 0, {}, []
    for page in range((highwater + 255) // 256):
        pointer = memory.q(4096 + page * 8)
        handle = memory.q(6144 + page * 8)
        assert pointer >> 63 == 1
        legacy = memory.row(6, handle)
        storage = memory.row(2, legacy[2])
        offset = pointer & ((1 << 63) - 1)
        assert legacy[3:] == (1, 0, 0, 0, 0)
        assert storage[2:] == (offset, 172032, 172032, 1, 1, 0)
        assert memory.start + offset + 172032 <= len(memory.raw)
        pages.append({"page": page, "relative_offset": offset,
                      "legacy_handle": handle, "storage_handle": legacy[2],
                      "storage_bytes": storage[3]})
    for index in range(1, highwater):
        pointer = memory.q(4096 + (index >> 8) * 8)
        assert pointer >> 63 == 1
        at = memory.start + (pointer & ((1 << 63) - 1)) + (index & 255) * 672
        assert at <= len(memory.raw) - 672
        if memory.q(at + 304):
            live += 1
            dtype = str(memory.q(at + 576))
            dtypes[dtype] = dtypes.get(dtype, 0) + 1
    return {"live_objects": memory.live_counts(), "valid_descriptors": live,
            "valid_descriptors_by_dtype": dtypes, "descriptor_pages": pages}


def with_results(before, number, descriptor_pages=None):
    pages = before["descriptor_pages"] if descriptor_pages is None else descriptor_pages
    assert pages[:len(before["descriptor_pages"])] == before["descriptor_pages"]
    added_pages = len(pages) - len(before["descriptor_pages"])
    assert added_pages >= 0
    result = {"live_objects": before["live_objects"].copy(),
              "valid_descriptors": before["valid_descriptors"] + number,
              "valid_descriptors_by_dtype": before["valid_descriptors_by_dtype"].copy(),
              "descriptor_pages": pages}
    for kind in range(3):
        result["live_objects"][kind] += number
    result["live_objects"][1] += added_pages
    result["live_objects"][5] += added_pages
    if number:
        result["valid_descriptors_by_dtype"]["2"] = result["valid_descriptors_by_dtype"].get("2", 0) + number
    return result


def assert_results(before, after, number):
    # Descriptor pages are real separately-owned native allocations. Each
    # page is verified above against its exact Storage and kind6 owner rows;
    # every other object-kind difference must match the final results exactly.
    assert after == with_results(before, number, after["descriptor_pages"]), (before, after, number)


def save_owner(directory, owner):
    directory.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(owner["bytes"]).hexdigest()
    path = directory / (digest + ".owner.xz")
    if not path.exists():
        path.write_bytes(lzma.compress(owner["bytes"], preset=1))
    return {"path": path.name, "sha256": digest, "pointer": owner["pointer"],
            "length": owner["length"], "live": owner["live"]}
