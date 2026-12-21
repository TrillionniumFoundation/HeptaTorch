"""Pinned state-dictionary mapping with native copy/cast and native60202 rebinding."""
from collections.abc import Iterable, Mapping
from contextlib import ExitStack
from copy import deepcopy
import struct

from heptatorch.tensors import Tensor
from .options import f32word, f64word
from .state import _StateEntry, raw_state


def _tensors(value, found=None, seen=None):
    found = {} if found is None else found
    seen = set() if seen is None else seen
    if id(value) in seen:
        return found
    seen.add(id(value))
    if isinstance(value, Tensor):
        found[id(value)] = value
    elif isinstance(value, Mapping):
        for key, item in value.items():
            _tensors(key, found, seen)
            _tensors(item, found, seen)
    elif isinstance(value, (tuple, list, set, frozenset)):
        for item in value:
            _tensors(item, found, seen)
    return found


class _StateLoading:
    def _cast_native_locked(self, value, code, created, *, force_copy=False):
        origin = value._runtime
        fact = origin._metadata_locked(value)
        if origin is self._runtime and fact["dtype_code"] == code and not force_copy:
            return value
        if fact["requires_grad"]:
            raise ValueError("import conversion is explicitly no-grad; differentiable state remains outside 60202")
        stage = None
        primary = None
        try:
            if origin is self._runtime:
                source = value
            else:
                stage = self._runtime._allocate_stage_locked(fact["shape"], fact["dtype_code"])
                self._runtime._copy_state(stage, value, no_grad=True)
                source = stage
            # Original60018 produces the new typed Tensor; no Python tensor arithmetic.
            ref = self._runtime._wire.reference
            records = self._runtime._exchange_locked([
                (19, source._handle), (60018, 1, 1, ref(1), code, 1), (41, ref(1))
            ])
            if records[2]["value"] != 1 or records[2]["payload"]:
                self._backend.protocol_failure("load cast releases its one temporary detach capability")
            result = self._runtime._adopt_locked(records[1])
            created.append(result)
            after = self._runtime._metadata_locked(result)
            if (after["dtype_code"] != code or after["shape"] != fact["shape"]
                    or after["requires_grad"] or not after["is_leaf"] or after["version"] != 0):
                self._backend.protocol_failure("load cast creates exact typed no-grad state at Version0")
            if origin._metadata_locked(value) != fact:
                origin._postcondition(False, "load conversion source metadata unchanged",
                                      stage="optimizer-load-source-stability", committed=False)
            return result
        except BaseException as error:
            primary = error
            raise
        finally:
            if stage is not None:
                try:
                    stage.close()
                except BaseException as secondary:
                    if primary is not None:
                        self._note(primary, "optimizer load staging release", secondary)
                    else:
                        raise

    def _cast_state_value_locked(self, parameter, value, created, key=None):
        value = raw_state(value)
        if isinstance(value, Tensor):
            # Pinned noncapturable/nonfused step preserves dtype. Every other
            # Tensor field follows the exact destination parameter dtype.
            group_index, occurrence = self._locations[parameter]
            parameter_dtype = self._members[group_index][occurrence][3]
            code = (value._runtime._metadata_locked(value)["dtype_code"]
                    if key == "step" else parameter_dtype)
            return self._cast_native_locked(value, code, created)
        if isinstance(value, dict):
            return {name: self._cast_state_value_locked(parameter, item, created, name)
                    for name, item in value.items()}
        if isinstance(value, tuple):
            return tuple(self._cast_state_value_locked(parameter, item, created) for item in value)
        if isinstance(value, list):
            return [self._cast_state_value_locked(parameter, item, created) for item in value]
        if isinstance(value, set):
            return {self._cast_state_value_locked(parameter, item, created) for item in value}
        if isinstance(value, frozenset):
            return frozenset(self._cast_state_value_locked(parameter, item, created) for item in value)
        # Retain arbitrary metadata values. Strings/bytes are atoms, never a
        # source for numerical values or an iterable converted into a Tensor.
        return value

    def _loaded_defaults(self, groups):
        for group in groups:
            if self._algorithm == 0:
                defaults = dict(nesterov=False, maximize=False, foreach=None,
                                differentiable=False, fused=False)
            else:
                defaults = dict(amsgrad=False, maximize=False, foreach=None,
                                capturable=False, differentiable=False, fused=None,
                                decoupled_weight_decay=True)
            for key, value in defaults.items():
                group.setdefault(key, value)
            if self._algorithm == 2:
                group["decoupled_weight_decay"] = True

    def _convert_loaded_steps_locked(self, created):
        if self._algorithm != 2:
            return
        for group in self.param_groups:
            for parameter in group["params"]:
                entry = self._state.get(parameter, ())
                if len(entry) and not isinstance(entry["step"], Tensor):
                    # This is scalar literal encoding, not host tensor math.
                    code = self._backend.default_scalar_dtype_locked()
                    number = float(entry["step"])
                    raw = (struct.pack("<I", f32word(number)) if code == 0
                           else struct.pack("<Q", f64word(number)))
                    value = self._runtime._from_bytes_locked(raw, (), code, False)
                    created.append(value)
                    entry["step"] = value

    def load_state_dict(self, state_dict):
        if self._busy:
            raise RuntimeError("load_state_dict inside an active step is outside this profile")
        if not isinstance(state_dict, Mapping):
            raise TypeError("optimizer state_dict must be a mapping")
        source = dict(state_dict)
        saved_input = source["param_groups"]
        if not isinstance(saved_input, (tuple, list)):
            raise TypeError("loaded param_groups must be an ordered sequence")
        if not isinstance(source["state"], Mapping):
            raise TypeError("loaded state must be a mapping")
        tensors = _tensors(source)
        owners = {id(self._runtime): self._runtime}
        for value in tensors.values():
            owners[id(value._runtime)] = value._runtime
        created, installed, primary = [], False, None
        # Lock every source Owner before the destination. Ordered RLocks match
        # Module.copy_ and prevent inverse cross-Owner lock acquisition.
        with ExitStack() as locks:
            for identity in sorted(owners):
                locks.enter_context(owners[identity]._lock)
            self._membership_locked()
            if self._busy:
                raise RuntimeError("load_state_dict inside an active step is outside this profile")
            for owner in owners.values():
                owner._check_open()
            try:
                if len(saved_input) != len(self.param_groups):
                    raise ValueError("loaded state dict has a different number of parameter groups")
                if any(len(saved["params"]) != len(current["params"])
                       for saved, current in zip(saved_input, self.param_groups)):
                    raise ValueError("loaded state dict group size differs")
                # Tensor-bearing group metadata is copied through native60018;
                # ordinary Python metadata follows deepcopy with identity memo.
                memo = {}
                for value in _tensors(saved_input).values():
                    code = value._runtime._metadata_locked(value)["dtype_code"]
                    memo[id(value)] = self._cast_native_locked(value, code, created, force_copy=True)
                saved = deepcopy(saved_input, memo)
                id_map = dict(zip(
                    (identifier for group in saved for identifier in group["params"]),
                    (parameter for group in self.param_groups for parameter in group["params"]),
                    strict=True,
                ))
                state = {}
                for key, value in source["state"].items():
                    if key in id_map:
                        parameter = id_map[key]
                        state[parameter] = self._cast_state_value_locked(parameter, value, created)
                    else:
                        state[key] = value
                groups = []
                for current, replacement in zip(self.param_groups, saved, strict=True):
                    replacement["params"] = current["params"]
                    if "param_names" in current and "param_names" not in replacement:
                        replacement["param_names"] = current["param_names"]
                    groups.append(replacement)
                self._loaded_defaults(groups)
                self._replace_all_state(state, groups)
                installed = True
                # Match __setstate__ progression: new state/groups are visible
                # before conversion of individual non-Tensor Adam step fields.
                self._convert_loaded_steps_locked(created)
                return None
            except BaseException as error:
                primary = error
                raise
            finally:
                if not installed:
                    for value in reversed(created):
                        if value._closed or value._runtime._broken:
                            continue
                        try:
                            value.close()
                        except BaseException as secondary:
                            if primary is not None:
                                self._note(primary, "failed load native temporary release", secondary)
                            else:
                                raise
