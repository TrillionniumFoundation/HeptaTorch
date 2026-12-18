"""Actual successor125/127 policy with the entire command-body inverse."""
import hashlib
import json
from pathlib import Path
import re
import sys
import types

POLICY = "516a1d7ed6c6b07131206c30ec4fb31537d1de524b640d21af01366d4393fe3c"
ORIGINAL_READER = "6a909d2fda8cdf557e5815636ffeb0321dbf17c3644899b4923c88c679a1e670"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(value, message):
    if not value:
        raise ValueError("successor parameter policy: " + message)



def checked_route_reader(repository, bind):
    path = repository / "tools/current_runtime/canonical933_admission/command_routes.py"
    raw = bind(path, "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9")
    need(len(raw) == 30035, "entire frozen readonly route reader")
    anchor = b"                if cmp in ('eq', 'ne'):\n"
    stronger = (b'                need(type(a) is int and type(b) is int,\n'
                b'                     "every actual branch compares resolved full u64 words")\n' + anchor)
    need(raw.count(anchor) == 1 and stronger not in raw, "one original trace comparison site")
    checked = raw.replace(anchor, stronger, 1)
    need(checked.count(stronger) == 1 and checked.replace(stronger, anchor, 1) == raw,
         "entire frozen route reader restored after additional symbolic-comparison rejection")
    reader = types.ModuleType("original3335_parameter_readonly_routes")
    reader.__file__ = str(path)
    exec(compile(checked, str(path), "exec", dont_inherit=True, optimize=0), reader.__dict__)
    reader.source_only_stricter_trace = dict(original_sha256=sha(raw), derived_sha256=sha(checked),
        added_constraint="all compared route words must be known integers, never assumed symbolic values",
        entire_original_reader_inverse_exact=True)
    return reader


def complete_delegation(functions, reader, start, stop, arguments, terminal_arguments, lookup):
    current = start
    visited = []
    names = set()
    while current != stop:
        need(current in functions and current not in names,
             "finite complete actual delegation graph: " + current)
        names.add(current)
        target, operands, path = reader.trace(functions[current], arguments, lookup)
        expected = terminal_arguments if target == stop else arguments
        need(operands == expected, "every original argument preserved through " + current)
        visited.append(dict(function=current, bytes=len(functions[current]),
                            sha256=sha(functions[current]), target=target, path=path))
        current = target
    return dict(start=start, terminal=stop, complete_actual_functions=visited,
                all_arguments_preserved=True, undeclared_calls_or_writes=False)



def family_command_relation(functions, reader, opcode):
    name = "rankn_expand225_previous_command"
    body = functions[name]
    need(len(body) == 3358 and sha(body) == "b23f447dca35540f9f3714199bc77b386585c79da1649f46a5b56b34f3e0a0e8",
         "entire reviewed family dispatcher, including its complete post-delegation path")
    getter = functions["ua_family"]
    need(len(getter) == 244 and sha(getter) == "95146f601c71cbba1cb1435de2b43111c789ed9ba2a7b203e2ca4a02f2b3b26e",
         "complete family getter reads only state4088 and masks its low byte")
    entry, rows = reader.blocks(body)
    need(entry == "start" and set(rows) == {"start","ieee","classify","chain","base",
         "complete","effect","claim","return"}, "all family dispatcher blocks")
    ieee = reader.partition_guard(rows["start"]["lines"][1:-1], "v6", "v8", lambda x:x == 220)
    chain = reader.partition_guard(rows["classify"]["lines"][:-1], "v22", "v24", lambda x:x == 217)
    need(rows["start"]["lines"][0] == '  v6:u64 = call(v2) {"function":"ua_family"}\n'
         and rows["start"]["lines"][-1] == '  branch v8 ieee(v0,v1,v2,v3,v4,v5) classify(v0,v1,v2,v3,v4,v5,v6)\n'
         and rows["classify"]["lines"][-1] == '  branch v24 chain(v16,v17,v18,v19,v20,v21) base(v16,v17,v18,v19,v20,v21)\n',
         "all original command arguments pass through the full family selector")
    branch_targets = []
    for label,target,result_name in (("ieee","ua2071_command","v15"),
                                     ("chain","ua2077_command","v31"),
                                     ("base","ua2019_command","v38")):
        row = rows[label]
        need(len(row["params"]) == 6 and len(row["lines"]) == 2, "one semantic delegation per family")
        result,kind,op,args,extra = reader.instruction(row["lines"][0])
        need(result == result_name and kind == "u64" and op == "call"
             and args == row["params"] and extra == {"function":target},
             "one complete original six-argument family delegation")
        need(row["lines"][1] == "  jump complete(" + ",".join(row["params"]+[result_name]) + ")\n",
             "every input and delegated return enter the complete postlude in order")
        branch_targets.append(target)
    need(rows["complete"]["lines"] == [
        '  v46:u64 = const() {"value":0}\n',
        '  v47:u64 = call(v41,v46) {"function":"getw"}\n',
        '  v48:u64 = const() {"value":0}\n',
        '  v49:bool = compare.eq(v47,v48)\n',
        '  branch v49 effect(v39,v40,v41,v42,v43,v45) return(v45)\n'],
        "every nonzero old error returns its original delegated result without further work")
    need(rows["return"]["params"] == ["v109"]
         and rows["return"]["lines"] == ["  ret(v109)\n"], "full unchanged result exit")
    effect = rows["effect"]["lines"]
    need(effect[:7] == [
        '  v56:u64 = call(v50,v53) {"function":"getr"}\n',
        '  v57:u64 = const() {"value":16}\n',
        '  v58:u64 = int.add.wrap(v53,v57)\n',
        '  v59:u64 = call(v50,v58) {"function":"getr"}\n',
        '  v60:u64 = const() {"value":16}\n',
        '  v61:u64 = int.add.wrap(v54,v60)\n',
        '  v62:u64 = call(v51,v61) {"function":"getw"}\n'],
        "complete postlude prefix reads the already-decoded request and already-written reply fields")
    def region(first,last):
        starts = [i for i,l in enumerate(effect) if l.startswith("  "+first+":")]
        stops = [i for i,l in enumerate(effect) if l.startswith("  "+last+":")]
        need(len(starts)==len(stops)==1 and starts[0]<stops[0],"complete pure guard region")
        return effect[starts[0]:stops[0]]
    first,_ = reader.pure(region("v63","v71"), {"v56":opcode})
    need(first["v70"] is False, "opcode125/127 cannot select217/220/221")
    middle,_ = reader.pure(region("v71","v88"), {"v59":0,"v62":0})
    need(type(middle["v87"]) is bool,
         "the pure argument predicate produces only a boolean and has no calls or writes")
    boolean_obligations = []
    for arbitrary_argument_predicate in (False,True):
        selected,_ = reader.pure(region("v88","v95"),
            {"v56":opcode,"v70":False,"v87":arbitrary_argument_predicate})
        need(selected["v94"] is False, "old opcode excludes every argument-predicate outcome and168/218")
        for arbitrary_claim_bit in (False,True):
            values,_ = reader.pure([effect[-2]], {"v94":False,"v100":arbitrary_claim_bit})
            need(values["v101"] is False, "every state4088 claim-bit outcome excludes the sole write")
            boolean_obligations.append([arbitrary_argument_predicate,arbitrary_claim_bit])
    need(region("v95","v101") == [
        '  v95:u64 = const() {"value":4088}\n',
        '  v96:u64 = call(v52,v95) {"function":"getw"}\n',
        '  v97:u64 = const() {"value":256}\n',
        '  v98:u64 = bit.and(v96,v97)\n',
        '  v99:u64 = const() {"value":0}\n',
        '  v100:bool = compare.ne(v98,v99)\n'],
        "entire remaining postlude reads one admitted header word and produces a boolean")
    need(effect[-2:] == [
        '  v101:bool = bool.and(v94,v100)\n',
        '  branch v101 claim(v52,v96,v55) return(v55)\n'],
        "the excluded claim is the only alternate effect exit")
    return dict(function=name,bytes=len(body),sha256=sha(body),getter_sha256=sha(getter),
        complete_u64_family_partitions={"220":ieee,"217":chain},
        semantic_targets=branch_targets,all_original_arguments_and_results_preserved=True,
        postlude_request_offsets=[0,16],postlude_reply_offsets=[16],
        postlude_state_offsets=[0,4088],
        postlude_write_impossible_for_every_error_argument_and_family_word=True,
        universal_boolean_obligations=boolean_obligations,
        scope="original admitted command frame/reply/state extents; every family and every u64 option/error word")


def actual_parameter_delegations(functions, repository, bind):
    reader = checked_route_reader(repository, bind)
    command_arguments = tuple(("original-command-argument", i) for i in range(6))
    publisher_arguments = (("original-state",), ("original-result",))
    rows = []
    for opcode in (125, 127):
        def read_opcode(target, operands):
            if target != "getr":
                return False, None
            need(operands == (command_arguments[0], command_arguments[3]),
                 "dispatch reads only the complete original opcode at the original offset")
            return True, opcode
        prefix = complete_delegation(functions, reader, "command",
            "rankn_expand225_previous_command", command_arguments, command_arguments, read_opcode)
        family = family_command_relation(functions, reader, opcode)
        suffixes = [complete_delegation(functions, reader, target,
            "softmin_protocol_previous_command", command_arguments, command_arguments, read_opcode)
            for target in family["semantic_targets"]]
        command = dict(prefix=prefix,complete_family_postlude=family,all_three_family_suffixes=suffixes)
        publish = complete_delegation(functions, reader, "int64mm2962_publish",
            "publish_tensor", publisher_arguments + (opcode,), publisher_arguments,
            lambda target, operands: (False, None))
        rows.append(dict(opcode=opcode, command=command, result_publication=publish))
    return dict(scope="all six original command arguments and every original result for opcode125/127",
                opcodes=rows, original_reader_sha256="75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9",
                stricter_trace=reader.source_only_stricter_trace,
                source_only=True, native_execution_performed=False)


def verify_policy(source, repository, bind):
    need(not sys.flags.optimize and __debug__, "all source predicates enabled")
    repository = Path(repository)
    need(repository.is_absolute() and repository.resolve(strict=True) == repository,
         "physical actual observer repository")
    here = repository / "tools/current_runtime/successor_admission"
    bind(Path(__file__).resolve())
    path = here / "runtime.py"
    runtime = types.ModuleType("successor_policy_actual_runtime")
    runtime.__file__ = str(path)
    exec(compile(bind(path), str(path), "exec", dont_inherit=True, optimize=0), runtime.__dict__)
    profile = runtime.profile(bind)
    need(type(source) is bytes and sha(source) == profile["source_sha256"],
         "complete source of the admitted actual successor")
    original = repository / "tools/current_runtime/canonical927_integration"
    raw = bind(original / "native-policy.json", POLICY)
    bind(original / "native_policy.py", ORIGINAL_READER)
    policy = json.loads(raw)
    functions = {m[1].decode():m[0] for m in re.finditer(
        rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n", source, re.M | re.S)}
    need(len(functions) == profile["functions"], "complete source-derived function denominator")
    for name, pin in policy["required_functions"].items():
        need(name in functions and sha(functions[name]) == pin["sha256"]
             and len(functions[name]) == pin["bytes"], "entire original parameter predicate: " + name)
    actual_routes = actual_parameter_delegations(functions, repository, bind)
    command = functions["softmin_protocol_previous_command"]
    pattern = rb'v494:u64 = call\(v467,v469,v470,v474,v475\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}'
    destinations = re.findall(pattern, command)
    need(len(destinations) == 1 and destinations[0].decode() in functions,
         "one source-admitted unary3 delegation destination")
    current = b'{"function":"' + destinations[0] + b'"}'
    previous = b'{"function":"native_parameterized_leaky_unary"}'
    need(command.count(current) == 1, "one exact entire unary destination literal")
    header_before = b"fn softmin_protocol_previous_command("
    header_after = b"fn command("
    publish_before = b'  v1940:u64 = call(v1916,v1924,v1920) {"function":"int64mm2962_publish"}\n'
    publish_after = b'  v1940:u64 = call(v1916,v1924) {"function":"publish_tensor"}\n'
    need(command.startswith(header_before) and command.count(header_before) == 1
         and command.count(publish_before) == 1, "exact complete retained command source sites")
    restored = command.replace(header_before, header_after, 1).replace(current, previous, 1)
    restored = restored.replace(publish_before, publish_after, 1)
    need(sha(restored) == policy["command_dispatch_body_sha256_at_initial_fixed933"],
         "complete original933 command restored through three explicitly proved source edits")
    return dict(schema="heptatorch.successor.parameter-admission-source-policy.v1",
        status="PASS_ACTUAL_SUCCESSOR_PARAMETER_SOURCE_POLICY_ONLY",
        source_sha256=sha(source), functions=profile["functions"], units=profile["units"],
        exact_actual_function_pins=policy["required_functions"], original_policy_sha256=POLICY,
        actual_command_sha256=sha(command), original_command_sha256=sha(restored),
        actual_unary3_destination=destinations[0].decode(), command_whole_body_inverse_exact=True,
        complete_actual_outer_command_and_publisher_delegations=actual_routes,
        actual_outer_command_sha256=sha(functions["command"]),
        current_retained_command_function="softmin_protocol_previous_command",
        exact_complete_command_inverse_edits=["function header", "unary3 destination", "guarded result publisher"],
        original125_127_arguments_errors_and_result_publisher_preserved=True,
        original_parameter_admission_opcodes=[125, 127],
        original_control_requests_unchanged=True, observed_status_used_to_select_expectations=False,
        native_execution_performed=False, numerical_qualification_transferred=False)
