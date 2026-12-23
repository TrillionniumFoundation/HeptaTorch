"""Source proof for the current state format checker, without changing owner predicates."""


def prove_state_tag_checker(bodies):
    import hashlib
    import json
    import re
    pins = {"default_scalar_previous_state_header":{"bytes":1019,"sha256":"fd45d4e1e9c39bd2d9286420253b7b81adf01cdd41e7287e7fea2a1dbef878c3"},"getw":{"bytes":809,"sha256":"ae8d61616fc02c7358714c3a2cb13e54fc36872f329ddd4fe59fe733799b6a3a"},"object_address":{"bytes":607,"sha256":"84dcf6bf58740d7859664891ed463c1024a46c75d13c1364d372eef319afd549"},"runtime_default_scalar_dtype_get":{"bytes":217,"sha256":"d5314edd7ba6ee1620ffdda159b3577431e05505ea68ef82cbdbf9f5dbfb7f01"},"runtime_default_scalar_dtype_valid":{"bytes":383,"sha256":"85684006e02bc593cdd0368a5e6fa70e75ef741d2d1222eeaa35b51e57038201"},"so_data_base":{"bytes":227,"sha256":"e01481f439eb4446995d12b0948145b7832d7ecaf870333bd5b50565761e57d5"},"so_slot_at":{"bytes":499,"sha256":"87f3950735aec7163a2ea8f81ccba005ca67a2250989f46a6c32851d021d6bec"},"so_slot_lookup":{"bytes":2260,"sha256":"c46c6cfc8d96d5bf5a33f3504d8a60e4318b2150cc0ea55f11c8fa1e84930ab4"},"so_state_header":{"bytes":2753,"sha256":"3cae67ee831d0d05264a172b8463f16654c646be92e55789bb7723751f9c4b27"},"so_state_size":{"bytes":968,"sha256":"48848091fbd7683051aba74a68cdff5a6a1a1b49f8c92cbd8a84c2e2243de835"},"so_storage_live":{"bytes":1257,"sha256":"7db4e501d11f7bde8e2ba2b5960bb0c47365b48eaf35bb3781ab80feaac978d7"},"so_uget":{"bytes":827,"sha256":"41ea0dd28fa72487c072b7d43035518a434917acd03543ab613723c4903904cf"},"state_header":{"bytes":1565,"sha256":"423ec50df0ac91731340e9e449b3567ae366828a7270359e2d73ffc791ce45c5"},"ua2019_state_header":{"bytes":8937,"sha256":"2d8c85f0b97bb4011655115a512e6079319913caf6f1e9a7b2a5f92488e65cbb"},"init_state":{"bytes":1255,"sha256":"4a6e0a3139429ed001322acdff068306e3ced25c5774eff3a67ae332419aaa17"},"so_state_init":{"bytes":1012,"sha256":"87e91dae6ce04c09b7df9d1d253dd467d07227f6f56f2d12c7f0b86daa2d8011"}}
    read_names = set(pins) - {"init_state", "so_state_init"}
    def check(value, message):
        if not value:
            raise ValueError("state tag proof: " + message)
    for name, pin in pins.items():
        raw = bodies[name]
        check(len(raw) == pin["bytes"] and hashlib.sha256(raw).hexdigest() == pin["sha256"],
              "complete actual function identity " + name)
    parsed = {}
    calls = {}
    read_ops = {
        "const", "int.cast", "int.add.wrap", "int.sub.wrap", "int.mul.wrap",
        "int.shl.checked", "int.shr.checked", "bit.and", "bit.or", "buffer.len", "buffer.load",
        "compare.eq", "compare.ne", "compare.lt", "compare.le", "compare.gt", "compare.ge",
        "bool.and", "bool.or", "select", "call",
    }
    for name in read_names:
        lines = bodies[name].decode().splitlines()
        header = re.fullmatch(r"fn " + re.escape(name) + r"\([^)]*\) -> \([^)]*\) effects\([^)]*\) entry\((\w+)\)", lines[0])
        check(header is not None and lines[-1] == "end", "entire function grammar")
        blocks = {}
        current = None
        callees = set()
        for line in lines[1:-1]:
            match = re.fullmatch(r"block (\w+)\(([^)]*)\)", line)
            if match:
                current = match[1]
                check(current not in blocks, "unique actual block")
                blocks[current] = dict(parameters=match[2], lines=[])
                continue
            check(current is not None and line.startswith("  "), "every instruction is accounted for")
            text = line[2:]
            blocks[current]["lines"].append(text)
            if text.startswith(("branch ", "jump ", "ret(")):
                continue
            match = re.fullmatch(r"(\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (\{.*\}))?", text)
            check(match is not None and match[3] in read_ops, "no write, allocation, syscall or unknown operation")
            if match[3] == "call":
                attrs = json.loads(match[5])
                check(set(attrs) == {"function"} and attrs["function"] in read_names,
                      "complete read-only call closure")
                callees.add(attrs["function"])
        check(header[1] in blocks, "actual entry exists")
        for label, block in blocks.items():
            check(bool(block["lines"]), "nonempty basic block")
            ends = block["lines"][-1]
            check(ends.startswith(("branch ", "jump ", "ret(")), "one explicit terminator")
            check(not any(line.startswith(("branch ", "jump ", "ret(")) for line in block["lines"][:-1]),
                  "no ignored code after a terminator")
            if ends.startswith("ret("):
                check(re.fullmatch(r"ret\(\w+\)", ends) is not None, "return one SSA value")
            else:
                if ends.startswith("branch "):
                    match = re.fullmatch(r"branch \w+ (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)", ends)
                    check(match is not None, "explicit branch")
                    destinations = [(match[1], match[2]), (match[3], match[4])]
                else:
                    match = re.fullmatch(r"jump (\w+)\(([^()]*)\)", ends)
                    check(match is not None, "explicit jump")
                    destinations = [(match[1], match[2])]
                for target, arguments in destinations:
                    check(target in blocks, "all targets are in this complete body")
                    params = blocks[target]["parameters"]
                    check((0 if not arguments else len(arguments.split(","))) ==
                          (0 if not params else len(params.split(","))), "full target arity")
        parsed[name] = blocks
        calls[name] = sorted(callees)
    visiting, complete = set(), set()
    def visit(name):
        check(name not in visiting, "no recursive hidden checker")
        if name in complete:
            return
        visiting.add(name)
        for child in calls[name]:
            visit(child)
        visiting.remove(name)
        complete.add(name)
    visit("state_header")
    check(complete == read_names, "all fourteen reachable functions, none omitted")

    def exact(name, block, parameters, lines):
        got = parsed[name][block]
        check(got["parameters"] == parameters and got["lines"] == lines.splitlines(),
              "actual control/data flow " + name + "/" + block)

    exact("state_header", "start", "s:mutbuf",
          'inherited:u64 = call(s) {"function":"default_scalar_previous_state_header"}\n'
          'zero:u64 = const() {"value":0}\n'
          'good:bool = compare.eq(inherited,zero)\n'
          'branch good size(s) previous(inherited)')
    exact("state_header", "previous", "error:u64", "ret(error)")
    exact("default_scalar_previous_state_header", "start", "v0:mutbuf",
          'v1:u64 = call(v0) {"function":"ua2019_state_header"}\n'
          'v2:u64 = const() {"value":0}\n'
          'v3:bool = compare.eq(v1,v2)\n'
          'branch v3 size(v0) previous(v1)')
    exact("default_scalar_previous_state_header", "previous", "v4:u64", "ret(v4)")
    # Each nonzero predecessor result is returned unchanged before any later block.
    # On the zero path all reachable code is read-only, so the earlier header
    # check cannot be invalidated by a later write.
    ua = "ua2019_state_header"
    exact(ua, "b0", "v0:mutbuf",
          'v1:usize = buffer.len(v0)\n'
          'v2:u64 = int.cast(v1) {"mode":"wrap"}\n'
          'v3:u64 = const() {"value":0}\n'
          'v4:bool = compare.eq(v2,v3)\n'
          'branch v4 b1(v0) b2(v0)')
    exact(ua, "b1", "v5:mutbuf", 'v7:u64 = const() {"value":0}\nret(v7)')
    exact(ua, "b2", "v6:mutbuf",
          'v8:usize = buffer.len(v6)\n'
          'v9:u64 = int.cast(v8) {"mode":"wrap"}\n'
          'v10:u64 = const() {"value":139264}\n'
          'v11:u64 = const() {"value":2352}\n'
          'v12:u64 = int.add.wrap(v10,v11)\n'
          'v13:u64 = const() {"value":131072}\n'
          'v14:u64 = int.add.wrap(v12,v13)\n'
          'v15:bool = compare.lt(v9,v14)\n'
          'branch v15 b3(v6) b4(v6)')
    exact(ua, "b3", "v16:mutbuf", 'v18:u64 = const() {"value":7}\nret(v18)')
    exact(ua, "b4", "v17:mutbuf",
          'v19:u64 = call(v17) {"function":"so_state_header"}\n'
          'v20:u64 = const() {"value":0}\n'
          'v21:bool = compare.ne(v19,v20)\n'
          'branch v21 b6(v17,v21) b5(v17)')
    tags = []
    for spelling in re.findall(rb'const\(\) \{"value":([0-9]+)\}', bodies["init_state"]):
        number = int(spelling)
        if 0 <= number < 1 << 64:
            tag = number.to_bytes(8, "little")
            if tag.startswith(b"HT") and all(32 <= byte < 127 for byte in tag):
                tags.append(number)
    check(len(tags) == 1, "the unchanged producer's unique actual format marker")
    tag = tags[0]
    exact(ua, "b5", "v22:mutbuf",
          'v26:u64 = const() {"value":64}\n'
          'v27:u64 = call(v22,v26) {"function":"getw"}\n'
          'v28:u64 = const() {"value":' + str(tag) + '}\n'
          'v29:bool = compare.ne(v27,v28)\n'
          'jump b6(v22,v29)')
    exact(ua, "b6", "v24:mutbuf,v25:bool", "branch v25 b7(v24) b8(v24)")
    exact(ua, "b7", "v30:mutbuf", 'v32:u64 = const() {"value":7}\nret(v32)')
    for value in ("v19", "v27"):
        check(len(re.findall(r"(?<!\w)" + value + r"(?!\w)", bodies[ua].decode())) == 2,
              "each opaque value is used only by its equality predicate")

    # The nonempty path cannot reach a zero return while avoiding b8.
    # Every route to b8 must have passed the exact b4/b5/b6 marker predicate.
    blocks = parsed[ua]
    reachable, todo = set(), ["b2"]
    returns = {}
    while todo:
        label = todo.pop()
        if label == "b8" or label in reachable:
            continue
        reachable.add(label)
        lines = blocks[label]["lines"]
        end = lines[-1]
        if end.startswith("ret("):
            var = end[4:-1]
            exact_value = [re.fullmatch(re.escape(var) + r':u64 = const\(\) \{"value":(\d+)\}', line) for line in lines[:-1]]
            exact_value = [m for m in exact_value if m]
            check(len(exact_value) == 1, "pre-marker returns are exact nonzero errors")
            returns[label] = int(exact_value[0][1])
            check(returns[label] != 0, "no nonempty zero-return bypass")
        else:
            todo.extend(re.findall(r"(\w+)\([^()]*\)", end))

    # Four equivalence classes are complete: the only uses of the backing
    # result and loaded marker are compare.ne against 0 and the fixed tag.
    partitions = []
    for backing_nonzero in (False, True):
        for mismatch in (False, True):
            values = {"v17": object()}
            label, arguments = "b4", [values["v17"]]
            for step in range(10):
                if label == "b8":
                    result = "CONTINUE_AFTER_MARKER"
                    break
                params = blocks[label]["parameters"].split(",")
                local = dict(zip((p.split(":")[0] for p in params if p), arguments))
                for line in blocks[label]["lines"]:
                    assign = re.fullmatch(r"(\w+):(\w+) = ([\w.]+)\(([^()]*)\)(?: (\{.*\}))?", line)
                    if assign:
                        name, typ, op, operands, metadata = assign.groups()
                        args = [local[x] for x in operands.split(",") if x]
                        attrs = json.loads(metadata) if metadata else {}
                        if op == "const":
                            value = attrs["value"]
                        elif op == "call":
                            if attrs["function"] == "so_state_header":
                                value = 7 if backing_nonzero else 0
                            else:
                                check(attrs["function"] == "getw" and args[1] == 64, "exact tag load")
                                value = tag ^ int(mismatch)
                        elif op == "compare.ne":
                            value = args[0] != args[1]
                        else:
                            raise ValueError("unexpected instruction in complete marker prefix")
                        local[name] = value
                    elif line.startswith("branch "):
                        m = re.fullmatch(r"branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)", line)
                        label, args = (m[2], m[3]) if local[m[1]] else (m[4], m[5])
                        arguments = [local[x] for x in args.split(",") if x]
                    elif line.startswith("jump "):
                        m = re.fullmatch(r"jump (\w+)\(([^()]*)\)", line)
                        label, arguments = m[1], [local[x] for x in m[2].split(",") if x]
                    elif line.startswith("ret("):
                        result = local[line[4:-1]]
                        label = None
                if label is None:
                    break
            else:
                raise ValueError("marker prefix did not terminate")
            check(result == ("CONTINUE_AFTER_MARKER" if not backing_nonzero and not mismatch else 7),
                  "complete zero/nonzero and match/mismatch partition")
            partitions.append(dict(backing_nonzero=backing_nonzero,marker_mismatch=mismatch,result=result))
    return ua, dict(
        schema="heptatorch.root64.actual-owner-tag-checker-projection.v1",
        status="PASS_ACTUAL_READONLY_DELEGATION_AND_MARKER_GATE",
        actual_chain=["state_header","default_scalar_previous_state_header",ua],
        source_functions=pins, readonly_complete_call_closure=calls,
        both_wrappers_propagate_every_nonzero_predecessor_unchanged=True,
        no_write_can_invalidate_the_predecessor_marker_check=True,
        nonempty_zero_returns_cannot_bypass_marker_gate=True,
        permitted_empty_buffer_branch_preserved=True,
        marker_offset=64, marker_ascii=tag.to_bytes(8,"little").decode("ascii"),
        prefix_partitions=partitions,pre_marker_nonzero_returns=returns,
        checker_name_is_an_actual_function=True,
        actual_top_checker_not_replaced_or_executed_by_proof=True,
        original_source_tag_predicate_must_still_run=True,
        native_or_Torch_executed=False,numerical_qualification=False)
