"""Independent arbitrary-value proof for exact scalar identity substitutions.

Every retained consumer is checked against complete typed symbolic value classes.
Only total operators may disappear. Every non-total operation and control edge
remains in order with the same input values; no producer planning data is trusted.
"""
import collections
import hashlib

class Refusal(AssertionError):
    def __init__(self, code, detail):
        self.code = code
        super().__init__(code + ": " + detail)

def need(ok, code, detail):
    if not ok: raise Refusal(code, detail)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

WIDTH = {"u8": 8, "u16": 16, "u32": 32, "u64": 64, "usize": 64}

def closed_literal(typ, value):
    if typ == "bool": return type(value) is bool
    return (typ in WIDTH and type(value) is int and
            0 <= value < (2 ** WIDTH[typ]))

def totality(inst, input_types):
    need(inst[0] == "op" and len(inst[1]) == 1, "TOTAL_SHAPE", "one operation result")
    _, outputs, op, names, attrs = inst
    t = outputs[0][1]; ts = tuple(input_types)
    need(len(names) == len(ts), "TOTAL_ARITY", op)
    if op == "const":
        need(not ts and set(attrs) == {"value"} and closed_literal(t, attrs["value"]),
             "TOTAL_LITERAL", "closed exact-type literal")
        theorem = "literal lies in its exact declared finite scalar domain"
    elif op == "int.cast":
        need(len(ts) == 1 and ts[0] in WIDTH and t in WIDTH and attrs == {"mode": "wrap"},
             "TOTAL_CAST", "unsigned source and unsigned wrap destination")
        theorem = "low destination-width bits of an unsigned finite input"
    else:
        need(attrs == {}, "TOTAL_ATTRIBUTES", "attributes have no unproved behavior")
        if op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap"):
            need(t in ("u64", "usize") and ts == (t, t), "TOTAL_RING", "64-bit same-type ring")
            theorem = "addition/subtraction/multiplication modulo 2^64"
        elif op in ("bit.and", "bit.or", "bit.xor"):
            need(t in WIDTH and ts == (t, t), "TOTAL_BITS", "same unsigned width")
            theorem = "bitwise operation is closed at the unsigned operand width"
        elif op in ("bool.and", "bool.or"):
            need(t == "bool" and ts == ("bool", "bool"), "TOTAL_BOOLEAN", op)
            theorem = "complete two-input Boolean truth table"
        elif op == "bool.not":
            need(t == "bool" and ts == ("bool",), "TOTAL_BOOLEAN", op)
            theorem = "complete unary Boolean truth table"
        elif op in ("compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt", "compare.ge"):
            need(t == "bool" and len(ts) == 2 and ts[0] in WIDTH and ts[0] == ts[1],
                 "TOTAL_COMPARE", "only same-type finite unsigned operands")
            theorem = "total order comparison of finite unsigned values; no floating cases"
        elif op == "select":
            need((t in WIDTH or t == "bool") and ts == ("bool", t, t),
                 "TOTAL_SELECT", "Boolean condition and same-type scalar arms")
            theorem = "one of two already-defined same-type finite scalar values"
        else:
            raise Refusal("TOTAL_OPCODE", "unproved, observable or potentially trapping operation " + op)
    return {"opcode": op, "input_types": list(ts), "result_type": t,
            "attributes": attrs, "closed_totality_theorem": theorem}

import json

def conditional_identity(inst, types, args, constants):
    """Derive an exact existing scalar value; no output/sample assertion trusted."""
    if inst[0] != "op" or len(inst[1]) != 1: return None
    _, outputs, opcode, names, attrs = inst
    t = outputs[0][1]
    if len(types) != len(args) or len(names) != len(args): return None
    ts = tuple(types)
    def literal_at(i, expected):
        item = constants.get(args[i])
        return (item is not None and item[0] == types[i] and
                type(item[1]) is type(expected) and item[1] == expected)
    chosen = None; statement = None
    if opcode == "int.cast" and t in WIDTH and ts == (t,) and attrs == {"mode":"wrap"}:
        chosen = 0; statement = "unsigned value already lies within identical source/destination width"
    elif attrs == {}:
        if t in WIDTH and ts == (t,t):
            if opcode in ("int.add.wrap","int.add.checked","bit.or","bit.xor"):
                if literal_at(0,0): chosen=1
                elif literal_at(1,0): chosen=0
                statement = "zero is an exact identity; finite input remains in range and checked addition cannot overflow"
            elif opcode in ("int.sub.wrap","int.sub.checked") and literal_at(1,0):
                chosen=0; statement="subtracting zero retains the finite unsigned input without underflow"
            elif opcode in ("int.mul.wrap","int.mul.checked"):
                if literal_at(0,1):chosen=1
                elif literal_at(1,1):chosen=0
                statement="multiplication by one retains the finite unsigned input without overflow"
            elif opcode in ("int.div.checked","int.div.wrap") and literal_at(1,1):
                chosen=0;statement="unsigned division by exact nonzero one yields the dividend within its type"
            elif opcode in ("int.shl.checked","int.shr.checked","int.shl.wrap","int.shr.wrap") and literal_at(1,0):
                chosen=0;statement="shift count exactly zero satisfies the original 0..63 guard and preserves every input bit"
            elif opcode=="bit.and":
                if literal_at(0,2**WIDTH[t]-1):chosen=1
                elif literal_at(1,2**WIDTH[t]-1):chosen=0
                statement="all width bits set is the unsigned bitwise-and identity"
            if chosen is None and opcode in ("bit.and","bit.or") and args[0]==args[1]:
                chosen=0;statement="bitwise idempotence of the same resolved unsigned value"
        elif t=="bool" and ts==("bool","bool"):
            if opcode=="bool.and":
                if literal_at(0,True):chosen=1
                elif literal_at(1,True):chosen=0
                statement="complete Boolean truth table: conjunction with true"
            elif opcode=="bool.or":
                if literal_at(0,False):chosen=1
                elif literal_at(1,False):chosen=0
                statement="complete Boolean truth table: disjunction with false"
            if chosen is None and opcode in ("bool.and","bool.or") and args[0]==args[1]:
                chosen=0;statement="complete Boolean truth table: idempotence"
        elif opcode=="select" and (t in WIDTH or t=="bool") and ts==("bool",t,t):
            if literal_at(0,True):chosen=1;statement="known true condition chooses the already-defined first typed arm"
            elif literal_at(0,False):chosen=2;statement="known false condition chooses the already-defined second typed arm"
            elif args[1]==args[2]:chosen=1;statement="both already-defined arms are the same typed value"
    if chosen is None:return None
    need(types[chosen]==t,"IDENTITY_OUTPUT_TYPE","exact original result type equals the selected input type")
    return {"selected_input":chosen,"selected_class":args[chosen],"opcode":opcode,"input_types":list(ts),
            "result_type":t,"attributes":attrs,"closed_totality_theorem":statement,
            "constant_input_proofs":[{"slot":i,"class":c,"type":constants[c][0],"value":constants[c][1]}
                                     for i,c in enumerate(args) if c in constants],
            "full_domain_effectless_and_nontrapping":True}


def attribute_text(line, vm):
    right = line[2:].split(" = ", 1)[1]
    match = vm.EXPR.fullmatch(right)
    need(match is not None, "ATTR_PARSE", "whole original expression")
    return match[3]

def check_relation(before, after, vm, graph_module):
    old, oh, obh, old_lines = graph_module.textual_blocks(before, vm)
    new, nh, nbh, new_lines = graph_module.textual_blocks(after, vm)
    need(oh == nh and obh == nbh and list(old["blocks"]) == list(new["blocks"]),
         "FRAME", "entire ABI, effects and every block header/order")
    graph = graph_module.forward_graph(old)
    graph_module.forward_graph(new)
    classes = {}; table = []; intern = {}; total = {}; output_classes = {}; constants = {}; identities = []
    def allocate(record):
        identity = len(table); table.append({"class": identity, **record}); return identity
    for label, block in old["blocks"].items():
        for slot, (name, typ) in enumerate(block["params"]):
            classes[(label,"parameter",slot,0)] = allocate(
                {"kind":"arbitrary-block-parameter","block":label,"slot":slot,"type":typ})
        for ordinal, inst in enumerate(block["code"]):
            if inst[0] != "op": continue
            key=(label,ordinal);node=graph["operations"][key]
            args=[classes[v] for v in node["inputs"]]
            identity = conditional_identity(inst,node["input_types"],args,constants)
            if identity is not None:
                theorem=identity;out=[identity["selected_class"]]
                identities.append({"block":label,"ordinal":ordinal,"identity":identity})
            else:
                try:theorem=totality(inst,node["input_types"])
                except Refusal:theorem=None
                out=[]
            total[key]=theorem
            if identity is not None:
                pass
            elif theorem is not None:
                expression=(label,inst[2],inst[1][0][1],
                            json.dumps(inst[4],sort_keys=True,separators=(",",":"),allow_nan=False),tuple(args))
                if expression not in intern:
                    intern[expression]=allocate({"kind":"closed-total-expression","block":label,
                       "opcode":inst[2],"type":inst[1][0][1],"attributes":inst[4],
                       "input_classes":args,"totality":theorem})
                out=[intern[expression]]
            else:
                out=[allocate({"kind":"preserved-opaque-operation-result","block":label,
                     "ordinal":ordinal,"slot":slot,"type":typ}) for slot,(name,typ) in enumerate(inst[1])]
            for value,c in zip(node["outputs"],out):classes[value]=c
            output_classes[key]=out
            if len(out)==1 and inst[2]=="const" and theorem is not None:
                constants[out[0]]=(inst[1][0][1],inst[4]["value"])
    deleted=[];retained=[];terminals=[];ordinals={}
    for label, block in old["blocks"].items():
        sequence=new["blocks"][label]["code"];cursor=0
        scope={name:(classes[(label,"parameter",slot,0)],typ) for slot,(name,typ) in enumerate(block["params"])}
        gone=[]
        def current_refs(names):
            need(all(n in scope for n in names),"NEW_UNDEFINED","new operands are already defined in this block")
            return [scope[n] for n in names]
        for ordinal, inst in enumerate(block["code"]):
            key=(label,ordinal)
            need(cursor<len(sequence),"MISSING_TERMINAL","every old block retains its terminal")
            current=sequence[cursor]
            if inst[0]=="op":
                refs=graph["inputs"][key]
                old_inputs=[(classes[v],typ) for v,typ in refs]
                eligible=total[key] is not None
                matched=False;new_inputs=[]
                if current[0]=="op":
                    new_inputs=current_refs(current[3])
                    same_outputs=([t for n,t in current[1]]==[t for n,t in inst[1]])
                    matched=(current[2]==inst[2] and same_outputs and
                      attribute_text(new_lines[label][cursor],vm)==attribute_text(old_lines[label][ordinal],vm) and
                      new_inputs==old_inputs)
                if matched:
                    ids=output_classes[key]
                    for (name,typ),identity in zip(current[1],ids):scope[name]=(identity,typ)
                    retained.append({"block":label,"old_ordinal":ordinal,"new_ordinal":cursor,
                      "opcode":inst[2],"old_inputs":inst[3],"new_inputs":current[3],
                      "exact_typed_input_classes":[[c,t] for c,t in old_inputs],"output_classes":ids,
                      "old_outputs":inst[1],"new_outputs":current[1],
                      "complete_opcode_attributes_and_result_types_retained":True,
                      "all_output_types_and_opaque_identity_slots_retained":True})
                    cursor+=1
                else:
                    need(eligible,"NON_TOTAL_CHANGE","cannot remove or change a call/memory/trapping/unproved operation")
                    gone.append(ordinal)
                    deleted.append({"block":label,"ordinal":ordinal,"instruction":inst,
                      "input_classes":[[c,t] for c,t in old_inputs],"output_classes":output_classes[key],
                      "totality":total[key],"full_domain_effectless_and_nontrapping":True})
            else:
                need(current[0]==inst[0],"TERMINAL_KIND","same terminal kind")
                if inst[0]=="ret":
                    shape=(len(inst[1]),);new_shape=(len(current[1]),);names=current[1]
                elif inst[0]=="jump":
                    shape=(inst[1],len(inst[2]));new_shape=(current[1],len(current[2]));names=current[2]
                else:
                    need(inst[0]=="branch","TERMINAL","known terminal")
                    shape=(inst[2],len(inst[3]),inst[4],len(inst[5]))
                    new_shape=(current[2],len(current[3]),current[4],len(current[5]))
                    names=[current[1]]+current[3]+current[5]
                old_inputs=[(classes[v],typ) for v,typ in graph["terminals"][key]["inputs"]]
                new_inputs=current_refs(names)
                need(shape==new_shape and old_inputs==new_inputs,"TERMINAL_VALUE",
                     "all control targets and complete ordered terminal values stay equal")
                terminals.append({"block":label,"old_ordinal":ordinal,"new_ordinal":cursor,
                  "kind":inst[0],"shape":shape,"exact_typed_input_classes":[[c,t] for c,t in old_inputs]})
                cursor+=1
        need(cursor==len(sequence),"NEW_EXTRA_OPERATION","no added operation or terminal")
        if gone:ordinals[label]=gone
    return {"removed":len(deleted),"ordinals":ordinals,"complete_independent_identity_theorems":identities,
            "totality":[{"block":x["block"],"ordinal":x["ordinal"],**x["totality"]} for x in deleted],
            "symbolic_classes":table,"deleted_total_operations":deleted,
            "all_retained_operations":retained,"all_terminals":terminals,
            "same_order_all_non_total_operations":True,
            "every_retained_consumer_receives_identical_typed_values":True,
            "all_parameter_ABIs_and_control_targets_unchanged":True}

def verify(before, intermediate, after, expected_pins, vm, graph_module):
    actual=[pin(before),pin(intermediate),pin(after)]
    need(actual==expected_pins and intermediate==before,"WHOLE_BODY_PINS","whole exact inputs; no hidden intermediate edits")
    proof=check_relation(before,after,vm,graph_module)
    return {"before":actual[0],"intermediate":actual[1],"after":actual[2],
      "folds":[],"deletion":proof,"same_complete_ABI_blocks_terminals":True,
      "all_calls_memory_and_potentially_trapping_operations_preserved_in_order":True,
      "all_retained_consumers_have_same_typed_symbolic_value_classes":True,
      "proof_scope":"typed HIA value/effect/trap semantics; VM instrumentation step counts and step-limit outcomes are excluded",
      "producer_imported_or_assertions_trusted":False}
