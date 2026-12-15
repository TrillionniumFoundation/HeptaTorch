"""Run the actual public step while retaining the original complete case predicates."""
import hashlib
import json

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def invoke(case, frontend, client, label, readonly):
    commands = [case.command()]
    expected_request = case.wire.packet(commands)
    exchanges = []
    before = case.owner(label + "-before") if readonly else None
    def exchange(request):
        need(type(request) is bytes and request == expected_request and not exchanges,
             "the actual public options step sends exactly the original single mode-1 request")
        response = case.session.exchange(request)
        status, records = case.wire.parse(response)
        call = dict(label=label, frame=case.session.frames, expected_status=0, actual_status=status,
                    request_sha256=sha(request), response_sha256=sha(response), commands=1)
        case.calls.append(call)
        if readonly:
            after = case.owner(label + "-after")
            unchanged = before["length"] == after["length"] and before["bytes"] == after["bytes"]
            call.update(whole_owner_unchanged=unchanged,
                        pointer_before=before["pointer"], pointer_after=after["pointer"])
            need(unchanged, (label, "complete Owner equality"))
        need(status == 0, (case.sample["id"], label, "native status", status, 0))
        need(len(records) == 1 and records[0]["opcode"] == commands[0][0],
             (label, "complete ordered replies"))
        exchanges.append(dict(request=request, response=response, record=records[0]))
        return response

    api = frontend.OwnedSGDStep(exchange, case.optimizer)
    error = None
    exception_outcome = None
    try:
        returned = api.step()
        need(returned is None, "the actual public options step returns None on success")
    except frontend.OptimizerTransportError:
        raise
    except RuntimeError as caught:
        error = dict(type=type(caught).__name__, message=str(caught))
        exception_outcome = getattr(caught, "optimizer_result", None)
        need(exception_outcome is not None and exception_outcome.success is False,
             "the public API raises the actual decoded native optimizer error")
    need(len(exchanges) == 1, "one actual native exchange per public options call")
    call = exchanges[0]
    outcome = client.decode_response(0, call["record"])
    need((error is None) == outcome.success and
         (outcome.success or exception_outcome == outcome),
         "public exception and independently decoded actual native result agree")
    if error is not None:
        need(error == dict(type="RuntimeError", message=outcome.message),
             "public RuntimeError retains the checked native message")
    if not hasattr(case, "public_calls"):
        case.public_calls = []
    case.public_calls.append(dict(label=label, frame=case.session.frames,
        request_sha256=sha(call["request"]), response_sha256=sha(call["response"]),
        request_mode=1, real_native_exchanges=1, returned_none=error is None,
        raised=error, decoded_outcome=outcome._asdict(),
        original_command_unchanged=True, public_method_invoked=True))
    (case.output / "public-step-calls.json").write_text(
        json.dumps(case.public_calls, sort_keys=True, indent=2, allow_nan=False) + "\n")
    return call["record"], outcome, error
