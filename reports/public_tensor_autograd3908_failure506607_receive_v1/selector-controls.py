def selector_controls(receiver, contract):
    """Small explicit metadata fixtures; no original artifact or diagnostic bytes."""
    root = contract["journal_selection"]["prefix"]
    required = contract["journal_selection"]["required_suffixes"]
    optional = contract["journal_selection"]["optional_suffixes"]
    members = {name: dict(kind="file", size=0, sha256=hashlib.sha256(b"").hexdigest())
               for name in contract["required_members"]}
    for number in range(3):
        journal = root + "explicit-non-native-session-" + str(number)
        for suffix in required + optional:
            members[journal + "/" + suffix] = dict(kind="file", size=0,
                sha256=hashlib.sha256(b"").hexdigest())
    unrelated = [
        root + "explicit-non-native-session-0/session/owner-program",
        "runner-temp/hia-public-tensor-autograd-main3908/autograd/a/actual/captures/0.json",
        "runner-temp/hia-public-tensor-autograd-main3908-native/public-cli.json",
    ]
    for name in unrelated:
        members[name] = dict(kind="file", size=1, sha256=hashlib.sha256(b"x").hexdigest())
    expected = sorted(set(members) - set(unrelated))
    actual = receiver.select_original_members(contract, members)
    need(actual == expected and len(actual) == 44,
         "all44 explicit metadata originals and no unrelated bytes")
    results = [dict(name="complete-three-session-selector", expected=expected, actual=actual,
                    original_artifact_read=False, NON_NATIVE=True)]
    without_optional = {name: row for name, row in members.items()
                        if not any(name.endswith("/" + suffix) for suffix in optional)}
    selected = receiver.select_original_members(contract, without_optional)
    need(len(selected) == 35 and set(selected) == set(expected) - (set(members) - set(without_optional)),
         "only genuinely absent optional diagnostic files are absent")
    results.append(dict(name="absent-optional-dtype-diagnostics", complete_selected=selected,
                        original_artifact_read=False, NON_NATIVE=True))
    failures = []
    for label in ("missing-process-receipt", "missing-request-stream",
                  "required-stream-symlink", "fourth-runtime-root",
                  "nested-runtime-root", "changed-fixed-contract-selector"):
        candidate = {name: dict(row) for name, row in members.items()}
        selected_contract = json.loads(json.dumps(contract))
        if label == "missing-process-receipt":
            del candidate[contract["required_members"][2]]
        elif label == "missing-request-stream":
            del candidate[root + "explicit-non-native-session-0/session/requests.frames.bin"]
        elif label == "required-stream-symlink":
            candidate[root + "explicit-non-native-session-0/session/responses.frames.bin"]["kind"] = "symlink"
        elif label == "fourth-runtime-root":
            candidate[root + "extra/runtime.json"] = dict(kind="file", size=0)
        elif label == "nested-runtime-root":
            old = root + "explicit-non-native-session-2/runtime.json"
            candidate[root + "nested/extra/runtime.json"] = candidate.pop(old)
        else:
            selected_contract["selected_prefixes"] = ["runner-temp/"]
        try:
            receiver.select_original_members(selected_contract, candidate)
        except ValueError as error:
            failures.append(dict(name=label, refused=True, type=type(error).__name__,
                message=str(error), original_artifact_read=False, NON_NATIVE=True))
        else:
            raise AssertionError("fixed selector admitted explicit invalid metadata: " + label)
    need(len(failures) == 6, "all six exact synthetic selector refusals")
    return dict(complete_positives=results, complete_refusals=failures,
                positive_count=2, refusal_count=6, original_artifact_read=False, NON_NATIVE=True)

