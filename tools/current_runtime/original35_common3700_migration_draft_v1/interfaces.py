"""Source-only interface draft. It does not admit a runtime or execute an observer.

The existing complete profile/build readers remain authoritative. These types
describe their boundary; the only helper checks recorded inventory structure.
No file, process, reference installation or compatibility gate is modified.
"""
from pathlib import Path
import re
from typing import Callable, Mapping, Protocol, Sequence

Bind = Callable[[Path, str | None], bytes]
SourceInverse = Callable[[bytes, Bind], tuple[bytes, Mapping[str, object]]]


class CompletePairAdapter(Protocol):
    def admit_pair(
        self,
        first: Path,
        second: Path,
        source_inverse: SourceInverse,
        *,
        expected_build_sha256: tuple[str, str],
        bind: Bind | None = None,
    ) -> tuple[Mapping[str, object], Mapping[str, object]]:
        """Preserve the existing signature and return real unmodified receipts.

        An implementation must retain the complete original reader, whole
        source inverse, actual producer/partition proofs, both cold product
        byte/mode checks, all tool/process streams and sampled resource gates.
        No implementation or numeric qualification is supplied by this draft.
        """
        ...


FIXED_PRODUCTS = (
    "runtime.hepta",
    "manifest.json",
    "heptatorch",
    "link.request.bin",
    "link.stderr",
    "toolchain/stack-module-compiler",
    "toolchain/stack-linker-session",
)


def required_product_names(unit_names: Sequence[str]) -> tuple[str, ...]:
    """Exact role-based inventory shape; each current unit is independently bound."""
    names = tuple(unit_names)
    if not names or len(names) != len(set(names)):
        raise ValueError("nonempty unique actual partition units required")
    if not all(isinstance(n, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", n)
               for n in names):
        raise ValueError("ordinary explicit module names required")
    products = list(FIXED_PRODUCTS)
    products.extend(n + suffix for n in names
                    for suffix in (".hepta", ".o", ".stderr"))
    if len(products) != len(set(products)):
        raise ValueError("product roles collide")
    return tuple(sorted(products))


def describe_recorded_inventory(
    unit_names: Sequence[str],
    first: Mapping[str, Mapping[str, object]],
    second: Mapping[str, Mapping[str, object]],
) -> dict[str, object]:
    """Compare complete recorded inventories without claiming physical admission."""
    expected = required_product_names(unit_names)
    if tuple(sorted(first)) != expected or tuple(sorted(second)) != expected:
        raise ValueError("each complete current inventory must contain all3U+7 roles")
    for name in expected:
        a, b = first[name], second[name]
        if set(a) != {"bytes", "sha256", "mode"} or set(b) != set(a):
            raise ValueError("complete byte/hash/mode records required")
        if type(a["bytes"]) is not int or a["bytes"] < 0:
            raise ValueError("nonnegative complete byte length required")
        if type(a["mode"]) is not int or not 0 <= a["mode"] <= 0o777:
            raise ValueError("explicit ordinary permission mode required")
        digest = a["sha256"]
        if (not isinstance(digest, str) or len(digest) != 64
                or any(c not in "0123456789abcdef" for c in digest)):
            raise ValueError("complete SHA256 required")
        if dict(a) != dict(b):
            raise ValueError("both complete recorded product entries differ")
    return {
        "status": "RECORDED_INVENTORY_STRUCTURE_ONLY",
        "units": len(unit_names),
        "products_per_build": len(expected),
        "recorded_entries_equal": True,
        "physical_files_reread": False,
        "current_source_inverse_executed": False,
        "native_executed": False,
        "original35_qualified": False,
        "original14_qualified": False,
    }
