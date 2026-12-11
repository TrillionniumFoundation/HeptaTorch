#!/usr/bin/env python3
"""Refusal controls for the conditional source and observed-domain admission."""


def run(marker, actual, historical):
    specialized, relation = marker.specialize(actual, historical)
    marker.need(specialized == historical and relation["complete_actual_body_round_trip_exact"],
                "positive complete native source specialization")
    changes = (
        ("wrong-added-graph", actual.replace(b'{"value":66}', b'{"value":67}', 1), historical),
        ("wrong-boolean-operation", actual.replace(b"bool.or(", b"bool.and(", 1), historical),
        ("wrong-preserve-write-offset", actual.replace(b'{"value":544}', b'{"value":552}', 1), historical),
        ("truncated-actual-body", actual[:-1], historical),
        ("extra-actual-byte", actual + b"\n", historical),
        ("wrong-historical-body", actual, historical.replace(b'{"value":44}', b'{"value":45}', 1)),
    )
    results = []
    for name, candidate, parent in changes:
        marker.need(candidate != actual or parent != historical, "a real changed source control")
        try:
            marker.specialize(candidate, parent)
        except ValueError:
            results.append(dict(name=name, status="REFUSED", actual_sha256=marker.sha(candidate),
                                historical_sha256=marker.sha(parent)))
        else:
            raise AssertionError("damaged source admitted: " + name)
    fact = dict(node=1, op=0, dtype=0, reachable=True)
    for name, facts, role in (
        ("live-graph66-backward", [dict(fact, op=66)], "backward"),
        ("live-graph66-r3", [dict(fact, op=66)], "r3"),
        ("non-F32-r3", [dict(fact, dtype=3)], "r3"),
        ("absent-live-domain", [], "backward"),
    ):
        try:
            marker.validate_domain(facts, role)
        except ValueError:
            results.append(dict(name=name, status="REFUSED"))
        else:
            raise AssertionError("invalid domain admitted: " + name)
    marker.need(len(results) == 10, "six real source mutations and four actual-domain predicate controls")
    return dict(status="PASS_SOURCE_REFUSAL_CONTROLS_ONLY", controls=results,
                native_executed=False, Torch_executed=False, synthetic_controls_grant_no_runtime_PASS=True)
