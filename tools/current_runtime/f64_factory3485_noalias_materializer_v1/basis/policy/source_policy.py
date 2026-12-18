"""Actual final3485 source admission for the original opcode125/127 policy.

Interpret only dispatch and refusal guards. Whole tensor operations and their
unchanged continuations remain opaque; no native or numerical code is run.
"""
import argparse
import ast
import copy
import hashlib
import itertools
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
SOURCE = {"bytes":11582508,"sha256":"8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"}
CANONICAL = {"bytes":2664217,"sha256":"aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"}
PINNED = {
    "basis-source-policy.py": (3536,"52b5efdfda70249fb96ff464535c0fbdb7409be89f7183020afe9ae7558a48da"),
    "native-policy.json": (1338,"516a1d7ed6c6b07131206c30ec4fb31537d1de524b640d21af01366d4393fe3c"),
    "native_policy.py": (1255,"6a909d2fda8cdf557e5815636ffeb0321dbf17c3644899b4923c88c679a1e670"),
    "basis-publication-domain.py": (27039,"7dfeabd45e7fab249a79d8cca7a2a74554f7b80ceddc0a959b88133ffb6b461c"),
    "basis-command_dispatch.py": (33830,"ad8c2971af709df045075c062b938d16a7e7e5d50335636ba6d750377fb7fb75"),
    "command_routes_basis.py": (30035,"75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"),
    "bounded_guard.py": (12301,"573f3c072748c244a7217ec8046f94af053c85dd3b582f2c03199ca6510006e6"),
    "binary_domain_basis.py": (17811,"85ea7c95315907e900140e3285c0a8fea9fb52ac4a0916835d54a1eb48502b69"),
    "body-pins.json": (2915,"3c239515604d4557c51402ab0129004b732b9d0d1d661e2e8de76d3cca7c88aa"),
}
LEGACY = "softmin_protocol_previous_command"
FAMILY = "rankn_expand225_previous_command"
PARAMETERS = (125,127)
U64_MAX = (1 << 64) - 1
PUBLICATION = ("int64mm2962_publish", "ranknf64legacy3_previous_int64mm2962_publish",
               "rankndetach3227_previous_int64mm2962_publish", "ranknmm_restore_v1_previous_publish")


def need(value, message):
    if not value:
        raise ValueError("final3485 parameter policy: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(raw):
    return dict(bytes=len(raw), sha256=sha(raw))


def source_paths():
    return [Path(__file__).resolve(), *[HERE/name for name in PINNED]]


def read(path):
    path = Path(path)
    a = path.lstat()
    need(stat.S_ISREG(a.st_mode) and a.st_nlink == 1 and not path.is_symlink(), "one regular complete input")
    raw = path.read_bytes()
    z = path.lstat()
    fields = ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
    need(len(raw) == a.st_size and all(getattr(a,n) == getattr(z,n) for n in fields), "stable whole input")
    return raw


def functions(raw, count):
    header = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
    need(type(raw) is bytes and raw.startswith(header), "complete source header")
    cursor, result = len(header), {}
    for match in re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S):
        name = match[1].decode()
        need(match.start() == cursor and name not in result, "contiguous unique complete function population")
        result[name], cursor = match[0], match.end()
    need(cursor == len(raw) and len(result) == count and header+b"".join(result.values()) == raw,
         "whole declared source denominator and every outside byte")
    return result


def module(filename):
    raw = read(HERE/filename)
    need((len(raw),sha(raw)) == PINNED[filename], "entire fixed original producer: " + filename)
    result = types.ModuleType("_parameter3485_" + filename.replace(".","_").replace("-","_"))
    result.__file__ = str(HERE/filename)
    sys.modules[result.__name__] = result
    exec(compile(raw,str(HERE/filename),"exec",dont_inherit=True,optimize=0),result.__dict__)
    need(read(HERE/filename) == raw, "original producer unchanged through import")
    return result


def helpers():
    for filename, expected in PINNED.items():
        raw = read(HERE/filename)
        need((len(raw),sha(raw)) == expected, "whole original input: " + filename)
    publication = module("basis-publication-domain.py")
    basis, guard, binary, dispatch = publication.load_helpers()
    return publication, basis, guard, dispatch


def required_functions(actual):
    policy = json.loads(read(HERE/"native-policy.json"))
    need(set(policy["required_functions"]) == {"conv_bias_forward","public_f32","terror","conv_cpu_route"},
         "the complete original four-predicate policy")
    records = []
    for filename in ("basis-source-policy.py","native_policy.py"):
        raw = read(HERE/filename)
        original = module(filename)
        function = next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name == "verify_policy")
        loops = [n for n in function.body if isinstance(n,ast.For)]
        need(len(loops) == 1, "one original complete required-functions predicate loop")
        loop = loops[0]
        text = ast.get_source_segment(raw.decode(),loop).encode()
        need(b"required_functions" in text, "the original required-function predicate")
        environment = dict(policy=policy,functions=actual,sha=original.sha,
                           need=getattr(original,"need",need))
        exec(compile(ast.Module(body=[copy.deepcopy(loop)],type_ignores=[]),str(HERE/filename),
                     "exec",dont_inherit=True,optimize=0),environment)
        records.append(dict(original_producer=pin(raw),complete_original_loop=pin(text),
                            original_loop_executed_unchanged_on_actual_3485_functions=True))
    return policy, records


def once(raw, before, after, label):
    need(raw.count(before) == 1, "one entire inverse region: " + label)
    at = raw.index(before)
    result = raw[:at]+after+raw[at+len(before):]
    need(result[:at]+before+result[at+len(after):] == raw, "complete local inverse: " + label)
    return result


def retained_inverse(actual, old, policy, publication, basis):
    actual_command = actual[LEGACY]
    command = publication.rename(actual_command,LEGACY,"command")
    pattern = rb'v494:u64 = call\(v467,v469,v470,v474,v475\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}'
    destinations = re.findall(pattern,command)
    need(len(destinations) == 1 and destinations[0] == b"native_parameterized_elu_unary"
         and destinations[0].decode() in actual, "entire actual unary3 destination")
    unary_new = b'{"function":"native_parameterized_elu_unary"}'
    unary_old = b'{"function":"native_parameterized_leaky_unary"}'
    unary_normalized = once(command,unary_new,unary_old,"unary3 target")
    restored = once(unary_normalized,publication.NEW_CALL,publication.OLD_CALL,"actual b122 publication call")
    need(sha(restored) == policy["command_dispatch_body_sha256_at_initial_fixed933"],
         "entire original parameter command policy hash")
    forward = once(restored,publication.OLD_CALL,publication.NEW_CALL,"publication forward")
    forward = once(forward,unary_old,unary_new,"unary forward")
    forward = publication.rename(forward,"command",LEGACY)
    need(forward == actual_command, "complete retained command forward and inverse")
    entry = publication.rename(actual["ua2019_entry"],"ua2019_entry","entry")
    entry_proof = basis.entry_guard(entry,old["entry"])
    start, stop = b'  v140:u64 = const() {"value":108}\n', b'  branch predicate_entry_admitted '
    need(entry.count(start) == entry.count(stop) == 1, "whole retained entry predicate region")
    region = entry[entry.index(start):entry.index(stop)]
    parameter_entry = []
    for opcode in PARAMETERS:
        values, _ = basis.pure(region.decode().splitlines(True),{"v139":opcode})
        need(values["predicate_entry_admitted"] is False, "125/127 retain the original command entry path")
        parameter_entry.append(dict(opcode=opcode,predicate_entry_admitted=False))
    need(actual["ua2019_entry"].count(b'{"function":"command"}') == 1,
         "retained entry still calls the actual global command exactly at its original call site")
    return restored, dict(actual_root_command=pin(actual["command"]),retained_alias=LEGACY,
        complete_actual_retained_body=pin(actual_command),complete_original_policy_body=pin(restored),
        whole_forward_and_inverse=True,only_retained_body_edits=["function header","unary3 target","b122 publication call"],
        actual_unary3_destination=destinations[0].decode(),
        actual_retained_entry=pin(actual["ua2019_entry"]),original_entry_guard=entry_proof,
        parameter_entry_paths=parameter_entry,retained_alias_is_not_presented_as_actual_root=True)


def parameter_prefixes(actual, guard):
    args = tuple(guard.Symbol("parameter-command-argument-"+str(i)) for i in range(6))
    returned = guard.Symbol("entire-original-command-return")
    inline = {n for n in actual if n.endswith("previous_command")}
    inline.update(("command","ua2019_command","ua2077_command","ua2071_command"))
    rows = []
    for opcode, (root,terminal) in itertools.product(PARAMETERS,
            (("command",FAMILY),("ua2019_command",LEGACY),("ua2077_command",LEGACY),("ua2071_command",LEGACY))):
        def getr(operands):
            need(operands == (args[0],args[3]), "parameter prefix reads only the exact full64 opcode")
            return opcode
        def delegate(operands):
            need(operands == args, "parameter prefix preserves all six arguments")
            return returned
        vm = guard.GuardVM(actual,readers={"getr":getr},inline=inline-{terminal},
            delegates={terminal:delegate},max_steps=4096)
        result = vm.run(root,args)
        need(result == returned and sum(c["function"] == terminal for c in vm.calls) == 1,
             "exactly one parameter prefix terminal with unchanged return and no effects")
        rows.append(dict(opcode=opcode,actual_root=root,terminal=terminal,actual=vm.evidence()))
    need(len(rows) == 8, "both parameter opcodes and all four actual command spines")
    return rows


def parameter_family(actual, old, guard, basis, dispatch):
    original = dispatch.command_family_suffix(actual,guard,basis)
    args = tuple(guard.Symbol("parameter-command-argument-"+str(i)) for i in range(6))
    returned = guard.Symbol("entire-original-command-return")
    roots = {0:"ua2019_command",217:"ua2077_command",220:"ua2071_command"}
    rows = []
    for opcode,family,param,reply,status in itertools.product(PARAMETERS,roots,
            original["parameter_partition"]["representatives"],original["reply_partition"]["representatives"],
            original["status_partition"]["representatives"]):
        def getr(operands):
            need(operands[0] == args[0], "same parameter request buffer")
            if operands[1] == args[3]: return opcode
            need(operands[1] == guard.add(args[3],16), "only original complete parameter word")
            return param
        def getw(operands):
            if operands == (args[2],4088): return family
            if operands == (args[2],0): return status
            need(operands == (args[1],guard.add(args[4],16)), "only original complete reply token")
            return reply
        def delegate(operands):
            need(operands == args, "all six family-selected parameter arguments")
            return returned
        vm = guard.GuardVM(actual,readers={"getr":getr,"getw":getw},inline={"ua_family"},
            delegates={n:delegate for n in roots.values()},max_steps=1024)
        result = vm.run(FAMILY,args)
        selected = [c for c in vm.calls if c["function"] in roots.values()]
        need(result == returned and len(selected) == 1 and selected[0]["function"] == roots[family]
             and all(c["function"] != "putw" for c in vm.calls),
             "complete parameter family partition preserves delegate, return and error without new writes")
        rows.append(dict(opcode=opcode,family=family,parameter=param,reply=reply,status=status,actual=vm.evidence()))
    need(len(rows) == 648 and original["complete_cells"] == 324, "complete original and parameter family partitions")
    return dict(original_0_through_119_proof_unchanged=original,parameter_cells=len(rows),cells=rows)


def parameter_entry(actual, old, guard, basis, dispatch):
    original = dispatch.frame_family_induction(actual,old,guard,basis)
    request, state = guard.Symbol("whole-original-request"),guard.Symbol("whole-original-state")
    rows = []
    for opcode,family,count in itertools.product(PARAMETERS,(0,217,220),(0,1)):
        def getw(operands):
            need(operands == (state,4088), "parameter scanner reads only the original family header")
            return family
        def getr(operands):
            need(operands[0] == request, "parameter scanner preserves the whole request buffer")
            if operands[1] == 8:return count
            need(count == 1 and operands[1] == 32, "arbitrary parameter record retains the exact wire address")
            return opcode
        vm = guard.GuardVM(actual,readers={"getw":getw,"getr":getr},max_steps=512)
        result = vm.run("ua_frame_family",(request,state))
        need(result == family and ("ua_frame_family","selected") not in vm.path
             and ("ua_frame_family","bad") not in vm.path,
             "each arbitrary 125/127 record preserves family and zero new-family flag")
        rows.append(dict(opcode=opcode,family=family,count=count,actual=vm.evidence()))
    need(len(rows) == 12, "complete parameter base and arbitrary-record steps")
    return dict(original_complete_induction=original,additional_parameter_steps=rows,
        mixed_frame_domain=dict(original_opcode_interval=[0,119],additional_opcodes=[125,127]),
        same_structurally_proven_finite_nonwrapping_loop=True,
        actual_outer_entry=dispatch.entry_protocol(actual,old,basis),
        original_execution_budgets_changed=False)


def parameter_publication(actual, old, guard):
    need(actual["publish_tensor"] == old["publish_tensor"], "whole original publication entry is unchanged")
    state = guard.Symbol("original-publication-state")
    node = guard.Symbol("entire-original-node-return")
    returned = guard.Symbol("entire-original-publication-return")
    rows = []
    for opcode in PARAMETERS:
        effects = []
        def terminal(args):
            need(args == (state,node), "parameter publication preserves original state and arbitrary node")
            effects.append(("publish_tensor",args))
            return returned
        vm = guard.GuardVM(actual,inline=PUBLICATION,
            delegates={"publish_tensor":terminal},max_steps=256)
        result = vm.run(PUBLICATION[0],(state,node,opcode))
        need(result == returned and effects == [("publish_tensor",(state,node))]
             and vm.calls[-1]["function"] == "publish_tensor",
             "parameter publication performs one identical terminal and preserves every return bit")
        need(all(c["function"] in set(PUBLICATION)|{"publish_tensor"} for c in vm.calls),
             "no validation, descriptor read, extra publication or error before parameter terminal")
        rows.append(dict(opcode=opcode,actual=vm.evidence()))
    return dict(actual_root=pin(actual[PUBLICATION[0]]),complete_actual_prefix_bodies={n:pin(actual[n]) for n in PUBLICATION},
        unchanged_terminal_body=pin(actual["publish_tensor"]),cells=rows,
        arbitrary_full_u64_node_and_terminal_return=True,descriptor_or_dtype_premises_needed=False,
        original_terminal_and_all_its_effects_opaque_and_exactly_once=True)


def cut_continuations(body, basis):
    _, blocks = basis.blocks(body)
    result, records = body, []
    for label in ("b124","b128"):
        original = blocks[label]["raw"]
        params = blocks[label]["params"]
        header = original.splitlines(True)[0]
        value = "parameter_policy_"+label+"_result"
        target = "__same_original_"+label
        replacement = header+('  '+value+':u64 = call('+','.join(params)+') {"function":"'+target+'"}\n'
                              +'  ret('+value+')\n').encode()
        result = once(result,original,replacement,"proof-only common continuation "+label)
        records.append(dict(block=label,original=original.decode(),proof_only_cut=replacement.decode(),
                            original_identity=pin(original),argument_names=params,opaque_operation=target))
    restored = result
    for row in reversed(records):
        restored = once(restored,row["proof_only_cut"].encode(),row["original"].encode(),
                        "restore proof-only common continuation "+row["block"])
    need(restored == body, "entire actual function inverse after proof-only continuation cuts")
    return result, records


def parameter_wire_routes(actual, restored, policy, publication, basis, guard):
    reference_name = "__original_policy_command_reference"
    reference = publication.rename(restored,"command",reference_name)
    current_cut, current_records = cut_continuations(actual[LEGACY],basis)
    reference_cut, reference_records = cut_continuations(reference,basis)
    need(current_records == reference_records, "both entire original continuations are byte identical")
    # These private bodies expose identical complete continuations as opaque
    # operations. They are never emitted or presented as candidate source.
    bodies = dict(actual)
    bodies[LEGACY], bodies[reference_name] = current_cut, reference_cut
    args = tuple(guard.Symbol("parameter-wire-argument-"+str(i)) for i in range(6))
    words = tuple(guard.Symbol("complete-parameter-word-"+str(i)) for i in range(7))
    allocated = guard.Symbol("original-allocation-snapshot")
    kernel_return = guard.Symbol("complete-original-kernel-return")
    published = guard.Symbol("complete-original-publication-return")
    returned = guard.Symbol("complete-original-continuation-return")
    rows = []
    for opcode,failed in itertools.product(PARAMETERS,(False,True)):
        status = guard.Symbol("complete-nonzero-original-error",minimum=1) if failed else 0
        target = policy["opcode"+str(opcode)]["route"]
        pair = []
        for root in (LEGACY,reference_name):
            effects = []
            counts = dict(kernel=0,publication=0,continuation=0,snapshot=0)
            def getr(operands):
                need(operands[0] == args[0], "parameter route retains original request buffer")
                if operands[1] == args[3]: return opcode
                for i,word in enumerate(words):
                    if operands[1] == guard.add(args[3],8*(i+1)):return word
                raise ValueError("final3485 parameter policy: unexpected parameter wire address")
            def getw(operands):
                if operands == (args[2],8):
                    need(counts["kernel"] == counts["snapshot"] == 0,
                         "original allocation snapshot precedes operation")
                    return allocated
                need(operands == (args[2],0) and counts["kernel"] == 1,
                     "original error is read after the one operation")
                return status
            def putw(operands):
                need(operands == (args[2],88,allocated) and counts["kernel"] == 0
                     and counts["snapshot"] == 0, "one original allocation snapshot write")
                counts["snapshot"] += 1
                effects.append(("putw",operands))
                return guard.Symbol("unused-original-putw-return")
            def kernel(operands):
                need(operands == (args[2],*words) and counts["snapshot"] == 1
                     and counts["kernel"] == 0, "one original operation with every full64 wire word")
                counts["kernel"] += 1
                effects.append((target,operands))
                return kernel_return
            def publish(operands):
                need(operands == (args[2],kernel_return) and not failed
                     and counts["kernel"] == 1 and counts["publication"] == 0,
                     "one original successful publication with the complete operation result")
                counts["publication"] += 1
                effects.append(("publish_tensor",operands))
                return published
            def finish(label,operands):
                need(label == ("b128" if failed else "b124")
                     and operands == (args[0],args[1],args[2],args[4],opcode,0 if failed else published,0)
                     and counts["kernel"] == 1 and counts["continuation"] == 0,
                     "exact original success/error continuation and all arguments")
                counts["continuation"] += 1
                effects.append(("same-original-"+label,operands))
                return returned
            delegates = {"putw":putw,target:kernel,"publish_tensor":publish,
                "__same_original_b124":lambda x:finish("b124",x),
                "__same_original_b128":lambda x:finish("b128",x)}
            vm = guard.GuardVM(bodies,readers={"getr":getr,"getw":getw},
                               inline=PUBLICATION,delegates=delegates,max_steps=4096)
            result = vm.run(root,args)
            need(result == returned and counts == dict(kernel=1,publication=int(not failed),continuation=1,snapshot=1),
                 "complete parameter route has one operation, one original continuation and correct publication")
            need(not any(c["function"] in ("command_argument","native_parameterized_elu_unary",
                                            "native_parameterized_leaky_unary") for c in vm.calls),
                 "unary3 and argument resolver changes are outside both parameter routes")
            pair.append(dict(root=root,trace=vm.evidence(),effects=[dict(operation=n,arguments=repr(a)) for n,a in effects]))
        need(pair[0]["effects"] == pair[1]["effects"], "identical ordered original effects and opaque continuations")
        rows.append(dict(opcode=opcode,post_operation_error="nonzero-full-u64" if failed else "zero",runs=pair))
    return dict(cells=rows,complete_cells=4,whole_original_continuation_inverses=current_records,
        actual_root_is_retained_alias_and_separately_reached_from_actual_entry=True,
        reference_is_historical_command_body_not_actual_root=True,
        all_seven_wire_words_and_operation_publication_continuation_returns_full_u64=True,
        tensor_operations_executed=False)


def parameter_public_lookup(actual, old, publication, guard):
    previous = publication.rename(actual["rankn_previous_public_node"],"rankn_previous_public_node","public_node")
    current_count = (b'  public_count:u64 = call(v86) {"function":"native_softmin_protocol_public_count"}\n'
                     b'  v87:u64 = const() {"value":0}\n'
                     b'  v88:bool = compare.eq(public_count,v87)\n')
    original_count = (b'  v87:u64 = const() {"value":1}\n'
                      b'  v88:bool = compare.ne(v86,v87)\n')
    restored = once(previous,current_count,original_count,"entire original public-count predicate")
    need(restored == old["public_node"], "every other byte of the retained original public lookup")
    forward = once(restored,original_count,current_count,"public-count forward")
    need(publication.rename(forward,"public_node","rankn_previous_public_node") == actual["rankn_previous_public_node"],
         "complete original public-lookup inverse and forward")
    for name in ("resolve_handle","dptr","tensor_dtype","so_uget"):
        need(actual[name] == old[name], "entire unchanged original lookup primitive: "+name)
    count_rows = []
    for count in (0,1):
        vm = guard.GuardVM(actual,max_steps=128)
        result = vm.run("native_softmin_protocol_public_count",(count,))
        need(result == count, "original zero/one public ownership counts preserved")
        count_rows.append(dict(public_count=count,result=result,actual=vm.evidence()))
    state,handle = guard.Symbol("original-lookup-state"),guard.Symbol("whole-original-public-handle")
    row_return = guard.Symbol("whole-nonzero-original-public-node",minimum=1)
    desc = guard.Symbol("original-valid-descriptor-address")
    rank = guard.Symbol("original-public-rank",maximum=4)
    rows = []
    for live in (False,True):
        delegated = []
        def previous_node(args):
            need(args == (state,handle), "one exact original public lookup and all of its effects")
            delegated.append(args)
            return row_return if live else 0
        def dptr(args):
            need(live and args == (state,row_return), "descriptor read only after original nonzero lookup")
            return desc
        def getw(args):
            need(live and args == (state,desc), "only the original valid descriptor rank is inspected")
            return rank
        vm = guard.GuardVM(actual,readers={"dptr":dptr,"getw":getw},
            delegates={"rankn_previous_public_node":previous_node},max_steps=128)
        result = vm.run("public_node",(state,handle))
        need(result == (row_return if live else 0) and delegated == [(state,handle)],
             "original rank0..4 public lookup return and all terminal effects preserved exactly once")
        rows.append(dict(original_lookup_returns_nonzero=live,actual=vm.evidence()))
    return dict(whole_retained_lookup_forward_and_inverse=True,
        actual_lookup_body=pin(actual["public_node"]),retained_lookup_body=pin(actual["rankn_previous_public_node"]),
        complete_original_lookup=pin(restored),public_count_inverse_before=current_count.decode(),
        public_count_inverse_after=original_count.decode(),original_public_count_cases=count_rows,
        wrapper_cases=rows,original_public_rank_interval=[0,4],
        encoded_public_counts_and_higher_ranks_not_admitted_by_this_old_domain=True,
        original_Owner_validity_and_native_tests_still_required=True)


def parameter_refusals(actual, policy, guard):
    state = guard.Symbol("original-parameter-state")
    first_handle = guard.Symbol("whole-valid-original-public-handle")
    descriptor = guard.Symbol("valid-original-descriptor")
    owner = guard.Symbol("live-original-owner-row",minimum=1)
    rank = guard.Symbol("original-rank0-through4",maximum=4)
    untouched = tuple(guard.Symbol("full-untouched-parameter-"+str(i)) for i in range(4))
    rows125 = []
    for nonzero_dtype,initial_error in itertools.product((False,True),(False,True)):
        dtype = guard.Symbol("all-nonzero-u64-dtypes",minimum=1) if nonzero_dtype else 0
        error = [guard.Symbol("preexisting-nonzero-error",minimum=1) if initial_error else 0]
        initial = error[0]
        writes, lookups = [], []
        def getw(args):
            need(args[0] == state, "same original public state")
            if args[1] == 0:return error[0]
            if args[1] == 8:return 2
            if args[1] == descriptor:return rank
            for delta,value in ((304,1),(192,1),(200,1),(576,dtype)):
                if args[1] == guard.add(descriptor,delta):return value
            raise ValueError("final3485 parameter policy: undeclared original public field")
        def resolve(args):
            need(error[0] == 0 and args[0] == state and args[1] in (first_handle,0),
                 "original error precedes all owner-handle lookups")
            return 1 if args[1] == first_handle else 0
        def live(args):
            need(error[0] == 0 and args in ((state,1),(state,0)), "original public owner lookup contract")
            lookups.append(args[1])
            return owner if args[1] == 1 else 0
        def so_uget(args):
            need(args == (state,guard.add(owner,48)), "original live owner records node1")
            return 1
        def dptr(args):
            need(args == (state,1), "descriptor read follows original bounded valid public node")
            return descriptor
        def putw(args):
            need(args[0:2] == (state,0) and error[0] == 0 and args[2] in (1,7),
                 "the first original public error is written once")
            error[0] = args[2];writes.append(args[2]);return guard.Symbol("unused-error-write-return")
        vm = guard.GuardVM(actual,readers={"getw":getw,"resolve_handle":resolve,"so_tensor_live":live,
            "so_uget":so_uget,"dptr":dptr},inline={"public_f32","public_node","rankn_previous_public_node",
            "native_softmin_protocol_public_count","tensor_dtype","terror"},delegates={"putw":putw},max_steps=2048)
        result = vm.run("conv_bias_forward",(state,first_handle,0,0,*untouched))
        expected = initial if initial_error else policy["opcode125"]["first_input_other_public_dtype" if nonzero_dtype else "first_input_public_dtype0"]
        need(result == 0 and error[0] == expected and writes == ([] if initial_error else [expected]),
             "opcode125 preserves original F32 missing-weight error1 and other-dtype error7 without replacement")
        need(lookups == ([] if initial_error else ([1] if nonzero_dtype else [1,0])),
             "no missing-weight or bias owner lookup can replace an already set first error")
        need(sum(c["function"] == "public_f32" for c in vm.calls) == 3,
             "all three original calls remain; later calls themselves enforce the old error guard")
        rows125.append(dict(dtype_partition="all-nonzero-u64" if nonzero_dtype else "zero",
            initial_error_partition="all-nonzero-u64" if initial_error else "zero",
            error_after=repr(error[0]),error_writes=writes,owner_lookup_order=lookups,actual=vm.evidence()))
    rows127 = []
    for nonzero_pad,flag,initial_error in itertools.product((False,True),(0,1,2),(False,True)):
        pad = guard.Symbol("all-nonzero-u64-padding",minimum=1) if nonzero_pad else 0
        mode = guard.Symbol("all-mode-values-at-least-two",minimum=2) if flag == 2 else flag
        error = [guard.Symbol("preexisting-nonzero-error",minimum=1) if initial_error else 0]
        initial,writes = error[0],[]
        def getw(args):
            need(args == (state,0), "configuration refusal reads only the original error word")
            return error[0]
        def putw(args):
            need(args == (state,0,policy["opcode127"]["configuration_refusal"]) and error[0] == 0,
                 "one exact original configuration refusal code")
            error[0] = args[2];writes.append(args[2]);return guard.Symbol("unused-error-write-return")
        vm = guard.GuardVM(actual,readers={"getw":getw},inline={"terror"},delegates={"putw":putw},max_steps=256)
        result = vm.run("conv_cpu_route",(state,first_handle,0,0,policy["opcode127"]["exact_request_stride"],
            pad,policy["opcode127"]["exact_request_dilation"],mode))
        expected = initial if initial_error else policy["opcode127"]["configuration_refusal"]
        need(result == 0 and error[0] == expected and writes == ([] if initial_error else [expected]),
             "opcode127 checks exact unsupported configuration before any handle and preserves the first error")
        need(all(c["function"] in ("terror","getw","putw") for c in vm.calls),
             "configuration refusal cannot touch public handles, shapes or tensor computation")
        rows127.append(dict(padding_partition="all-nonzero-u64" if nonzero_pad else "zero",
            mode_partition="all-u64-at-least2" if flag == 2 else flag,
            initial_error_partition="all-nonzero-u64" if initial_error else "zero",
            error_after=repr(error[0]),error_writes=writes,actual=vm.evidence()))
    need(len(rows125) == 4 and len(rows127) == 12, "complete declared policy refusal partitions")
    return dict(opcode125_cases=rows125,opcode127_cases=rows127,
        complete_policy_guard_cells=16,owner_contract=dict(first_public_tensor_live=True,
            ordinary_original_public_count=1,node=1,next_node=2,rank_interval=[0,4],missing_weight=0,missing_bias=0,
            lower_owner_validity_is_an_original_precondition_not_numerical_qualification=True),
        original_three_public_f32_calls_preserved=True,
        original_control_requests_or_expected_statuses_modified=False,tensor_operations_executed=False)


def prove(source, canonical):
    need(__debug__ and not sys.flags.optimize, "every original and new source predicate enabled")
    need(type(source) is bytes and pin(source) == SOURCE, "complete actual final ninth-layer 3485 source")
    need(type(canonical) is bytes and pin(canonical) == CANONICAL, "complete original canonical800 source")
    before = {str(path):read(path) for path in source_paths()}
    actual,old = functions(source,3485),functions(canonical,800)
    publication,basis,guard,dispatch = helpers()
    policy,loops = required_functions(actual)
    restored,inverse = retained_inverse(actual,old,policy,publication,basis)
    result = dict(schema="heptatorch.f64-factory3485.parameter-admission-source-policy.v1",
        status="PASS_ACTUAL_FINAL3485_PARAMETER_SOURCE_POLICY_ONLY",source=SOURCE,canonical=CANONICAL,
        source_sha256=sha(source),functions=3485,complete_canonical_functions=800,
        actual_root_command="command",retained_command_alias=LEGACY,
        actual_command_sha256=sha(actual["command"]),original_command_sha256=sha(restored),
        exact_actual_function_pins=policy["required_functions"],
        original_policy_sha256=PINNED["native-policy.json"][1],
        original_native_reader_sha256=PINNED["native_policy.py"][1],
        original_successor_reader_sha256=PINNED["basis-source-policy.py"][1],
        original_required_function_loops=loops,
        original_readers_are_preserved_whole_and_only_their_exact_required_function_loops_executed=True,
        legacy_933_or_2831_population_not_fabricated=True,
        original_parameter_admission_opcodes=list(PARAMETERS),opcode125=policy["opcode125"],opcode127=policy["opcode127"],
        retained_command_and_entry=inverse,
        actual_parameter_command_prefixes=parameter_prefixes(actual,guard),
        actual_parameter_family=parameter_family(actual,old,guard,basis,dispatch),
        actual_parameter_entry=parameter_entry(actual,old,guard,basis,dispatch),
        actual_parameter_publication=parameter_publication(actual,old,guard),
        actual_parameter_wire_routes=parameter_wire_routes(actual,restored,policy,publication,basis,guard),
        original_public_lookup_domain=parameter_public_lookup(actual,old,publication,guard),
        original_parameter_refusal_guards=parameter_refusals(actual,policy,guard),
        producer_files={name:pin(raw) for name,raw in before.items()},
        command_whole_body_inverse_exact=True,actual_retained_alias_is_not_substituted_for_actual_root=True,
        original_control_requests_unchanged=True,observed_status_used_to_select_expectations=False,
        original_numeric_tests_and_budgets_unchanged=True,
        source_only=True,native_execution_performed=False,Torch_executed=False,
        compiler_or_cold_executed=False,numerical_qualification_transferred=False,
        new_native_original_owner_and_numerical_gates_still_required=True)
    need({str(path):read(path) for path in source_paths()} == before, "every complete producer unchanged through proof")
    result["all_complete_producers_unchanged"] = True
    return result


def verify_policy(source, repository, bind):
    """Original admission call shape, bound to real final3485 and canonical800."""
    need(__debug__ and not sys.flags.optimize, "all source predicates enabled")
    repository = Path(repository)
    need(repository.is_absolute() and repository.resolve(strict=True) == repository,
         "physical actual observer repository")
    for path in source_paths():
        expected = PINNED[path.name][1] if path.name in PINNED else None
        raw = bind(path,expected) if expected else bind(path)
        need(type(raw) is bytes and raw == read(path), "caller binds the entire actual producer: "+path.name)
    original = repository/"tools/current_runtime/source/runtime.hepta"
    canonical = bind(original,CANONICAL["sha256"])
    need(type(canonical) is bytes and canonical == read(original), "caller binds the actual original canonical source")
    return prove(source,canonical)


def physical_input(spelling):
    path = Path(spelling)
    need(path.is_absolute() and path.resolve(strict=True) == path, "absolute physical complete source input")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source",required=True)
    parser.add_argument("--canonical",required=True)
    parser.add_argument("--output",required=True)
    args = parser.parse_args()
    source_path,canonical_path = physical_input(args.source),physical_input(args.canonical)
    output = Path(args.output)
    need(output.is_absolute() and output.parent.resolve(strict=True) == output.parent and not output.exists(),
         "new report in a physical existing output directory")
    source,canonical = read(source_path),read(canonical_path)
    result = prove(source,canonical)
    need(read(source_path) == source and read(canonical_path) == canonical,
         "both complete physical sources unchanged through proof")
    result["physical_inputs"] = {str(source_path):pin(source),str(canonical_path):pin(canonical)}
    result["all_complete_sources_unchanged"] = True
    raw = (json.dumps(result,sort_keys=True,indent=2)+"\n").encode()
    with output.open("xb") as stream:stream.write(raw)
    need(read(output) == raw, "entire report write and readback")
    print(json.dumps(dict(status=result["status"],source_sha256=sha(source),
        parameter_prefixes=8,parameter_family_cells=648,parameter_wire_cells=4,
        refusal_guard_cells=16,report=pin(raw),native_execution_performed=False),sort_keys=True))


if __name__ == "__main__":
    main()
