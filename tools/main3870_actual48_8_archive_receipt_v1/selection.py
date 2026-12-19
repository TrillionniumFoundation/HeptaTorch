"""Select every original wide48/8 report and exact case-wire file; never execute archived code."""
from pathlib import PurePosixPath

APP = "applications/wide48-8"
CASE_FILES = ("report.json", "transport.json", "stderr.bin", "stdout-after-eof.bin",
              "requests.frames.bin", "responses.frames.bin", "frames.json")
PROFILE_FILES = ("result.json", "observed/report.json", "observed/native/report.json",
                 "qualification/report.json")

def require(ok, message):
    if not ok:
        raise AssertionError("fixed main3870 complete application selection: " + message)

def exact_windows():
    context = [
        APP + "/report.json", APP + "/outer-context.json",
        APP + "/source-admission/report.json",
        APP + "/historical-reference/report.json",
        APP + "/image-admission/report.json",
        APP + "/historical-reference/complete-originals/inputs/fixed48-reference.json",
        APP + "/historical-reference/complete-originals/inputs/fixed65-wide8-reference.json",
    ]
    labels = ["source", "reference-restoration", "image-admission"]
    windows = [dict(index=0, role="complete_application_context_and_full_references",
                    required=context, case_ordinals=[])]
    for side in ("a", "b"):
        for profile, count in (("public48", 48), ("wide8", 8)):
            prefix = APP + "/" + side + "/" + profile
            context.extend(prefix + "/" + leaf for leaf in PROFILE_FILES)
            labels.extend((side + "/" + profile + "/native", side + "/" + profile + "/pure"))
            for first in range(0, count, 16):
                ordinals = list(range(first, min(first + 16, count)))
                names = [prefix + "/observed/native/" + ("%02d" % ordinal) + "/" + leaf
                         for ordinal in ordinals for leaf in CASE_FILES]
                windows.append(dict(index=len(windows), role="complete_original_case_wire_files",
                    side=side, profile=profile, case_ordinals=ordinals, required=names))
    context.extend(APP + "/processes/" + label + "/" + leaf
                   for label in labels for leaf in ("runner.json", "runner.stdout", "runner.stderr"))
    for window in windows:
        window["required"] = sorted(window["required"])
        require(window["required"] == sorted(set(window["required"])),
                "exact original window population has no duplicate")
        require(0 < len(window["required"]) <= 128, "original128 selected-file window bound")
        for path in window["required"]:
            p = PurePosixPath(path)
            require(not p.is_absolute() and str(p) == path and ".." not in p.parts,
                    "exact contained original path")
    names = [name for window in windows for name in window["required"]]
    require(len(windows) == 9 and len(names) == len(set(names)) == 840,
            "one context and eight complete-case windows cover840 originals exactly")
    require(sum(len(w["case_ordinals"]) for w in windows) == 112,
            "all112 original native cases retained, sixteen cases at most per window")
    require(sum(len(w["required"]) for w in windows[1:]) == 784,
            "all seven original case files for every actual case")
    return windows

def bind_manifest(archive, limits):
    rows = archive["complete_files"]
    require(type(rows) is list and len(rows) == 4385, "exact4385 original archive rows")
    table = {row["path"]: row for row in rows}
    require(len(table) == len(rows), "complete original manifest has no duplicate path")
    windows = exact_windows()
    total = 0
    for window in windows:
        missing = [name for name in window["required"] if name not in table]
        require(not missing, "every whole original case/context file exists: " + repr(missing))
        selected = [table[name] for name in window["required"]]
        raw = sum(row["identity"]["bytes"] for row in selected)
        require(len(selected) <= limits["maximum_selected_file_count"]
                and all(row["identity"]["bytes"] <= limits["maximum_member_bytes"] for row in selected),
                "all original per-file/count bounds; actual windows preserve raw totals separately")
        window["complete_original_rows"] = selected
        window["whole_original_bytes"] = raw
        window["logical_group_may_span_transport_windows"] = raw > limits["maximum_selected_original_bytes"]
        total += raw
    require(total <= limits["maximum_all_window_original_bytes"],
            "explicit finite cumulative original-data bound across separate windows")
    return dict(schema="heptatorch.main3870.complete-application-window-selection.v1",
        complete_archive_file_count=4385, complete_windows=windows,
        complete_selected_original_file_count=840, complete_native_cases=112,
        complete_case_wire_original_files=784, complete_context_and_reference_files=56,
        cumulative_whole_original_bytes=total, all_original_paths_once=True,
        logical_selection_groups=9, transport_windows_are_derived_from_complete_actual_bytes=True,
        original_single_receipt_window_limits_preserved=True,
        original_inline79_receiver_unchanged=True, native_reexecuted=False,
        Torch_reexecuted=False, qualifier_reexecuted=False,
        archived_code_executed=False, qualification="TRANSPORT_PLAN_ONLY")

def inspect_manifest(archive, limits):
    rows = archive["complete_files"]
    require(type(rows) is list and len(rows) == 4385, "complete4385 manifest before selection diagnostic")
    table = {row["path"]: row for row in rows}
    require(len(table) == len(rows), "all original manifest paths unique before diagnostic")
    groups, all_rows, missing = [], [], []
    for group in exact_windows():
        current_missing = [name for name in group["required"] if name not in table]
        present = [table[name] for name in group["required"] if name in table]
        groups.append(dict(logical_group=group, complete_present_original_rows=present,
            missing_original_paths=current_missing,
            actual_complete_present_bytes=sum(row["identity"]["bytes"] for row in present),
            complete_over_member_bound=[row for row in present
                if row["identity"]["bytes"] > limits["maximum_member_bytes"]]))
        all_rows.extend(present); missing.extend(current_missing)
    return dict(schema="heptatorch.main3870.original-selection-diagnostic.v1",
        complete_original_archive_file_count=4385, complete_logical_groups=groups,
        exact_required_original_file_count=840, actual_present_original_files=len(all_rows),
        complete_missing_original_paths=missing,
        actual_present_original_bytes=sum(row["identity"]["bytes"] for row in all_rows),
        complete_limits=limits, cumulative_byte_bound_pass=
            sum(row["identity"]["bytes"] for row in all_rows) <= limits["maximum_all_window_original_bytes"],
        all_original_file_bytes_known_from_full_manifest=True,
        original_payloads_received=False, native_reexecuted=False, qualification="MANIFEST_ONLY")
