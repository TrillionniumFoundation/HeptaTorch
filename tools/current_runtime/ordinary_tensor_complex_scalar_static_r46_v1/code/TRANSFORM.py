"""Add the complex scalar protocol; reuse the existing shared warning helper."""
ANCHOR = "    def __int__(self):\n        with self._session._gate:\n            if self.numel() != 1:\n                raise ValueError(\"only one element tensors can be converted to Python scalars\")\n            value = self.item()\n            if isinstance(value, complex):\n                # Complex tensors use checked int64 conversion in the native API.\n                if (value.imag != 0 or not math.isfinite(value.real)\n                        or not -(1 << 63) <= value.real < (1 << 63)):\n                    raise RuntimeError(\"value cannot be converted to type int64_t without overflow\")\n                return int(value.real)\n            # Floating tensors use Python's unbounded integer conversion.\n            return int(value)\n"
METHOD = "    def __complex__(self):\n        from ._grad_mode import is_grad_enabled\n        with self._session._gate:\n            metadata = self.metadata()\n            if metadata.requires_grad and is_grad_enabled():\n                _warn_scalar_requires_grad_once()\n            if metadata.numel != 1:\n                raise ValueError(\"only one element tensors can be converted to Python scalars\")\n            return complex(self.item())\n"
def transform(raw):
    a=ANCHOR.encode();m=METHOD.encode()
    if raw.count(a)!=1 or b"    def __complex__(" in raw or raw.count(b"def _warn_scalar_requires_grad_once():")!=1:
        raise ValueError("exact composed scalar parent and shared warning helper required")
    return raw.replace(a,a+b"\n"+m,1)
def inverse(raw):
    a=ANCHOR.encode();m=METHOD.encode();joined=a+b"\n"+m
    if raw.count(joined)!=1 or raw.count(b"    def __complex__(")!=1:
        raise ValueError("exact added complex scalar slot required")
    return raw.replace(joined,a,1)
