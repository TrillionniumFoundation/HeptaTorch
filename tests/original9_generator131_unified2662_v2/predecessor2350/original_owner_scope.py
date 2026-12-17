#!/usr/bin/env python3
"""Explicit source projections for the original rank <= 4 request domain.

These projections are used only by historical source predicates. The native
tests execute the complete 1466-function image, with the original numerical,
allocation, rollback and complete Owner observers. No projected HIA is built.
"""
import hashlib
import json
from pathlib import Path
import re
import stat
import types

SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
ROUTES = "75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9"
OLD_WRAPPER = "7d16fb215fa2acaa8e6eca8186a1605934b8b5c22e1cd91e1ef158477c7e558e"
COUNT = "c8ae50b421c06628547930e8d99b0cb02a099923bfc7a98f00563b6353371621"
MASK = (1 << 64) - 1
FUNCTION = re.compile(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n", re.M)


def need(ok, message):
    if not ok:
        raise ValueError("rankn original-domain source: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def stable_read(path, expected=None):
    path = Path(path)
    before = path.lstat()
    need(path.is_absolute() and path.resolve(strict=True) == path and stat.S_ISREG(before.st_mode)
         and before.st_nlink == 1, "ordinary canonical source input")
    raw = path.read_bytes()
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mode, s.st_mtime_ns, s.st_ctime_ns)
    need(identity(before) == identity(after) and len(raw) == before.st_size, "stable complete source bytes")
    need(expected is None or sha(raw) == expected, "pinned complete source reader")
    return raw


def functions(raw):
    rows = list(FUNCTION.finditer(raw))
    out = {m[1].decode(): m[0] for m in rows}
    need(len(out) == len(rows) == len(re.findall(rb"^fn ", raw, re.M)), "complete unique function population")
    return out


def actual(source):
    need(type(source) is bytes and sha(source) == SOURCE, "complete fixed actual aggregate")
    result = functions(source)
    need(len(result) == 1466, "all 1466 complete bodies")
    return result


def rename(body, old, new):
    a, b = ("fn " + old + "(").encode(), ("fn " + new + "(").encode()
    need(body.startswith(a) and body.count(a) == 1 and b not in body, "one complete function alias")
    changed = body.replace(a, b, 1)
    need(changed.replace(b, a, 1) == body, "whole alias inverse")
    return changed


def reader(repository, bind):
    path = Path(repository) / "tools/current_runtime/canonical933_admission/command_routes.py"
    raw = bind(path, ROUTES)
    module = types.ModuleType("rankn_fixed_source_guard_reader")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    return module


def evaluate(body, arguments, callback, route, *, maximum_steps=256):
    """Evaluate only a small ownership/dispatch predicate, never tensor math."""
    block, blocks = route.blocks(body)
    incoming = tuple(arguments)
    history = []
    for _ in range(maximum_steps):
        row = blocks[block]
        need(len(row["params"]) == len(incoming), "exact block argument count")
        values = dict(zip(row["params"], incoming))
        history.append(block)
        for pos, line in enumerate(row["lines"]):
            returned = re.fullmatch(r"  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n", line)
            if returned:
                need(pos == len(row["lines"]) - 1, "terminal return")
                return values[returned[1]], history
            edge = re.fullmatch(r"  (?:jump (\w+)\(([^)]*)\)|branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\))\n", line)
            if edge:
                need(pos == len(row["lines"]) - 1, "terminal branch")
                if edge[1]:
                    block, spelling = edge[1], edge[2]
                else:
                    need(type(values[edge[3]]) is bool, "boolean branch condition")
                    block, spelling = (edge[4], edge[5]) if values[edge[3]] else (edge[6], edge[7])
                incoming = tuple(values[x] for x in spelling.split(",") if x)
                break
            name, kind, op, names, extra = route.instruction(line)
            need(name not in values, "unique SSA value")
            operands = tuple(values[x] for x in names)
            if op == "const":
                need(not operands and set(extra) == {"value"}, "explicit scalar literal")
                value = extra["value"]
            elif op == "call":
                need(set(extra) == {"function"}, "one literal call destination")
                value = callback(extra["function"], operands)
            elif op.startswith("compare."):
                need(len(operands) == 2 and not extra, "binary comparison")
                a, b = operands
                cmp = op[8:]
                if cmp == "eq": value = a == b
                elif cmp == "ne": value = a != b
                else:
                    need(type(a) is int and type(b) is int, "known ordered scalar operands")
                    value = {"lt": a < b, "le": a <= b, "gt": a > b, "ge": a >= b}[cmp]
            elif op in ("bool.and", "bool.or"):
                need(not extra and len(operands) == 2 and all(type(x) is bool for x in operands), "boolean scalar operands")
                value = all(operands) if op == "bool.and" else any(operands)
            elif op == "int.add.wrap":
                need(not extra and len(operands) == 2, "explicit offset addition")
                value = route.add(*operands)
            elif op == "int.shr.checked":
                need(not extra and len(operands) == 2 and 0 <= operands[1] < 64, "bounded scalar shift")
                value = operands[0] >> operands[1]
            elif op == "bit.and":
                need(not extra and len(operands) == 2, "scalar mask")
                value = operands[0] & operands[1]
            elif op == "select":
                need(not extra and len(operands) == 3 and type(operands[0]) is bool, "scalar select")
                value = operands[1] if operands[0] else operands[2]
            elif op == "buffer.len":
                need(not extra and len(operands) == 1 and type(operands[0]) is bytes, "finite protocol predicate input")
                value = len(operands[0])
            else:
                raise ValueError("operation outside source predicate evaluator: " + op)
            values[name] = value
        else:
            raise ValueError("missing predicate terminator")
    raise ValueError("predicate did not terminate within its explicit source bound")


def command_chain(source, repository, bind):
    body = actual(source)
    route = reader(repository, bind)
    sequence = ("command", "rankn_i64_bitwise_previous_command", "rankn_i64_unary_previous_command", "rankn_join_previous_command", "rankn_index_select_previous_command", "rankn_i64_compare_previous_command", "rankn_i64_multi_previous_command", "rankn_i64_dim_previous_command", "rankn_i64_default_previous_command", "rankn_i64_binary_previous_command", "rankn_i64_reduce_previous_command", "rankn_previous_command", "is_set_to_previous_command", "memory_formats_previous_command")
    excluded = {158: "rankn_i64_bitwise_command", 157: "rankn_i64_unary_command", 156: "rankn_join_command", 154: "rankn_index_select_command", 153: "rankn_i64_compare_command", 152: "rankn_i64_multi_command", 151: "rankn_i64_dim_command", 150: "rankn_i64_default_command", 149: "rankn_i64_binary_command", 148: "rankn_i64_reduce_command", 147: "rankn_command", 146: "native_tensor_is_set_to_command", 145: "native_tensor_contiguous_command",
                144: "native_is_contiguous_command", 143: "native_memory_format_clone_command", 142: "native_targeted_grad_command"}
    arguments = tuple(("argument", i) for i in range(6))
    representatives = sorted(set(range(161)) | {1 << 32, (1 << 32) + 147, (1 << 32) + 154, (1 << 32) + 155, (1 << 32) + 156, (1 << 32) + 157, (1 << 32) + 158, MASK})
    rows = []
    for opcode in representatives:
        name, args, chain = "command", arguments, []
        for index in range(len(sequence)):
            need(name == sequence[index], "entire expected wrapper chain")
            def read(target, operands):
                if target == "getr":
                    need(operands == (arguments[0], arguments[3]), "only full-width request opcode is read")
                    return True, opcode
                return False, None
            target, delegated, path = route.trace(body[name], args, read)
            chain.append(dict(function=name, sha256=sha(body[name]), target=target, path=path))
            if opcode in excluded and target == excluded[opcode]:
                break
            need(delegated == arguments, "all six old arguments are unchanged")
            name, args = target, delegated
            if name == "targeted_grad_previous_command":
                break
        if opcode not in excluded:
            need(name == "targeted_grad_previous_command" and args == arguments, "every old opcode reaches retained full command")
        else:
            need(target == excluded[opcode], "each new opcode has its explicit destination")
        rows.append(dict(opcode=opcode, chain=chain))
    alias = rename(body["targeted_grad_previous_command"], "targeted_grad_previous_command", "command")
    need(sha(alias) == OLD_WRAPPER, "the entire preceding 140/141 wrapper is retained")
    return alias, dict(actual_source_sha256=SOURCE, actual_functions=1466,
        complete_actual_wrapper_bodies={n: sha(body[n]) for n in sequence}, retained_1247_wrapper_sha256=OLD_WRAPPER,
        unchanged_original_arguments=True, new_registered_opcodes=sorted(excluded), paths=rows,
        source_projection_only=True, projected_source_compiled=False, numerical_qualification_transferred=False)


def route_map(source, canonical, repository, bind):
    body = actual(source)
    historical = functions(canonical)
    need(sha(canonical) == CANONICAL, "complete original route source")
    command, proof = command_chain(source, repository, bind)
    body["command"] = command
    peek = rename(body["rankn_previous_scalar_peek_public"], "rankn_previous_scalar_peek_public", "scalar_peek_public")
    guard = body["scalar_peek_public"]
    need(b'const() {"value":4}' in guard and b'compare.gt(v5,v6)' in guard and b'branch v7 refuse(s_inspect) done(r_inspect)' in guard,
         "exact read-only rank threshold before returning the preceding lookup")
    body["scalar_peek_public"] = peek
    proof["scalar_peek_public"] = dict(actual_wrapper_sha256=sha(guard), retained_body_sha256=sha(peek),
        domain="the original tensor rank 0 through 4, including failed/stale lookup", new_effects="two reads after successful old lookup")
    valid = rename(body["rankn_previous_valid"], "rankn_previous_valid", "valid")
    need(valid == historical["valid"], "complete original validity body retained")
    proof["valid"] = dict(actual_wrapper_sha256=sha(body["valid"]), retained_body_sha256=sha(valid), old_rank_domain=list(range(5)))
    body["valid"] = valid
    original = b'  branch v141 b9(v72,v73,v76) b10(v72,v76,v141)\n'
    current = b'''  typed_detach_opcode:u64 = const() {"value":19}
  typed_detach_selected_opcode:bool = compare.eq(v73,typed_detach_opcode)
  typed_detach_selected_dtype:bool = bool.or(v123,v138)
  typed_detach_permitted:bool = bool.and(typed_detach_selected_opcode,typed_detach_selected_dtype)
  typed_detach_not_permitted:bool = bool.not(typed_detach_permitted)
  typed_detach_enforce:bool = bool.and(v141,typed_detach_not_permitted)
  branch typed_detach_enforce b9(v72,v73,v76) b10(v72,v76,typed_detach_enforce)
'''
    argument = body["command_argument"]
    need(argument.count(current) == 1 and original not in argument and argument.replace(current, original, 1) == historical["command_argument"],
         "entire original command-argument inverse, only declared typed-detach guard")
    need(b'v123:bool = compare.eq(v84,v122)' in argument and b'v122:u64 = const() {"value":4}' in argument
         and b'v134:u64 = const() {"value":5}' in argument and b'v135:u64 = const() {"value":6}' in argument
         and b'v138:bool = bool.or(v136,v137)' in argument, "typed-detach exception is confined to dtypes 4, 5, 6")
    proof["command_argument"] = dict(actual_body_sha256=sha(argument), projected_body_sha256=sha(historical["command_argument"]),
        complete_one_region_inverse=True, unchanged_dtype_domain=[0, 1, 2, 3], exception_opcode=19, exception_dtypes=[4, 5, 6])
    body["command_argument"] = historical["command_argument"]
    return body, proof


def resource_map(source, canonical, repository, bind):
    body, proof = route_map(source, canonical, repository, bind)
    current = b'''  rankn_gc_rank:u64 = call(gc_s,gc_node) {"function":"getw"}
  rankn_gc_limit:u64 = const() {"value":4}
  rankn_gc_extended:bool = compare.gt(rankn_gc_rank,rankn_gc_limit)
  branch rankn_gc_extended rankn_half_geometry(gc_s,gc_index) rankn_half_inline(gc_s,gc_index,gc_node,gc_offset,gc_empty)
block rankn_half_inline(rhi_s:mutbuf,rhi_index:u64,rhi_node:u64,rhi_offset:u64,rhi_empty:bool)
  branch rhi_empty next(rhi_s,rhi_index) geometry_storage(rhi_s,rhi_index,rhi_node,rhi_offset)
block rankn_half_geometry(rhg_s:mutbuf,rhg_index:u64)
  rhg_valid:u64 = call(rhg_s,rhg_index) {"function":"rankn_descriptor_valid"}
  rhg_one:u64 = const() {"value":1}
  rhg_ok:bool = compare.eq(rhg_valid,rhg_one)
  branch rhg_ok next(rhg_s,rhg_index) invalid()
'''
    previous = b'  branch gc_empty next(gc_s,gc_index) geometry_storage(gc_s,gc_index,gc_node,gc_offset)\n'
    audit = body["half_dtype_audit"]
    need(audit.count(current) == 1 and previous not in audit, "exact single new rank-N geometry branch")
    restored = audit.replace(current, previous, 1)
    path = Path(repository) / "tools/current_runtime/half_view_owner_audit/geometry_v2/audit.hepta"
    template = bind(path)
    need(restored == functions(template)["half_dtype_audit"], "all preceding Half/BF16 audit bytes remain intact")
    body["half_dtype_audit"] = restored
    proof["half_dtype_audit"] = dict(actual_body_sha256=sha(audit), preceding_body_sha256=sha(restored),
        complete_one_region_inverse=True, old_rank_domain=list(range(5)), new_rank_domain=[5, 64],
        original_inline_arguments_preserved=True, historical_template_sha256=sha(template))
    return body, proof


def parameter_command(source, repository, bind):
    body = actual(source)
    _, proof = command_chain(source, repository, bind)
    command = rename(body["softmin_protocol_previous_command"], "softmin_protocol_previous_command", "command")
    proof["inner_command_sha256"] = sha(command)
    proof["outer_140_141_wrapper_sha256"] = sha(rename(body["targeted_grad_previous_command"], "targeted_grad_previous_command", "command"))
    return command, proof


def constructor_map(source, canonical, repository, bind):
    body, old = actual(source), functions(canonical)
    need(sha(canonical) == CANONICAL, "complete historical constructor source")
    alias = rename(body["softmin_protocol_previous_graph_reset"], "softmin_protocol_previous_graph_reset", "graph_reset")
    need(alias == old["graph_reset"], "every original graph_reset byte retained in actual alias")
    route = reader(repository, bind)
    wrapper = body["graph_reset"]
    args = (("state",), ("retained_prefix",))
    target, delegated, trace = route.trace(wrapper, args,
        lambda name, operands: (True, 0) if name == "native_softmin_protocol_public_audit" and operands == (args[0], 0) else (False, None))
    need(target == "softmin_protocol_previous_graph_reset" and delegated == args, "original reset receives exact state and prefix")
    audit = body["native_softmin_protocol_public_audit"]
    _, blocks = route.blocks(audit)
    need(blocks["word"]["lines"][-3:] == ['  v25:u64 = const() {"value":2}\n', '  v26:bool = compare.le(v24,v25)\n',
        '  branch v26 next(v18,v19,v20) encoded(v18,v19,v20,v21,v24)\n'], "all original public words 0/1/2 skip encoded-owner validation")
    need(blocks["pass"]["lines"] == ['  v74:u64 = const() {"value":0}\n', '  ret(v74)\n'], "successful read-only audit result")
    need(not re.search(rb'"function":"(?:putw|so_uput|memory_fill|hold_release)"|\bstore\.', audit), "audit does not mutate Owner")
    body["graph_reset"] = alias
    proof = dict(actual_source_sha256=SOURCE, actual_wrapper_sha256=sha(wrapper), actual_retained_alias_sha256=sha(actual(source)["softmin_protocol_previous_graph_reset"]),
        original_body_sha256=sha(alias), original_public_word_domain=[0, 1, 2], wrapper_path=trace,
        complete_old_body_retained=True, current_scope_projection=True, projected_source_compiled=False,
        original_reset_numerical_and_owner_observation_required=True)
    return body, proof


def fe_source(source, canonical, repository, bind):
    body, old = actual(source), functions(canonical)
    need(sha(canonical) == CANONICAL, "complete original FE source")
    proof = {}
    for name in ("valid", "retained_row_release_original"):
        alias_name = "rankn_previous_" + name
        alias = rename(body[alias_name], alias_name, name)
        need(alias == old[name], "entire original FE body remains in actual alias: " + name)
        wrapper = body[name]
        need(b'const() {"value":4}' in wrapper, "exact inline-rank boundary")
        if name == "valid":
            need(b'branch v7 refuse(s_inspect) done(r_inspect)' in wrapper and b'compare.gt(v5,v6)' in wrapper,
                 "valid returns the old result unchanged for original rank")
        else:
            need(b'compare.le(v2,v3)' in wrapper and b'branch v10 old(s,node) extended(s,node,v1)' in wrapper,
                 "inline rank takes the single exact original release delegation")
        proof[name] = dict(wrapper_sha256=sha(wrapper), retained_alias_sha256=sha(body[alias_name]), original_body_sha256=sha(alias),
                           old_rank_domain=[0, 1, 2, 3, 4], whole_alias_inverse=True)
    original_branch = b'  branch v28 b5(v19,v20,v21) b15(v19,v21)\n'
    current_branch = b'''  branch v28 b5(v19,v20,v21) protocol_nonzero(v19,v21,v26)
block protocol_nonzero(pns:mutbuf,pnp:u64,pnr:u64)
  pntwo:u64 = const() {"value":2}
  pnold:bool = compare.le(pnr,pntwo)
  branch pnold b15(pns,pnp) protocol_existing(pns,pnp,pnr)
block protocol_existing(pes:mutbuf,pep:u64,per:u64)
  pec:u64 = call(per) {"function":"native_softmin_protocol_public_count"}
  pez:u64 = const() {"value":0}
  pebad:bool = compare.eq(pec,pez)
  branch pebad protocol_invalid(pes) b15(pes,pep)
block protocol_invalid(pis:mutbuf)
  pie:u64 = const() {"value":9}
  pir:u64 = call(pis,pie) {"function":"terror"}
  ret(pir)
'''
    original_write = b'  v164:u64 = call(v158,v162,v163) {"function":"putw"}\n'
    current_write = b'''  previous_public_word:u64 = call(v158,v162) {"function":"getw"}
  previous_public_count:u64 = call(previous_public_word) {"function":"native_softmin_protocol_public_count"}
  already_public:bool = compare.ge(previous_public_count,v163)
  public_word:u64 = select(already_public,previous_public_word,v163)
  v164:u64 = call(v158,v162,public_word) {"function":"putw"}
'''
    name = "retained_publish_original"
    restored = body[name]
    for before, after in ((original_branch, current_branch), (original_write, current_write)):
        need(restored.count(after) == 1 and before not in restored, "one exact public-count change")
        restored = restored.replace(after, before, 1)
    need(restored == old[name], "all other allocation, publication, cleanup and calls are byte exact")
    decoder = body["native_softmin_protocol_public_count"]
    need(sha(decoder) == COUNT, "entire exact public-count decoder")
    route = reader(repository, bind)
    counts = []
    for word in (0, 1, 2):
        value, path = evaluate(decoder, (word,), lambda *args: (_ for _ in ()).throw(ValueError("decoder call")), route)
        published = word if value >= 1 else 1
        need(published == 1, "every original public state writes the original word one")
        counts.append(dict(public_word=word, decoded_count=value, published_word=published, path=path))
    proof[name] = dict(actual_body_sha256=sha(body[name]), original_body_sha256=sha(restored), complete_two_region_inverse=True,
                      original_public_word_domain=[0, 1, 2], decoder_sha256=COUNT, complete_old_domain_counts=counts)
    projected = source
    for name in proof:
        need(projected.count(body[name]) == 1, "unique full projected FE body")
        projected = projected.replace(body[name], old[name], 1)
    return projected, dict(actual_source_sha256=SOURCE, projected_source_sha256=sha(projected), changed_selected_bodies=proof,
        original_domain_projection_only=True, projected_source_compiled=False, all_original_FE_numerical_and_owner_predicates_required=True,
        historical_numerical_qualification_transferred=False)


def original_owner_unit(current, historical, source, repository, bind):
    """Recover a labelled historical source fixture through the entire unit.

    The actual new Owner unit remains compiled and linked in the tested image.
    Generator131's old source-only fixture requires the complete earlier unit.
    """
    old_pin = "867a27b3a86634ea6a873909eb8bc16d5d8027c98c7cb9340376fba51312ec86"
    new_pin = "eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
    need(sha(current) == new_pin and sha(historical) == old_pin, "both entire Owner source identities")
    bodies = actual(source)
    path = Path(repository) / "tools/current_runtime/build.py"
    raw = bind(path, "9c93f8ff3fcfda8358e51a4c12efb3b0e0962abed9b5a750ca32d5a5568ac14d")
    builder = types.ModuleType("rankn_original_owner_unit_parser")
    builder.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), builder.__dict__)
    before = builder.parse_source(historical, unit=True)["definitions"]
    after = builder.parse_source(current, unit=True)["definitions"]
    need(before.keys() == after.keys() and len(before) == 10
         and [n for n in before if before[n] != after[n]] == ["step_impl"], "all ten Owner definitions, one complete changed function")
    declarations = (b'fn native_targeted_grad_commit_error(q:readbuf,o:mutbuf,n:u64) -> (u64) effects(read,write,trap) external()\n'
                    b'fn native_targeted_grad_error_clear_reply(o:mutbuf) -> (u64) effects(read,write,trap) external()\n')
    anchor = b'fn frame_valid(s:readbuf) -> (u64) effects(read,write,trap) external()\n'
    need(historical.count(anchor) == 1 and declarations not in historical and current.count(declarations) == 1,
         "only the exact declared extra external functions")
    forward = historical.replace(before["step_impl"], after["step_impl"], 1).replace(anchor, declarations + anchor, 1)
    inverse = current.replace(declarations, b"", 1).replace(after["step_impl"], before["step_impl"], 1)
    need(forward == current and inverse == historical, "every Owner source byte reconstructed in both directions")
    need(b'  branch ok commit(old,next,n,rw_ordinary) refusal(os,oo,old,next,sl,po,hs,hp,er,rw_ordinary)\n' in after["step_impl"],
         "ordinary commit/refusal retains every original argument")
    route = reader(repository, bind)
    request = bodies["native_targeted_grad_error_single_request"]
    commit = bodies["native_targeted_grad_commit_error"]
    def words(values):
        return b"".join(v.to_bytes(8, "little") for v in values)
    def read(name, operands):
        if name in ("getr", "getw"):
            buffer, offset = operands
            need(type(buffer) is bytes and 0 <= offset <= len(buffer) - 8, "bounded original protocol word")
            return int.from_bytes(buffer[offset:offset + 8], "little")
        need(name == "native_targeted_grad_error_single_request" and len(operands) == 1,
             "only the complete declared request predicate may be called")
        return evaluate(request, operands, read, route)[0]
    checked = []
    for opcode in sorted(set(range(161)) | {1 << 32, (1 << 32) + 142, (1 << 32) + 154, (1 << 32) + 155, (1 << 32) + 156, (1 << 32) + 157, (1 << 32) + 158, MASK}):
        packet = words([3688527548797375560, 1, 96, 0, opcode, 0, 0, 0, 0, 1, 0, 0])
        accepted, _ = evaluate(request, (packet,), read, route)
        need(accepted == int(opcode == 142), "the whole request predicate admits only full-width opcode 142")
        for status in (6, 10):
            reply = words([3688536413609874504, 3, 1, 0, 142, status, 6072914162617762865, 0])
            committed, _ = evaluate(commit, (packet, reply, 64), read, route)
            need(committed == (status if opcode == 142 else 0), "all old opcodes retain the original ordinary transaction path")
        checked.append(dict(opcode=opcode, new_semantic_commit_eligible=bool(accepted)))
    return historical, dict(actual_source_sha256=SOURCE, actual_support_sha256=new_pin, historical_support_sha256=old_pin,
        changed_functions=["step_impl"], unchanged_complete_functions=9,
        complete_forward_bytes_equal=True, complete_inverse_bytes_equal=True,
        request_predicate_sha256=sha(request), commit_predicate_sha256=sha(commit),
        only_semantic_commit_opcode=142, complete_protocol_predicates=checked,
        ordinary_commit_and_refusal_arguments_unchanged=True, source_fixture_only=True,
        projected_support_compiled=False, actual_new_support_must_remain_linked=True,
        original_native_generator_and_tensor_Owner_observations_required=True)
