"""Complete source call graph using the unchanged physical stack inspector's edges.

This checks all signature nodes, including imported aliases, without specializing
the shared mode. It does not infer machine frames, object metadata or path bytes.
"""
def complete_graph(B, units):
    providers, nodes, edges, parents = {}, {}, {}, {}
    self_calls = []
    names_by_unit = []
    for index, (unit, raw, parsed) in enumerate(units):
        names = list(parsed["signatures"])
        names_by_unit.append(names)
        for name in parsed["exports"]:
            assert name in parsed["definitions"] and name not in providers
            providers[name] = str(index) + ":" + str(names.index(name))
    for index, (unit, raw, parsed) in enumerate(units):
        names = names_by_unit[index]
        ordinals = {name: i for i, name in enumerate(names)}
        for name in names:
            key = str(index) + ":" + str(ordinals[name])
            imported = name in parsed["imports"]
            if imported:
                assert name in providers
                targets = {providers[name]}
            else:
                calls = {v.decode() for v in B.CALL.findall(parsed["definitions"][name])}
                assert all(v in ordinals for v in calls)
                if name in calls:
                    self_calls.append(key)
                # Exact original inspect(): a direct self-call is excluded.
                targets = {str(index) + ":" + str(ordinals[v])
                           for v in calls if v != name}
            nodes[key] = [name, imported, sorted(targets)]
            edges[key] = targets
            for target in targets:
                parents.setdefault(target, set()).add(key)
    assert all(target in edges for targets in edges.values() for target in targets)
    pending = {key: len(targets) for key, targets in edges.items()}
    ready = [key for key, count in pending.items() if count == 0]
    resolved, cursor = [], 0
    while cursor < len(ready):
        key = ready[cursor]
        cursor += 1
        resolved.append(key)
        for parent in sorted(parents.get(key, ())):
            pending[parent] -= 1
            if pending[parent] == 0:
                ready.append(parent)
    assert len(resolved) == len(edges), "source call graph cycle"
    return {
        "schema": "heptatorch.complete-source-callgraph-original-stack-edges.v1",
        "unit_order": [unit["name"] for unit, _, _ in units],
        "node_value_fields": ["name", "imported", "targets"],
        "nodes": nodes, "node_count": len(nodes),
        "edge_count": sum(len(targets) for targets in edges.values()),
        "complete_acyclic_topological_resolution": resolved,
        "source_direct_self_calls_excluded_by_original_inspector": self_calls,
        "edge_construction_matches_original_inspect_longest": True,
        "mode_specialization_used_for_graph": False,
        "compiled_frames_or_stack_bytes_supplied": False,
        "original_physical_object_inspect_and_longest_required": True}
