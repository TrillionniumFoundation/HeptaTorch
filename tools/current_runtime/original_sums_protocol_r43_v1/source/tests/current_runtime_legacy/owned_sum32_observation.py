"""Balance only the observation getter's extra owned gradient reference.

Opcode91 and opcode41 execute as two real frames. Complete acquired owner
bytes are preserved; a real release restores the old borrowed observation.
"""
import hashlib
import json
import lzma
import struct
from pathlib import Path
import re
import sys

CONTRACT = {'source': '5d582fd8071689102005a5e6bf3da3d7c0f80538e23956238986bacf8d937379', 'image': 'f84698a4747b14eaf27291c12f3149c23e3e27489748063d542fc14ab6236d31', 'functions': {'inspect_command': {'bytes': 2064, 'sha256': 'dca08ad4b285edf407b6da7d1dd55523044654a7669b1ddaacf040f313595b59'}, 'native_softmin_protocol_public_count': {'bytes': 626, 'sha256': 'c8ae50b421c06628547930e8d99b0cb02a099923bfc7a98f00563b6353371621'}, 'native_softmin_protocol_public_acquire': {'bytes': 1461, 'sha256': 'c1cd57057ec73b61d06955133af58635d859ae33d7eee7f58cc033dd37aae73d'}, 'drop_tensor': {'bytes': 1314, 'sha256': '496c29ca7f62be5386008d612bf5973bd0f05f4dc75f89dd65577f5ff88a13d5'}, 'rankn_drop_tensor': {'bytes': 1321, 'sha256': '0870aa512db141a766ece6977e2a332160881303e3a58423115fc8cb372f96b4'}}, 'parent': {'bytes': 41863, 'sha256': 'd4dc0ed1bf219a0360cb9a5357c2fd841e5fdd6dd25373288757220130a123e5'}, 'observer': {'bytes': 16085, 'sha256': '3e44b0e74f7ed9b3980a6a7d54b0d51562a0c5eb650ec70075c10234248b321e'}, 'owner': {'bytes': 71619, 'sha256': '2ca32b11009cb2a11d6198ee7c554e60f31b50ed9ceff8a3b3c7f9dd890e06a5'}}

def require(ok, rule):
    if not ok:
        raise AssertionError(rule)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def install(parent, observer, owner, source, binary, bind, case_class):
    bind(Path(__file__).resolve())
    source_raw = bind(Path(source), CONTRACT["source"])
    bind(Path(binary), CONTRACT["image"])
    functions = {m.group(1).decode(): m.group() for m in re.finditer(
        rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\([^\n]*\n.*?^end\n", source_raw, re.M | re.S)}
    require(len(functions) == 3950, "entire original Sum32 actual source census")
    for name, pin in CONTRACT["functions"].items():
        require(len(functions[name]) == pin["bytes"] and sha(functions[name]) == pin["sha256"],
                "complete real gradient getter and release function " + name)
    for name, module in (("parent", parent), ("observer", observer), ("owner", owner)):
        raw = bind(Path(module.__file__), CONTRACT[name]["sha256"])
        require(len(raw) == CONTRACT[name]["bytes"], "complete original Sum32 " + name + " module")
    case_module = sys.modules[case_class.__module__]
    case_raw = bind(Path(case_module.__file__))
    case_start = case_raw.index(b"\ndef case_class(parent, owner):")
    case_end = case_raw.find(b"\ndef ", case_start + 1)
    original_case_source = case_raw[case_start:] if case_end < 0 else case_raw[case_start:case_end]
    require(len(original_case_source) == 27544 and
            sha(original_case_source) == "191bdc7d1f69679912345ddca8efcf4e06bc1f29659ec7d65c1b349a17b68a54",
            "whole original SumCase alias coalescing and last-alias release")
    original_case_bindings = dict(case_class.__dict__)
    original_issue_one = case_class.issue_one
    original_bindings = dict(parent.Case.__dict__)
    original_init = parent.Case.__init__
    original_gradient = parent.Case.gradient
    observations = []

    def gradient(driver, token, expected):
        prior = getattr(driver, "_owned_observation_depth", 0)
        prior_token = getattr(driver, "_owned_observation_token", None)
        driver._owned_observation_depth = prior + 1
        driver._owned_observation_token = token
        try:
            return original_gradient(driver, token, expected)
        finally:
            driver._owned_observation_depth = prior
            driver._owned_observation_token = prior_token

    def issue_one(driver, command, label, partial=False):
        if not (label.startswith("hold_") and label.endswith("_gradient")):
            return original_issue_one(driver, command, label, partial=partial)
        middle = label[len("hold_"):-len("_gradient")]
        names = [name for name in driver.live if middle.endswith("_" + name)]
        require(len(names) == 1 and tuple(command) == (91, driver.live[names[0]])
                and partial is False,
                "exact original coalesced held-gradient event command")
        prior = getattr(driver, "_owned_observation_depth", 0)
        prior_token = getattr(driver, "_owned_observation_token", None)
        prior_label = getattr(driver, "_owned_alias_hold_label", None)
        driver._owned_observation_depth = prior + 1
        driver._owned_observation_token = command[1]
        driver._owned_alias_hold_label = label
        try:
            return original_issue_one(driver, command, label, partial=partial)
        finally:
            driver._owned_observation_depth = prior
            driver._owned_observation_token = prior_token
            driver._owned_alias_hold_label = prior_label

    def initialize(driver, args, observed, reference, row, directory):
        require(observed is observer, "exact original Sum32 complete-frame observer")
        original_init(driver, args, observed, reference, row, directory)
        n = driver.n
        prior_exchange = n.s.exchange
        cells = dict(zip(prior_exchange.__code__.co_freevars,
                         [x.cell_contents for x in prior_exchange.__closure__]))
        require(prior_exchange.__name__ == "exchange" and cells.get("self") is n
                and set(cells) == {"exchange_original", "self"},
                "exact original complete-frame observer closure")
        raw_exchange = cells["exchange_original"]
        require(getattr(raw_exchange, "__self__", None) is n.s,
                "actual original owned native transport")

        def save_acquired(raw_owner, frame):
            raw = raw_owner["bytes"]
            digest = sha(raw)
            require(raw_owner["pointer"] > 0 and raw_owner["length"] == len(raw),
                    "complete acquired physical owner")
            if digest not in n.owner_blobs:
                folder = n.observation_output / "complete-owner"
                folder.mkdir(exist_ok=True)
                path = folder / (digest + ".bin.xz")
                packed = lzma.compress(raw, format=lzma.FORMAT_XZ, check=lzma.CHECK_CRC64)
                dec = lzma.LZMADecompressor(format=lzma.FORMAT_XZ)
                require(dec.decompress(packed) == raw and dec.eof and not dec.unused_data,
                        "full acquired owner archive round trip")
                with path.open("xb") as stream:
                    stream.write(packed)
                n.owner_blobs[digest] = dict(path=str(path.relative_to(n.observation_output)),
                    bytes=len(raw), sha256=digest, compressed_bytes=len(packed),
                    compressed_sha256=sha(packed), mode=path.stat().st_mode & 0o7777)
            return dict(label="owned-gradient-acquired", frame=frame,
                        pointer=raw_owner["pointer"], length=len(raw), sha256=digest)

        def journal(row):
            n.frame_journal.write(json.dumps(row, separators=(",", ":"), allow_nan=False) + "\n")
            n.frame_journal.flush()
            n.boundaries.append(row)

        def exchange(body):
            if not getattr(driver, "_owned_observation_depth", 0) or len(body) != 96:
                return prior_exchange(body)
            if body[:8] != b"HTORCH03" or struct.unpack_from("<3Q", body, 8) != (1,96,0):
                return prior_exchange(body)
            command = list(struct.unpack_from("<8Q", body, 32))
            if command[0] != 91 or any(command[2:]):
                return prior_exchange(body)
            before, before_ref, before_raw = n.capture_owner("owned-gradient-before")
            prior = observer.Memory(before_raw)
            target = prior.public_node(command[1])
            target_words = prior.node(target)
            grad = target_words[48] if target_words[45] else 0
            if not grad or not prior.node(grad)[25]:
                return prior_exchange(body)
            gradient_words = prior.node(grad)
            token = gradient_words[24]
            require(command[1] == driver._owned_observation_token
                    and command[1] in driver.live.values(),
                    "only the original Sum32 gradient observation or exact coalesced hold of a live target")
            alias_label = getattr(driver, "_owned_alias_hold_label", None)
            alias_names = sorted(name for name, held in driver.live.items() if held == token)
            if alias_label is not None:
                require(alias_names and driver.active_event is not None,
                        "repeat held-gradient getter retains an existing original live alias")
            require(gradient_words[25] == 1 and gradient_words[30] == gradient_words[38] == 1
                    and gradient_words[4] == gradient_words[5] == gradient_words[72] == 0,
                    "original owned F32 gradient root has one published reference")
            require(target_words[4] in (0, 1) and target_words[72] == 0
                    and 0 <= target_words[0] <= 4,
                    "original fully verified Sum32 F32 target domain")
            page = prior.q(4096 + (grad >> 8) * 8)
            offset = prior.start + (page & ((1 << 63)-1)) + (grad & 255)*672 + 200
            require(prior.q(offset) == 1 and prior.public_node(token) == grad,
                    "actual descriptor page and old public owner")
            first = dict(frame=n.s.frames+1, request_sha256=sha(body), request_bytes=len(body),
                         commands=[command], before=before_ref)
            second = None
            try:
                response = raw_exchange(body)
                status, records = n.w.parse(response)
                first.update(frame=n.s.frames, response_sha256=sha(response),
                             response_bytes=len(response), frame_status=status, record_count=len(records))
                require(status == 0 and len(records) == 1 and records[0]["opcode"] == 91
                        and records[0]["value"] == token and records[0]["payload"] == b"",
                        "real owned opcode91 returns the exact existing gradient")
                acquired_owner = n.s.owner()
                acquired_ref = save_acquired(acquired_owner, n.s.frames)
                acquired_raw = acquired_owner["bytes"]
                first["after"] = acquired_ref
                require(len(acquired_raw) == len(before_raw), "owned acquire preserves full owner extent")
                expected = bytearray(before_raw)
                struct.pack_into("<Q", expected, offset, (1 << 32) | 2)
                require(acquired_raw == bytes(expected),
                        "all acquired owner bytes except exactly the tagged count word are unchanged")
                acquired = owner.decode_owner(acquired_raw, acquired_ref["pointer"])
                require(acquired["tables"] == before["tables"] and len(acquired["tables"]) == 8,
                        "all eight complete tables unchanged by the owned acquire")
                require(set(acquired["nodes"]) == set(before["nodes"]),
                        "complete acquired descriptor inventory")
                differences = [(key, i, a, b) for key in before["nodes"]
                    for i, (a,b) in enumerate(zip(before["nodes"][key], acquired["nodes"][key])) if a != b]
                require(differences == [(str(grad),25,1,(1 << 32)|2)],
                        "all complete84 descriptors differ only in actual count1 to count2")
                acquired_ref["owned_contract"] = dict(status="PASS_EXACT_REAL_OWNED_ACQUIRE",
                    gradient_node=grad, descriptor_byte_offset=200, physical_word_offset=offset,
                    before_count=1, acquired_word=(1 << 32)|2,
                    complete_other_owner_bytes_unchanged=True,
                    original_boolean_snapshot_claimed=False)
                first["checks"] = acquired_ref["owned_contract"]
                release = n.w.packet([(41,token)])
                second = dict(frame=n.s.frames+1, request_sha256=sha(release), request_bytes=len(release),
                              commands=[[41,token,0,0,0,0,0,0]], before=acquired_ref)
                release_response = raw_exchange(release)
                release_status, release_records = n.w.parse(release_response)
                second.update(frame=n.s.frames, response_sha256=sha(release_response),
                    response_bytes=len(release_response), frame_status=release_status, record_count=len(release_records))
                require(release_status == 0 and len(release_records) == 1
                        and release_records[0]["opcode"] == 41 and release_records[0]["value"] == 1
                        and release_records[0]["payload"] == b"",
                        "real opcode41 releases only the newly acquired observation reference")
                after, after_ref, after_raw = n.capture_owner("owned-gradient-released")
                second["after"] = after_ref
                require(after_raw == before_raw and len(after_raw) == len(before_raw)
                        and after_ref["pointer"] > 0 and before_ref["pointer"] > 0,
                        "real balanced release restores every owner byte; successful addresses may differ")
                old_checks = owner.verify_frame_boundary(before, after, [command], status, records, body,
                    before_raw=before_raw, after_raw=after_raw)
                second["checks"] = dict(status="PASS_REAL_BALANCED_RELEASE",
                    every_owner_byte_restored=True, original_borrowed_effect_checks=old_checks,
                    original_boolean_predicates_executed_on_real_released_owner=True)
                binding = dict(case=directory.name, target_node=target, gradient_node=grad, gradient_token=token,
                    observation_role="coalesced-original-hold" if alias_label is not None else "original-gradient-observer",
                    held_event_label=alias_label, existing_live_aliases=alias_names,
                    complete_original_last_alias_release_guard_unchanged=True,
                    full_target84=list(target_words), before_gradient84=list(gradient_words),
                    acquired_gradient84=acquired["nodes"][str(grad)], physical_count_offset=offset,
                    before=before_ref, acquired=acquired_ref, released=after_ref,
                    acquire_frame=first["frame"], release_frame=second["frame"],
                    acquire_request_hex=body.hex(), acquire_response_hex=response.hex(),
                    release_request_hex=release.hex(), release_response_hex=release_response.hex(),
                    original_borrowed_effect_checks=old_checks,
                    user_reference_retained=True, native_owner_projection=False)
                observations.append(binding)
                return response
            except BaseException as error:
                import traceback
                row = second if second is not None else first
                row["observer_error"] = dict(type=type(error).__name__, message=str(error),
                                            traceback=traceback.format_exc())
                raise
            finally:
                journal(first)
                if second is not None:
                    journal(second)

        n.s.exchange = exchange

    parent.Case.__init__ = initialize
    parent.Case.gradient = gradient
    case_class.issue_one = issue_one

    def restore():
        parent.Case.__init__ = original_init
        parent.Case.gradient = original_gradient
        case_class.issue_one = original_issue_one
        require(dict(case_class.__dict__) == original_case_bindings,
                "whole original SumCase alias and release method binding inverse")
        require(dict(parent.Case.__dict__) == original_bindings,
                "entire original Sum32 parent class binding inverse")

    proof = dict(source_sha256=CONTRACT["source"], native_sha256=CONTRACT["image"],
        original_full_modules={key: CONTRACT[key] for key in ("parent", "observer", "owner")},
        actual_full_native_functions=CONTRACT["functions"],
        exact_original_parent_constructor_called=True,
        exact_original_gradient_method_called=True,
        original_SumCase_body_changed=False,
        observation_scope="original Case.gradient or original SumCase coalesced hold of an already live gradient",
        whole_original_SumCase_sha256=sha(original_case_source),
        exact_original_issue_one_called=True,
        all_original_owner_predicates_on_real_released_state=True,
        native_owner_projection=False, current_native_execution_claimed=False)
    return observations, restore, proof
