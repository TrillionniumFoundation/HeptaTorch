"""Clearly synthetic format controls for the pure stopped div/rem reader.

No HIA, Torch, child process, original native result or Owner is fabricated here.
"""
import gzip
import struct


def source_controls(A, reader):
    controls = []
    def positive(name, function):
        detail = function()
        controls.append(dict(name=name, status="PASS", expected_rejection=False, detail=detail))
    def refused(name, function):
        caught = None
        try:
            function()
        except ValueError as error:
            caught = str(error)
        A.need(type(caught) is str and caught, "synthetic malformed format must be rejected")
        controls.append(dict(name=name, status="PASS", expected_rejection=True,
                             exception_type="ValueError", message=caught))
    request, response = b"HTOWNR01", b"HTOWNS01"
    body1, body2 = bytes(range(32)), bytes(range(64))
    def framed(magic, raw):
        return magic + struct.pack("<Q", len(raw)) + raw
    request_raw = framed(request, body1) + framed(request, body2)
    response_raw = framed(response, body2) + framed(response, body1)
    def full_frames():
        A.need(reader.complete_frames(A, request_raw, request) == [body1, body2]
               and reader.complete_frames(A, response_raw, response) == [body2, body1],
               "two whole synthetic frames in their original order")
        return dict(request=A.identity(request_raw), response=A.identity(response_raw), frames_each=2)
    positive("two_complete_ordered_synthetic_frame_streams", full_frames)
    refused("wrong_frame_magic", lambda: reader.complete_frames(A, request_raw, response))
    refused("incomplete_frame_header", lambda: reader.complete_frames(A, b"x" * 15, request))
    refused("incomplete_frame_body", lambda: reader.complete_frames(A, request_raw[:-1], request))
    refused("trailing_frame_byte", lambda: reader.complete_frames(A, request_raw + b"x", request))
    refused("oversized_declared_frame", lambda: reader.complete_frames(
        A, request + struct.pack("<Q", reader.FRAME_LIMIT + 1) + body1, request))
    refused("undersized_declared_frame", lambda: reader.complete_frames(
        A, request + struct.pack("<Q", 31) + body1[:31], request))
    refused("nonbytes_frame_stream", lambda: reader.complete_frames(A, bytearray(request_raw), request))
    empty, sample = b"", bytes(range(256)) * 3
    empty_zip, sample_zip = gzip.compress(empty, mtime=0), gzip.compress(sample, mtime=0)
    def full_gzip():
        A.need(reader.complete_owner(A, empty_zip, 0, A.identity(empty)["sha256"]) == empty
               and reader.complete_owner(A, sample_zip, len(sample), A.identity(sample)["sha256"]) == sample,
               "complete single-member empty and nonempty synthetic bytes")
        return dict(empty=A.identity(empty), sample=A.identity(sample))
    positive("complete_single_member_synthetic_gzip", full_gzip)
    refused("incomplete_gzip", lambda: reader.complete_owner(
        A, sample_zip[:-1], len(sample), A.identity(sample)["sha256"]))
    refused("trailing_gzip_byte", lambda: reader.complete_owner(
        A, sample_zip + b"x", len(sample), A.identity(sample)["sha256"]))
    refused("concatenated_gzip", lambda: reader.complete_owner(
        A, sample_zip + empty_zip, len(sample), A.identity(sample)["sha256"]))
    refused("wrong_decoded_digest", lambda: reader.complete_owner(A, sample_zip, len(sample), "0" * 64))
    refused("wrong_decoded_extent", lambda: reader.complete_owner(
        A, sample_zip, len(sample) - 1, A.identity(sample)["sha256"]))
    refused("float_extent", lambda: reader.complete_owner(
        A, sample_zip, float(len(sample)), A.identity(sample)["sha256"]))
    refused("boolean_extent", lambda: reader.complete_owner(
        A, empty_zip, False, A.identity(empty)["sha256"]))
    refused("over_original_Owner_bound", lambda: reader.complete_owner(
        A, sample_zip, reader.MAX_OWNER + 1, A.identity(sample)["sha256"]))
    A.need(len(controls) == 17 and sum(row["expected_rejection"] for row in controls) == 15,
           "two synthetic format positives and fifteen exact format refusals")
    return dict(schema="heptatorch.i64-divrem.stopped-readback.synthetic-format-controls.v1",
                status="PASS_SYNTHETIC_FORMAT_CONTROLS_ONLY", controls=controls,
                total=17, positive=2, negative=15, actual_native_executed=False,
                actual_Torch_executed=False, actual_Owner_observed=False,
                native_output_replayed=False, qualification=False)
