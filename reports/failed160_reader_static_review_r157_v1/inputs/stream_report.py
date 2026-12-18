"""Bounded per-case decoding of a fixed aggregate JSON object.

The exact codec supplies the unchanged integer/TokenDecimal parser and encoder.
Only the top-level results array is represented lazily. Every element is parsed
once while its complete range is indexed, and parsed again whenever consumed.
The caller still compares the whole canonical encoding against every raw byte.
No source, native observer, process, Torch module, or external input is executed.
"""
import json


def need(condition, label):
    if not condition:
        raise ValueError(label)


class Results(list):
    """Read-only list interface backed by complete original JSON element spans."""
    def __init__(self, text, spans, decoder):
        list.__init__(self)
        self._text = text
        self._spans = tuple(spans)
        self._decoder = decoder

    def __len__(self):
        return len(self._spans)

    def __bool__(self):
        return bool(self._spans)

    def __iter__(self):
        for start, end in self._spans:
            value, actual_end = self._decoder.raw_decode(self._text, start)
            need(actual_end == end, "complete original case span consumed")
            yield value

    def __getitem__(self, key):
        if type(key) is not int:
            raise TypeError("case access requires one integer index")
        start, end = self._spans[key]
        value, actual_end = self._decoder.raw_decode(self._text, start)
        need(actual_end == end, "complete original indexed case span consumed")
        return value

    def _readonly(self, *args, **kwargs):
        raise TypeError("original case array is read-only")

    __setitem__ = __delitem__ = __iadd__ = __imul__ = _readonly
    append = clear = extend = insert = pop = remove = reverse = sort = _readonly


def parse_report(raw, codec):
    need(type(raw) is bytes and len(raw) <= 128 * 1024 * 1024, "bounded complete JSON bytes")
    need(raw.isascii(), "original pretty JSON has only ASCII bytes")
    text = raw.decode("ascii")
    decoder = json.JSONDecoder(object_pairs_hook=codec._object_pairs, parse_int=int,
        parse_float=codec.TokenDecimal, parse_constant=codec._nonfinite)
    position, size = 0, len(text)

    def whitespace(at):
        while at < size and text[at] in " \t\r\n":
            at += 1
        return at

    def token(at, expected):
        at = whitespace(at)
        need(at < size and text[at] == expected, "original JSON structural delimiter " + expected)
        return at + 1

    position = token(position, "{")
    fields = {}
    spans = None
    position = whitespace(position)
    need(position < size and text[position] != "}", "nonempty original report object")
    while True:
        position = whitespace(position)
        key, position = decoder.raw_decode(text, position)
        need(type(key) is str and key not in fields, "unique original top-level JSON string key")
        position = token(position, ":")
        position = whitespace(position)
        if key == "results":
            position = token(position, "[")
            spans = []
            position = whitespace(position)
            if position < size and text[position] != "]":
                while True:
                    start = whitespace(position)
                    value, position = decoder.raw_decode(text, start)
                    need(type(value) is dict, "complete original case object")
                    spans.append((start, position))
                    need(len(spans) <= 160, "bounded original160 case array")
                    del value
                    position = whitespace(position)
                    need(position < size, "case array has closing delimiter")
                    if text[position] == "]":
                        break
                    position = token(position, ",")
                    position = whitespace(position)
                    need(position < size and text[position] != "]", "no trailing array comma")
            position = token(position, "]")
            need(len(spans) == 160, "complete original160 case array")
            fields[key] = Results(text, spans, decoder)
        else:
            fields[key], position = decoder.raw_decode(text, position)
        position = whitespace(position)
        need(position < size, "top-level object has closing delimiter")
        if text[position] == "}":
            position += 1
            break
        position = token(position, ",")
        position = whitespace(position)
        need(position < size and text[position] != "}", "no trailing object comma")
    need(spans is not None and "results" in fields, "one original complete results array")
    need(whitespace(position) == size, "complete original JSON EOF and no second value")
    return fields
