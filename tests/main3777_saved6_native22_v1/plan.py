"""Complete finite original17 public path census; this does not execute HIA or native."""
def plan(recipe, index):
    events, observations, live = [], [], []
    query_opcode = "original-dtype/private-aware-202-or-147"

    def event(opcode, label, expected_status=0):
        events.append(dict(label=label, opcode=opcode, expected_status=expected_status))

    def tensor(label):
        observations.append(label)
        event(query_opcode, label + ":query")
        event(query_opcode, label + ":read")

    def create(name, row):
        event(147, "create:" + name)
        live.append(name)
        if row["requires"]:
            event(202, "enable-required:" + name)

    event(53, "initial-complete-Owner-audit")
    for name, row in recipe["inputs"].items():
        create(name, row)
        tensor("input:" + name)
    create("seed", recipe["seed"])
    tensor("seed-before")
    completed = True
    for operation in recipe["operations"]:
        refusal = recipe.get("forward_refusal", {})
        status = refusal["error"] if refusal.get("name") == operation["name"] else 0
        event(32, "forward:" + operation["name"], status)
        if status:
            completed = False
            break
        live.append(operation["name"])
        tensor("forward-result:" + operation["name"])
        event(53, "Owner-after-forward:" + operation["name"])
    required = [name for name, row in recipe["inputs"].items() if row["requires"]]
    if completed:
        event(94, "current-nonleaf-retention-remains-disabled")
        if "wrong_seed" in recipe:
            create("wrong-seed", recipe["wrong_seed"])
            event(57, "wrong-seed-atomic-refusal", recipe["wrong_seed_expected_error"])
        if "pre_backward_mutation" in recipe:
            tensor("before-Saved-Version-mutation")
            event(201, "public-inplace-no-grad-fill")
            tensor("after-Saved-Version-mutation")
        failure = recipe.get("backward_expected_error", 0)
        event(57, "backward-first-retained", failure)
        if not failure:
            for name in required:
                event(91, "first-get-gradient:" + name)
                live.append("first-gradient:" + name)
                tensor("first-gradient:" + name)
            event(53, "Owner-first-backward-all-gradients")
            for name in required:
                event(92, "clear-first-binding:" + name)
            event(53, "Owner-first-clear-with-held-public-gradients")
            for name in required:
                tensor("held-first-after-clear:" + name)
            event(57, "backward-second-freeing")
            for name in required:
                event(91, "second-get-gradient:" + name)
                live.append("second-gradient:" + name)
                tensor("second-gradient:" + name)
            for name in required:
                tensor("held-first-after-second:" + name)
            for name in required:
                event(92, "clear-second-binding:" + name)
            event(53, "Owner-second-clear")
            event(57, "after-freed-ordinary57", recipe["freed_backward_expected_error"])
        else:
            for name in required:
                event(91, "refused-backward-zero-gradient:" + name)
    else:
        for name in required:
            event(91, "refused-forward-zero-gradient:" + name)
    tensor("seed-after-all-graph-actions")
    for name in recipe["inputs"]:
        tensor("input-final-before-release:" + name)
    for role in reversed(live):
        event(202, "release-public:$" + "{" + role + "}")
        event(147, "released-public-handle-refusal:$" + "{" + role + "}", 1)
    event(53, "final-complete-Owner-audit")
    refused = sum(row["expected_status"] != 0 for row in events)
    return dict(index=index, name=recipe["name"], complete_noninitial_event_templates=events,
                complete_tensor_observation_labels=observations,
                public_frames=1 + len(events), public_commands=len(events), refusals=refused,
                owner_observations=1 + len(events) + 2 * refused, tensors=len(observations),
                source="independent complete original-runner path census; neither HIA nor native executed")

LEGACY_CASE_NAME = "f32-three-matmul-all-rank2-legacy-inline-freed10-contract"


def plan_current(recipe, index):
    """Only new case20 selects the original inline legacy-family release protocol."""
    result = plan(recipe, index)
    selected = index == 20
    if selected != (recipe["name"] == LEGACY_CASE_NAME):
        raise ValueError("exact index20 legacy inline protocol fixture")
    if selected:
        labels = {"release-public:${" + row["name"] + "}" for row in recipe["operations"]}
        changed = 0
        for event in result["complete_noninitial_event_templates"]:
            if event["label"] in labels:
                if event["opcode"] != 202 or event["expected_status"] != 0:
                    raise ValueError("entire original successful operation release event")
                event["opcode"] = "recognized-legacy-inline-op25-release147/5-or-original202/4"
                changed += 1
        if changed != len(recipe["operations"]):
            raise ValueError("every complete current operation release event")
        inputs = recipe["inputs"]
        if list(inputs) != ["a", "b", "c"] or any(
                row["dtype"] != 0 or row["requires"] != 1 or len(row["shape"]) != 2
                for row in inputs.values()):
            raise ValueError("exact separately bound original147-created input population")
        queries = {phase + name + ":" + action for name in inputs
                   for phase in ("input:", "input-final-before-release:")
                   for action in ("query", "read")}
        releases = {"release-public:${" + name + "}" for name in inputs}
        query_count = release_count = 0
        for event in result["complete_noninitial_event_templates"]:
            if event["label"] in queries:
                if event["opcode"] != "original-dtype/private-aware-202-or-147" or event["expected_status"] != 0:
                    raise ValueError("whole original input query/read event")
                event["opcode"] = 147
                query_count += 1
            elif event["label"] in releases:
                if event["opcode"] != 202 or event["expected_status"] != 0:
                    raise ValueError("whole original input release event")
                event["opcode"] = "observed-original147-created-inline-leaf-release147/5"
                release_count += 1
        if (query_count, release_count) != (12, 3):
            raise ValueError("all twelve bound input query/read and three original147/5 releases")
    return result

def plan_saved6(recipe, index):
    """Preserve all original plans; add only two explicitly named error-prefix lifecycles."""
    result = plan_current(recipe, index)
    if index not in (13, 21):
        return result
    if recipe["no_gradient_committed_on_refusal"] is not False or not recipe["name"].endswith("-audited-Saved6-prefix-commit"):
        raise ValueError("two separately named Saved6 compatibility recipes only")
    events = result["complete_noninitial_event_templates"]
    for name in ("a", "b", "c"):
        label = "refused-backward-zero-gradient:" + name
        selected = [event for event in events if event["label"] == label]
        if len(selected) != 1 or selected[0] != dict(label=label, opcode=91, expected_status=0):
            raise ValueError("one original complete post-refusal getter per leaf")
        selected[0]["label"] = "saved6-get-gradient:" + name
    points = [at for at, event in enumerate(events) if event["label"] == "saved6-get-gradient:c"]
    if len(points) != 1:
        raise ValueError("complete selected c getter position")
    query = "original-dtype/private-aware-202-or-147"
    extra = [
        dict(label="saved6-prefix-gradient:c:query", opcode=query, expected_status=0),
        dict(label="saved6-prefix-gradient:c:read", opcode=query, expected_status=0),
        dict(label="Owner-after-Saved6-prefix-commit", opcode=53, expected_status=0),
        dict(label="clear-Saved6-prefix-binding:c", opcode=92, expected_status=0),
        dict(label="get-cleared-Saved6-binding:c", opcode=91, expected_status=0),
        dict(label="saved6-held-after-clear:c:query", opcode=query, expected_status=0),
        dict(label="saved6-held-after-clear:c:read", opcode=query, expected_status=0),
        dict(label="Owner-after-Saved6-prefix-clear", opcode=53, expected_status=0),
    ]
    events[points[0] + 1:points[0] + 1] = extra
    released = next(at for at, event in enumerate(events) if event["label"].startswith("release-public:"))
    events[released:released] = [
        dict(label="release-public:$" + "{saved6-gradient:c}", opcode=202, expected_status=0),
        dict(label="released-public-handle-refusal:$" + "{saved6-gradient:c}", opcode=147, expected_status=1),
    ]
    observations = result["complete_tensor_observation_labels"]
    at = observations.index("seed-after-all-graph-actions")
    observations[at:at] = ["saved6-prefix-gradient:c", "saved6-held-after-clear:c"]
    refused = sum(row["expected_status"] != 0 for row in events)
    result.update(public_commands=len(events), public_frames=1 + len(events),
                  refusals=refused, atomic_refusals=refused - 1, prefix_commits=1,
                  owner_observations=1 + len(events) + 2 * refused, tensors=len(observations),
                  source="complete Saved6 prefix plan; original20 plans preserved; no execution inferred")
    return result
