"""Add only the integral scalar protocol to an otherwise unchanged client."""
ANCHOR = "    def item(self):\n        with self._session._gate:\n            count = self.numel()\n            if count != 1:\n                raise RuntimeError(f\"a Tensor with {count} elements cannot be converted to Scalar\")\n            meta, raw = self._values()\n            values = struct.unpack(\"<\" + meta.dtype.format, raw)\n            return complex(*values) if meta.dtype in (complex64, complex128) else values[0]\n"
METHOD = "    def __int__(self):\n        with self._session._gate:\n            if self.numel() != 1:\n                raise ValueError(\"only one element tensors can be converted to Python scalars\")\n            value = self.item()\n            if isinstance(value, complex):\n                # Complex tensors use checked int64 conversion in the native API.\n                if (value.imag != 0 or not math.isfinite(value.real)\n                        or not -(1 << 63) <= value.real < (1 << 63)):\n                    raise RuntimeError(\"value cannot be converted to type int64_t without overflow\")\n                return int(value.real)\n            # Floating tensors use Python's unbounded integer conversion.\n            return int(value)\n"
def transform(raw):
    a=ANCHOR.encode();m=METHOD.encode()
    if raw.count(a)!=1 or b"    def __int__(" in raw:
        raise ValueError("exact original item method and absent integer slot required")
    return raw.replace(a,a+b"\n"+m,1)
def inverse(raw):
    a=ANCHOR.encode();m=METHOD.encode();joined=a+b"\n"+m
    if raw.count(joined)!=1 or raw.count(b"    def __int__(")!=1:
        raise ValueError("exact added integral slot required")
    return raw.replace(joined,a,1)
