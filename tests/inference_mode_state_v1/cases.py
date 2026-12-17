"""Result-free C10 InferenceMode requests with the complete old Boolean suite."""
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "tests/autograd_boolean_state_v1/cases.py"
ORIGINAL_PIN = dict(bytes=3805,sha256="0b0c0d6b4528e3d5056bf894825053cdaaf30db537d53dd0dbd28a3d8f6db6d9")
ORIGINAL_INPUT = dict(bytes=8716448,sha256="84d7a60ccd06ce54bda6dd6864a6346eea95075b67ee665a80ac2c691181acfa")
U64_MAX = (1 << 64) - 1
EDGES = (0,1,2,3,4,5,6,7,63,64,65,127,128,255,256,1023,1024,1791,1792,2047,2048,2049,
         65535,65536,(1<<31)-1,1<<31,(1<<32)-1,1<<32,(1<<53)-1,1<<53,
         (1<<63)-1,1<<63,U64_MAX-1,U64_MAX)
KEYSETS = (0,U64_MAX,0x5555555555555555,0xaaaaaaaaaaaaaaaa,
           *(1<<bit for bit in range(64)),*(U64_MAX^(1<<bit) for bit in range(64)))
SYMBOLS = ("heptatorch_autograd_state_default","heptatorch_autograd_state_get",
           "heptatorch_autograd_state_set","heptatorch_autograd_guard_open",
           "heptatorch_autograd_guard_close","heptatorch_inference_mode_validate",
           "heptatorch_inference_mode_word","heptatorch_inference_mode_restore",
           "heptatorch_inference_mode_constant")
ARITIES = (0,2,3,3,2,3,3,2,1)
ORIGINAL_REQUESTS = 272389
ORIGINAL_RESPONSE_WORDS = 364549
ORIGINAL_NATIVE_EXPORT_CALLS = 346117
# These totals are checked against every generated row, not used to omit rows.
REQUESTS = 477339
RESPONSE_WORDS = 2055627
NATIVE_EXPORT_CALLS = 1531359
NEW_GROUPS = {
    "inference_constants":34,
    "word_u64_edges":39304,
    "word_all_flags":128,
    "word_all_key_bits":528,
    "restore_u64_edges":1156,
    "restore_all_flags":64,
    "restore_all_key_bits":264,
    "validate_u64_edges":39304,
    "validate_all_flags":384,
    "atomic_u64_edges":39304,
    "atomic_all_flags_keysets":16896,
    "inference_nested_normal":33792,
    "inference_nested_exception":33792,
}

def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def original():
    raw = ORIGINAL.read_bytes()
    need(identity(raw) == ORIGINAL_PIN, "whole immutable original Boolean request generator")
    specification = importlib.util.spec_from_file_location("inference_complete_original_cases", ORIGINAL)
    value = importlib.util.module_from_spec(specification)
    exec(compile(raw,str(ORIGINAL),"exec",dont_inherit=True,optimize=0),value.__dict__)
    need(ORIGINAL.read_bytes() == raw and value.REQUESTS == ORIGINAL_REQUESTS
         and value.RESPONSE_WORDS == ORIGINAL_RESPONSE_WORDS
         and value.NATIVE_EXPORT_CALLS == ORIGINAL_NATIVE_EXPORT_CALLS,
         "all original Boolean constants and source bytes remain exact")
    return value


def new_requests():
    for selector in EDGES:
        yield "inference_constants",(7,selector,0,0,0,0,0,0)
    for current in EDGES:
        for enabled in EDGES:
            for selector in EDGES:
                yield "word_u64_edges",(8,current,enabled,selector,0,0,0,0)
    for flags in range(64):
        for enabled in range(2):
            yield "word_all_flags",(8,flags,enabled,0,0,0,0,0)
    for value in KEYSETS:
        for enabled in range(2):
            for selector in (1,2):
                yield "word_all_key_bits",(8,value,enabled,selector,0,0,0,0)
    for previous in EDGES:
        for selector in EDGES:
            yield "restore_u64_edges",(9,previous,selector,0,0,0,0,0)
    for flags in range(64):
        yield "restore_all_flags",(9,flags,0,0,0,0,0,0)
    for value in KEYSETS:
        for selector in (1,2):
            yield "restore_all_key_bits",(9,value,selector,0,0,0,0,0)
    for flags in EDGES:
        for enabled in EDGES:
            for selector in EDGES:
                yield "validate_u64_edges",(10,flags,enabled,selector,0,0,0,0)
    for flags in range(64):
        for enabled in range(2):
            for selector in range(3):
                yield "validate_all_flags",(10,flags,enabled,selector,0,0,0,0)
    for index,flags in enumerate(EDGES):
        included = KEYSETS[(index*7+3)%len(KEYSETS)]
        excluded = KEYSETS[(index*11+5)%len(KEYSETS)]
        for enabled in EDGES:
            for selector in EDGES:
                yield "atomic_u64_edges",(11,flags,included,excluded,enabled,selector,0,0)
    for flags in range(64):
        for index,included in enumerate(KEYSETS):
            excluded = KEYSETS[(index*17+11)%len(KEYSETS)]
            for enabled in range(2):
                yield "atomic_all_flags_keysets",(11,flags,included,excluded,enabled,index%3,0,0)
    for op,group in ((12,"inference_nested_normal"),(13,"inference_nested_exception")):
        for flags in range(64):
            for index,included in enumerate(KEYSETS):
                excluded = KEYSETS[(index*17+11)%len(KEYSETS)]
                for outer in range(2):
                    for inner in range(2):
                        mutation = KEYSETS[(index*23+flags)%len(KEYSETS)]
                        changed_flags = (flags*7+index+3*outer+5*inner)%64
                        yield group,(op,flags,included,excluded,outer,inner,changed_flags,mutation)


def requests():
    parent = original()
    for group,row in parent.requests():
        yield group, row + (0,0,0,0)
    yield from new_requests()


def admitted(row):
    op,a,b,c,d,e,f,g = row
    if op <= 6:
        raise ValueError("the complete original reader owns original Boolean admission")
    if op == 7:
        return a < 4
    if op == 8:
        return b < 2 and c < 3 and (c != 0 or a < 64)
    if op == 9:
        return b < 3 and (b != 0 or a < 64)
    if op == 10:
        return a < 64 and b < 2 and c < 3
    if op == 11:
        return a < 64 and d < 2 and e < 3
    if op in (12,13):
        return a < 64 and d < 2 and e < 2 and f < 64
    raise ValueError("no unknown result-free InferenceMode operation")


def framing(row):
    op = row[0]
    if op <= 6:
        return (6,5) if op in (5,6) else (1,1)
    if op <= 10:
        return 1,1
    if op == 11:
        return 7, (7 if admitted(row) else 1)
    if op in (12,13):
        need(admitted(row),"all nested scope inputs are actually C10 constructible")
        return 18,14
    raise ValueError("unknown input framing")


def encoded():
    parent = original()
    old_raw,old_population = parent.encoded()
    need(identity(old_raw) == ORIGINAL_INPUT,"complete original 272389-row physical input identity")
    population = dict(parent.GROUPS,**NEW_GROUPS)
    observed = {key:0 for key in population}
    raw = bytearray()
    recovered = bytearray()
    words = calls = count = 0
    for group,row in requests():
        need(type(row) is tuple and len(row)==8
             and all(type(value) is int and 0 <= value <= U64_MAX for value in row),
             "every complete eight-u64 request is retained")
        if count < ORIGINAL_REQUESTS:
            need(row[0] <= 6 and row[4:] == (0,0,0,0),
                 "the entire original Boolean input prefix is unchanged except four explicit zero words")
            recovered.extend(struct.pack("<4Q",*row[:4]))
        else:
            need(row[0] >= 7,"the new population follows the whole immutable original prefix")
        observed[group] += 1
        raw.extend(struct.pack("<8Q",*row))
        extent,foreign = framing(row)
        words += extent
        calls += foreign
        count += 1
    need(observed == population and count == REQUESTS and words == RESPONSE_WORDS
         and calls == NATIVE_EXPORT_CALLS and bytes(recovered) == old_raw,
         "complete selected requests, old full prefix inverse, words and calls")
    return bytes(raw),dict(requests=count,response_words=words,native_export_calls=calls,
        groups=observed,complete_original_boolean_population=old_population,
        complete_original_boolean_input=identity(old_raw),original_prefix_words_zero_extended=4,
        original_prefix_whole_byte_inverse=True)


def write(output):
    output = Path(output)
    output.mkdir(parents=True,exist_ok=False)
    raw,population = encoded()
    with (output/"requests.bin").open("xb") as stream:
        stream.write(raw)
    original_raw,original_population = original().encoded()
    with (output/"original-boolean-requests.bin").open("xb") as stream:
        stream.write(original_raw)
    original_manifest = dict(schema="heptatorch.autograd-boolean-state.result-free-requests.v1",
        **original_population,input=identity(original_raw),expected_outputs_included=False)
    with (output/"original-boolean-manifest.json").open("x") as stream:
        stream.write(json.dumps(original_manifest,sort_keys=True,indent=2)+"\n")
    report = dict(schema="heptatorch.inference-mode-state.result-free-requests.v1",
                  **population,input=identity(raw),expected_outputs_included=False)
    with (output/"request-manifest.json").open("x") as stream:
        stream.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
    return report
