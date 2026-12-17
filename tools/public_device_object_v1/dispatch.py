"""Public Python argument transport; all device semantics are actual HIA calls.

The two overloads and their ordinary argument/error dispatch come from the full
frozen PythonArgParser sources. No device names, enumerators, property results,
parser decision table or observed-reference lookup is kept in this module.
"""
import sys
import traceback
import warnings

U64 = (1 << 64) - 1
_MKLDNN_WARNED = False
_NOTICE = ("'mkldnn' is no longer used as device type. So torch.device('mkldnn') will be "
           "deprecated and removed in the future. Please use other valid device types instead.")


def need(ok, message):
    if not ok:
        raise RuntimeError(message)


def value(native, selector, a, b=0, c=0):
    result = native(selector, a, b, c)
    need(type(result) is int and 0 <= result <= U64, "exact native device result")
    return result


def plain(word):
    need(word >> 32 == 0, "unexpected HIA device status")
    return word


def text(native, descriptor, style=2):
    operation = 5 if style == 0 else 6 if style == 1 else 7
    length = plain(value(native, 4, descriptor, operation))
    need(0 < length <= 128, "complete native device text length")
    result = bytes(plain(value(native, 5, descriptor, style, offset))
                   for offset in range(length))
    return result.decode("ascii")


def _runtime(message):
    # C10 exception translation passes c_str() to PyErr_SetString. In particular,
    # embedded NUL truncates an error string, although the parser saw every byte.
    raw = message if type(message) is bytes else message.encode("utf-8")
    raise RuntimeError(raw.split(b"\0", 1)[0].decode("utf-8"))


def _raw_string(native, argument):
    return native.adapter.string_bytes(argument)


def _registered_names(native):
    count = plain(value(native, 7, 0, 0))
    need(0 < count <= 256, "complete native parser registration count")
    names = []
    for position in range(count):
        kind = plain(value(native, 7, 1, position))
        descriptor = plain(value(native, 2, kind, 0, 2))
        names.append(text(native, descriptor))
    need(len(set(names)) == count, "complete unique native parser names")
    return ", ".join(names)


def _error(native, result, raw):
    status, payload = result >> 32, result & ((1 << 32) - 1)
    need(status and payload == 0, "complete packed native device error")
    if status == 2:
        _runtime("Device string must not be empty")
    if status == 3:
        _runtime(b"Invalid device string: '" + raw + b"'")
    if status == 4:
        digits = raw.split(b":", 1)[1]
        _runtime(b"Could not parse device index '" + digits +
                 b"' in device string '" + raw + b"'")
    if status == 5:
        name = raw.split(b":", 1)[0]
        _runtime(b"Expected one of " + _registered_names(native).encode("ascii") +
                 b" device type at start of device string: " + name)
    if status == 6:
        _runtime(b"type (string) must not include an index because index "
                 b"was passed explicitly: " + raw)
    if status == 7:
        _runtime("Device index must not be negative")
    raise RuntimeError("unexpected HIA device constructor status " + str(status))


def _parse(native, argument):
    raw = _raw_string(native, argument)
    state = 0
    for byte in raw:
        state = value(native, 0, state, byte)
    result = value(native, 1, state)
    if result >> 32:
        _error(native, result, raw)
    return result, raw


def _long(argument):
    # PyLong_AsLongLongAndOverflow accepts int subclasses without invoking
    # their overridden __int__. int.__index__ makes that same integer payload.
    result = int.__index__(argument)
    if not -(1 << 63) <= result < 1 << 63:
        raise ValueError("Overflow when unpacking long long")
    return result


def _matched(native, kind, argument):
    actual = native.adapter.scalar_kind(argument)
    if kind == "device":
        return actual in (1, 2, 3, 4)
    if kind == "str":
        return actual in (1, 2)
    return actual == 3


def _signature(native, args, kwargs, second, raising=False):
    names = ("type", "index") if second else ("device",)
    kinds = ("str", "int") if second else ("device",)
    if len(args) > len(names):
        if raising:
            if second:
                raise TypeError("device() takes from 1 to 2 positional arguments but " +
                                str(len(args)) + " were given")
            raise TypeError("device() takes 1 positional argument but " +
                            str(len(args)) + (" was given" if len(args) == 1 else " were given"))
        return None
    remaining, parsed = len(kwargs), []
    for position, (name, kind) in enumerate(zip(names, kinds)):
        keyword = position >= len(args)
        missing = keyword and name not in kwargs
        argument = kwargs.get(name) if keyword else args[position]
        optional = second and position == 1
        if optional and (missing or argument is None):
            parsed.append(None)
        elif missing:
            if raising:
                # Preserve the original formatter's singular-count suffix.
                raise TypeError('device() missing 1 required positional arguments: "' + name + '"')
            return None
        elif _matched(native, kind, argument):
            parsed.append(argument)
        else:
            if raising:
                expected = "torch.device" if kind == "device" else kind
                prefix = "device(): argument '" + name + "'"
                if not keyword:
                    prefix += " (position " + str(position + 1) + ")"
                raise TypeError(prefix + " must be " + expected + ", not " +
                                native.adapter.typename(argument))
            return None
        if keyword and not missing:
            remaining -= 1
    if remaining:
        if not raising:
            return None
        for key in kwargs:
            if not isinstance(key, (str, bytes)):
                raise TypeError("keywords must be strings")
            if key not in names:
                raise TypeError("device() got an unexpected keyword argument '" +
                                _raw_string(native, key).decode("utf-8") + "'")
            if names.index(key) < len(args):
                raise TypeError("device() got multiple values for argument '" +
                                _raw_string(native, key).decode("utf-8") + "'")
        raise TypeError("invalid keyword arguments")
    return parsed


def _argument_description(native, args, kwargs):
    # The original formatter trims the final delimiter only if positional
    # arguments exist. Its one-key kwargs-only spelling is retained exactly.
    pieces = [native.adapter.typename(argument) for argument in args]
    pieces += [str(key) + "=" + native.adapter.typename(argument)
               for key, argument in kwargs.items()]
    body = "".join(piece + ", " for piece in pieces)
    if args:
        body = body[:-2]
    return "(" + body + ")"


def _annotated(native, args, kwargs, name):
    argument = args[0] if args else kwargs[name]
    typename = native.adapter.typename(argument)
    matching = typename == "torch.device"
    detail = typename
    if isinstance(argument, (tuple, list)):
        inner = ", ".join(native.adapter.typename(item) for item in argument)
        if isinstance(argument, tuple):
            inner += "," if len(argument) == 1 else ""
            detail += " of (" + inner + ")"
        else:
            detail += " of [" + inner + "]"
    if not args:
        detail = name + "=" + detail
    if not matching:
        detail = "!" + detail + "!"
    return "(" + detail + (", " if not args else "") + ")"


def _invalid(native, args, kwargs):
    total = len(args) + len(kwargs)
    if total == 2:
        _signature(native, args, kwargs, True, True)
    message = ("device() received an invalid combination of arguments - got " +
               _argument_description(native, args, kwargs) + ", but expected one of:\n" +
               " * (torch.device device)\n")
    if total == 1:
        if kwargs and "device" not in kwargs:
            message += ("      didn't match because some of the keywords were incorrect: " +
                        ", ".join(str(key) for key in kwargs) + "\n")
        else:
            message += ("      didn't match because some of the arguments have invalid types: " +
                        _annotated(native, args, kwargs, "device") + "\n")
    message += " * (str type, int index = -1)\n"
    raise TypeError(message)


def _constructor(native, args, kwargs, pending):
    first = _signature(native, args, kwargs, False)
    second = None if first is not None else _signature(native, args, kwargs, True)
    if first is None and second is None:
        _invalid(native, args, kwargs)
    if first is not None:
        argument = first[0]
        category = native.adapter.scalar_kind(argument)
        if category == 4:
            return native.adapter.descriptor(argument)
        if category == 3:
            index = _long(argument)
            # The original negative-index check precedes accelerator lookup.
            # Its numerical decision comes from the real HIA from_parts call.
            first_type = plain(value(native, 7, 1, 0))
            checked = value(native, 2, first_type, index & U64, 1)
            if checked >> 32:
                _error(native, checked, b"")
            accelerator = native.default_accelerator()
            if accelerator is None:
                _runtime("Cannot access accelerator device when none is available.")
            descriptor = value(native, 2, accelerator, index & U64, 1)
            if descriptor >> 32:
                _error(native, descriptor, b"")
            return descriptor
        descriptor, raw = _parse(native, argument)
        _mark_notice(native, descriptor, pending)
        return descriptor
    argument, index = second
    descriptor, raw = _parse(native, argument)
    # Native parse warnings occur before explicit-index/overflow errors. Mark
    # their process-once event now; emit through the enclosing finally block.
    _mark_notice(native, descriptor, pending)
    present = plain(value(native, 4, descriptor, 2))
    need(present in (0, 1), "native has-index boolean")
    if present:
        result = value(native, 3, descriptor, 0, 0)
        _error(native, result, raw)
    integer = 0 if index is None else _long(index)
    result = value(native, 3, descriptor, integer & U64, int(index is not None))
    if result >> 32:
        _error(native, result, raw)
    return result


def _mark_notice(native, descriptor, pending):
    global _MKLDNN_WARNED
    notice = plain(value(native, 4, descriptor, 8))
    need(notice in (0, 1), "native warning-source kind")
    if notice and not _MKLDNN_WARNED:
        _MKLDNN_WARNED = True
        pending[0] = True


def construct(native, args, kwargs):
    need(type(args) is tuple and (kwargs is None or type(kwargs) is dict),
         "complete CPython construction arguments")
    kwargs = {} if kwargs is None else kwargs
    pending = [False]
    try:
        return _constructor(native, args, kwargs, pending)
    finally:
        if pending[0]:
            if sys.exception() is None:
                warnings.warn(_NOTICE, UserWarning, stacklevel=2)
            else:
                # The original warning handler prints a warning-as-error while
                # unwinding, then restores the original constructor exception.
                try:
                    warnings.warn(_NOTICE, UserWarning, stacklevel=2)
                except BaseException as warning_error:
                    traceback.print_exception(warning_error)
