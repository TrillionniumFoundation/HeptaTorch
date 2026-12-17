"""Replay an unchanged historical expected4 assertion as an actual retained FAIL."""
import struct
import binding as b


def error_record(error):
    return dict(type=type(error).__name__, message=str(error))


def exact_refusal(request, response, wire, error, opcode):
    b.need(error_record(error) == dict(type="ValueError", message="unassigned opcode remains rejected"),
           "only the exact historical unknown-opcode assertion failed")
    b.need(len(request) >= 48, "complete fixed original request")
    source = struct.unpack_from("<Q", request, 40)[0]
    b.need(request == wire.packet([(opcode, source)]), "same original valid-source and six-zero request words")
    status, records = wire.parse(response)
    b.need(status == {125: 1, 127: 10}[opcode] and records == [],
           "exact actual assigned-route refusal, not an arbitrary expected failure")
    return dict(opcode=opcode, historical_expected_status=4, actual_status=status,
                original_assertion=error_record(error), original_classification="FAIL",
                complete_original_owner_rollback_reexecuted=True)


def exact_failure(session, wire, error, opcode):
    b.need(session.at > 0, "a complete actually recorded request precedes the original assertion")
    return exact_refusal(session.requests[session.at - 1], session.responses[session.at - 1],
                         wire, error, opcode)


def replay_recipe(name, recipe, observer, parameters, session, saved):
    result = None
    if name == "packet-controls":
        try:
            recipe(observer, *parameters)
        except ValueError as error:
            proof = exact_failure(session, observer.wire, error, 125)
            b.need(saved.get("result") is None and saved["error"]["type"] == proof["original_assertion"]["type"]
                   and saved["error"]["message"] == proof["original_assertion"]["message"]
                   and isinstance(saved["error"]["traceback"], str)
                   and saved["error"]["traceback"].endswith("ValueError: unassigned opcode remains rejected\n")
                   and "finish_error" not in saved, "retain the entire original failure and clean actual transport")
        else:
            raise ValueError("the original expected4 contract unexpectedly passed")
    else:
        result = recipe(observer, *parameters)
    return result, session.finish()
