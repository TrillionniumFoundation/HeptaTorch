def select_original_members(contract, members):
    root = "runner-temp/hia-public-tensor-autograd-main3908/"
    prefix = root + "autograd/a/actual/journals/"
    process_prefix = root + "autograd/a/process/"
    expected_exact = [
        root + "autograd/report.json",
        root + "autograd/a/actual/report.json",
        root + "autograd/a/process/owner.json",
        root + "autograd/a/process/owner.json.request.json",
        root + "autograd/a/process/stdout.raw",
        root + "autograd/a/process/stderr.raw",
        root + "getw-source-controls.json",
        root + "reference-warning-source-controls.json",
        root + "source.json",
        root + "installation/installation.json",
        root + "archive-source-custody.json",
    ]
    required_suffixes = [
        "runtime.json", "request-events.jsonl", "request-events-readback.json",
        "runtime-state.json", "admission.json",
        "session/requests.frames.bin", "session/responses.frames.bin",
        "session/transport.json",
    ]
    optional_suffixes = [
        "dtype/native-close.json", "dtype/object-calls.raw", "dtype/native-calls.raw",
    ]
    need(contract["selected_prefixes"] == [process_prefix]
         and contract["selected_exact_paths"] == expected_exact
         and contract["required_members"] == expected_exact
         and contract["journal_selection"] == dict(prefix=prefix,
             required_suffixes=required_suffixes, optional_suffixes=optional_suffixes,
             complete_sessions=3),
         "one fixed failed Autograd source-bound diagnostic selection")
    regular = {name for name, row in members.items() if row["kind"] == "file"}
    roots = sorted(name[:-len("/runtime.json")] for name in regular
                   if name.startswith(prefix) and name.endswith("/runtime.json"))
    need(len(roots) == len(set(roots)) == 3
         and all(name.startswith(prefix) and "/" not in name[len(prefix):]
                 and name[len(prefix):] for name in roots),
         "the three complete dynamic journal roots created by the original observer")
    required = set(expected_exact)
    for journal in roots:
        required.update(journal + "/" + suffix for suffix in required_suffixes)
    need(required <= regular, "every original failure report and complete required session stream exists")
    selected = required | {name for name in regular if name.startswith(process_prefix)}
    for journal in roots:
        selected.update(journal + "/" + suffix for suffix in optional_suffixes
                        if journal + "/" + suffix in regular)
    need(all(name.startswith(root) for name in selected),
         "selected original bytes remain below the exact failed Autograd output")
    return sorted(selected)

