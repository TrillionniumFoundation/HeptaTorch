"""Static value-core input scope; never inspect observations or predicted results."""


def route(request, requests):
    args = request["args"]
    if request["kwargs"]:
        return "frontend_observation_only"
    if request["operation"] == "construct" and len(args) in (1, 2):
        first = args[0]
        if (first["kind"] != "str"
                or any(ord(char) == 0 or ord(char) > 127 for char in first["value"])):
            return "frontend_observation_only"
        if len(args) == 1:
            return "parser"
        second = args[1]
        if second["kind"] == "none":
            return "explicit_index"
        if second["kind"] == "int" and -(2**63) <= int(second["value"]) < 2**63:
            return "explicit_index"
        return "frontend_observation_only"
    if request["operation"] in ("eq", "ne", "lt", "le", "gt", "ge") and len(args) == 2:
        if all(value["kind"] == "device_ref"
               and type(value["value"]) is int and 0 <= value["value"] < request["index"]
               and route(requests[value["value"]], requests) in ("parser", "explicit_index")
               for value in args):
            return "value_comparison"
    return "frontend_observation_only"


def partition(requests):
    if [row["index"] for row in requests] != list(range(len(requests))):
        raise ValueError("complete ordered device recipe indices required")
    return {row["index"]: route(row, requests) for row in requests}


def declare(requests):
    rows, counts, groups = [], {}, {}
    for request in requests:
        selected = route(request, requests)
        counts[selected] = counts.get(selected, 0) + 1
        group = groups.setdefault(request["group"], {})
        group[selected] = group.get(selected, 0) + 1
        rows.append(dict(index=request["index"], route=selected))
    return dict(schema="heptatorch.device-value.static-python-input-scope.v1",
        requests=len(requests), counts=counts, groups=groups, rows=rows,
        only_result_free_recipe_inputs_read=True, no_observed_outcome_filtering=True,
        frontend_observations_candidate_completion_credit=0,
        candidate_or_reference_qualification_transferred=False)
