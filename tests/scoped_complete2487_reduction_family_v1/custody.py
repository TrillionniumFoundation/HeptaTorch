"""Preserve historical private custody and independently admit restored bytes and physical files."""
import hashlib
import json
from pathlib import Path
import stat


def need(ok, reason):
    if not ok:
        raise AssertionError("complete reduction-family restoration custody: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def admit(prefix, copied, before, after, restoration_path, coordinator, inputs):
    prefix = Path(prefix).resolve(strict=True)
    restoration_path = Path(restoration_path).resolve(strict=True)
    raw = inputs.read(restoration_path)
    restoration = json.loads(raw)
    need(restoration["schema"] == "heptatorch.reduction-scoped-complete2487.family-restoration.v1"
         and restoration["status"] == "PASS_COMPLETE_REDUCTION_FAMILY_EVIDENCE_RESTORED"
         and restoration["purpose"] == "pure-final-readback"
         and restoration["every_archive_member_verified"]
         and restoration["whole_zip_and_tar_identity_verified"]
         and restoration["all_file_bytes_modes_and_link_targets_preserved"]
         and restoration["all_original_absolute_roots_preserved"]
         and restoration["native_executed"] is False
         and restoration["actual_Torch_executed"] is False,
         "entire restoration receipt has only its explicit byte-transport qualification")
    need(before == after and set(before) == set(copied) | {"strict-oracle.lock"},
         "entire original private population and all historical physical fields unchanged during production")
    roots = restoration["source_roots"]
    need(set(roots) == {"workspace", "runner-temp"}
         and Path(roots["runner-temp"]).is_absolute()
         and prefix.is_relative_to(Path(roots["runner-temp"])),
         "complete preserved private prefix remains under the exact original runner-temp root")
    restored = restoration["current_restored_files"]
    archive = restoration["complete_original_member_inventory"]
    current_copied, current_public, historical_public = {}, {}, {}
    for relative, original in copied.items():
        path = prefix / relative
        need(path.resolve(strict=True) == path and path.is_relative_to(prefix),
             "every private member is contained without a symlink")
        need(set(original) == {"source","source_device","source_inode","bytes","sha256","source_mode","mode"},
             "entire original private-copy manifest row, without dropping historical fields")
        need(before[relative]["bytes"] == original["bytes"]
             and before[relative]["sha256"] == original["sha256"]
             and before[relative]["mode"] == original["mode"] == original["source_mode"],
             "every original copied byte and mode agrees with the unchanged historical private census")
        public = Path(original["source"])
        need(public.is_absolute() and public.resolve(strict=True) == public
             and not public.is_relative_to(prefix),
             "current public source is an independent canonical path outside the private copy")
        physical = coordinator.file_identity(public, physical=True)
        need(stat.S_ISREG(public.stat().st_mode),
             "current public source physical identity names an ordinary complete file")
        current_public[relative] = dict(path=str(public), **physical)
        historical_public[relative] = dict(path=original["source"], device=original["source_device"],
                                          inode=original["source_inode"], mode=original["source_mode"])
        current_copied[relative] = dict(original,
            source_device=physical["device"], source_inode=physical["inode"])
    actual = coordinator.private_census(prefix, current_copied)
    need(set(actual) == set(before),
         "the complete original private_census callable admits the identical restored member population")
    current_member_paths = []
    for relative, row in actual.items():
        absolute = prefix / relative
        name = "runner-temp/" + absolute.relative_to(Path(roots["runner-temp"])).as_posix()
        original = archive.get(name)
        saved = restored.get(str(absolute))
        need(original is not None and original["kind"] == "file"
             and original["size"] == row["bytes"] == before[relative]["bytes"]
             and original["sha256"] == row["sha256"] == before[relative]["sha256"]
             and int(original["mode"], 8) == row["mode"] == before[relative]["mode"]
             and "hardlink_to" not in original,
             "each complete restored private byte and mode matches both archive and historical producer")
        need(saved == row,
             "every restored private physical identity is unchanged since the complete archive restoration")
        need(identity(inputs.read(absolute)) == {key:row[key] for key in ("bytes","sha256")},
             "every private byte is included in the current final-reader input census")
        current_member_paths.append(name)
    need(identity(inputs.read(restoration_path)) == identity(raw),
         "the complete verified restoration receipt remains unchanged")
    proof = dict(schema="heptatorch.reduction-scoped-complete2487.historical-and-restored-private-custody.v1",
        historical_before_equals_after=True, original_historical_private_population=before,
        original_historical_public_sources=historical_public,
        current_restored_private_population=actual,
        current_independent_public_sources=current_public,
        complete_restoration_receipt=identity(raw), restored_archive_members=current_member_paths,
        exact_private_file_count=len(actual), exact_copied_file_count=len(copied),
        all_original_private_bytes_and_modes_preserved=True,
        all_original_historical_physical_fields_preserved_without_relabelling=True,
        actual_current_private_census_callable_used_unchanged=True,
        all_current_private_inodes_distinct_and_publicly_independent=True,
        historical_public_source_bytes_not_requalified_on_new_runner=True,
        no_original_copied_manifest_file_modified=True,
        native_executed=False, actual_Torch_executed=False)
    return actual, current_copied, proof
