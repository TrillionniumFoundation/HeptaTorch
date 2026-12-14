          MAX_MEMBERS = 20000
          MAX_TOTAL_UNCOMPRESSED = 34359738368
          MAX_MEMBER_UNCOMPRESSED = 2147483648
          MAX_DIAGNOSTIC_FILE = 2097152
          MAX_DIAGNOSTIC_TOTAL = 8388608
          MAX_DIRECTORY_BYTES = 4194304
          
          def diagnostic_paths():
              names = {"pipeline-launch.stdout", "pipeline-launch.stderr", "pipeline-launch.json"}
              names.update("pipeline/" + name for name in ("initial.json", "result.json", "failure.json"))
              for stage in ("artifact", "product", "derivation", "execution"):
                  prefix = "pipeline/launcher-" + stage + "/"
                  names.update(prefix + name for name in
                               ("intent.json", "first.json", "terminal.json", "stdout", "stderr"))
              prefix = "pipeline/execution/"
              names.update(prefix + name for name in (
                  "initial.json", "result.json", "failure.json", "fresh-environment.stdout",
                  "fresh-environment.stderr", "fresh-environment-launcher.json", "installed-inputs.json",
                  "actual-disk-before-materialization.json", "actual-disk-before-SOURCE.json",
                  "actual-disk-before-cold.json", "create-independent-alias.json",
                  "mount-independent-alias.json", "unmount-independent-alias.json",
                  "SOURCE-verification.json", "cold-verification.json"))
              for stage in ("SOURCE", "cold"):
                  prefix = "pipeline/execution/" + stage + "/"
                  names.update(prefix + name for name in (
                      "request.json", "stdin.bin", "unit-before.json", "launch-intent.json",
                      "first.json", "terminal.json", "bounded-stop.json", "start.stdout", "start.stderr"))
                  names.update(prefix + "child/" + name for name in
                               ("before.json", "first.json", "terminal.json", "failure.json"))
              return names
          
          def read_diagnostics(archive):
              # Parse only after the whole fixed compressed ZIP SHA was verified.
              # No member is extracted to disk or imported/executed.
              requested = diagnostic_paths()
              rows, selected, missing, actual_names = [], {}, [], set()
              total = 0
              with zipfile.ZipFile(io.BytesIO(archive), "r") as source:
                  members = source.infolist()
                  need(0 < len(members) <= MAX_MEMBERS, "bounded complete original ZIP directory")
                  for index, member in enumerate(members):
                      name = member.filename
                      need(name == member.orig_filename and isinstance(name, str) and name
                           and len(name.encode("utf-8")) <= 4096 and "\\" not in name
                           and "\x00" not in name and not name.startswith("/"),
                           "complete ordinary original member path")
                      stripped = name[:-1] if member.is_dir() else name
                      parts_ = PurePosixPath(stripped).parts
                      need(parts_ and all(part not in ("", ".", "..") for part in parts_)
                           and "/".join(parts_) == stripped and stripped not in actual_names,
                           "unique canonical original member path")
                      actual_names.add(stripped)
                      mode = member.external_attr >> 16
                      kind = stat.S_IFMT(mode)
                      need(not (member.flag_bits & 1) and member.compress_type in (0, 8),
                           "unencrypted stored or DEFLATE original member")
                      need(kind in (0, stat.S_IFREG, stat.S_IFDIR)
                           and not (member.is_dir() and kind == stat.S_IFREG)
                           and not (not member.is_dir() and kind == stat.S_IFDIR),
                           "ordinary file or directory; never symbolic/special link")
                      need(0 <= member.file_size <= MAX_MEMBER_UNCOMPRESSED
                           and 0 <= member.compress_size <= len(archive)
                           and 0 <= member.header_offset < len(archive),
                           "bounded complete original directory extents")
                      need(not member.is_dir() or member.file_size == 0, "empty directory entry")
                      total += member.file_size
                      need(total <= MAX_TOTAL_UNCOMPRESSED, "whole declared uncompressed bound")
                      chosen = name in requested and not member.is_dir()
                      rows.append(dict(index=index, name=name, directory=member.is_dir(),
                          bytes=member.file_size, compressed_bytes=member.compress_size,
                          compression=member.compress_type, CRC32=member.CRC, flag_bits=member.flag_bits,
                          external_attr=member.external_attr, create_system=member.create_system,
                          create_version=member.create_version, extract_version=member.extract_version,
                          header_offset=member.header_offset, timestamp=list(member.date_time),
                          extra=pin(member.extra), comment=pin(member.comment), selected=chosen))
                  selected_rows = [row for row in rows if row["selected"]]
                  need(selected_rows, "at least one original diagnostic file")
                  need(all(row["bytes"] <= MAX_DIAGNOSTIC_FILE for row in selected_rows)
                       and sum(row["bytes"] for row in selected_rows) <= MAX_DIAGNOSTIC_TOTAL,
                       "all selected diagnostic files fit complete, untruncated byte bounds")
                  for row in selected_rows:
                      with source.open(members[row["index"]], "r") as stream:
                          raw = stream.read(row["bytes"] + 1)
                          need(len(raw) == row["bytes"] and stream.read(1) == b"",
                               "selected original member complete size, CRC and EOF")
                      selected["original-members/" + row["name"]] = raw
                      row["complete_body"] = pin(raw)
                  file_names = {row["name"] for row in rows if not row["directory"]}
                  missing = sorted(requested - file_names)
              directory = dict(schema="heptatorch.own1565.original-artifact-diagnostic-directory.v1",
                  original_ZIP=dict(bytes=ZIP_BYTES, sha256=ZIP_SHA256), directory_entries=len(rows),
                  ordinary_files=sum(not row["directory"] for row in rows),
                  declared_uncompressed_bytes=total, entries=rows,
                  exact_requested_paths=sorted(requested), absent_requested_paths=missing,
                  selected_paths=sorted(row["name"] for row in rows if row["selected"]),
                  selection_rule="Only the complete explicit diagnostic_paths set; no arbitrary suffix search",
                  selected_contents_complete=True, all_member_contents_read=False,
                  no_extraction=True, no_product_execution=True)
              directory_raw = (json.dumps(directory, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
              need(len(directory_raw) <= MAX_DIRECTORY_BYTES, "complete directory JSON bound")
              return directory_raw, selected, directory
          
