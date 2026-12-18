"""Exact JSON data codec with original decimal number tokens.

parse(raw) uses Python int for integer tokens and TokenDecimal for decimal or
exponent tokens. Duplicate object keys and nonfinite constants are rejected.

encode(value, pretty=False) returns ASCII bytes without a trailing newline.
Compact layout matches json.dumps(..., ensure_ascii=True, sort_keys=True,
separators=(",", ":"), allow_nan=False). Pretty layout matches indent=2.
Decimal tokens retain their original spelling. No float value or float key is
accepted, and a plain Decimal without an original token is rejected.

Integer spelling follows Python int/json.dumps: for example, JSON integer -0
becomes 0. Decimal -0.0 and exponent spellings remain exact. Arithmetic on a
TokenDecimal may return a plain Decimal; encode refuses to invent its token.
"""
from decimal import Decimal, InvalidOperation
import json
from json.encoder import encode_basestring_ascii
import re

__all__ = ["TokenDecimal", "parse", "encode"]

_NUMBER = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?\Z")


def _decimal_token(token):
    if type(token) is not str:
        raise TypeError("a decimal JSON token must be a string")
    if _NUMBER.fullmatch(token) is None or not any(c in token for c in ".eE"):
        raise ValueError("expected one complete decimal or exponent JSON token")
    return token


class TokenDecimal(Decimal):
    """An immutable Decimal whose token records the original JSON spelling."""

    __slots__ = ("_json_token",)

    def __new__(cls, token):
        token = _decimal_token(token)
        try:
            result = Decimal.__new__(cls, token)
        except InvalidOperation as error:
            raise ValueError("decimal token is not representable by Decimal") from error
        if not Decimal.is_finite(result):
            raise ValueError("nonfinite decimal JSON token")
        object.__setattr__(result, "_json_token", token)
        return result

    @property
    def token(self):
        return self._json_token

    def __setattr__(self, name, value):
        raise AttributeError("TokenDecimal and its original token are immutable")

    def __delattr__(self, name):
        raise AttributeError("TokenDecimal and its original token are immutable")

    def __copy__(self):
        return self

    def __deepcopy__(self, memo):
        memo[id(self)] = self
        return self


def _object_pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate JSON object key: " + repr(key))
        result[key] = value
    return result


def _nonfinite(token):
    raise ValueError("nonfinite JSON constant: " + token)


def parse(raw):
    """Parse JSON bytes/text without converting a numeric token through float."""
    return json.loads(
        raw,
        object_pairs_hook=_object_pairs,
        parse_int=int,
        parse_float=TokenDecimal,
        parse_constant=_nonfinite,
    )


def _token_text(value):
    if type(value) is not TokenDecimal:
        raise TypeError("Decimal values require an original TokenDecimal token")
    token = _decimal_token(value.token)
    # Check the complete decimal coefficient, exponent and sign, including zero.
    if Decimal(token).as_tuple() != Decimal.as_tuple(value):
        raise ValueError("decimal value no longer matches its original JSON token")
    return token


def _key_text(key):
    if isinstance(key, str):
        return encode_basestring_ascii(key)
    if key is True:
        return '"true"'
    if key is False:
        return '"false"'
    if key is None:
        return '"null"'
    if isinstance(key, int):
        return encode_basestring_ascii(int.__repr__(key))
    if isinstance(key, float):
        raise TypeError("float keys have no original JSON token")
    raise TypeError("JSON object keys must be str, int, bool or None")


def encode(value, pretty=False):
    """Return sorted, ensure_ascii=True JSON bytes, without a trailing newline."""
    if type(pretty) is not bool:
        raise TypeError("pretty must be a bool")
    active = set()
    colon = ": " if pretty else ":"

    def emit(item, level):
        if isinstance(item, str):
            yield encode_basestring_ascii(item)
        elif item is None:
            yield "null"
        elif item is True:
            yield "true"
        elif item is False:
            yield "false"
        elif isinstance(item, int):
            yield int.__repr__(item)
        elif isinstance(item, float):
            raise TypeError("float values have no original JSON token")
        elif isinstance(item, Decimal):
            yield _token_text(item)
        elif isinstance(item, (list, tuple)):
            if not item:
                yield "[]"
                return
            marker = id(item)
            if marker in active:
                raise ValueError("Circular reference detected")
            active.add(marker)
            try:
                yield "["
                child_indent = "  " * (level + 1)
                for index, child in enumerate(item):
                    if index:
                        yield ","
                    if pretty:
                        yield "\n" + child_indent
                    yield from emit(child, level + 1)
                if pretty:
                    yield "\n" + "  " * level
                yield "]"
            finally:
                active.remove(marker)
        elif isinstance(item, dict):
            if not item:
                yield "{}"
                return
            marker = id(item)
            if marker in active:
                raise ValueError("Circular reference detected")
            active.add(marker)
            try:
                # Sorting original keys before coercion matches json.dumps.
                # As in json.dumps, incomparable mixed key types raise TypeError.
                for key in item:
                    _key_text(key)
                items = sorted(item.items())
                yield "{"
                child_indent = "  " * (level + 1)
                for index, (key, child) in enumerate(items):
                    if index:
                        yield ","
                    if pretty:
                        yield "\n" + child_indent
                    yield _key_text(key)
                    yield colon
                    yield from emit(child, level + 1)
                if pretty:
                    yield "\n" + "  " * level
                yield "}"
            finally:
                active.remove(marker)
        else:
            raise TypeError("unsupported JSON value type: " + type(item).__name__)

    return "".join(emit(value, 0)).encode("ascii")


def iterencode(value, pretty=False):
    """Yield the same exact sorted ASCII encoding as bounded byte fragments."""
    if type(pretty) is not bool:
        raise TypeError("pretty must be a bool")
    active = set()
    colon = ": " if pretty else ":"

    def emit(item, level):
        if isinstance(item, str):
            yield encode_basestring_ascii(item)
        elif item is None:
            yield "null"
        elif item is True:
            yield "true"
        elif item is False:
            yield "false"
        elif isinstance(item, int):
            yield int.__repr__(item)
        elif isinstance(item, float):
            raise TypeError("float values have no original JSON token")
        elif isinstance(item, Decimal):
            yield _token_text(item)
        elif isinstance(item, (list, tuple)):
            if not item:
                yield "[]"
                return
            marker = id(item)
            if marker in active:
                raise ValueError("Circular reference detected")
            active.add(marker)
            try:
                yield "["
                child_indent = "  " * (level + 1)
                for index, child in enumerate(item):
                    if index:
                        yield ","
                    if pretty:
                        yield "\n" + child_indent
                    yield from emit(child, level + 1)
                if pretty:
                    yield "\n" + "  " * level
                yield "]"
            finally:
                active.remove(marker)
        elif isinstance(item, dict):
            if not item:
                yield "{}"
                return
            marker = id(item)
            if marker in active:
                raise ValueError("Circular reference detected")
            active.add(marker)
            try:
                # Sorting original keys before coercion matches json.dumps.
                # As in json.dumps, incomparable mixed key types raise TypeError.
                for key in item:
                    _key_text(key)
                items = sorted(item.items())
                yield "{"
                child_indent = "  " * (level + 1)
                for index, (key, child) in enumerate(items):
                    if index:
                        yield ","
                    if pretty:
                        yield "\n" + child_indent
                    yield _key_text(key)
                    yield colon
                    yield from emit(child, level + 1)
                if pretty:
                    yield "\n" + "  " * level
                yield "}"
            finally:
                active.remove(marker)
        else:
            raise TypeError("unsupported JSON value type: " + type(item).__name__)

    for token in emit(value, 0):
        yield token.encode("ascii")
