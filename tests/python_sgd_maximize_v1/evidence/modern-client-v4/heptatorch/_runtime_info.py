"""Versioned native feature discovery; no Tensor computation occurs here."""

from ._native import NativeError, ProtocolError, encode_packet

CAPABILITY_COMMAND = 61000
CAPABILITY_MAGIC = 0x48544331
FEATURES = {
    "owned_gradient_results": 1 << 0,
    "f64_sgd_scalar64": 1 << 1,
    "f32_selection_views": 1 << 2,
    "f32_expand_views": 1 << 3,
    "f32_sgd_fused": 1 << 4,
    "f64_selection_views": 1 << 5,
    "memory_formats": 1 << 6,
    "log_softmax_axis_backward": 1 << 7,
    "native_grad_mode": 1 << 8,
    "resize_inplace": 1 << 9,
    "gradient_layout_warnings": 1 << 10,
    "f32_partition_groups": 1 << 11,
    "f64_partition_groups": 1 << 12,
}


def query(native):
    """Read a v1 feature word, or identify the legacy unadvertised protocol."""
    with native._lock:
        if native.closed:
            raise ProtocolError("native session has been released")
        if native._runtime_capability_cache is not None:
            return dict(native._runtime_capability_cache)
        try:
            # Discovery is a read-only wire request. It must precede any
            # no_grad synchronization, whose historical opcode has another
            # meaning on some unadvertised runtime images.
            row, = native.exchange(encode_packet([(CAPABILITY_COMMAND, 1)]),
                                   expected_opcodes=(CAPABILITY_COMMAND,))
        except NativeError as error:
            if error.status != 4:
                raise
            result = {"protocol_version": 0, "feature_bits": None, "advertised": False,
                      **{name: None for name in FEATURES}}
        else:
            if row.payload or row.value >> 32 != CAPABILITY_MAGIC:
                raise ProtocolError("invalid native capability response")
            bits = row.value & 0xffffffff
            result = {"protocol_version": 1, "feature_bits": bits, "advertised": True,
                      **{name: bool(bits & flag) for name, flag in FEATURES.items()}}
        native._runtime_capability_cache = result
        return dict(result)
