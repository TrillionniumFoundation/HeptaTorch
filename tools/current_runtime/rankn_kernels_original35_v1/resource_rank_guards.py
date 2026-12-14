#!/usr/bin/env python3
"""Complete original R4 source inverses and physical rank/public/Hold domains.

The original snapshots, resource recipes and numerical comparisons still run.
The extra callback observes their already copied Owner after the original
validator; it issues no native commands and does not edit the live process.
"""
import hashlib
import json
import lzma
from pathlib import Path
import re
import struct


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError("original resource rank/public/Hold domain: " + message)


def functions(raw):
    matches = list(re.finditer(rb"^fn ([A-Za-z0-9_]+)\([^\n]*\n[\s\S]*?^end\n", raw, re.M))
    result = {m[1].decode(): m[0] for m in matches}
    need(len(result) == len(matches), "unique complete function declarations")
    return result


def source_relation(actual, historical):
    need(actual["public_node"] == PUBLIC_NODE and actual["scalar_peek_public"] == SCALAR_PEEK_PUBLIC,
         "both complete rank guards with unchanged old call and old result")
    need(actual["native_softmin_protocol_public_count"] == NATIVE_SOFTMIN_PROTOCOL_PUBLIC_COUNT,
         "complete pure public-reference decoding helper")
    aliases = {}
    for name, alias, old_pin, current_pin, lines, old_lines in (
        ("public_node", "rankn_previous_public_node", ORIGINAL["public_node"],
         "1933a367a5d16aaef2b82b126e1a368315a138b2fd21f7b82857b916797f1065",
         '  public_count:u64 = call(v86) {"function":"native_softmin_protocol_public_count"}\n'
         '  v87:u64 = const() {"value":0}\n  v88:bool = compare.eq(public_count,v87)\n',
         '  v87:u64 = const() {"value":1}\n  v88:bool = compare.ne(v86,v87)\n'),
        ("scalar_peek_public", "rankn_previous_scalar_peek_public", ORIGINAL["scalar_peek_public"],
         "94e0d272970b59498d0be1147a8fa1d1ae8ae830d5544221503e8602186e1156",
         '  peek_public_count:u64 = call(v84) {"function":"native_softmin_protocol_public_count"}\n'
         '  v85:u64 = const() {"value":0}\n  v86:bool = compare.eq(peek_public_count,v85)\n',
         '  v85:u64 = const() {"value":1}\n  v86:bool = compare.ne(v84,v85)\n'),
    ):
        retained = actual[alias]
        need(sha(retained) == current_pin, "complete retained public validator: " + alias)
        before, after = lines.encode(), old_lines.encode()
        need(retained.count(before) == 1 and after not in retained, "unique old public-flag inverse")
        restored = retained.replace(before, after, 1)
        head, prior_head = ("fn " + alias + "(").encode(), ("fn " + name + "(").encode()
        need(restored.count(head) == 1 and prior_head not in restored, "one entire header inverse")
        restored = restored.replace(head, prior_head, 1)
        need(restored == historical[name] and sha(restored) == old_pin,
             "all original public validator bytes restored: " + name)
        aliases[name] = dict(actual_sha256=sha(actual[name]), retained_alias=alias,
            retained_alias_sha256=current_pin, original_sha256=old_pin,
            full_body_inverse_exact=True, source_edits=[
                dict(before_hex=before.hex(), after_hex=after.hex(), count=1),
                dict(before_hex=head.hex(), after_hex=prior_head.hex(), count=1)],
            required_physical_domain=dict(live_descriptor_rank=[0,1,2,3,4], public_flag=[0,1]),
            original_zero_result_returns_before_added_read=True,
            original_nonzero_result_is_returned_unchanged_on_required_domain=True,
            added_effects_on_required_domain=["dptr", "getw", "pure integer comparison"])
    audit = actual["so_audit_records"]
    need(sha(audit) == "aeb9860337e6bcc0d2a282183d63a07a2650b8170212c1cdc1eb0a800681abfe",
         "entire actual Hold audit")
    current = b'''  rn_geom_tag:u64 = const() {"value":4}
  rn_is_geometry:bool = compare.eq(v554,rn_geom_tag)
  branch rn_is_geometry rankn_geometry_record(v542,v543,v544,v545) rankn_ordinary_hold(v542,v543,v544,v545,v554)
block rankn_ordinary_hold(rnoh_s:mutbuf,rnoh_kind:u64,rnoh_index:u64,rnoh_row:u64,rnoh_tag:u64)
  rnoh_max:u64 = const() {"value":3}
  rnoh_bad:bool = compare.gt(rnoh_tag,rnoh_max)
  branch rnoh_bad b60(rnoh_s,rnoh_kind,rnoh_index,rnoh_row,rnoh_bad) b59(rnoh_s,rnoh_kind,rnoh_index,rnoh_row)
block rankn_geometry_record(rngr_s:mutbuf,rngr_kind:u64,rngr_index:u64,rngr_row:u64)
  rngr_valid:u64 = call(rngr_s,rngr_row) {"function":"rankn_geometry_hold_valid"}
  rngr_one:u64 = const() {"value":1}
  rngr_good:bool = compare.eq(rngr_valid,rngr_one)
  branch rngr_good b71(rngr_s,rngr_kind,rngr_index,rngr_row) b63(rngr_s)
'''
    previous = b'''  v555:u64 = const() {"value":3}
  v556:bool = compare.gt(v554,v555)
  branch v556 b60(v542,v543,v544,v545,v556) b59(v542,v543,v544,v545)
'''
    need(audit.count(current) == 1 and previous not in audit, "one complete added geometry branch")
    restored = audit.replace(current, previous, 1)
    need(restored == historical["so_audit_records"] and sha(restored) == ORIGINAL["so_audit_records"],
         "complete old audit restored; every other table and predicate retained")
    aliases["so_audit_records"] = dict(actual_sha256=sha(audit), original_sha256=sha(restored),
        full_body_inverse_exact=True, source_edits=[dict(before_hex=current.hex(), after_hex=previous.hex(), count=1)],
        required_physical_domain=dict(live_Hold_tag=[0,1,2,3]),
        new_tag4_branch_unreachable_on_required_domain=True,
        ordinary_branch_has_identical_comparison_and_successor_arguments=True)
    closure, todo = set(), ["dptr", "getw"]
    while todo:
        name = todo.pop()
        if name in closure:
            continue
        need(name in actual and actual[name] == historical[name], "entire unchanged read closure: " + name)
        closure.add(name)
        todo.extend(target.decode() for target in re.findall(rb'\{"function":"([A-Za-z0-9_]+)"\}', actual[name]))
    need(closure == {"dptr", "getw", "object_address", "so_uget", "so_data_base"}, "complete five-body read closure")
    pure = {"const", "int.shr.checked", "int.mul.wrap", "int.add.wrap", "compare.lt", "compare.ge",
            "int.cast", "int.shl.checked", "bit.or", "bit.and", "buffer.load", "call"}
    operations = {op.decode() for name in closure
                  for op in re.findall(rb"^  [A-Za-z0-9_]+:[A-Za-z0-9_]+ = ([A-Za-z0-9_.]+)\(", actual[name], re.M)}
    need(operations <= pure and "buffer.load" in operations, "added rank read has no mutation or allocation")
    return dict(obligations=aliases, public_count_helper_sha256=sha(NATIVE_SOFTMIN_PROTOCOL_PUBLIC_COUNT),
        public_flag_truth_table=[dict(flag=0, decoded=0, old_refuses=True, current_refuses=True),
                                 dict(flag=1, decoded=1, old_refuses=False, current_refuses=False)],
        excluded_public_flag_domain="all encodings other than the original literal 0 and 1",
        complete_read_closure={name:sha(actual[name]) for name in sorted(closure)},
        complete_read_instruction_set=sorted(operations),
        native_executed=False, source_proof_only=True, original_PASS_transferred=False)


def verify_source(source, canonical):
    need(sha(source) == SOURCE and sha(canonical) == CANONICAL, "complete actual and canonical source identities")
    actual, historical = functions(source), functions(canonical)
    need(len(actual) == 1466 and len(historical) == 800, "entire source function populations")
    return source_relation(actual, historical)


MARK_ANCHOR = "        self.row['snapshots'].append(event)\n        return snap\n"
MARK_ADDITION = ("        self.row['snapshots'].append(event)\n"
                 "        resource7_rank_domain(self,label,raw,snap,event['owner'])\n"
                 "        return snap\n")


def fixture_scope(files):
    pins = {"case_transport.py": CASE_TRANSPORT_PY_SHA, "owner_view05.py": OWNER_VIEW05_PY_SHA,
            "owner_state.py": OWNER_STATE_PY_SHA, "source-obligations.json": SOURCE_OBLIGATIONS_JSON_SHA,
            "test_wrapped_scalar_resources.py": TEST_WRAPPED_SCALAR_RESOURCES_PY_SHA}
    need(set(files) == set(pins), "entire original fixture source set")
    need(all(sha(files[name]) == pin for name,pin in pins.items()), "all original fixture bytes")
    case = files["case_transport.py"]
    need(case.count(MARK_ANCHOR.encode()) == 1
         and case.index(b"result=observer.verify_snapshot(snap)") < case.index(MARK_ANCHOR.encode()),
         "additional raw-domain callback follows the unchanged original validator")
    owner = files["owner_view05.py"]
    need(b'all(w(node, f) in (0, 1) for f in (32, 200, 240, 304, 360, 408))' in owner
         and b'row[4] in (0, 1, 2, 3)' in owner,
         "unchanged original Owner predicate already requires ordinary public flags and Hold tags")
    obligations = json.loads(files["source-obligations.json"])
    return dict(complete_original_sources=pins,
        original_ownership_predicates_unchanged=True,
        ordinary_public_flag_source="unchanged original verify_snapshot descriptor-flags at byte200",
        ordinary_Hold_tag_source="unchanged original verify_snapshot Hold-dtype-fields at column4",
        actual_raw_domain_required_after_every_original_Case_mark=True,
        callback_after_original_validation_and_complete_owner_save=True,
        full_obligations_sha256=sha(files["source-obligations.json"]))


def physical_domain(raw, snapshot=None):
    raw = bytes(raw)
    if not raw:
        need(snapshot is None or (snapshot["length"] == 0 and not snapshot["nodes"]
                                  and not snapshot["tables"]), "empty original Owner agrees")
        return dict(owner_bytes=0, owner_sha256=sha(raw), descriptor_count=0,
                    live_descriptor_count=0, live_Hold_count=0, ranks=[], public_flags=[], Hold_tags=[])
    need(len(raw) >= BASE+128 and raw[64:72] == b"HTSINT02" and raw[BASE:BASE+8] == b"HTOSIN02",
         "actual complete state and Owner tags")
    def q(at):
        need(type(at) is int and 0 <= at <= len(raw)-8, "bounded full Owner u64 read")
        return struct.unpack_from("<Q", raw, at)[0]
    slots, pool, next_id = q(BASE+16), q(BASE+24), q(8)
    data = BASE + 144 + 552*slots
    need(q(BASE+8) == 2 and q(BASE+48) == 1 and 0 < slots <= 65536
         and slots & (slots-1) == 0 and 0 < pool <= 1<<30 and pool & (pool-1) == 0
         and len(raw) == data+pool and 1 <= next_id <= 65536,
         "complete original capacity and exact Owner extent")
    if snapshot is not None:
        need(snapshot["length"] == len(raw) and snapshot["full_sha256"] == sha(raw)
             and (snapshot["header"]["next"],snapshot["header"]["slots"],snapshot["header"]["pool"])
             == (next_id,slots,pool)
             and set(snapshot["nodes"]) == {str(i) for i in range(1,next_id)},
             "same complete physical snapshot and every original descriptor")
    ranks, flags, tags, live_count = set(), set(), set(), 0
    for node in range(1,next_id):
        page = q(4096+8*(node>>8))
        need(page >> 63 == 1, "tagged actual descriptor page")
        page_at = data+(page & (TAG-1))
        at = page_at+(node&255)*672
        need(data <= page_at and page_at+256*672 <= len(raw) and at+672 <= len(raw),
             "entire84Q descriptor belongs to a complete physical page")
        words = struct.unpack_from("<84Q",raw,at)
        need(words[38] in (0,1) and words[25] in (0,1), "original public flag 0/1; encoded references excluded")
        flags.add(words[25])
        if words[38]:
            need(words[0] <= 4, "original live descriptor rank0..4")
            ranks.add(words[0]); live_count += 1
        if snapshot is not None:
            need(list(words) == snapshot["nodes"][str(node)], "every raw descriptor word agrees with original decoder")
    holds = 0
    for slot in range(slots):
        at = BASE+128+(5*slots+slot)*64
        need(at+64 <= data, "complete bounded Hold row")
        row = struct.unpack_from("<8Q",raw,at)
        need(row[1] in (0,1), "committed Hold live flag")
        if row[1]:
            need(row[0] != 0 and row[4] in (0,1,2,3), "original live Hold tag0..3; rank geometry excluded")
            tags.add(row[4]); holds += 1
        if snapshot is not None:
            need(list(row) == snapshot["tables"]["6"][slot], "every raw Hold word agrees with original decoder")
    return dict(owner_bytes=len(raw), owner_sha256=sha(raw), slots=slots, pool=pool, next=next_id,
        descriptor_count=next_id-1, live_descriptor_count=live_count, live_Hold_count=holds,
        ranks=sorted(ranks), public_flags=sorted(flags), Hold_tags=sorted(tags),
        actual_original_public_domain=True, rank_geometry_branch_excluded=True,
        native_commands_issued_by_callback=0, owner_reads_issued_by_callback=0)


def route_relation(actual, route):
    """Admit the exact already-executed source projection, never compiled code."""
    encoded = json.dumps(route,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    need(len(encoded) == 748305
         and sha(encoded) == "3d65ff9a712f905f44b0b02fffa9c0b033688ad1755e44af1a25f4ae1930ad2d",
         "entire independently executed original-domain route proof, including every trace")
    need(route["source_sha256"] == SOURCE and route["canonical_source_sha256"] == CANONICAL
         and route["domain"] == "resource7" and route["functions"] == len(actual) == 1466
         and all(route[key] == sha(actual[name]) for key,name in (
             ("actual_command_sha256","command"), ("actual_entry_sha256","entry"),
             ("actual_to_command_sha256","to_command")))
         and route["all_declared_guards_and_delegations_verified"] is True,
         "same complete actual source and three executed dispatcher identities")
    need(route["historical_body_substituted_for_actual_body"] is True
         and route["source_projection_only"] is True and route["projected_source_compiled"] is False
         and route["native_execution_performed"] is False and route["runtime_qualification_transferred"] is False,
         "historical bodies are explicit proof subjects only and were never compiled or qualified")
    scope = route["original_domain_scope"]
    need(scope["actual_source_sha256"] == SOURCE and scope["actual_functions"] == 1466
         and scope["unchanged_original_arguments"] is True
         and scope["source_projection_only"] is True and scope["projected_source_compiled"] is False
         and scope["numerical_qualification_transferred"] is False
         and len(scope["paths"]) == 169
         and scope["new_registered_opcodes"] == list(range(142,155))+[156,157,158]
         and len(scope["complete_actual_wrapper_bodies"]) == 14
         and all(sha(actual[name]) == pin for name,pin in scope["complete_actual_wrapper_bodies"].items()),
         "all fourteen actual wrapper bodies and every original argument route")
    return dict(complete_route_proof_sha256=sha(encoded), complete_route_proof_bytes=len(encoded),
        actual_functions=1466, actual_command_wrappers=14, checked_opcode_routes=169,
        actual_source_sha256=SOURCE, source_projection_only=True, projected_source_compiled=False,
        requires_actual_source_and_linked_image_bound_by_constructor=True,
        native_execution_performed=False, original_numeric_qualification_transferred=False,
        historical_false_literal_replaced_by_complete_scoped_source_admission=True)


def route_negative_controls(actual, route):
    result = []
    for key,value in (("source_projection_only",False),("projected_source_compiled",True),
                      ("historical_body_substituted_for_actual_body",False),
                      ("actual_command_sha256",route["projected_original_command_sha256"])):
        changed = dict(route)
        need(changed[key] != value, "real copied route mutation")
        changed[key] = value
        try:
            route_relation(actual,changed)
        except (ValueError,AssertionError) as error:
            result.append(dict(field=key,status="REJECTED",reason=str(error)))
        else:
            raise AssertionError("copied invalid route admitted: " + key)
    return result


class RankGuardProof:
    def __init__(self, adapter, admission):
        self.adapter, self.checks = adapter, []
        self.directory = adapter.out / "actual-original-rank-public-hold-domain"
        self.directory.mkdir()
        actual = adapter.bind(adapter.build / "runtime.hepta", SOURCE)
        adapter.bind(adapter.build / "heptatorch", IMAGE)
        canonical, inverse = admission.restore_canonical(actual, adapter.bind)
        need(inverse == adapter.actual_current_inverse, "same complete source composition inverse")
        self.source = verify_source(actual, canonical)
        self.route = adapter.fusion_source_path_proof["actual_original_command_route"]
        self.route_proof = route_relation(adapter.hia,self.route)
        self.route_controls = route_negative_controls(adapter.hia,self.route)
        self.fixture = fixture_scope({name:adapter.bind(adapter.repo/R4/name) for name in (
            "case_transport.py", "owner_view05.py", "owner_state.py", "source-obligations.json",
            "test_wrapped_scalar_resources.py")})

    def obligation(self, parsed, name, pin):
        need(name in ORIGINAL and pin == ORIGINAL[name] and parsed == self.adapter.hia,
             "one exact original R4 obligation against actual1466 source")
        proof = self.source["obligations"][name]
        need(sha(parsed[name]) == proof["actual_sha256"], "complete actually executed source body")
        return dict(proof, name=name, relation="complete old body inverse on independently observed original domain",
                    original_fixture_source=self.fixture, source_relation=self.source,
                    complete_original_request_route=self.route,
                    source_relation_is_conditional_on_stated_domain=True,
                    physical_observation_scope="original committed Case.mark snapshots",
                    transaction_internal_state_universality_claimed=False)

    def verify_current_route(self, route, parsed):
        need(route == self.route and parsed == self.adapter.hia,
             "the old resource obligation uses this same fully bound route and current bodies")
        need(route_relation(parsed,route) == self.route_proof,
             "complete route proof is unchanged at the original to_command obligation")
        return True

    def observe(self, case, label, raw, snapshot, owner_record):
        observation = physical_domain(raw,snapshot)
        need(owner_record["bytes"] == len(raw) and owner_record["sha256"] == observation["owner_sha256"],
             "same complete Owner saved by original mark")
        path = case.out / owner_record["path"]
        packed = path.read_bytes()
        need(sha(packed) == owner_record["archive_sha256"] and lzma.decompress(packed) == bytes(raw),
             "unchanged original complete Owner archive independently replays")
        observation.update(case_directory=str(case.out), label=label, original_owner=dict(owner_record),
                           original_snapshot_index=len(case.row["snapshots"])-1,
                           original_owner_predicates_executed_before_callback=True)
        self.checks.append(observation)

    def finish(self):
        report = dict(schema="heptatorch.original-resource.rank-public-hold-domain.v1",
            source_sha256=SOURCE, native_sha256=IMAGE, source_relation=self.source,
            complete_original_request_route=self.route,
            complete_route_source_admission=self.route_proof,
            copied_route_negative_controls=self.route_controls,
            source_relation_is_conditional_on_stated_domain=True,
            physical_observation_scope="original committed Case.mark snapshots",
            transaction_internal_state_universality_claimed=False,
            exact_original_fixture=self.fixture, physical_observations=self.checks,
            physical_observation_count=len(self.checks),
            original_numerical_expectations_modified=False, original_resource_thresholds_modified=False,
            original_owner_predicates_modified=False, old_five_fusion_obligation_denominator_modified=False,
            numeric_or_resource_PASS_granted_by_source_proof=False)
        with (self.directory/"proof.json").open("x") as stream:
            stream.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
        return report

SOURCE = "d764c800fd50f693ae33e65999eb9603399e2245952535eda51eaca0240ed180"
IMAGE = "aecf086a4ea89c4fc0f256f60639f2b5bd610dc9bf37122f7fb0e6ecd58096c0"
CANONICAL = "aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
BASE = 139264
TAG = 1 << 63
R4 = "tests/wrapped_scalar_resource_review/portable07b"
ORIGINAL = {
    "public_node": "331b4818f0c3093f0b5df7fea00f5a31a6b27b75ba4d55f748b213495b6a7a1a",
    "scalar_peek_public": "3aba747e8e7e165595b4a32fca6720be005a8f2f61a841e1debf88ad353737db",
    "so_audit_records": "7b8169a2338aa0ea8cf0d3767f843ab787c8ac124713b2feac1eb9ffcb78700c",
}
PUBLIC_NODE = b'fn public_node(s:mutbuf,x:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,x:u64)\n  v1:u64 = call(s,x) {"function":"rankn_previous_public_node"}\n  v2:u64 = const() {"value":0}\n  v3:bool = compare.eq(v1,v2)\n  branch v3 done(v1) inspect(s,x,v1)\nblock inspect(s_inspect:mutbuf,x_inspect:u64,r_inspect:u64)\n  v4:u64 = call(s_inspect,r_inspect) {"function":"dptr"}\n  v5:u64 = call(s_inspect,v4) {"function":"getw"}\n  v6:u64 = const() {"value":4}\n  v7:bool = compare.gt(v5,v6)\n  branch v7 refuse(s_inspect) done(r_inspect)\nblock done(r_done:u64)\n  ret(r_done)\nblock refuse(s_refuse:mutbuf)\n  v8:u64 = const() {"value":7}\n  v9:u64 = call(s_refuse,v8) {"function":"terror"}\n  ret(v9)\nend\n'
SCALAR_PEEK_PUBLIC = b'fn scalar_peek_public(s:mutbuf,x:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(s:mutbuf,x:u64)\n  v1:u64 = call(s,x) {"function":"rankn_previous_scalar_peek_public"}\n  v2:u64 = const() {"value":0}\n  v3:bool = compare.eq(v1,v2)\n  branch v3 done(v1) inspect(s,x,v1)\nblock inspect(s_inspect:mutbuf,x_inspect:u64,r_inspect:u64)\n  v4:u64 = call(s_inspect,r_inspect) {"function":"dptr"}\n  v5:u64 = call(s_inspect,v4) {"function":"getw"}\n  v6:u64 = const() {"value":4}\n  v7:bool = compare.gt(v5,v6)\n  branch v7 refuse(s_inspect) done(r_inspect)\nblock done(r_done:u64)\n  ret(r_done)\nblock refuse(s_refuse:mutbuf)\n  v8:u64 = const() {"value":0}\n  ret(v8)\nend\n'
NATIVE_SOFTMIN_PROTOCOL_PUBLIC_COUNT = b'fn native_softmin_protocol_public_count(v0:u64) -> (u64) effects(read,write,trap) entry(start)\nblock start(v0:u64)\n  v1:u64 = const() {"value":1}\n  v2:bool = compare.eq(v0,v1)\n  branch v2 one(v1) encoded(v0)\nblock one(v3:u64)\n  ret(v3)\nblock encoded(v4:u64)\n  v5:u64 = const() {"value":32}\n  v6:u64 = int.shr.checked(v4,v5)\n  v7:u64 = const() {"value":1}\n  v8:bool = compare.eq(v6,v7)\n  v9:u64 = const() {"value":4294967295}\n  v10:u64 = bit.and(v4,v9)\n  v11:u64 = const() {"value":2}\n  v12:bool = compare.ge(v10,v11)\n  v13:bool = bool.and(v8,v12)\n  v14:u64 = const() {"value":0}\n  v15:u64 = select(v13,v10,v14)\n  ret(v15)\nend\n'
CASE_TRANSPORT_PY_SHA = '7f17be13ccbf3565e7837ffe4841e2cff876f116ae93e1e13cb560a815fb6b0b'
OWNER_VIEW05_PY_SHA = 'e54509ceba0ef3bf171f5fc1018665dc97e56eeccec0cba1e8c14f9a7ed81501'
OWNER_STATE_PY_SHA = '7d98289bb7f827d12359839c40b0c2269af6c28e6aee147671b19534972ce77d'
SOURCE_OBLIGATIONS_JSON_SHA = '4fa8028bec733a72ac2857dce326e25d6d378aafd1045c2504bb5828553cf2bb'
TEST_WRAPPED_SCALAR_RESOURCES_PY_SHA = '9925244a326107793255fe8ea2681797e8f7bf00adf6d1b03022a94c6f3a3e72'
