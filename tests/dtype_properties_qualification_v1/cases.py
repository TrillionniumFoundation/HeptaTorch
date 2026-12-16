#!/usr/bin/env python3
"""Retain all seven original export calls and append independently observed properties."""
import importlib.util
import hashlib
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
NATIVE = HERE / "native_cases.py"
NATIVE_PIN = dict(bytes=5675,sha256="57b8e0b361bb59c0618011746a9da6cb60dde2d6d486ecebc487360c0ce119fe")
SYMBOLS = ("heptatorch_can_cast","heptatorch_promote_types","heptatorch_dtype_bind",
           "heptatorch_dtype_keyword","heptatorch_dtype_finish",
           "heptatorch_native_can_cast","heptatorch_native_promote_types",
           "heptatorch_dtype_property")
ARITIES = (2,2,7,2,3,2,2,3)
MAGIC = b"HIADPR01"
U64 = 2**64-1
INVALID_DTYPES = (47,48,63,64,255,65535,2**32-1,2**32,2**63-1,2**63,U64)
INVALID_OPERATIONS = (8,9,255,2**32-1,2**32,2**63-1,2**63,U64)
CONTROL_INDICES = (0,1,7,8,9,10,11,63,64,2**32-1,2**32,2**63,U64)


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


def public_property_rows(actual_packed,population):
    need(type(actual_packed) is bytes and len(actual_packed) % 40 == 0,
         "whole actual public property ABI expansion")
    packed = list(struct.iter_unpack("<5Q",actual_packed))
    need(population["public_observations"] == 329
         and population["public_dtype_objects"] == 47 and population["public_members"] == 7
         and population["actual_ABI_requests"] == len(packed)
         and population["all_ABI_values_derived_only_from_actual_public_records"] is True
         and population["original_exception_outcomes_preserved_without_normalization"] is True
         and population["invalid_raw_ABI_controls_in_public_reference"] == 0,
         "complete independently observed public property population, including actual exceptions")
    expansion = population["complete_public_to_ABI_expansion"]
    need(type(expansion) is list and len(expansion) == len(packed),
         "every actual public observation retains its complete ABI expansion record")
    result,scalars,abbreviations = [],{},{}
    for index,(entry,record) in enumerate(zip(packed,expansion)):
        position,operation,dtype,offset,word = entry
        need(position == index and operation < 8 and dtype < 47
             and record["index"] == index and record["request"] == [operation,dtype,offset]
             and record["actual_packed"] == word
             and type(record["actual_public_observation"]) is int
             and 0 <= record["actual_public_observation"] < 329,
             "every ordered actual public input and complete packed outcome remains bound")
        if operation < 7:
            need(offset == 0 and (operation,dtype) not in scalars,
                 "one actual scalar-property outcome for each public operation/type")
            scalars[(operation,dtype)] = word
        else:
            need(word >= 0x20 and word <= 0x7e and (dtype,offset) not in abbreviations,
                 "one complete actual ASCII abbreviation byte at each observed index")
            abbreviations[(dtype,offset)] = word
        result.append(dict(label="property-actual-"+str(index),symbol=7,
            args=[operation,dtype,offset],expected=word,reference_index=None,
            property_reference_index=index,actual_public_observation=record["actual_public_observation"],
            actual_public_member=record["actual_public_member"],
            original_row_sha256=record["original_row_sha256"],kind="property/actual-public-reference"))
    need(set(scalars) == {(operation,dtype) for operation in range(7) for dtype in range(47)},
         "all329 actual scalar representations are present, including47 actual abbreviation lengths")
    lengths = {dtype:scalars[(6,dtype)] for dtype in range(47)}
    need(all(1 <= value <= 10 for value in lengths.values())
         and set(abbreviations) == {(dtype,offset) for dtype in range(47)
                                    for offset in range(lengths[dtype])}
         and population["actual_abbreviation_bytes"] == len(abbreviations)
         and len(result) == 329+len(abbreviations),
         "every actual abbreviation byte is present; no native/source table supplies any expected value")
    return result,lengths


def property_controls(lengths):
    result = []
    def append(kind,operation,dtype,index,status):
        result.append(dict(label="property-control-"+str(len(result)),symbol=7,
            args=[operation,dtype,index],expected=status<<32,reference_index=None,
            property_reference_index=None,actual_public_observation=None,kind="property/raw-"+kind))
    for operation in INVALID_OPERATIONS:
        for dtype in tuple(range(47))+INVALID_DTYPES:
            for index in CONTROL_INDICES:
                append("operation",operation,dtype,index,5)
    need(len(result) == 6032,"all declared invalid-operation precedence controls")
    for operation in range(8):
        for dtype in INVALID_DTYPES:
            for index in CONTROL_INDICES:
                append("dtype",operation,dtype,index,1)
    need(len(result) == 7176,"all declared invalid-public-dtype precedence controls")
    for operation in range(7):
        for dtype in range(47):
            for index in CONTROL_INDICES[1:]:
                append("scalar-index",operation,dtype,index,6)
    need(len(result) == 11124,"all declared nonzero scalar-index controls")
    for dtype in range(47):
        length = lengths[dtype]
        for index in (length,length+1,63,64,2**32-1,2**32,2**63,U64):
            append("abbreviation-index",7,dtype,index,6)
    need(len(result) == 11500
         and len({tuple(row["args"]) for row in result}) == len(result),
         "all11500 distinct raw ABI controls, separate from actual Torch public inputs")
    return result


def fixtures(public_rows,primary_rows,actual_native_packed,actual_property_packed,property_population):
    native = module(NATIVE,"properties_complete_original_native_cases",NATIVE_PIN)
    old_wire,old_rows,old_population = native.fixtures(public_rows,primary_rows,actual_native_packed)
    need(native.SYMBOLS == SYMBOLS[:7] and native.ARITIES == ARITIES[:7]
         and len(old_rows) == old_population["total_native_calls_per_load"] == 74072
         and old_population["original_foreign_calls"] == 538752
         and old_population["native_domain_foreign_calls"] == 53824
         and old_population["total_foreign_calls"] == 592576,
         "all complete original18-function/seven-export requests remain independently required")
    actual,lengths = public_property_rows(actual_property_packed,property_population)
    controls = property_controls(lengths)
    result = old_rows+actual+controls
    wire = MAGIC+struct.pack("<Q",len(result))
    wire += b"".join(struct.pack("<9Q",row["symbol"],*(row["args"]+[0]*(7-len(row["args"]))),
                                 row["expected"]) for row in result)
    need(result[:74072] == old_rows and len(wire) == 16+72*len(result)
         and native.MAGIC+struct.pack("<Q",74072)+wire[16:16+72*74072] == old_wire,
         "the entire old seven-export wire and all old result words are an unchanged ordered prefix")
    population = dict(old_population)
    population.update(complete_original_native_domain_population=old_population,
        original_seven_export_calls_per_load=74072,original_seven_export_foreign_calls=592576,
        property_public_observations=329,property_semantic_calls_per_load=len(actual),
        property_abbreviation_bytes_per_load=len(actual)-329,
        property_raw_ABI_controls_per_load=len(controls),
        property_semantic_foreign_calls=8*len(actual),property_raw_ABI_foreign_calls=8*len(controls),
        property_foreign_calls=8*(len(actual)+len(controls)),
        total_native_calls_per_load=len(result),total_foreign_calls=8*len(result),
        complete_original_seven_export_wire=identity(old_wire),whole_receiving_wire=identity(wire),
        complete_seven_export_fixture_source=NATIVE_PIN,
        complete_actual_property_population=property_population,
        actual_public_property_reference_required=True,property_values_from_source_model=False,
        raw_ABI_controls_passed_to_Torch=0,old_image_qualification_transferred=False,
        Python_dtype_object_qualified=False,public_qualification="HOLD")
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
