"""Input-only complete boolean-state requests; no expected HIA or C10 results."""
import hashlib
import json
import struct
from pathlib import Path

U64_MAX = (1 << 64) - 1
BOUNDARIES = (0,1,2,5,6,7,63,64,65,127,128,255,256,1023,1024,1791,1792,2047,2048,2049,
              65535,65536,(1<<31)-1,1<<31,(1<<32)-1,1<<32,(1<<53)-1,1<<53,
              (1<<63)-1,1<<63,U64_MAX-1,U64_MAX)
SYMBOLS = ("heptatorch_autograd_state_default","heptatorch_autograd_state_get",
           "heptatorch_autograd_state_set","heptatorch_autograd_guard_open",
           "heptatorch_autograd_guard_close")
GROUPS = {
    "default":1,"all_getters":384,"all_setters":768,"all_guard_opens":768,
    "all_guard_restores":49152,"complete_small_record_domain":135300,
    "u64_getter_edges":1024,"u64_record_edges":1024,
    "u64_setter_edges":32768,"u64_open_edges":32768,
    "nested_normal":9216,"nested_exception":9216,
}
REQUESTS = 272389
RESPONSE_WORDS = 364549
NATIVE_EXPORT_CALLS = 346117


def requests():
    yield "default", (0,0,0,0)
    for state in range(64):
        for field in range(6):
            yield "all_getters", (1,state,field,0)
            for enabled in range(2):
                yield "all_setters", (2,state,field,enabled)
                yield "all_guard_opens", (3,state,field,enabled)
    # Guard-record input domain is independent of production guard_open output.
    for record in range(1024,1792):
        for current in range(64):
            yield "all_guard_restores", (4,current,record,0)
    for current in range(66):
        for record in range(2050):
            yield "complete_small_record_domain", (4,current,record,0)
    for state in BOUNDARIES:
        for field in BOUNDARIES:
            yield "u64_getter_edges", (1,state,field,0)
            yield "u64_record_edges", (4,state,field,0)
            for enabled in BOUNDARIES:
                yield "u64_setter_edges", (2,state,field,enabled)
                yield "u64_open_edges", (3,state,field,enabled)
    for operation,group in ((5,"nested_normal"),(6,"nested_exception")):
        for state in range(64):
            for outer in range(6):
                for inner in range(6):
                    for outer_enabled in range(2):
                        for inner_enabled in range(2):
                            packed = 4*inner + 2*inner_enabled + outer_enabled
                            yield group, (operation,state,outer,packed)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def encoded():
    rows = list(requests())
    population = {key:0 for key in GROUPS}
    for group,row in rows:
        population[group] += 1
        if len(row) != 4 or any(type(value) is not int or not 0 <= value <= U64_MAX for value in row):
            raise ValueError("whole four-u64 request")
    if len(rows) != REQUESTS or population != GROUPS:
        raise ValueError("complete input population")
    words = sum(6 if row[0] in (5,6) else 1 for _,row in rows)
    calls = sum(5 if row[0] in (5,6) else 1 for _,row in rows)
    if words != RESPONSE_WORDS or calls != NATIVE_EXPORT_CALLS:
        raise ValueError("complete response and call framing")
    raw = b"".join(struct.pack("<QQQQ",*row) for _,row in rows)
    return raw, dict(requests=len(rows),response_words=words,native_export_calls=calls,groups=population)


def write(output):
    output = Path(output)
    output.mkdir(parents=True,exist_ok=False)
    raw,population = encoded()
    (output / "requests.bin").write_bytes(raw)
    report = dict(schema="heptatorch.autograd-boolean-state.result-free-requests.v1",
                  **population,input=identity(raw),expected_outputs_included=False)
    (output / "request-manifest.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    return report
