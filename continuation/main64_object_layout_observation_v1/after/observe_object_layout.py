def observe_object_layout(name, raw, stack_view):
    """Record actual ELF bytes without changing native tool acceptance or failure."""
    observation = {
        "schema": "heptatorch.complete-object-elf-layout-observation.v1",
        "name": name, "status": "OBJECT_LAYOUT_OBSERVATION_STARTED",
        "ELF_u64_fields_are_decimal_strings": True,
        "whole_object_identity_observed": False,
        "section_headers": [], "allocated_sections": [],
        "linker_rejection_classified": False,
        "native_image_size_inferred": False,
    }
    try:
        observation["object"] = {
            "blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode()
                                     + b"\0" + raw).hexdigest(),
            "bytes": len(raw), "sha256": sha(raw),
        }
        observation["whole_object_identity_observed"] = True
        observation["header_prefix_hex"] = raw[:64].hex()
        require(len(raw) >= 64, "object layout: complete ELF64 header required")
        h = struct.unpack_from("<16sHHIQQQIHHHHHH", raw, 0)
        require(h[0][:6] == b"\x7fELF\x02\x01" and h[1] == 1 and h[2] == 62,
                "object layout: x86-64 little-endian relocatable ELF required")
        observation["header"] = {
            "ident_hex": h[0].hex(), "e_type": h[1], "e_machine": h[2],
            "e_version": h[3], "e_entry": str(h[4]), "e_phoff": str(h[5]),
            "e_shoff": str(h[6]), "e_flags": h[7], "e_ehsize": h[8],
            "e_phentsize": h[9], "e_phnum": h[10], "e_shentsize": h[11],
            "e_shnum": h[12], "e_shstrndx": h[13],
        }
        require(h[8] == 64 and h[11] == 64 and 0 < h[12] and h[13] < h[12],
                "object layout: complete ordinary section header table required")
        require(h[6] <= len(raw) and h[12] * 64 <= len(raw) - h[6],
                "object layout: complete section headers outside object")
        sections = [struct.unpack_from("<IIQQQQIIQQ", raw, h[6] + i * 64)
                    for i in range(h[12])]

        def file_bytes(offset, size):
            require(offset <= len(raw) and size <= len(raw) - offset,
                    "object layout: complete file-backed section outside object")
            return raw[offset:offset + size]

        names_header = sections[h[13]]
        require(names_header[1] == 3, "object layout: section name table is not STRTAB")
        names = file_bytes(names_header[4], names_header[5])
        decoded_names = []
        for index, section in enumerate(sections):
            require(section[0] < len(names), "object layout: section name offset")
            end = names.find(b"\0", section[0])
            require(end >= 0, "object layout: unterminated section name")
            name_bytes = names[section[0]:end]
            decoded_names.append(name_bytes)
            payload = b"" if section[1] == 8 else file_bytes(section[4], section[5])
            record = {
                "index": index, "header_file_offset": str(h[6] + index * 64),
                "header_hex": raw[h[6] + index * 64:h[6] + (index + 1) * 64].hex(),
                "name_ascii_escaped": name_bytes.decode("ascii", errors="backslashreplace"),
                "name_hex": name_bytes.hex(), "sh_name": section[0],
                "sh_type": section[1], "sh_flags": str(section[2]),
                "sh_addr": str(section[3]), "sh_offset": str(section[4]),
                "sh_size": str(section[5]), "sh_link": section[6],
                "sh_info": section[7], "sh_addralign": str(section[8]),
                "sh_entsize": str(section[9]),
                "allocated": bool(section[2] & 2), "writable": bool(section[2] & 1),
                "executable": bool(section[2] & 4),
                "NOBITS": section[1] == 8, "file_bytes": len(payload),
                "file_payload_sha256": None if section[1] == 8 else sha(payload),
            }
            observation["section_headers"].append(record)
            if record["allocated"]:
                observation["allocated_sections"].append(dict(record))
        observation["all_declared_section_headers_observed"] = (
            len(observation["section_headers"]) == h[12])
        observation["allocated_section_count"] = len(observation["allocated_sections"])
        observation["section_headers_end_offset"] = str(h[6] + h[12] * 64)
        observation["section_table_ends_at_object_end"] = h[6] + h[12] * 64 == len(raw)

        def canonical_section(section_name, inspector_offset, inspector_size):
            indices = [i for i, value in enumerate(decoded_names) if value == section_name]
            require(len(indices) == 1, "object layout: unique canonical section required")
            index = indices[0]
            section = sections[index]
            require(section[1] != 8, "object layout: canonical section must have file bytes")
            payload = file_bytes(section[4], section[5])
            require(len(payload) >= 64, "object layout: complete canonical header required")
            words = struct.unpack_from("<8Q", payload, 0)
            return {
                "section_index": index, "name": section_name.decode("ascii"),
                "offset": str(section[4]), "bytes": str(section[5]),
                "payload_sha256": sha(payload), "header_hex": payload[:64].hex(),
                "header_words_u64": [str(value) for value in words],
                "inspector_offset": str(inspector_offset),
                "inspector_bytes": str(inspector_size),
                "whole_section_matches_inspector_extent": (
                    section[4] == inspector_offset and section[5] == inspector_size),
            }, words

        metadata, mw = canonical_section(
            b".hia.interface", stack_view["metadata_at"], stack_view["metadata_bytes"])
        stack, sw = canonical_section(
            b".hia.stack", stack_view["stack_at"], stack_view["stack_bytes"])
        metadata.update(
            interfaces=str(mw[2]), functions=str(mw[3]),
            exports=str(mw[4]), imports=str(mw[5]),
            canonical_bytes_from_observed_header=str(64 + 256 * mw[2]),
            canonical_length_matches=(int(metadata["bytes"]) == 64 + 256 * mw[2]))
        matrix_bytes = sw[2] * ((sw[2] + 7) // 8)
        expected_stack_bytes = 64 + 64 * sw[2] + ((matrix_bytes + 7) // 8) * 8
        stack.update(
            functions=str(sw[2]), row_bytes=str(sw[5]),
            canonical_row_bytes=str((sw[2] + 7) // 8),
            canonical_bytes_from_observed_header=str(expected_stack_bytes),
            canonical_length_matches=(int(stack["bytes"]) == expected_stack_bytes),
            canonical_row_width_matches=(sw[5] == (sw[2] + 7) // 8))
        observation["canonical_metadata"] = metadata
        observation["canonical_stack"] = stack
        observation["fixed_stack_inspector"] = {
            "source_sha256": stack_view["source_sha256"],
            "object_sha256": stack_view["object_sha256"],
            "text_sha256": stack_view["text_sha256"],
            "text_at": str(stack_view["text_at"]),
            "metadata_at": str(stack_view["metadata_at"]),
            "metadata_bytes": str(stack_view["metadata_bytes"]),
            "stack_at": str(stack_view["stack_at"]),
            "stack_bytes": str(stack_view["stack_bytes"]),
            "function_count": str(stack_view["function_count"]),
            "row_bytes": str(stack_view["row_bytes"]),
        }
        observation["whole_identity_matches_stack_inspector"] = (
            sha(raw) == stack_view["object_sha256"])
        observation["status"] = "OBSERVED_COMPLETE_OBJECT_ELF_LAYOUT"
    except Exception as error:
        observation["status"] = "OBJECT_ELF_LAYOUT_OBSERVATION_ERROR"
        observation["error_type"] = type(error).__name__
        observation["error"] = str(error)
    return observation


