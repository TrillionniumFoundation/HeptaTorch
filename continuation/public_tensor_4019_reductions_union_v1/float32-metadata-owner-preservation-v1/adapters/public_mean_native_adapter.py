"""Original Runtime/Owner observations for the isolated combined public candidate."""
import os
import struct
from pathlib import Path


def verify_owner_successor_provenance(base, terminal, proof, profile):
    expected = {"owner_source":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owners.hepta","blob_sha":"00ea4f1eae4724c56de25c64774f6ed63fc43bb0","bytes":49592,"sha256":"dbd819acf69733652080c4e2325fe55dbc092b511ed0c7515787ac0fb4472e7f"},"owner_component":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/owner-metadata-component.json","blob_sha":"737e48f1449c8499f2ccc926f09e4f25c0234c32","bytes":62485,"sha256":"352ceeb86074aaa3f61c9a3a437c37936c9aada39db26ab49c4b8128519dc984"},"complete_unit_inputs":{"path":"continuation/public_tensor_4019_reductions_union_v1/float32-metadata-owner-preservation-v1/complete-64-unit-inputs.json","blob_sha":"746b217187595d54a2db4aa83a940e3bdd0d7f5b","bytes":153001,"sha256":"75a491d369891ef756328fe4c01ca6754a40fec524ce15e86ff10475d122a8f8"}}
    profiles = {"public4019-float32-metadata-owner-candidate-v1":"heptatorch.float32-metadata-owner-preservation.complete-public-native-admission.v1","float32-metadata-owner-original-core-suites-v1":"heptatorch.float32-metadata-owner-preservation.complete-core-candidate-native-admission.v1"}
    base.need(type(profile) is str and profile in profiles,
              "one explicitly fixed current Owner successor profile")
    base.need(type(terminal) is dict and type(proof) is dict,
              "complete terminal and independently admitted build proof")
    base.need(terminal.get("owner_successor_profile") == profile
              and proof.get("schema") == profiles[profile]
              and proof.get("status") == "PASS_ACTUAL_CANDIDATE_BUILD_ONLY_PENDING_PUBLIC_EXECUTION"
              and terminal.get("original_Owner_source_unchanged") is False
              and proof.get("original_Owner_source_unchanged") is False
              and proof.get("exact_owner_successor_verified") is True
              and proof.get("all63_predecessor_non_owner_units_unchanged") is True
              and terminal.get("complete_original_build_readback") == proof,
              "exact current profile and full terminal/build Owner provenance join")
    for field, terminal_field in (("owner_source", "owner_successor_source"),
                                  ("owner_component", "owner_successor_component"),
                                  ("complete_unit_inputs", "owner_successor_complete_units")):
        base.need(proof.get(field) == terminal.get(terminal_field) == expected[field],
                  "full path/blob/bytes/SHA Owner successor provenance " + field)
    return True


class NativeAPI:
    side = "native"

    def __init__(self, base, output, runtime, observer):
        self.runtime, self.observer, self.base = runtime, observer, base
        self.output = Path(output).absolute()
        base.need(self.output == self.output.resolve()
                  and not self.output.exists() and not self.output.is_symlink(),
                  "fresh canonical native adapter output")
        self.output.mkdir(parents=True)
        self.cas = self.output / "owner-cas"
        self.cas.mkdir()
        self.checkpoints, self.empty_checks = [], []
        self._cas_files = {}
        self._progress_number = 0
        self._progress_fact = None
        self._verified = False
        with runtime._lock:
            runtime._check_open()
            base.need(runtime._session is not None and runtime._eventlog is not None
                      and observer.base is not None,
                      "actual original live Runtime, Owner and initialized observer")

    def make(self, shape, flat_values, dtype_name, requires_grad=False):
        self.base.need(dtype_name in ("float32", "bool", "int64", "float64",
                                     "float16", "bfloat16"),
                       "one of the six existing native dtype objects")
        return self.runtime.tensor(flat_values, shape=shape,
                                   dtype=getattr(self.runtime.dtypes, dtype_name),
                                   requires_grad=requires_grad)

    def copy_into(self, destination, source):
        return destination.copy_(source, no_grad=True)

    def close(self, tensor):
        return tensor.close()

    def _capture_locked(self, label):
        R, C = self.runtime, self.base
        C.need(type(label) is str and bool(label), "explicit complete observation label")
        R._check_open()
        # This reads the real waiting process. It sends no request and drains no queue.
        owner = R._session.owner(read_bytes=True)
        raw = owner["bytes"]
        C.need(set(owner) == {"pointer", "length", "bytes", "live"}
               and type(raw) is bytes and owner["length"] == len(raw)
               and owner["live"] == 1 and len(raw) <= 64 * (1 << 20)
               and (owner["pointer"] == 0) == (owner["length"] == 0),
               "complete original live Owner bytes and original read bound")
        identity = C.identity(raw)
        path = self.cas / (identity["sha256"] + ".bin")
        if path.exists():
            current_raw, file_fact = C.whole(path, identity)
            C.need(current_raw == raw, "complete already saved Owner bytes")
            C.need(self._cas_files.get(str(path)) == file_fact,
                   "previous Owner CAS file remains physically identical")
        else:
            file_fact = C.write_bytes(path, raw)
            self._cas_files[str(path)] = file_fact
        writer = R._eventlog.snapshot()
        C.need(not writer["closed"] and not writer["failed"]
               and writer["open_ordinal"] is None
               and writer["started"] == writer["finished"]
               and writer["records"] == 2 * writer["finished"],
               "complete committed live original request journal prefix")
        journal_raw, journal_fact = C.whole(R._eventlog.path, writer["identity"])
        C.need(writer == R._eventlog.snapshot()
               and len(journal_raw) == writer["identity"]["bytes"],
               "same original writer through complete physical prefix read")
        index = len(self.checkpoints)
        row = dict(sequence=index, label=label,
                   owner=dict(pointer=owner["pointer"], length=owner["length"],
                              live=owner["live"], identity=identity),
                   owner_file=file_fact,
                   journal_prefix=dict(identity=writer["identity"],
                                       writer_snapshot=writer, file=journal_fact),
                   original_Owner_read=True, native_request_sent=False)
        row["receipt_file"] = C.write(self.output / "checkpoints" /
                                     ("%04d.json" % index), row)
        self.checkpoints.append(row)
        return raw, row

    def checkpoint(self, label):
        with self.runtime._lock:
            unused, row = self._capture_locked(label)
            return row

    def assert_empty(self, label):
        with self.runtime._lock:
            raw, checkpoint = self._capture_locked(label)
            proof = self.observer.Memory(raw).empty_public_and_graph()
            self.base.need(proof == {"live_tensor_slots": 0, "live_descriptors": []},
                           "complete unchanged original empty Owner predicate")
            row = dict(label=label, status="PASS_ORIGINAL_EMPTY_PUBLIC_AND_GRAPH",
                       checkpoint=checkpoint, complete_original_observer_proof=proof)
            row["receipt_file"] = self.base.write(self.output / "empty-proofs" /
                                                  ("%02d.json" % len(self.empty_checks)), row)
            self.empty_checks.append(row)
            return row

    def save_progress(self, report):
        C = self.base
        raw = C.encode(report)
        target = self.output / "suite-progress.json"
        if self._progress_fact is not None:
            C.need(C.whole(target, self._progress_fact["identity"])[1] == self._progress_fact,
                   "previous complete suite progress remains intact")
        else:
            C.need(not target.exists() and not target.is_symlink(),
                   "fresh initial complete suite progress")
        temporary = self.output / (".suite-progress-%06d.tmp" % self._progress_number)
        C.write_bytes(temporary, raw)
        os.replace(temporary, target)
        directory = os.open(self.output, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        saved, fact = C.whole(target, C.identity(raw))
        C.need(saved == raw, "atomic complete suite progress readback")
        self._progress_number += 1
        self._progress_fact = fact
        return fact

    def _verify_frames(self, requests, responses, events, transport):
        C, wire = self.base, self.runtime._wire
        request_at = response_at = 0
        rows = []
        for index, event in enumerate(events):
            C.need(request_at + 16 <= len(requests)
                   and response_at + 16 <= len(responses),
                   "both complete original frame headers")
            request_magic, request_size = struct.unpack_from("<8sQ", requests, request_at)
            response_magic, response_size = struct.unpack_from("<8sQ", responses, response_at)
            C.need(request_magic == wire.transport.REQUEST_MAGIC
                   and response_magic == wire.transport.RESPONSE_MAGIC
                   and 32 <= request_size <= wire.MIB and 32 <= response_size <= wire.MIB,
                   "original framed protocol and original body bounds")
            request_at += 16
            response_at += 16
            request = requests[request_at:request_at + request_size]
            response = responses[response_at:response_at + response_size]
            C.need(len(request) == request_size and len(response) == response_size,
                   "every complete original request and response body")
            magic, count, total, reserved = struct.unpack_from("<8s3Q", request)
            C.need(magic == b"HTORCH03" and total == len(request) and reserved == 0
                   and count <= 16383 and 32 + count * 64 <= len(request),
                   "actual whole request command extent")
            opcodes = [struct.unpack_from("<Q", request, 32 + 64 * i)[0]
                       for i in range(count)]
            status, records = wire.parse(response)
            C.need(event["ordinal"] == index and event["opcodes"] == opcodes
                   and event["native_frame"] == index + 1
                   and event["response"] == C.identity(response)
                   and event["native_status"] == status
                   and event["response_records"] == len(records)
                   and event["status"] == ("NATIVE_REFUSAL" if status else "SUCCESS"),
                   "each original terminal journal event matches both actual frame bodies")
            if status:
                C.need(not records, "actual refused frame has no published result")
            else:
                C.need([row["opcode"] for row in records] == opcodes,
                       "actual complete successful result opcode sequence")
            C.need(transport["rows"][index] ==
                   dict(frame=index + 1, pid=transport["pid"],
                        response_bytes=response_size, stdin_open=True),
                   "complete unchanged original Owner transport observation")
            rows.append(dict(frame=index + 1, request=C.identity(request),
                             response=C.identity(response), opcodes=opcodes,
                             status=status))
            request_at += request_size
            response_at += response_size
        C.need(request_at == len(requests) and response_at == len(responses)
               and len(rows) == transport["frames"] == len(transport["rows"]),
               "complete original input/output EOF, with no missing or trailing frame")
        return rows

    def verify_after_close(self):
        R, C = self.runtime, self.base
        with R._lock:
            C.need(not self._verified and R._closed and not R._broken
                   and not R._handles and not R._pending and not R._errors,
                   "one verification after the original successful Runtime close")
            session = R._session
            C.need(session is not None and session.exit_code == 0
                   and all(getattr(session, name) is None
                           for name in ("input", "output", "stderr", "marker", "ack", "read_control"))
                   and session.requests.closed and session.responses.closed,
                   "original Owner finish completed EOF/exit-zero and closed original streams")
            terminal_raw, terminal_fact = C.whole(R.journal / "runtime.json")
            state_raw, state_fact = C.whole(R.journal / "runtime-state.json")
            readback_raw, readback_fact = C.whole(R.journal / "request-events-readback.json")
            transport_raw, transport_fact = C.whole(R.journal / "session" / "transport.json")
            terminal, state = C.decode(terminal_raw), C.decode(state_raw)
            saved_readback, transport = C.decode(readback_raw), C.decode(transport_raw)
            wanted = "CLOSED_ORIGINAL_NATIVE_EOF_AND_EXIT_ZERO"
            C.need(terminal["schema"] == "heptatorch.public.module-state-runtime.v1"
                   and state["schema"] == "heptatorch.public.tensor-runtime-live-state.v1"
                   and terminal["status"] == state["status"] == wanted
                   and terminal["closed"] is True and state["closed"] is True
                   and not terminal["broken_transport"] and not state["broken_transport"]
                   and terminal["errors"] == state["errors"] == []
                   and terminal["pending_release_count"] == state["pending_release_count"] == 0
                   and terminal["tracked_public_handles"] == []
                   and state["tracked_public_handle_count"] == 0
                   and terminal["native_exit_code"] == state["native_exit_code"] == 0,
                   "complete original Runtime terminal and live-state success predicates")
            C.need(terminal["source"] == R._spec["source"]
                   and terminal["native"] == R._spec["native"]
                   and terminal["side"] == R._side
                   and terminal["complete_original_build_readback"] == R._proof
                   and terminal["complete_source_and_image_inputs"] == R._observed
                   and terminal["numerical_kernels_in_HIA"] is True
                   and terminal["Python_numerical_kernels"] is False
                   and terminal["original_session_source_unchanged"] is True
                   and terminal["original_Owner_source_unchanged"] is False
                   and terminal["old_image_qualification_transferred"] is False,
                   "the runtime retained its actual complete admission and explicit Owner successor")
            verify_owner_successor_provenance(C, terminal, R._proof, "public4019-float32-metadata-owner-candidate-v1")
            writer = R._eventlog.snapshot()
            C.need(writer["closed"] and not writer["failed"] and writer["open_ordinal"] is None
                   and writer["started"] == writer["finished"]
                   and writer["records"] == 2 * writer["finished"]
                   and state["journal"] == writer,
                   "original committed closed journal state")
            events, proof = R._event_history(require_terminal=True)
            C.need(proof == saved_readback and proof["complete_request_events"] == events
                   and terminal["complete_request_events"] == events
                   and proof["all_complete_records_read"] is True
                   and proof["expected_identity_checked"] is True
                   and proof["identity"] == writer["identity"],
                   "whole original strict journal reader and saved full terminal history agree")
            journal_raw, journal_fact = C.whole(R._eventlog.path, writer["identity"])
            C.need(terminal["child_pid"] == state["child_pid"] == session.pid == transport["pid"]
                   and terminal["native_frames"] == state["native_frames"] == session.frames
                   == transport["frames"] == writer["finished"] == len(events)
                   and session.frames > 0 and transport["exit_code"] == 0
                   and transport["responses_before_stdin_eof"] is True
                   and transport["executable_sha256"] == session.binary_sha256
                   == terminal["native"]["sha256"]
                   and transport["rows"] == session.rows,
                   "complete original process, image and nonzero frame population")
            requests, request_fact = C.whole(R.journal / "session" / "requests.frames.bin")
            responses, response_fact = C.whole(R.journal / "session" / "responses.frames.bin")
            frame_rows = self._verify_frames(requests, responses, events, transport)
            prefixes = []
            for row in self.checkpoints:
                saved = row["journal_prefix"]
                wanted_prefix = saved["identity"]
                count = wanted_prefix["bytes"]
                C.need(count <= len(journal_raw)
                       and C.identity(journal_raw[:count]) == wanted_prefix,
                       "every complete observed committed prefix remains in the final journal")
                original_writer = saved["writer_snapshot"]
                C.need(original_writer["started"] == original_writer["finished"]
                       and original_writer["finished"] <= len(events)
                       and original_writer["records"] <= proof["records"],
                       "each observed terminal prefix is within the complete final event population")
                prefixes.append(dict(sequence=row["sequence"], label=row["label"],
                                     identity=wanted_prefix, complete_prefix_equal=True,
                                     committed_records=original_writer["records"]))
            for path, fact in self._cas_files.items():
                C.need(C.whole(path, fact["identity"])[1] == fact,
                       "every whole observed Owner CAS remains physically unchanged")
            C.need(len(self.empty_checks) == 1
                   and all(row["complete_original_observer_proof"] ==
                           {"live_tensor_slots": 0, "live_descriptors": []}
                           for row in self.empty_checks),
                   "one actual complete original empty Owner check after all27 unchanged cases")
            result = dict(schema="heptatorch.public-interfaces.original-runtime-readback.v1",
                          status="PASS_COMPLETE_ORIGINAL_RUNTIME_AND_OWNER_READBACK",
                          actual_original_runtime_terminal_checked=True,
                          original_Runtime_overridden=False, original_Session_overridden=False,
                          Tensor_methods_simulated=False,
                          runtime_report=terminal_fact, runtime_state=state_fact,
                          original_event_readback=readback_fact, original_event_log=journal_fact,
                          original_transport=transport_fact,
                          complete_requests=request_fact, complete_responses=response_fact,
                          original_closed_writer_state=writer,
                          complete_actual_frame_checks=frame_rows,
                          complete_checkpoint_prefix_checks=prefixes,
                          complete_empty_Owner_checks=self.empty_checks,
                          complete_Owner_CAS_files=list(self._cas_files.values()),
                          checkpoint_count=len(self.checkpoints),
                          canonical_public_installation_modified=False)
            result["receipt_file"] = C.write(self.output / "complete-runtime-readback.json", result)
            self._verified = True
            return result
