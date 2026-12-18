#!/usr/bin/env python3
"""Pure source/control-data review. No native, Torch, observer, or numeric kernel."""
import argparse, hashlib, itertools, json, math, pathlib, re
MASK = (1 << 64) - 1

def need(value, message):
    if not value:
        raise AssertionError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()

def definitions(raw):
    text = raw.decode("utf-8")
    result = {}
    for match in re.finditer(r"^fn ([A-Za-z0-9_]+)\(.*?^end\n", text, re.M | re.S):
        need(match[1] not in result, "unique complete function")
        result[match[1]] = match[0]
    return result

def split_args(text):
    return [] if not text else text.split(",")

class Program:
    def __init__(self, bodies):
        self.bodies = bodies
        self.functions = {}
        self.coverage = set()
        self.steps = 0
        for name, text in bodies.items():
            lines = text.splitlines()
            head = re.fullmatch(r"fn (\w+)\((.*?)\) -> \((.*?)\) effects\((.*?)\) entry\((\w+)\)", lines[0])
            need(head is not None and head[1] == name and lines[-1] == "end", "whole HIA function")
            blocks = {}
            current = None
            for line in lines[1:-1]:
                if line.startswith("block "):
                    match = re.fullmatch(r"block (\w+)\((.*?)\)", line)
                    need(match is not None and match[1] not in blocks, "unique block")
                    current = match[1]
                    params = [x.split(":")[0] for x in split_args(match[2])]
                    blocks[current] = [params, []]
                else:
                    need(current is not None and line.startswith("  "), "complete instruction line")
                    blocks[current][1].append(line.strip())
            self.functions[name] = (head[5], blocks)

    def call(self, name, args, callbacks, call_log=None, depth=0):
        need(depth <= 32, "bounded source call depth")
        if name in callbacks:
            if call_log is not None:
                call_log.append((name, list(args)))
            return callbacks[name](*args)
        need(name in self.functions, "unknown external source call rejected: " + name)
        label, blocks = self.functions[name]
        incoming = list(args)
        local_steps = 0
        while True:
            need(label in blocks, "closed branch destination")
            params, instructions = blocks[label]
            need(len(params) == len(incoming), "exact block argument arity")
            env = dict(zip(params, incoming))
            self.coverage.add(name + ":" + label)
            branched = False
            for line in instructions:
                self.steps += 1
                local_steps += 1
                need(local_steps <= 2000000 and self.steps <= 150000000, "explicit source interpretation budget")
                if line.startswith("ret("):
                    m = re.fullmatch(r"ret\((\w+)\)", line)
                    need(m is not None, "one-result return")
                    return env[m[1]]
                if line.startswith("jump "):
                    m = re.fullmatch(r"jump (\w+)\((.*?)\)", line)
                    need(m is not None, "closed jump")
                    label = m[1]
                    incoming = [env[x] for x in split_args(m[2])]
                    branched = True
                    break
                if line.startswith("branch "):
                    m = re.fullmatch(r"branch (\w+) (\w+)\((.*?)\) (\w+)\((.*?)\)", line)
                    need(m is not None and type(env[m[1]]) is bool, "boolean branch")
                    label, actual = (m[2], m[3]) if env[m[1]] else (m[4], m[5])
                    incoming = [env[x] for x in split_args(actual)]
                    branched = True
                    break
                m = re.fullmatch(r"(\w+):(u64|bool) = ([a-z0-9_.]+)\((.*?)\)(?: (.*))?", line)
                need(m is not None, "closed pure instruction syntax: " + line)
                dst, kind, op, values, attributes = m.groups()
                argv = [env[x] for x in split_args(values)]
                attrs = {} if attributes is None else json.loads(attributes)
                if op == "const":
                    need(not argv and set(attrs) == {"value"}, "constant operands")
                    value = attrs["value"]
                elif op == "call":
                    need(set(attrs) == {"function"}, "call attributes")
                    value = self.call(attrs["function"], argv, callbacks, call_log, depth + 1)
                elif op.startswith("compare."):
                    need(len(argv) == 2 and not attrs, "comparison arity")
                    a, b = argv
                    suffix = op[len("compare."):]
                    need(suffix in {"eq","ne","lt","le","gt","ge"}, "closed comparison")
                    value = {"eq": a == b, "ne": a != b, "lt": a < b, "le": a <= b, "gt": a > b, "ge": a >= b}[suffix]
                elif op in {"bool.and", "bool.or"}:
                    need(len(argv) == 2 and all(type(x) is bool for x in argv), "boolean operands")
                    value = (argv[0] and argv[1]) if op == "bool.and" else (argv[0] or argv[1])
                elif op == "select":
                    need(len(argv) == 3 and type(argv[0]) is bool, "select operands")
                    value = argv[1] if argv[0] else argv[2]
                elif op in {"int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.rem.checked"}:
                    need(len(argv) == 2 and all(type(x) is int and 0 <= x <= MASK for x in argv), "u64 operands")
                    a, b = argv
                    if op == "int.add.wrap": value = (a + b) & MASK
                    elif op == "int.sub.wrap": value = (a - b) & MASK
                    elif op == "int.mul.wrap": value = (a * b) & MASK
                    else:
                        need(b != 0, "checked divisor nonzero")
                        value = a // b if op == "int.div.checked" else a % b
                else:
                    raise AssertionError("unknown opcode rejected: " + op)
                need(type(value) is bool if kind == "bool" else type(value) is int and 0 <= value <= MASK, "exact result type")
                env[dst] = value
            need(branched, "block must end in branch or return")

def strides(shape):
    answer = []
    size = 1
    for dim in reversed(shape):
        answer.append(size)
        size *= dim
    return list(reversed(answer))

def coordinates(shape, index):
    result = []
    for dim in reversed(shape):
        result.append(index % dim)
        index //= dim
    need(index == 0, "logical index in geometry")
    return list(reversed(result))

def broadcast(left, right):
    rank = max(len(left), len(right))
    padded = ([1] * (rank-len(left)) + list(left), [1] * (rank-len(right)) + list(right))
    out = []
    for a, b in zip(*padded):
        need(a == b or a == 1 or b == 1, "independent broadcast compatibility")
        out.append(max(a, b))
    return out

def target_index(out, target, flat):
    coord = coordinates(out, flat)
    padded = coord[len(out)-len(target):] if target else []
    value = 0
    for dim, axis in zip(target, padded):
        value = value * dim + (0 if dim == 1 else axis)
    return value

class Memory:
    def __init__(self):
        self.words = {}
        self.shapes = {}
        self.pointers = {}
        self.data = {}

    def descriptor(self, node, shape, stride=None, offset=0):
        stride = strides(shape) if stride is None else list(stride)
        pointer = 0x10000 + node * 0x1000
        data = 0x1000000 + node * 0x10000 + offset * 8
        self.pointers[node] = pointer
        self.shapes[node] = list(shape)
        self.data[node] = data
        self.words[pointer] = len(shape)
        self.words[pointer + 8] = math.prod(shape)
        self.words[pointer + 16] = data
        self.words[pointer + 576] = 4
        for i, dim in enumerate(shape): self.words[pointer + 96 + 8*i] = dim
        for i, value in enumerate(stride): self.words[pointer + 128 + 8*i] = value
        return node

    def callbacks(self):
        def dptr(state, node):
            need(state == 0 and node in self.pointers, "only declared synthetic descriptor")
            return self.pointers[node]
        def getw(state, address):
            need(state == 0 and address in self.words, "only declared synthetic word")
            return self.words[address]
        def dtype_width(dtype):
            need(dtype == 4, "fixed F64 stride width")
            return 8
        return {"dptr": dptr, "getw": getw, "dtype_width": dtype_width}

def run_sum(program, target, gradient, fail=None):
    memory = Memory()
    memory.descriptor(1, target)
    memory.descriptor(2, gradient)
    callbacks = memory.callbacks()
    payload = {}
    symbols = {0: ()}
    next_symbol = 0x7000000000000000
    allocated = []
    stores = []
    reads = []
    def symbol(indices):
        nonlocal next_symbol
        next_symbol += 1
        symbols[next_symbol] = tuple(indices)
        return next_symbol
    for i in range(math.prod(gradient)):
        payload[memory.data[2] + i*8] = symbol([i])
    def geometry(state, node):
        need(state == 0 and node in (1,2), "geometry precondition argument")
        return 0 if fail == "geometry" else 1
    def allocate(state, rank, shape_pointer, requires, owns, dtype):
        need((state,rank,shape_pointer,requires,owns,dtype) == (0,len(target),memory.pointers[1]+96,0,1,4), "exact reduction allocation arguments")
        if fail == "allocation": return 0
        allocated.append(memory.descriptor(3, target))
        return 3
    def address(node, flat):
        return program.call("taddr", [0,node,flat], callbacks)
    def read(state, node, flat):
        need(state == 0 and node in (2,3) and flat < math.prod(memory.shapes[node]), "logical source or fresh contribution read")
        at = address(node, flat)
        need(at in payload, "fresh contribution cleared before read")
        reads.append([node,flat])
        return payload[at]
    def store(state, at, width, value):
        need(state == 0 and width == 8 and 3 in memory.data, "fresh F64 store")
        need(memory.data[3] <= at < memory.data[3] + 8*math.prod(target) and (at-memory.data[3]) % 8 == 0, "all stores inside fresh synthetic contribution")
        index = (at-memory.data[3])//8
        if fail == "clear_store" and not stores: return 0
        if fail == "reduce_store" and len(stores) == math.prod(target): return 0
        need(value in symbols, "opaque symbolic value")
        stores.append([index,list(symbols[value])])
        payload[at] = value
        return 1
    def add(op, left, right):
        need(op == 1 and left in symbols and right in symbols, "only original F64-add call is abstracted")
        return symbol(symbols[left] + symbols[right])
    def error(state, code):
        need(state == 0 and code == 7, "unchanged unsupported error code")
        return 0
    callbacks.update({"f64ad_geometry":geometry, "typed_descriptor":allocate,
                      "tget":read, "typed_store":store,
                      "f64_scalar_binary":add, "terror":error})
    result = program.call("f64broadcastad_sum_to", [0,1,2], callbacks)
    if fail:
        need(result == 0, "complete declared failure path returns zero")
        return {"failure":fail, "result":result, "allocations":len(allocated), "stores":len(stores)}
    need(result == 3 and allocated == [3], "one fresh contribution result")
    expected = [[] for _ in range(math.prod(target))]
    for i in range(math.prod(gradient)):
        expected[target_index(gradient,target,i)].append(i)
    actual = [list(symbols[payload[memory.data[3]+i*8]]) for i in range(math.prod(target))]
    need(actual == expected, "actual source loops preserve complete logical reduction membership and order")
    need(len(stores) == math.prod(target)+math.prod(gradient), "every fresh cell cleared and every input accumulated once")
    need([x[0] for x in stores[:math.prod(target)]] == list(range(math.prod(target))), "complete initialization order")
    need(all(not x[1] for x in stores[:math.prod(target)]), "positive-zero initialization represented by empty sum")
    return {"target":target, "gradient":gradient, "groups":actual,
            "clear_stores":math.prod(target), "accumulation_stores":math.prod(gradient),
            "data_reads":len(reads), "scope":"symbolic add terms; no floating-point arithmetic or allocation implementation executed"}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    config_path = pathlib.Path(args.config)
    cfg = json.loads(config_path.read_bytes())
    root = config_path.parent
    output = pathlib.Path(args.output)
    output.mkdir(parents=True, exist_ok=False)
    raw = {}
    for name, item in cfg["inputs"].items():
        raw[name] = (root/item["path"]).read_bytes()
        need(pin(raw[name]) == item["pin"], "complete immutable input: "+name)
    need(pin(pathlib.Path(__file__).read_bytes()) == cfg["reviewer"], "reviewer whole pin")
    source = definitions(raw["candidate"])
    parent = definitions(raw["parent"])
    inv = json.loads(raw["inverse"])
    need(len(source)==3405 and len(parent)==3400, "whole function census")
    need(list(parent)==inv["parent_order"] and list(source)==inv["parent_order"]+inv["appended"], "complete definition order")
    changed = set(inv["replacements"])
    need(changed == {"binary","f64binaryad_node_valid","f64binaryad_backward"}, "exact three edited functions")
    for name in parent:
        if name in changed:
            record=inv["replacements"][name]
            need(parent[name]==record["original"] and source[name]==record["effective"], "complete declared function inverse")
            need(pin(parent[name].encode())==record["original_pin"] and pin(source[name].encode())==record["effective_pin"], "whole replacement pins")
        else:
            need(parent[name]==source[name], "all3397 remaining whole functions unchanged")
    restored = raw["candidate"].decode()
    for name in inv["appended"]:
        need(restored.count(source[name])==1, "one complete appended definition")
        restored=restored.replace(source[name],"")
    for name in changed:
        need(restored.count(source[name])==1, "one complete changed definition")
        restored=restored.replace(source[name],parent[name])
    need(restored.encode()==raw["parent"], "whole parent inverse exact including whitespace")
    forward=restored
    for name in changed: forward=forward.replace(parent[name],source[name])
    # Appended definitions follow the producer's exact whole-parent suffix.
    suffix=raw["candidate"].decode()[len(forward):]
    need(suffix=="".join(source[n] for n in inv["appended"]), "exact appended suffix")
    need((forward+suffix).encode()==raw["candidate"], "whole forward roundtrip")
    need(source["f64binaryad_backward"] == parent["f64binaryad_backward"].replace('"function":"f64binaryad_add_leaf"','"function":"f64broadcastad_add_leaf"').replace('"function":"f64binaryad_computed_leaf"','"function":"f64broadcastad_computed_leaf"'), "all backward block/arguments/order conserved except seven named calls")
    need(parent["f64binaryad_backward"].count('"function":"f64binaryad_add_leaf"')==3 and parent["f64binaryad_backward"].count('"function":"f64binaryad_computed_leaf"')==4, "exact old call census")

    selected=["f64broadcastad_axis","f64broadcastad_shape","f64broadcastad_sum_to",
              "f64broadcastad_add_leaf","f64broadcastad_computed_leaf","bindex","taddr"]
    program=Program({n:source[n] for n in selected})
    cases=json.loads(raw["cases"])
    need(len(cases)==168 and [c["id"] for c in cases]==list(range(168)), "complete frozen168 population")
    rows=[]
    index_checks=0
    stride_checks=0
    reductions={}
    for case in cases:
        left,right=[t["shape"] for t in case["tensors"]]
        out=broadcast(left,right)
        need(max(len(left),len(right),len(out))<=4 and 1<=math.prod(out)<=256, "declared positive finite domain")
        memory=Memory()
        for node,tensor in enumerate(case["tensors"],1):
            memory.descriptor(node,tensor["shape"],tensor["strides"],tensor["offset"])
        memory.descriptor(3,out)
        callbacks=memory.callbacks()
        need(program.call("f64broadcastad_shape",[0,1,2,0],callbacks)==1, "actual new shape function admits full case")
        need(program.call("f64broadcastad_shape",[0,1,2,3],callbacks)==1, "actual shape validates complete output")
        item={"id":case["id"],"left":left,"right":right,"output":out,"maps":[],"addresses":[]}
        for node,target in enumerate((left,right),1):
            mapping=[]
            for flat in range(math.prod(out)):
                actual=program.call("bindex",[0,3,node,flat],callbacks)
                expected=target_index(out,target,flat)
                need(actual==expected and 0<=actual<math.prod(target), "every actual bindex versus independent coordinate projection")
                mapping.append(actual)
                index_checks+=1
            item["maps"].append(mapping)
            tensor=case["tensors"][node-1]
            addresses=[]
            for flat in range(math.prod(target)):
                actual=program.call("taddr",[0,node,flat],callbacks)
                expected=memory.data[node]+8*sum(a*b for a,b in zip(coordinates(target,flat),tensor["strides"]))
                need(actual==expected, "actual old taddr preserves complete original stride geometry")
                addresses.append(actual-memory.data[node])
                stride_checks+=1
            item["addresses"].append(addresses)
            key=json.dumps([target,out])
            if key not in reductions:
                reductions[key]=run_sum(program,target,out)
        rows.append(item)

    shape_controls=[]
    for name,left,right,out,wrong_count in [
        ("scalar",[],[],[],None),("one256",[1],[256],[256],None),
        ("rank4",[1,2,1,4],[3,1,5,1],[3,2,5,4],None),
        ("rank5",[1,1,1,1,1],[1],None,None),("zero",[0],[1],None,None),
        ("dim257",[257],[1],None,None),("u64max",[MASK],[1],None,None),
        ("incompatible",[2],[3],None,None),("count257",[257],[1],None,None),
        ("count512",[2,256],[1,1],None,None),("output_rank",[2,1],[1,3],[6],None),
        ("output_dimension",[2,1],[1,3],[2,4],None),("output_count",[2,1],[1,3],[2,3],7)]:
        mem=Memory();mem.descriptor(1,left);mem.descriptor(2,right)
        if out is not None:mem.descriptor(3,out)
        if wrong_count is not None:mem.words[mem.pointers[3]+8]=wrong_count
        result=program.call("f64broadcastad_shape",[0,1,2,0 if out is None else 3],mem.callbacks())
        expected=1 if name in {"scalar","one256","rank4"} else 0
        need(result==expected,"shape boundary control "+name)
        shape_controls.append({"name":name,"result":result})
    failure_controls=[run_sum(program,[1,3],[2,3],failure) for failure in ("geometry","allocation","clear_store","reduce_store")]
    route_controls=[]
    for wrapper in ("f64broadcastad_add_leaf","f64broadcastad_computed_leaf"):
        for same,reduced in ((1,99),(0,0),(0,99)):
            calls=[]
            callbacks={
                "gradient_shape_matches":lambda s,l,g,same=same:same,
                "f64broadcastad_sum_to":lambda s,l,g,reduced=reduced:reduced,
                "f64binaryad_add_leaf":lambda s,l,g:71,
                "f64binaryad_computed_leaf":lambda s,l,g:72}
            result=program.call(wrapper,[0,11,22],callbacks,calls)
            if same:
                wanted="f64binaryad_add_leaf" if wrapper.endswith("add_leaf") else "f64binaryad_computed_leaf"
                need(calls==[("gradient_shape_matches",[0,11,22]),(wanted,[0,11,22])], "same-shape exact original call and arguments")
            elif reduced:
                need(calls==[("gradient_shape_matches",[0,11,22]),("f64broadcastad_sum_to",[0,11,22]),("f64binaryad_computed_leaf",[0,11,reduced])], "reduced contribution exact computed-leaf path")
            else:
                need(calls==[("gradient_shape_matches",[0,11,22]),("f64broadcastad_sum_to",[0,11,22])] and result==0, "failed reduction never accumulated")
            route_controls.append({"wrapper":wrapper,"same":same,"reduced":reduced,"result":result,"calls":calls})

    # Actual complete constructor source fixes a new Version's value field to zero.
    constructor=source["scalar_previous_typed_descriptor"]
    slot=source["so_slot_new"]
    need('v641:u64 = const() {"value":3}\n  v642:u64 = call(v617,v641) {"function":"so_slot_new"}' in constructor, "actual fresh Version kind3 allocation")
    need('v644:u64 = const() {"value":24}\n  v645:u64 = int.add.wrap(v643,v644)\n  v646:u64 = const() {"value":1}\n  v647:u64 = call(v617,v645,v646) {"function":"so_uput"}' in constructor, "Version refcount initialized at24")
    need('v45:u64 = const() {"value":64}\n  v46:u64 = const() {"value":0}\n  v47:u64 = call(v34,v37,v45,v46) {"function":"so_fill_range"}' in slot, "new slot complete64-byte zero fill")
    need(source["tversion"].count('const() {"value":16}')==1, "actual Version value at16")
    need('"function":"bump_version"' not in source["f64broadcastad_sum_to"], "new reduction contains no Version bump")
    closure=sorted(set(selected+[
        "typed_descriptor","unifiedhalf2876_previous_typed_descriptor","f64ad_previous_typed_descriptor",
        "scalar_previous_typed_descriptor","so_slot_new","so_fill_range","so_version_live","tversion",
        "f64inplacead_gradient_layout","f64inplacead_gradient_copy","f64inplacead_contract_matches",
        "f64binaryad_add_leaf","f64binaryad_computed_leaf","f64savedfix_accumulate_body",
        "f64ad_assign","f64ad_geometry","typed_autograd217_gradient_structure",
        "gradient_shape_matches","ua2019_gradient_shape_matches","ua2077_gradient_shape_matches",
        "typed_autograd217_previous_shape_matches","typed_store","tget"]))
    need(all(name in source for name in closure), "complete reviewed ordinary callee closure present")
    contracts=json.loads(raw["package"])["files"]
    contract_pins={}
    for name in ("source/contracts/pytorch-fixed215-ExpandUtils.h","source/contracts/pytorch-fixed215-input_metadata.cpp"):
        item=contracts[name]
        need(pin(item["text"].encode())==item["pin"],"complete fixed215 upstream source pin")
        contract_pins[name]=item["pin"]
    details={
        "schema":"heptatorch.broadcast3405.independent-source-mapping-review.r158.v1",
        "case_rows":rows,"symbolic_reductions":list(reductions.values()),
        "shape_boundary_controls":shape_controls,"allocation_store_failure_controls":failure_controls,
        "leaf_route_controls":route_controls,"interpreted_blocks":sorted(program.coverage),
        "reviewed_complete_functions":{n:{"pin":pin(source[n].encode()),"source":source[n]} for n in closure},
        "fixed215_primary_contracts":contract_pins,
        "interpretation_contract":{
            "source_functions":selected,"u64_wrap_bits":64,"unknown_opcodes_and_calls":"reject",
            "descriptors":"synthetic complete positive-rank<=4 word maps",
            "geometry":"explicit successful existing-geometry precondition, with one rejection control",
            "allocation":"synthetic fresh contiguous descriptor; no allocation implementation executed",
            "f64_add":"opaque ordered concatenation of input labels; no floating-point values evaluated",
            "data_storage":"synthetic fresh contribution only",
            "failure_domain":"declared geometry/allocation/first clear/first accumulation-store failures only"},
        "conditional_arguments":{
            "axis":"For 0<=axis<rank<=4, rank-1-axis is within the four inline dimension words; absent leading axes yield1.",
            "shape":"Accepted iterations keep count in1..256. Every accepted dimension is1..256; the pre-check product is at most65536, so accepted paths cannot use u64 overflow. Equal-or-one dimensions implement right alignment. Output rank, every dimension, and numel are checked when output is supplied.",
            "bindex":"For flat index below output numel, div/rem yields mixed-radix output coordinates. Aligned target dimensions either keep that coordinate or map to0 when dimension1. The suffix product equals the target contiguous logical stride, so the result is a valid target logical index.",
            "strides":"Reduction group indices are logical. The complete old taddr computes physical element addresses from the declared strides; actual168 original geometry is checked at every logical input element.",
            "fresh_version":"Conditioned on the original admitted Owner, successful allocator and non-aliasing slot/data contracts, original typed_descriptor chain allocates a zero-filled kind3 slot, initializes refcount24, and leaves value16 zero. New reduction only writes fresh data and never calls bump_version.",
            "leaf_layout":"Complete original computed_leaf invokes gradient_layout. Existing bindings preserve the contribution; initial dense gradients use the original contract/copy-policy0 branch; initial non-dense gradients retain a contiguous contribution. Exact layout/Version effects remain those unchanged original functions.",
            "same_shape":"Binary's original same-shape compute branch is retained. Both new leaf wrappers call the exact original helper and arguments before any reduction on same-shape inputs. Backward differs only at seven helper call names; other blocks, arguments, order and Saved handling are byte-identical."},
        "limits":["No native or Torch execution.","No runtime allocation/OOM/Owner memory proof.","No global family or high-rank qualification.","No floating-point reduction order or bitwise numeric parity proof.","The finite source interpretation covers all frozen168 shapes, all logical indices, all listed controls, not every possible execution state."]}
    report={
        "status":"PASS_INDEPENDENT_BROADCAST3405_SOURCE_AND_FINITE_MAPPING_REVIEW",
        "source":pin(raw["candidate"]),"parent":pin(raw["parent"]),
        "whole_inverse_and_forward_roundtrip":True,"functions":3405,
        "unchanged_parent_functions":3397,"replacements":sorted(changed),"added":inv["appended"],
        "cases":len(cases),"logical_bindex_checks":index_checks,"logical_stride_checks":stride_checks,
        "unique_symbolic_reductions":len(reductions),"shape_boundary_controls":len(shape_controls),
        "declared_failure_controls":len(failure_controls),"wrapper_route_controls":len(route_controls),
        "source_interpretation_steps":program.steps,"source_interpretation_blocks":len(program.coverage),
        "complete_reviewed_functions":len(closure),"native_executed":False,"torch_executed":False,
        "numerical_runtime_qualified":False,"physical_owner_qualified":False,"global_family_qualified":False,
        "details":pin(encoded(details)),"input_pins":{k:pin(v) for k,v in raw.items()}}
    (output/"details.json").write_bytes(encoded(details))
    (output/"report.json").write_bytes(encoded(report))
    for name,item in cfg["inputs"].items():
        need((root/item["path"]).read_bytes()==raw[name], "whole input unchanged after review")
    print(json.dumps({k:v for k,v in report.items() if k not in ("input_pins",)},sort_keys=True))

if __name__=="__main__":
    main()
