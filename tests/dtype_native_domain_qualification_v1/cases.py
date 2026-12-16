#!/usr/bin/env python3
"""Append the complete native48 domain to every original five-export ABI request."""
import importlib.util
import hashlib
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / "tests/public_dtype_arguments_v1/cases.py"
ORIGINAL_PIN = dict(bytes=16292,sha256="790abf6ced487e1231c43e82d851933da5d86a3f3c44b8d3673bd3ffdccdc0d7")
DOMAIN = ROOT / "tests/dtype_native_domain_v1/cases.py"
DOMAIN_PIN = dict(bytes=2412,sha256="e7b45654bb9b97dbc308b2001b743d19e218fce3e9c7499879d8ebabb1db4f4e")
SYMBOLS = ("heptatorch_can_cast","heptatorch_promote_types","heptatorch_dtype_bind",
           "heptatorch_dtype_keyword","heptatorch_dtype_finish",
           "heptatorch_native_can_cast","heptatorch_native_promote_types")
ARITIES = (2,2,7,2,3,2,2)
MAGIC = b"HIANDM01"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def module(path,name,pin):
    raw = path.read_bytes()
    need(identity(raw) == pin,"entire original fixture source: "+str(path))
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    need(path.read_bytes() == raw,"entire original fixture source remains unchanged")
    return result


def originals():
    return (module(ORIGINAL,"native_domain_complete_argument_cases",ORIGINAL_PIN),
            module(DOMAIN,"native_domain_complete_enum_cases",DOMAIN_PIN))


def fixtures(public_rows,primary_rows,actual_native_packed):
    original,domain = originals()
    old_wire,old_rows,old_population = original.fixtures(public_rows,primary_rows)
    native_rows = domain.fixtures(actual_native_packed)
    need(old_population["total_native_calls_per_load"] == len(old_rows) == 67344
         and old_population["original_scalar"] == 6728
         and old_population["public_bind"] == 30186
         and old_population["public_finish"] == 29902
         and old_population["public_keyword"] == 6
         and old_population["raw_ABI_controls"] == 522
         and old_population["Python_call_rejected_before_binding"] == 0
         and old_population["nonstring_keyword_rows_bound"] == 2,
         "the entire original scalar/public-binding/raw-control population is retained")
    need(original.SYMBOLS == SYMBOLS[:5] and original.ARITIES == ARITIES[:5]
         and domain.SYMBOLS == SYMBOLS[5:] and len(native_rows) == 6728,
         "five original ABI signatures plus exactly two complete native-domain signatures")
    result = list(old_rows)
    semantic,raw_controls = 0,0
    for native_row in native_rows:
        api,left,right = native_row["request"]
        valid = left < 48 and right < 48
        reference_index = api*48*48+left*48+right if valid else None
        result.append(dict(label="native-domain-"+str(native_row["index"]),
            symbol=5+api,args=[left,right],expected=native_row["expected"],
            reference_index=None,native_request_index=native_row["index"],
            native_reference_index=reference_index,kind="native-domain/"+native_row["kind"]))
        semantic += int(valid)
        raw_controls += int(not valid)
    need(len(result) == 74072 and result[:67344] == old_rows
         and semantic == 4608 and raw_controls == 2120,
         "every original call and every native-domain semantic/control call is retained separately")
    wire = MAGIC+struct.pack("<Q",len(result))
    wire += b"".join(struct.pack("<9Q",row["symbol"],*(row["args"]+[0]*(7-len(row["args"]))),
                                 row["expected"]) for row in result)
    need(len(wire) == 16+72*len(result)
         and b"HIADARG1"+struct.pack("<Q",67344)+wire[16:16+72*67344] == old_wire,
         "all complete original nine-word fixture bytes remain the exact ordered prefix")
    population = dict(complete_original_argument_population=old_population,
        original_native_calls_per_load=67344,native_domain_calls_per_load=6728,
        native_domain_semantic_calls_per_load=semantic,native_domain_raw_ABI_controls_per_load=raw_controls,
        total_native_calls_per_load=len(result),loads_per_cold=4,cold_builds=2,total_loads=8,
        original_foreign_calls=538752,native_domain_foreign_calls=53824,
        native_domain_semantic_foreign_calls=36864,native_domain_raw_ABI_foreign_calls=16960,
        total_foreign_calls=592576,actual_native_reference_rows=4608,
        materialized_native_reference_rows=4418,undefined_native_reference_rows=190,
        whole_original_wire=identity(old_wire),whole_receiving_wire=identity(wire),
        complete_original_module=ORIGINAL_PIN,complete_native_domain_module=DOMAIN_PIN,
        actual_Cpp_reference_required=True,public_bridge_qualification_transferred=False)
    return wire,result,population


def decode(raw,rows):
    need(type(raw) is bytes and len(raw) == 2*len(rows)*24,
         "both complete actual C/C++ load-phase raw streams")
    phases = []
    for phase in range(2):
        observed = []
        for index,row in enumerate(rows):
            actual_phase,actual_index,value = struct.unpack_from("<3Q",raw,(phase*len(rows)+index)*24)
            need(actual_phase == phase and actual_index == index,
                 "complete ordered actual native call identity")
            need(value == row["expected"],"actual native argument/scalar mismatch: "+row["label"])
            observed.append(value)
        phases.append(observed)
    need(phases[0] == phases[1],"all words unchanged through real full unload/reload")
    return phases

