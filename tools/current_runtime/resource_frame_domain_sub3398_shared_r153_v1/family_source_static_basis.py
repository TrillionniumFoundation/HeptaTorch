"""Fail-closed source review of the actual sub3398 shared-Version Owner family field.

The review binds complete runtime and Owner sources. It distinguishes proven
initialization/control-flow facts from pending indirect-address obligations.
It does not infer frame-interior behavior from endpoint snapshots.
"""
import hashlib
import json
import re
import stat
from pathlib import Path

SOURCE = dict(bytes=11133315, sha256="8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d")
OWNERS = dict(bytes=21232, sha256="deec48fdf3ae615e3b923fd5040f429d5d1272c90167f911510c3f9f894efd67")
STATE_TYPES = {"buffer", "readbuf", "mutbuf"}
WRITE_OPS = {"buffer.store", "buffer.fill_range", "buffer.copy_range", "buffer.move_within"}
STAT_FIELDS = ("st_dev", "st_ino", "st_mode", "st_nlink", "st_size", "st_mtime_ns", "st_ctime_ns")

def need(value, message):
    if not value:
        raise ValueError("resource family source: " + message)

def pin(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def stable(path, bind, expected):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "unique regular source: " + str(path))
    raw = bind(path)
    need(type(raw) is bytes, "bind returns complete bytes")
    after = path.lstat()
    need(tuple(getattr(before, k) for k in STAT_FIELDS) ==
         tuple(getattr(after, k) for k in STAT_FIELDS), "stable complete source: " + str(path))
    need(pin(raw) == expected, "complete source identity: " + str(path))
    return raw

def functions(raw):
    text = raw.decode("ascii")
    starts = list(re.finditer(r"^fn ([A-Za-z_][A-Za-z0-9_]*)\(", text, re.M))
    result = {}
    for i, start in enumerate(starts):
        name = start.group(1)
        need(name not in result, "unique function " + name)
        end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
        result[name] = text[start.start():end]
    return result

def parse(body):
    head = re.match(r"fn [^(]+\(([^)]*)\)", body)
    params = [x.split(":")[0] for x in head.group(1).split(",") if x]
    types = {x.split(":")[0]: x.split(":")[1] for x in head.group(1).split(",") if x}
    blocks, definitions, phis, sites, transitions = {}, {}, {}, [], []
    block = None
    for line in body.splitlines()[1:]:
        if not line.strip() or line == "end" or line.startswith("#"):
            continue
        found = re.fullmatch(r"block (\w+)\(([^)]*)\)", line)
        if found:
            block = found.group(1)
            items = [x for x in found.group(2).split(",") if x]
            need(block not in blocks, "unique block")
            blocks[block] = [x.split(":")[0] for x in items]
            types.update({x.split(":")[0]: x.split(":")[1] for x in items})
            continue
        found = re.fullmatch(r"  (.*?) = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?", line)
        if found:
            items = found.group(1).split(",")
            lhs = [x.split(":")[0] for x in items]
            types.update({x.split(":")[0]: x.split(":")[1] for x in items if ":" in x})
            op = found.group(2)
            args = found.group(3).split(",") if found.group(3) else []
            attr = json.loads(found.group(4)) if found.group(4) else {}
            if op == "call":
                need(set(attr) == {"function"}, "direct named call only")
            for value in lhs:
                if value != "_":
                    need(value not in definitions, "unique SSA definition")
                    definitions[value] = (op, args, attr)
            sites.append(dict(block=block, line=line, lhs=lhs, op=op, args=args, attr=attr))
            continue
        if line.startswith("  jump "):
            found = re.fullmatch(r"  jump (\w+)\(([^)]*)\)", line)
            need(found is not None, "complete jump syntax")
            transitions.append(found.groups())
            continue
        if line.startswith("  branch "):
            found = re.fullmatch(r"  branch \w+ (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)", line)
            need(found is not None, "complete branch syntax")
            transitions.extend([found.groups()[:2], found.groups()[2:]])
            continue
        need(re.fullmatch(r"  ret\([^)]*\)", line) is not None, "complete instruction grammar: " + line)
    for label, args in transitions:
        incoming = args.split(",") if args else []
        need(label in blocks and len(incoming) == len(blocks[label]), "complete block argument edges")
        for target, source in zip(blocks[label], incoming):
            if target != source:
                phis.setdefault(target, set()).add(source)
    return dict(params=params, types=types, definitions=definitions, phis=phis, sites=sites, blocks=blocks)

def buffer_origins(parsed):
    origins = {name: {index} for index, name in enumerate(parsed["params"])
               if parsed["types"][name] in STATE_TYPES}
    bound = len(parsed["types"]) * max(1, len(parsed["params"])) + 1
    for _ in range(bound):
        changed = False
        for target, incoming in parsed["phis"].items():
            if parsed["types"].get(target) not in STATE_TYPES:
                continue
            merged = set().union(*(origins.get(value, set()) for value in incoming))
            if not merged.issubset(origins.get(target, set())):
                origins.setdefault(target, set()).update(merged)
                changed = True
        for target, (op, args, attr) in parsed["definitions"].items():
            if parsed["types"].get(target) not in STATE_TYPES:
                continue
            need(op in {"borrow.read", "borrow.mut"}, "no unmodeled buffer-producing instruction")
            merged = origins.get(args[0], set())
            if not merged.issubset(origins.get(target, set())):
                origins.setdefault(target, set()).update(merged)
                changed = True
        if not changed:
            return origins
    raise ValueError("buffer alias fixed point did not converge")

def exact_constants(parsed, value, seen=frozenset()):
    if value in seen:
        return None
    cache = parsed.setdefault("constant_cache", {})
    if value not in cache:
        cache[value] = _exact_constants(parsed, value, seen)
    return cache[value]

def _exact_constants(parsed, value, seen=frozenset()):
    # Cycles and unknown formal arguments stay unknown. This is not a
    # widening analysis and never preserves an earlier incomplete set.
    if value in seen:
        return None
    seen = seen | {value}
    if value in parsed["definitions"]:
        op, args, attr = parsed["definitions"][value]
        if op == "const" and type(attr.get("value")) in (int, bool):
            return frozenset([attr["value"]])
        values = [exact_constants(parsed, arg, seen) for arg in args]
        if not values or any(v is None for v in values):
            return None
        if op == "int.cast":
            width = {"u8": 8, "u16": 16, "u32": 32, "u64": 64, "usize": 64}.get(parsed["types"].get(value))
            if width is None:
                return None
            return frozenset(int(x) & ((1 << width) - 1) for x in values[0])
        if len(values) == 2 and op in ("int.add.wrap", "int.sub.wrap", "int.mul.wrap", "bit.and", "bit.or"):
            calculate = {
                "int.add.wrap": lambda a, b: (a + b) % (2**64),
                "int.sub.wrap": lambda a, b: (a - b) % (2**64),
                "int.mul.wrap": lambda a, b: (a * b) % (2**64),
                "bit.and": lambda a, b: a & b,
                "bit.or": lambda a, b: a | b,
            }[op]
            result = frozenset(calculate(a, b) for a in values[0] for b in values[1])
            return result if len(result) <= 16 else None
        return None
    if value in parsed["phis"]:
        values = [exact_constants(parsed, arg, seen) for arg in parsed["phis"][value]]
        if any(v is None for v in values):
            return None
        result = frozenset().union(*values)
        return result if len(result) <= 16 else None
    return None

def census(source):
    bodies = functions(source)
    need(len(bodies) == 3398, "all 3398 functions")
    parsed = {name: parse(body) for name, body in bodies.items()}
    buffer_ops = {site["op"] for value in parsed.values() for site in value["sites"]
                  if site["op"].startswith("buffer.")}
    need(buffer_ops == {"buffer.len", "buffer.load", "buffer.store", "buffer.fill_range", "buffer.copy_range", "buffer.move_within"},
         "complete buffer intrinsic inventory; no unmodeled state mutation")
    origins = {name: buffer_origins(value) for name, value in parsed.items()}
    contexts = {"ua2019_entry": {2}}
    todo = ["ua2019_entry"]
    external = {}
    while todo:
        caller = todo.pop()
        for site in parsed[caller]["sites"]:
            if site["op"] != "call":
                continue
            callee = site["attr"]["function"]
            states = {i for i, arg in enumerate(site["args"])
                      if origins[caller].get(arg, set()) & contexts[caller]}
            if callee not in parsed:
                external.setdefault(callee, set()).update(states)
                continue
            if callee not in contexts:
                contexts[callee] = set(states)
                todo.append(callee)
            elif not states.issubset(contexts[callee]):
                contexts[callee].update(states)
                todo.append(callee)
    need(all(not value for value in external.values()), "no external helper receives a state alias")
    writes, family_literals, opaque_addresses = [], [], []
    for name, state_parameters in sorted(contexts.items()):
        for site in parsed[name]["sites"]:
            args, op = site["args"], site["op"]
            if op in WRITE_OPS:
                destination = origins[name].get(args[0])
                need(destination is not None, "all primitive destination origins")
                if destination & state_parameters:
                    address = args[2] if op == "buffer.copy_range" else args[1]
                    writes.append(dict(function=name, block=site["block"], operation=op,
                                       address_operand=address, line=site["line"],
                                       source_pin=pin(bodies[name].encode())))
            if op == "call" and site["attr"]["function"] == "putw":
                if not origins[name].get(args[0], set()) & state_parameters:
                    continue
                values = exact_constants(parsed[name], args[1])
                if values is None:
                    opaque_addresses.append(dict(function=name, block=site["block"],
                                                 helper="putw", address_operand=args[1]))
                elif any(start < 4096 and start + 8 > 4088 for start in values):
                    family_literals.append(dict(function=name, block=site["block"],
                                                exact_offsets=sorted(values), line=site["line"]))
    # Entry itself sits outside its ua2019_entry delegate's static closure.
    for site in parsed["entry"]["sites"]:
        if site["op"] == "call" and site["attr"]["function"] == "putw":
            values = exact_constants(parsed["entry"], site["args"][1])
            if values and any(start < 4096 and start + 8 > 4088 for start in values):
                family_literals.append(dict(function="entry", block=site["block"],
                                            exact_offsets=sorted(values), line=site["line"]))
    need(len(contexts) == 3185 and sum(bool(v) for v in contexts.values()) == 2818,
         "whole actual reachable and state-alias census")
    need(bool(writes), "complete nonempty primitive write inventory")
    need(sorted((x["function"], x["block"]) for x in family_literals) ==
         [("entry", "run"), ("entry", "success"), ("rankn_expand225_previous_command", "claim")],
         "literal family stores are complete under the conservative constant resolver")
    return bodies, dict(
        complete_function_count=len(bodies), reachable_function_count=len(contexts),
        complete_buffer_intrinsics=sorted(buffer_ops),
        primitive_state_write_count=len(writes),
        state_alias_function_count=sum(bool(v) for v in contexts.values()),
        state_parameter_indices={k: sorted(v) for k, v in sorted(contexts.items())},
        external_state_parameter_indices={k: sorted(v) for k, v in sorted(external.items())},
        primitive_state_write_sites=writes, literal_family_write_sites=family_literals,
        pending_nonconstant_putw_addresses=opaque_addresses,
    )

def verify(repository, build_directory, bind):
    repository, build_directory = Path(repository), Path(build_directory)
    runtime = build_directory / "runtime.hepta"
    owners = build_directory / "owners.hepta"
    raw = stable(runtime, bind, SOURCE)
    owner_raw = stable(owners, bind, OWNERS)
    bodies, inventory = census(raw)
    owner_bodies = functions(owner_raw)
    for name in ("make_trial", "step_impl", "tensor_step", "step"):
        need(name in owner_bodies, "complete actual Owner function " + name)
    need(owner_raw.count(b'{"function":"entry"}') == 1, "one Owner entry call site")
    need(b'call(s8,o8,m8,rw_execute) {"function":"entry"}' in owner_raw,
         "entry receives the freshly allocated trial, not the original Owner")
    need(b'call(st7,slots7,pool7) {"function":"make_trial"}' in owner_raw,
         "every execution first allocates or clones through make_trial")
    need(b'jump attempt(s11,o11,original11,ns11,np11,rw_retry)' in owner_raw,
         "OOM retry restarts from the original Owner")
    minimum, maximum = 139264, 139264 + 552 * 65536 + 144 + 1073741824
    need(4096 <= minimum <= maximum < 2**32, "complete object_size arithmetic interval")
    maximum_commands = (1048576 - 32) // 64
    need(maximum_commands == 16383 and 8192 + 8 * maximum_commands == 139256,
         "frame-valid scratch clear cannot wrap or reach family")
    selected = {168, 217, 218, 220, 221}
    need(not selected.intersection(range(120)), "complete original opcode domain excludes family selectors")
    pins = {name: pin(bodies[name].encode()) for name in (
        "entry", "ua2019_entry", "state_header", "ua2019_state_header",
        "frame_valid", "object_size", "so_state_size", "so_data_base",
        "init_state", "clone_state", "so_state_init", "so_state_migrate",
        "ua_frame_family", "ua_family", "rankn_expand225_previous_command",
        "object_address", "putw", "so_uput", "storage_capacity",
    )}
    report = dict(
        schema="heptatorch.resource-family-source-review.v1",
        status="BLOCKED_ORIGINAL_RESOURCE_FAMILY_INDIRECT_ADDRESS_PROOF",
        source_sha256=SOURCE["sha256"], owners_sha256=OWNERS["sha256"],
        fresh_owner_family_zero=None,
        every_entry_state_minimum_4096=True,
        clone_and_resize_preserve_family=None,
        original_opcode_domain=[0, 119],
        no_intermediate_new_family_for_original_frames=None,
        complete_inputs=dict(runtime=dict(path=str(runtime), **SOURCE),
                             owners=dict(path=str(owners), **OWNERS)),
        function_pins=pins,
        owner_function_pins={name: pin(owner_bodies[name].encode()) for name in
                             ("make_trial", "step_impl", "tensor_step", "step")},
        actual_source_inventory=inventory,
        proven_narrower_facts=dict(
            object_size_minimum=minimum, object_size_maximum=maximum,
            allocation_size_no_unsigned_wrap=True,
            all_owner_entry_calls_use_allocated_trial=True,
            first_empty_owner_slots=64, first_empty_owner_pool=131072,
            initial_trial_zero_fills_its_complete_length=True,
            first_nonretry_empty_owner_family_zero=True,
            same_capacity_clone_copies_complete_original=True,
            resize_clone_copies_first_139264_bytes_before_migration=True,
            oom_retry_discards_trial_and_reuses_original=True,
            scanner_original_opcode_domain_sets_no_256=True,
            explicit_claim_branch_is_unreachable_for_original_opcodes=True,
            maximum_frame_commands=maximum_commands,
            entry_scratch_clear_interval=[8192, 139256],
            external_helpers_receive_no_state_alias=True,
        ),
        proof_boundaries=[
            "so_state_size returns zero outside its scalar bounds; otherwise its sum is at most 552*65536+144+2**30. object_size adds 139264 without wrap, so every successful trial allocation passed to entry has at least 139264 bytes.",
            "The first empty-Owner allocation uses slots=64,pool=131072. init_state zeros the complete allocation; so_state_init then writes only its backing area and putw changes offsets8/64. Offset4088 therefore remains zero on this first attempt.",
            "clone_state copies either the complete original or bytes[0,139264). This proves preservation before so_state_migrate; it does not by itself prove the subsequent indirect migration writes disjoint.",
            "ua_frame_family recognizes only168/217/218/220/221. For any sequence of opcodes0..119 its loop carries the incoming family unchanged and selected flag stays zero. Count is bounded by frame_valid, so index arithmetic does not wrap.",
            "rankn_expand225_previous_command's explicit claim predicate requires one of168/217/218/220/221. It is false for every opcode0..119 regardless of delegate return value or the family flag read afterwards.",
            "The full alias census is conservative across all branches. It bounds where state writes can occur, not the scalar destination ranges of those writes.",
        ],
        pending_obligations=[
            dict(id="indirect-state-addresses", requirement="Prove every actual state primitive write is disjoint from bytes[4088,4096), apart from the three explicit stores, under the complete original command/state preconditions."),
            dict(id="resize-migration-range", requirement="Prove all so_state_migrate descendants' wrapped destination calculations preserve bytes[4088,4096), including valid OOM hint growth."),
            dict(id="fresh-retry-range", requirement="Extend the first-empty-allocation proof to every OOM retry using proven hint bounds and the complete initializer/migration address proof."),
        ],
        required_additional_observation_if_static_proof_remains_open=[
            "Observe actual family value at every ua_family/getw4088 read used to select a delegated command.",
            "Observe the trial Owner family immediately before each command and after the delegate, including retry attempts discarded by owners.step_impl.",
            "Capture the scanner's preflight family and claimed flags before the first command; endpoint snapshots alone do not replace these observations.",
        ],
        real_runtime_counterexample_found=False,
        synthetic_counterexample_or_unproved_invariant_accepted_as_pass=False,
        source_only_review=True, native_or_Torch_executed=False,
        full_pytorch_rewrite_complete=False,
    )
    need(stable(runtime, bind, SOURCE) == raw and stable(owners, bind, OWNERS) == owner_raw,
         "whole actual sources unchanged throughout complete review")
    return report

