"""Exact immutable native252 ZIP admission; ordinary file reads only."""
import hashlib, io, json, lzma, stat, zipfile

CHUNK = 1 << 20

def identity(data):
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}

def safe_name(name):
    assert isinstance(name, str) and name and not name.startswith("/")
    assert not any(c in name for c in ("\\", "\x00", "\n", "\r", "\t"))
    assert all(part not in ("", ".", "..") for part in name.split("/"))
    return name

def strict_xz_stream(source, destination, expected):
    decoder = lzma.LZMADecompressor()
    total = 0
    digest = hashlib.sha256()
    at = 0
    while at < len(source):
        assert not decoder.eof, "trailing XZ data"
        block = source[at:at + CHUNK]
        at += len(block)
        while True:
            decoded = decoder.decompress(block, max_length=CHUNK)
            block = b""
            destination.write(decoded)
            total += len(decoded)
            digest.update(decoded)
            assert total <= expected["bytes"], "bounded complete ZIP length"
            if decoder.eof:
                assert not decoder.unused_data and at == len(source), "one complete XZ stream"
                break
            if decoder.needs_input:
                break
    assert decoder.eof and not decoder.unused_data, "complete XZ CRC and EOF"
    observed = {"bytes": total, "sha256": digest.hexdigest()}
    assert observed == expected, "entire decompressed ZIP identity"
    destination.flush()
    destination.seek(0)
    return observed

def verify_zip_members(source, raw_manifest, expected_counts):
    manifest = json.loads(raw_manifest)
    records = manifest["files"]
    assert isinstance(records, dict) and records
    assert all(row["kind"] in ("file", "directory") for row in records.values())
    files = sum(row["kind"] == "file" for row in records.values())
    directories = sum(row["kind"] == "directory" for row in records.values())
    member_bytes = sum(row["bytes"] for row in records.values())
    assert (files, directories, member_bytes) == tuple(expected_counts)
    assert (manifest["file_count"], manifest["directory_count"], manifest["regular_bytes"]) == tuple(expected_counts)
    expected = {}
    for name, row in records.items():
        safe_name(name)
        assert name != "complete-file-manifest.json"
        assert isinstance(row["bytes"], int) and row["bytes"] >= 0
        assert isinstance(row["mode"], int) and 0 <= row["mode"] <= 0o7777
        assert len(row["sha256"]) == 64 and all(c in "0123456789abcdef" for c in row["sha256"])
        directory = row["kind"] == "directory"
        if directory:
            assert {k: row[k] for k in ("bytes", "sha256")} == identity(b"")
        member = name + "/" if directory else name
        assert member not in expected
        expected[member] = (row, (stat.S_IFDIR if directory else stat.S_IFREG) | row["mode"])
    expected["complete-file-manifest.json"] = (identity(raw_manifest), stat.S_IFREG | 0o644)
    source.seek(0, 2)
    size = source.tell()
    assert size >= 22
    source.seek(-22, 2)
    ending = source.read()
    assert ending[:4] == b"PK\x05\x06" and ending[-2:] == b"\x00\x00", "exact physical ZIP EOF"
    source.seek(0)
    total = 0
    with zipfile.ZipFile(source) as archive:
        infos = archive.infolist()
        assert not archive.comment
        assert len(infos) == len(expected) == len({i.filename for i in infos})
        assert set(archive.namelist()) == set(expected), "entire fixed member population"
        for info in infos:
            assert info.create_system == 3 and not (info.flag_bits & 1), "original Unix, unencrypted member"
            row, mode = expected[info.filename]
            assert (info.external_attr >> 16) == mode, "exact regular/directory type and original mode"
            assert info.is_dir() == stat.S_ISDIR(mode)
            assert info.file_size == row["bytes"]
            digest = hashlib.sha256()
            observed_size = 0
            with archive.open(info) as member:
                while True:
                    block = member.read(CHUNK)
                    if not block:
                        break
                    observed_size += len(block)
                    digest.update(block)
                    assert observed_size <= row["bytes"]
            assert {"bytes": observed_size, "sha256": digest.hexdigest()} == {k: row[k] for k in ("bytes", "sha256")}
            total += observed_size
    assert total == member_bytes + len(raw_manifest)
    return {"files": files, "directories": directories, "entries": len(expected),
            "original_member_bytes": member_bytes, "including_manifest_bytes": total,
            "all_names_types_modes_SHA256_ZIP_CRC_EOF_verified": True}

def complete_parts(data, prefix):
    safe_name(prefix)
    parts, files = [], {}
    for index, at in enumerate(range(0, len(data), CHUNK)):
        name = prefix + "/part-%03d.bin" % index
        block = data[at:at + CHUNK]
        files[name] = block
        parts.append({"path": name, "offset": at, **identity(block)})
    assert b"".join(files[row["path"]] for row in parts) == data
    return parts, files
