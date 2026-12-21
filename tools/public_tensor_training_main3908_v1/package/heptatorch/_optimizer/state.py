"""Persistent writable state views with native import at mutation boundaries.

Known Tensor fields are bound by 60202. Incomplete user dictionaries remain
visible and are diagnosed when a gradient-bearing group uses them. Unknown
keys are retained verbatim. No read calls the configuration synchronizer.
"""
from collections.abc import MutableMapping

_MISSING = object()


class _StateEntry(MutableMapping):
    def __init__(self, optimizer, parameter, data):
        if not isinstance(data, dict):
            raise TypeError("state entry backing must be a dict")
        self._optimizer, self._parameter, self._data = optimizer, parameter, data

    def __getitem__(self, key):
        return self._data[key]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)

    def _replace(self, replacement):
        self._optimizer._replace_state_entry(self._parameter, self, replacement)

    def __setitem__(self, key, value):
        replacement = dict(self._data)
        replacement[key] = value
        self._replace(replacement)

    def __delitem__(self, key):
        replacement = dict(self._data)
        del replacement[key]
        self._replace(replacement)

    def clear(self):
        self._replace({})

    def update(self, *args, **kwargs):
        replacement = dict(self._data)
        replacement.update(*args, **kwargs)
        self._replace(replacement)

    def setdefault(self, key, default=None):
        if key in self._data:
            return self._data[key]
        self[key] = default
        return default

    def pop(self, key, default=_MISSING):
        if key not in self._data:
            if default is _MISSING:
                raise KeyError(key)
            return default
        value = self._data[key]
        del self[key]
        return value

    def popitem(self):
        replacement = dict(self._data)
        item = replacement.popitem()
        self._replace(replacement)
        return item

    def __ior__(self, other):
        self.update(other)
        return self

    def copy(self):
        return dict(self._data)

    def __repr__(self):
        return repr(self._data)


class _StateMap(MutableMapping):
    default_factory = dict

    def __init__(self, optimizer):
        self._optimizer, self._data = optimizer, {}

    def __getitem__(self, key):
        with self._optimizer._runtime._lock:
            if self._optimizer._state is self:
                self._optimizer._membership_locked()
            if key not in self._data:
                self._data[key] = _StateEntry(self._optimizer, key, {})
            return self._data[key]

    def __setitem__(self, key, value):
        if self._optimizer._state is self:
            self._optimizer._replace_state_value(key, value)
        else:
            self._install(key, value)

    def __delitem__(self, key):
        if self._optimizer._state is self:
            self._optimizer._delete_state_value(key)
        else:
            del self._data[key]

    def __iter__(self):
        return iter(self._data)

    def __len__(self):
        return len(self._data)

    def __contains__(self, key):
        return key in self._data

    def get(self, key, default=None):
        # defaultdict.get does not invoke its factory.
        return self._data.get(key, default)

    def clear(self):
        if self._optimizer._state is self:
            self._optimizer._replace_all_state({}, None)
        else:
            self._data.clear()

    def _install(self, key, value):
        if isinstance(value, _StateEntry):
            value = value._data
        self._data[key] = (
            _StateEntry(self._optimizer, key, value) if isinstance(value, dict) else value
        )

    def _merge_native(self, parameter, fields):
        entry = self._data.get(parameter)
        if entry is None:
            entry = _StateEntry(self._optimizer, parameter, {})
            self._data[parameter] = entry
        if not isinstance(entry, _StateEntry):
            raise TypeError("native state refresh requires a dictionary entry")
        # Publication after acknowledged native mutation is not a second import.
        entry._data.update(fields)
        return entry

    def __repr__(self):
        return repr(self._data)


def raw_state(value):
    return value._data if isinstance(value, _StateEntry) else value
