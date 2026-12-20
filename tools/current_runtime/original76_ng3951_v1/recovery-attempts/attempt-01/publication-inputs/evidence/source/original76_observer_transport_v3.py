"""Explicit native getter transport for the frozen original76 observer.

The immutable comparison readers and Memory.public_node assertion stay intact.
Only observational Native.one(91) is balanced; explicit Case.issue(91) is not
intercepted. Successful frames replace their owned mapping by the original HIA
transaction contract. Every balance restores all logical native owner bytes;
each actual mapping handoff is independently checked and retained.
"""
import hashlib
import json

BASE_OBSERVER = "519007114e258d7d64432d308233242767a5f0984fc9a78df0d14ca183e2ea63"
SOURCE = "0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3"
IMAGE = "866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac"

PAYLOAD = r'''

# Explicit NG3951 borrowed-gradient transport. Original observer prefix above
# remains byte-identical, including public_node's singleton assertion.
import json as _ng_json
import lzma as _ng_lzma

_ng_source_sha = "0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3"
_ng_image_sha = "866b2872d65d328d915a7991456d3b215d32d4651426f5b37ac408d9b5564cac"
_ng_functions = {
    "drop_tensor": "496c29ca7f62be5386008d612bf5973bd0f05f4dc75f89dd65577f5ff88a13d5",
    "gradient_get_public": "128a0219a48696c22b720e02589d7948852879989836ca93e1908221118f3872",
    "native_softmin_protocol_public_acquire": "c1cd57057ec73b61d06955133af58635d859ae33d7eee7f58cc033dd37aae73d",
    "native_softmin_protocol_public_count": "c8ae50b421c06628547930e8d99b0cb02a099923bfc7a98f00563b6353371621",
    "retained_publish_original": "c3b5236da6ac77640c81cc6f6a4a1778a7bb1f5bee3bec15215ac5d0690198b0",
    "scanad3845_grad_get": "3ae65c7e7f6aa0cabb0850b56ddc514ff2fa6ca16bfa3d7bdbea3a9997daf31f",
    "inspect_command": "dca08ad4b285edf407b6da7d1dd55523044654a7669b1ddaacf040f313595b59",
    "to_view_public": "443f00e9e77c00f772cb4376fc7dbce52b0970580541f2ee309c259cdd79c2d9",
    "to_view_refresh": "7de0c5bb649e31c6b852aff83579b13124bdc37daf7260cab464a898dc0fb1a2",
}
_ng_original_init = Native.__init__
_ng_original_one = Native.one
_ng_original_finish = Native.finish

def _ng_need(ok, message):
    if not ok:
        raise ValueError("original76 borrowed gradient: " + message)

def _ng_owned_identity(owner):
    raw = owner["bytes"]
    _ng_need(isinstance(raw, bytes) and owner["length"] == len(raw)
             and isinstance(owner["pointer"], int) and owner["pointer"] > 0,
             "complete actual owner")
    return {"pointer": owner["pointer"], "length": owner["length"], "sha256": sha(raw)}

def _ng_owner_file(self, owner):
    result = _ng_owned_identity(owner)
    target = self._ng_directory / "owners" / (result["sha256"] + ".bin.xz")
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        _ng_need(_ng_lzma.decompress(target.read_bytes()) == owner["bytes"],
                 "entire existing actual-owner archive")
    else:
        packed = _ng_lzma.compress(owner["bytes"], format=_ng_lzma.FORMAT_XZ,
                                   check=_ng_lzma.CHECK_CRC64, preset=1)
        _ng_need(_ng_lzma.decompress(packed) == owner["bytes"],
                 "entire actual-owner archive roundtrip")
        with target.open("xb") as stream:
            stream.write(packed)
        _ng_need(target.read_bytes() == packed, "entire written actual-owner archive")
    result["path"] = "owners/" + target.name
    return result

def _ng_success_commit(self, before, after):
    _ng_owned_identity(before)
    _ng_owned_identity(after)
    _ng_need(before["pointer"] != after["pointer"],
             "successful HIA frame commits a separately allocated trial")
    _ng_need(self.s.mapped(after["pointer"]) and not self.s.mapped(before["pointer"]),
             "new committed owner mapped and immediately preceding owner released")

def _ng_attempt(self, value):
    path = self._ng_directory / ("attempt-%06d.json" % value["attempt"])
    path.write_text(_ng_json.dumps(value, sort_keys=True, indent=2) + "\n")

def _ng_same_owner(actual, expected, label):
    _ng_owned_identity(actual)
    _ng_owned_identity(expected)
    _ng_need(actual["length"] == expected["length"]
             and actual["bytes"] == expected["bytes"], label)

def _ng_acquire_only(before, after, at):
    _ng_owned_identity(before)
    _ng_owned_identity(after)
    _ng_need(before["length"] == after["length"], "acquisition owner length")
    _ng_need(isinstance(at, int) and 0 <= at <= len(before["bytes"]) - 8,
             "complete reference-word address")
    _ng_need(struct.unpack_from("<Q", before["bytes"], at)[0] == 1,
             "exact original singleton reference")
    _ng_need(struct.unpack_from("<Q", after["bytes"], at)[0] == 4294967298,
             "exact native acquired reference encoding")
    _ng_need(before["bytes"][:at] == after["bytes"][:at]
             and before["bytes"][at + 8:] == after["bytes"][at + 8:],
             "every other native owner byte unchanged by acquisition")

def _ng_init(self, binary, source, protocol, output):
    _ng_original_init(self, binary, source, protocol, output)
    raw = source.read_bytes()
    _ng_need(sha(raw) == _ng_source_sha and sha(binary.read_bytes()) == _ng_image_sha,
             "complete current source and actual native image")
    bodies = {}
    for name, digest in _ng_functions.items():
        matches = list(re.finditer(rb"^fn " + name.encode()
                       + rb"\([^\n]*\n.*?^end\n", raw, re.M | re.S))
        _ng_need(len(matches) == 1 and sha(matches[0][0]) == digest,
                 "complete actual ownership function " + name)
        bodies[name] = {"bytes": len(matches[0][0]), "sha256": digest,
                        "source": matches[0][0].decode()}
    owner_raw = source.with_name("owners.hepta").read_bytes()
    _ng_need(sha(owner_raw) ==
             "7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806",
             "complete original HIA owner transport")
    owner_bodies = {}
    for name, digest in {
        "step_impl": "522e32162357d1e22f3ed971c580a0c57b0db302260c5887a855bdc7ef30efab",
        "tensor_step": "b49b1976bcef58e247e3c65673fcc224ff082c24a0e01336ab5680bb98a2dc4f",
    }.items():
        matches = list(re.finditer(rb"^fn " + name.encode()
                       + rb"\([^\n]*\n.*?^end\n", owner_raw, re.M | re.S))
        _ng_need(len(matches) == 1 and sha(matches[0][0]) == digest,
                 "whole successful-frame owner transition " + name)
        owner_bodies[name] = {"bytes": len(matches[0][0]), "sha256": digest,
                              "source": matches[0][0].decode()}
    self._ng_directory = output / "borrowed-gradient"
    self._ng_directory.mkdir(parents=True, exist_ok=False)
    self._ng_records = []
    self._ng_metadata_records = []
    self._ng_attempts = 0
    self._ng_source_record = {"source_sha256": _ng_source_sha,
                             "native_sha256": _ng_image_sha,
                             "complete_functions": bodies,
                             "owners_sha256": sha(owner_raw),
                             "complete_owner_functions": owner_bodies,
                             "successful_frame_contract": "allocate trial, clone original, execute, drop original, return trial"}
    (self._ng_directory / "source-bindings.json").write_text(
        _ng_json.dumps(self._ng_source_record, sort_keys=True, indent=2) + "\n")

def _ng_one(self, *cmd):
    if len(cmd) == 2 and cmd[0] == 13:
        # Frozen snapshots read grad_fn and is_leaf immediately after metadata.
        # Current wire mode 1 performs the native lazy view-history refresh.
        # Explicit mode arguments and all Case.issue commands remain untouched.
        record = _ng_original_one(self, 13, cmd[1], 1)
        item = {"original_command": list(cmd), "actual_command": [13, cmd[1], 1],
                "frame": self.s.frames, "opcode": record["opcode"],
                "value": record["value"], "payload_bytes": len(record["payload"]),
                "payload_sha256": sha(record["payload"])}
        self._ng_metadata_records.append(item)
        with (self._ng_directory / "metadata-getters.jsonl").open("a") as stream:
            stream.write(_ng_json.dumps(item, sort_keys=True) + "\n")
        return record
    if not cmd or cmd[0] != 91:
        return _ng_original_one(self, *cmd)
    _ng_need(len(cmd) == 2, "original two-word observational getter")
    before = self.s.owner()
    memory = Memory(before["bytes"])
    node = memory.node(memory.public_node(cmd[1]))
    gradient = node[48] if node[45] else 0
    if not gradient:
        return _ng_original_one(self, *cmd)
    descriptor = memory.node(gradient)
    if descriptor[25] == 0:
        return _ng_original_one(self, *cmd)
    _ng_need(descriptor[25] == 1 and descriptor[30] == 1,
             "original already-public singleton gradient")
    token = descriptor[24]
    _ng_need(memory.public_node(token) == gradient, "exact original public gradient")
    page = memory.q(4096 + (gradient >> 8) * 8)
    _ng_need(page & TAG, "native gradient descriptor page")
    at = memory.start + (page & (TAG - 1)) + (gradient & 255) * 672 + 200
    first_frame = self.s.frames
    self._ng_attempts += 1
    attempt = {"attempt": self._ng_attempts, "status": "BEFORE_NATIVE_GETTER",
               "input": cmd[1], "gradient": gradient, "token": token,
               "reference_word_offset": at, "first_frame": first_frame,
               "before": _ng_owner_file(self, before)}
    _ng_attempt(self, attempt)
    record = _ng_original_one(self, *cmd)
    _ng_need(record["opcode"] == 91 and record["value"] == token
             and record["payload"] == b"", "exact successful native getter record")
    acquired = self.s.owner()
    attempt.update(status="AFTER_NATIVE_GETTER", acquired=_ng_owner_file(self, acquired),
                   getter_record={"opcode": record["opcode"], "value": record["value"],
                                  "payload_hex": record["payload"].hex()})
    _ng_attempt(self, attempt)
    _ng_success_commit(self, before, acquired)
    release = None
    if acquired["bytes"] == before["bytes"]:
        _ng_same_owner(acquired, before, "unchanged predecessor borrowed getter")
        restored = acquired
        outcome = "BORROWED_NATIVE_GETTER_UNCHANGED"
    else:
        _ng_acquire_only(before, acquired, at)
        release = _ng_original_one(self, 41, token)
        _ng_need(release["opcode"] == 41 and release["value"] == 1
                 and release["payload"] == b"", "one actual temporary-reference release")
        restored = self.s.owner()
        attempt.update(status="AFTER_NATIVE_RELEASE", restored=_ng_owner_file(self, restored),
                       release_record={"opcode": release["opcode"], "value": release["value"],
                                       "payload_hex": release["payload"].hex()})
        _ng_attempt(self, attempt)
        _ng_success_commit(self, acquired, restored)
        _ng_same_owner(restored, before, "every native owner byte restored after release")
        outcome = "ACQUIRED_REFERENCE_BALANCED_BY_NATIVE_RELEASE"
    entry = {"status": outcome, "input": cmd[1], "gradient": gradient, "token": token,
             "reference_word_offset": at, "first_frame": first_frame,
             "last_frame": self.s.frames, "before": _ng_owner_file(self, before),
             "acquired": _ng_owner_file(self, acquired),
             "restored": _ng_owner_file(self, restored),
             "getter_record": {"opcode": record["opcode"], "value": record["value"],
                               "payload_hex": record["payload"].hex()},
             "release_record": None if release is None else {
                 "opcode": release["opcode"], "value": release["value"],
                 "payload_hex": release["payload"].hex()},
             "all_owner_bytes_restored": True, "numeric_expectations_modified": False,
             "successful_mapping_handoffs_verified": True,
             "physical_pointer_identity_required_only_for_original_refusal_assertions": True}
    attempt.update(status=outcome, all_owner_bytes_restored=True)
    _ng_attempt(self, attempt)
    self._ng_records.append(entry)
    with (self._ng_directory / "records.jsonl").open("a") as stream:
        stream.write(_ng_json.dumps(entry, sort_keys=True) + "\n")
    return record

def _ng_finish(self):
    try:
        return _ng_original_finish(self)
    finally:
        records = self._ng_records
        report = {"schema": "heptatorch.original76.borrowed-gradient-transport.v1",
                  "status": "RECORDED_ACTUAL_NATIVE_TRANSPORT",
                  "source_sha256": _ng_source_sha, "native_sha256": _ng_image_sha,
                  "calls": len(records), "attempts": self._ng_attempts, "records": records,
                  "metadata_getters": self._ng_metadata_records,
                  "metadata_getter_count": len(self._ng_metadata_records),
                  "balanced_acquisitions": sum(r["status"] ==
                      "ACQUIRED_REFERENCE_BALANCED_BY_NATIVE_RELEASE" for r in records),
                  "predecessor_borrowed_calls": sum(r["status"] ==
                      "BORROWED_NATIVE_GETTER_UNCHANGED" for r in records),
                  "original_memory_assertions_unchanged": True,
                  "explicit_case_issue_commands_unchanged": True,
                  "numerical_comparisons_unchanged": True,
                  "numerical_suite_pass_inferred": False}
        (self._ng_directory / "report.json").write_text(
            _ng_json.dumps(report, sort_keys=True, indent=2) + "\n")

Native.__init__ = _ng_init
Native.one = _ng_one
Native.finish = _ng_finish
'''

def adapt(observer):
    if hashlib.sha256(observer).hexdigest() != BASE_OBSERVER:
        raise ValueError("complete frozen format-only observer identity")
    suffix = PAYLOAD.encode()
    changed = observer + suffix
    if changed[:-len(suffix)] != observer or changed[len(observer):] != suffix:
        raise ValueError("entire appended transport inverse")
    return changed, {
        "schema": "heptatorch.original76.borrowed-gradient-derivation.v1",
        "kind": "EXPLICIT_OBSERVATIONAL_NATIVE_GETTER_TRANSPORT",
        "before": {"bytes": len(observer), "sha256": hashlib.sha256(observer).hexdigest()},
        "after": {"bytes": len(changed), "sha256": hashlib.sha256(changed).hexdigest()},
        "append": {"bytes": len(suffix), "sha256": hashlib.sha256(suffix).hexdigest()},
        "whole_inverse_exact": True,
        "frozen_observer_prefix_byte_identical": True,
        "original_Memory_assertions_unchanged": True,
        "all_original_comparison_readers_byte_identical": True,
        "explicit_Case_issue_commands_unchanged": True,
        "native_source_sha256": SOURCE,
        "native_image_sha256": IMAGE,
        "native_execution_required": True,
        "metadata_getter_mapping": {"implicit_mode": 1, "explicit_modes_unchanged": True,
                                    "frozen_grad_fn_and_is_leaf_getter_intent": True},
        "original_successful_frame_mapping_contract": "allocate trial, drop original, return trial",
        "requires_whole_owner_bytes_and_length_restoration": True,
        "all_original_refusal_pointer_assertions_unchanged": True,
        "qualification_transferred": False,
    }
