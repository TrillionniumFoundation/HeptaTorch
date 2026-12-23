"""Literal logical inputs and public call arguments; no logical results are computed.

Complete original147/192/264 case sources stay independent ancestors. This
successor selects their public any/all calls, adds a separately named parser
population, and reads literal raw inputs. Accepted/refusal declarations describe
argument domains only; real native and fixed Torch supply every outcome/value.
"""
import hashlib
import json
import math
import struct
import types

FAMILIES = ("logical147", "public_f64_192", "half264", "public_parser")
OPERATIONS = (("any",118),("all",119))
WIDTHS = {0:4,1:1,2:8,4:8,5:2,6:2}
DTYPES = {0:"float32",1:"bool",2:"int64",4:"float64",5:"float16",6:"bfloat16"}
ORIGINAL_TOTALS = {"logical147":147,"public_f64_192":192,"half264":264}
PUBLIC_PER_OPERATION = {"logical147":40,"public_f64_192":64,"half264":88,"public_parser":18}


def need(value, message):
    if not value:
        raise ValueError("logical literal contract: " + message)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),
                blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())


def decode(raw):
    def pairs(rows):
        result = {}
        for key,value in rows:
            need(key not in result, "unique JSON keys")
            result[key] = value
        return result
    return json.loads(raw,object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))


def read_fixed(read, pin):
    need(set(pin) == {"path","blob_sha","bytes","sha256"}, "plain complete source pin")
    raw = read(pin)
    need(type(raw) is bytes and identity(raw) ==
         {key:pin[key] for key in ("bytes","sha256","blob_sha")}, "complete literal input "+pin["path"])
    return raw


def module(read, pin, name):
    raw = read_fixed(read,pin)
    result = types.ModuleType(name)
    result.__file__ = pin["path"]
    exec(compile(raw,pin["path"],"exec",dont_inherit=True,optimize=0),result.__dict__)
    need(read_fixed(read,pin) == raw, "complete original recipe module retained")
    return result


def call_arguments(spec):
    call = spec["public_call"]
    need(set(call) == {"kind","value","keepdim"}, "complete public call argument encoding")
    kind,value = call["kind"],call["value"]
    if kind == "none":
        need(value is None, "literal None")
        dim = None
    elif kind == "tuple":
        need(type(value) is list, "literal tuple payload")
        dim = tuple(value)
    elif kind == "list":
        need(type(value) is list, "literal list payload")
        dim = list(value)
    elif kind == "scalar":
        need(type(value) in (int,bool), "literal scalar argument")
        dim = value
    else:
        raise ValueError("unknown public call argument kind")
    return dim,call["keepdim"]


def argument_contract(shape, call):
    """Only argument admission and shape; never inspect input values or compute truth."""
    dim,keepdim = call_arguments(dict(public_call=call))
    if type(keepdim) is not bool or type(dim) is bool:
        return "PARSER_TYPE",None,None
    if dim is None:
        axes = list(range(len(shape)))
        normalized = list(axes)
    else:
        axes = [dim] if type(dim) is int else list(dim)
        if any(type(axis) is not int and not (index > 0 and type(axis) is bool)
               for index,axis in enumerate(axes)):
            return "PARSER_TYPE",None,None
        axes = [int(axis) for axis in axes]
        need(len(axes) <= 4 and all(-(1<<63) <= axis < 1<<63 for axis in axes),
             "declared public subset fits original wire dimensions")
        effective = max(1,len(shape))
        if any(not -effective <= axis < effective for axis in axes):
            return "AXIS_RANGE",None,axes
        normalized = [axis+effective if axis < 0 else axis for axis in axes]
        if len(set(normalized)) != len(normalized):
            return "DUPLICATE_AXIS",None,axes
    selected = set(normalized)
    output_shape = [1 if index in selected else size for index,size in enumerate(shape)] if keepdim else [
        size for index,size in enumerate(shape) if index not in selected]
    return "RETURNED",output_shape,axes


def normalize_original(family, index, original, source, raw):
    if family == "logical147":
        dtype = {"float32":0,"bool":1,"int64":2}[original["dtype"]]
        strides,offset = list(original["strides"]),original["offset"]
    elif family == "public_f64_192":
        dtype,strides,offset = 4,None,0
    else:
        dtype,strides,offset = original["native_dtype"],None,0
    shape = list(original["shape"])
    need(dtype in WIDTHS and len(shape) <= 4 and all(type(size) is int and size >= 0 for size in shape)
         and len(raw) % WIDTHS[dtype] == 0, "exact source recipe geometry and byte width")
    call = dict(kind="none" if original["axes"] is None else "list",
                value=original["axes"],keepdim=original["keepdim"])
    outcome,output_shape,axes = argument_contract(shape,call)
    key = family+":"+str(index)
    return dict(name=family+"/"+original["name"],recipe_key=key,origin="ORIGINAL_LITERAL_RECIPE",
        original_family=family,original_case_index=index,original_source=source,
        original_recipe=original,native_dtype=dtype,dtype=DTYPES[dtype],
        shape=shape,strides=strides,offset=offset,input_count=len(raw)//WIDTHS[dtype],
        requires_grad=original["requires_grad"],public_call=call,
        input_identity=identity(raw),argument_outcome=outcome,expected_output_shape=output_shape)


def load(read, plan):
    need(plan["schema"] == "heptatorch.public-logical.finite-plan.v1"
         and (plan["operation"],plan["opcode"]) in OPERATIONS
         and plan["family"] in FAMILIES
         and plan["call_forms"] == ["tensor","functional"]
         and plan["child_timeout_seconds"] == 600
         and plan["native_children"] == 2 and plan["reference_children"] == 1
         and plan["host_expected_values_computed"] is False
         and plan["old_ATen_qualification_transferred"] is False,
         "one exact finite family/operation and original process budgets")
    ancestors = plan["original_sources"]
    logical = module(read,ancestors["logical147_cases"],"public_logical_original147")
    f64 = module(read,ancestors["public_f64_192_cases"],"public_logical_original192")
    half = decode(read_fixed(read,ancestors["half264_cases"]))
    need(len(logical.CASES) == 147 and len(logical.RECIPES) == 49
         and logical.CASE_SHA256 == hashlib.sha256(logical.canonical(logical.CASES)).hexdigest()
         and len(f64.CASES) == 192 and len(f64.RECIPES) == 64
         and f64.CASE_SHA256 == hashlib.sha256(f64.canonical(f64.CASES)).hexdigest()
         and len(f64.ALLOCATION_CASES) == 2 and len(f64.BOUNDARY_OBSERVATIONS) == 6
         and half["expected_observations"] == len(half["cases"]) == 264
         and half["expected_outputs_included"] is False
         and half["requires_grad_or_general_views_in_compatibility_scope"] is False,
         "all original complete case populations and declared boundaries remain intact")
    half_inputs = {}
    for entry in plan["half_input_sources"]:
        need(set(entry) == {"original_path","pin"}, "one original literal half input")
        original_path,pin = entry["original_path"],entry["pin"]
        need(original_path in half["input_blobs"] and original_path not in half_inputs
             and {key:pin[key] for key in ("bytes","sha256")} ==
                 {key:half["input_blobs"][original_path][key] for key in ("bytes","sha256")},
             "whole original literal half file identity")
        half_inputs[original_path] = read_fixed(read,pin)
    need(set(half_inputs) == set(half["input_blobs"]) and len(half_inputs) == 23,
         "all23 complete original half input files, no output oracle")
    operation,family = plan["operation"],plan["family"]
    selected,raws = [],{}
    if family == "logical147":
        for index,spec in enumerate(logical.CASES):
            if spec["operation"] == operation and spec["dtype"] != "float64":
                raw = logical.raw_input(spec)
                row = normalize_original(family,index,spec,ancestors["logical147_cases"],raw)
                selected.append((index,row))
                raws[row["recipe_key"]] = raw
    elif family == "public_f64_192":
        for index,spec in enumerate(f64.CASES):
            if spec["operation"] == operation:
                raw = f64.raw_input(spec)
                row = normalize_original(family,index,spec,ancestors["public_f64_192_cases"],raw)
                selected.append((index,row))
                raws[row["recipe_key"]] = raw
    elif family == "half264":
        for index,spec in enumerate(half["cases"]):
            if spec["operation"] == operation:
                raw = half_inputs[spec["input"]["path"]]
                need(len(raw) == spec["input"]["bytes"]
                     and hashlib.sha256(raw).hexdigest() == spec["input"]["sha256"],
                     "each entire half original input agrees with its original call")
                row = normalize_original(family,index,spec,ancestors["half264_cases"],raw)
                selected.append((index,row))
                raws[row["recipe_key"]] = raw
    else:
        parser = decode(read_fixed(read,plan["public_parser_input"]))
        need(parser["schema"] == "heptatorch.public-logical.explicit-parser-inputs.v1"
             and len(parser["rows"]) == 18 and parser["actual_Torch_executed"] is False
             and parser["host_expected_output_present"] is False,
             "independent parser recipes are not original ATen observations")
        for index,item in enumerate(parser["rows"]):
            shape = item["shape"]
            words = [0x3f800000] if not shape else [0,0x3f800000,0x80000000,0x7fc00001]
            raw = struct.pack("<"+"I"*len(words),*words)
            call = dict(kind=item["kind"],value=item["value"],keepdim=item["keepdim"])
            outcome,output_shape,axes = argument_contract(shape,call)
            need(outcome == item["expected"], "explicit fixed-parser branch declaration")
            key = "public_parser:"+str(index)
            row = dict(name="public_parser/"+operation+"/"+item["name"],recipe_key=key,
                origin="NEW_PUBLIC_PARSER_CALL",original_family=None,original_case_index=None,
                original_source=None,original_recipe=None,parser_input=plan["public_parser_input"],
                parser_ordinal=index,native_dtype=0,dtype="float32",shape=shape,strides=None,offset=0,
                input_count=len(words),requires_grad=False,public_call=call,input_identity=identity(raw),
                argument_outcome=outcome,expected_output_shape=output_shape)
            selected.append((None,row))
            raws[key] = raw
    need(len(selected) == PUBLIC_PER_OPERATION[family] == plan["public_recipe_count"]
         and [index for index,row in selected] == plan["original_case_indices"]
         and [row["name"] for index,row in selected] == plan["exact_recipe_names"]
         and len({row["recipe_key"] for index,row in selected}) == len(selected)
         and plan["paired_case_count"] == 2*len(selected)
         and plan["native_reference_comparisons"] == 4*len(selected)
         and plan["native_cold_consistency_checks"] == 2*len(selected)
         and plan["native_empty_Owner_checks_per_child"] == 2*len(selected)+1,
         "all literal recipes in exact full order, both public forms and exact finite counts")
    raw_population = logical.canonical(logical.CASES) if family == "logical147" else (
        f64.canonical(f64.CASES) if family == "public_f64_192" else (
            read_fixed(read,ancestors["half264_cases"]) if family == "half264" else
            read_fixed(read,plan["public_parser_input"])))
    expected_names = [form+":"+row["name"] for form in plan["call_forms"] for index,row in selected]
    need(expected_names == plan["expected_case_names"], "every original/new form label")
    def raw_input(spec):
        raw = raws[spec["recipe_key"]]
        need(identity(raw) == spec["input_identity"], "unchanged full literal input bytes")
        return raw
    return dict(selected=selected,raw_input=raw_input,original_case_sha256=hashlib.sha256(raw_population).hexdigest(),
        exact_recipe_names=plan["exact_recipe_names"],family=family,operation=operation,opcode=plan["opcode"],
        original_populations=dict(logical147=147,public_f64_192=192,half264=264),
        original_private_wrapped_f64_cases_retained=27,
        original_sum_bool_cases_retained=49+64+88,
        original_public_f64_allocation_cases_retained=2,
        original_public_f64_boundary_observations_retained=6,
        original_case_or_comparison_programs_modified=False,
        original_ancestors_reexecuted_by_public_calls=False,
        input_file_count=len(half_inputs),input_bytes=sum(map(len,half_inputs.values())),
        plan=plan)
