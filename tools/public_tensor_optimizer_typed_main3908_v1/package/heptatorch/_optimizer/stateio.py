"""Native state import/configuration, preserving Python metadata and Owner rollback."""
from collections.abc import Mapping
import struct

from heptatorch.tensors import Tensor
from .protocol import Payload, packet, qwords
from .state import _StateEntry, _StateMap, raw_state


class _StateOperations:
    def _state_value(self, parameter, overrides=None):
        if overrides is not None and parameter in overrides:
            return raw_state(overrides[parameter])
        return raw_state(self._state._data.get(parameter, {}))

    def _compile_state_locked(self, parameter, data, options, *, strict=False):
        def deferred(error):
            if strict:
                raise error
            return dict(mask=0, handles=(0, 0, 0, 0), deferred=True,
                        reason=type(error).__name__ + ": " + str(error))
        if not isinstance(data, Mapping):
            return deferred(TypeError("optimizer state entry must be a mapping"))
        if not data:
            return dict(mask=0, handles=(0, 0, 0, 0), deferred=False, reason=None)
        if self._algorithm == 0:
            value = data.get("momentum_buffer")
            if value is None:
                return dict(mask=0, handles=(0, 0, 0, 0), deferred=False, reason=None)
            wanted = [(0, "momentum_buffer", value, False)]
        else:
            names = ["exp_avg", "exp_avg_sq"]
            if options["amsgrad"]:
                names.append("max_exp_avg_sq")
            names.append("step")
            for name in names:
                if name not in data:
                    return deferred(KeyError(name))
            wanted = [(1, "step", data["step"], True),
                      (2, "exp_avg", data["exp_avg"], False),
                      (3, "exp_avg_sq", data["exp_avg_sq"], False)]
            if options["amsgrad"]:
                wanted.append((4, "max_exp_avg_sq", data["max_exp_avg_sq"], False))
        group_index, occurrence = self._locations[parameter]
        _, parameter_incarnation, shape, parameter_dtype, parameter_width = self._members[group_index][occurrence]
        handles, incarnations, mask = [0, 0, 0, 0], set(), 0
        for field, name, value, scalar in wanted:
            if not isinstance(value, Tensor):
                return deferred(TypeError(name + " must be an actual native Tensor"))
            if value._runtime is not self._runtime:
                return deferred(ValueError(name + " requires this optimizer's exact Owner; use load_state_dict"))
            if value._closed:
                return deferred(ValueError(name + " has a closed public capability"))
            facts = self._runtime._metadata_locked(value)
            allowed_types = ((0, 4), (4, 8)) if scalar else ((parameter_dtype, parameter_width),)
            if (facts["dtype_code"], facts["dtype_width"]) not in allowed_types:
                return deferred(TypeError(name + " has the wrong parameter-directed or scalar-step dtype"))
            expected_shape = () if scalar else shape
            if facts["shape"] != expected_shape or facts["requires_grad"] != 0:
                return deferred(ValueError(name + " requires exact shape and no-grad"))
            incarnation = facts["incarnation"]
            if incarnation == parameter_incarnation or incarnation in incarnations:
                return deferred(ValueError(
                    "60202 requires distinct Tensor nodes for parameter and state fields"
                ))
            incarnations.add(incarnation)
            slot = 0 if self._algorithm == 0 else field - 1
            handles[slot] = value._handle
            mask |= 1 << field
        return dict(mask=mask, handles=tuple(handles), deferred=False, reason=None)

    @staticmethod
    def _state_signature(compiled):
        return compiled["mask"], compiled["handles"]

    def _import_command(self, group_index, parameter, compiled):
        owner_group, occurrence = self._locations[parameter]
        if owner_group != group_index:
            raise AssertionError("complete native group/parameter binding")
        return (60202, self._handles[group_index], self._algorithm, 0, occurrence,
                compiled["mask"], Payload(qwords(compiled["handles"])), 0)

    def _group_transaction_locked(self, group_index, options, overrides=None,
                                  strict_parameters=()):
        configuration = self._config_words(options)
        strict_parameters = set(strict_parameters)
        compiled, clears, imports = {}, [], []
        structural = (self._algorithm == 2
                      and bool(configuration[5]) != bool(self._configs[group_index][5]))
        for parameter in self._unique_groups[group_index]:
            strict = parameter in strict_parameters
            if self._algorithm == 0 and options["momentum"] == 0:
                strict = False
            value = self._compile_state_locked(
                parameter, self._state_value(parameter, overrides), options, strict=strict
            )
            compiled[parameter] = value
            old = self._native_states.get(parameter, (0, (0, 0, 0, 0)))
            new = self._state_signature(value)
            if structural and old[0]:
                clears.append(self._import_command(group_index, parameter,
                    dict(mask=0, handles=(0, 0, 0, 0))))
            if new != old or (structural and new[0]):
                if new[0] or not structural:
                    imports.append(self._import_command(group_index, parameter, value))
        commands = list(clears)
        if configuration != self._configs[group_index]:
            commands.append((60201, self._handles[group_index], self._algorithm, 1,
                             Payload(qwords((0, *configuration)))))
        commands.extend(imports)
        return dict(group=group_index, configuration=configuration, options=dict(options),
                    commands=commands, states=compiled)

    def _run_transactions_locked(self, transactions):
        commands = [command for transaction in transactions for command in transaction["commands"]]
        # Check every byte/command bound before opening the original Owner frame.
        if commands:
            packet(commands, versioned=False)
            records = self._backend.optimizer_locked(commands, versioned=False)
            for record in records:
                self._ack(record, "state/configuration")
        for transaction in transactions:
            index = transaction["group"]
            self._configs[index] = transaction["configuration"]
            self._native_groups[index] = transaction["options"]
            for parameter, compiled in transaction["states"].items():
                self._native_states[parameter] = self._state_signature(compiled)
        if commands:
            self._guard_committed_readback(
                lambda: [self._verify_group_locked(t["group"]) for t in transactions],
                "state/configuration readback",
            )

    def _single_state_transactions_locked(self, values):
        transactions = []
        by_group = {}
        for parameter, value in values.items():
            if parameter in self._locations:
                by_group.setdefault(self._locations[parameter][0], {})[parameter] = value
        for group_index, overrides in by_group.items():
            # State writes use already committed configuration, never pending lr/flags.
            options = self._native_groups[group_index]
            compiled, commands = {}, []
            for parameter, value in overrides.items():
                row = self._compile_state_locked(parameter, raw_state(value), options)
                compiled[parameter] = row
                if self._state_signature(row) != self._native_states.get(
                        parameter, (0, (0, 0, 0, 0))):
                    commands.append(self._import_command(group_index, parameter, row))
            transactions.append(dict(group=group_index, configuration=self._configs[group_index],
                options=dict(options), commands=commands, states=compiled))
        return transactions

    def _replace_state_entry(self, parameter, entry, replacement):
        with self._runtime._lock:
            self._membership_locked()
            linked = {key: replacement for key, value in self._state._data.items()
                      if isinstance(value, _StateEntry) and value._data is entry._data}
            if not linked:
                # Detached saved dictionaries have no live optimizer binding.
                dict.clear(entry._data)
                dict.update(entry._data, replacement)
                return
            transactions = self._single_state_transactions_locked(linked)
            self._run_transactions_locked(transactions)
            def commit():
                # Retain the original backing dictionary and all aliases to it.
                dict.clear(entry._data)
                dict.update(entry._data, replacement)
            self._guard_committed_readback(commit, "Python state dictionary commit")

    def _replace_state_value(self, key, value):
        with self._runtime._lock:
            self._membership_locked()
            data = raw_state(value)
            prepared = _StateEntry(self, key, data) if isinstance(data, dict) else data
            transactions = self._single_state_transactions_locked({key: data})
            self._run_transactions_locked(transactions)
            self._guard_committed_readback(
                lambda: self._state._data.__setitem__(key, prepared),
                "Python state value commit",
            )

    def _delete_state_value(self, key):
        with self._runtime._lock:
            self._membership_locked()
            if key not in self._state._data:
                raise KeyError(key)
            transactions = self._single_state_transactions_locked({key: {}})
            self._run_transactions_locked(transactions)
            self._guard_committed_readback(
                lambda: self._state._data.__delitem__(key),
                "Python state deletion commit",
            )

    def _replace_all_state(self, values, groups):
        if not isinstance(values, Mapping):
            raise TypeError("optimizer state must be a mapping")
        with self._runtime._lock:
            self._membership_locked()
            selected_groups = self.param_groups if groups is None else groups
            prepared = _StateMap(self)
            for key, value in values.items():
                prepared._install(key, raw_state(value))
            overrides = {parameter: raw_state(prepared._data.get(parameter, {}))
                         for parameter in self._locations}
            transactions = []
            for index, group in enumerate(selected_groups):
                # State replacement/load changes dictionaries, not pending native configuration.
                options = self._native_groups[index]
                transactions.append(self._group_transaction_locked(index, options, overrides))
            self._run_transactions_locked(transactions)
            self._state = prepared
            if groups is not None:
                self.param_groups = groups

    def _inventory_locked(self, group_index, occurrence):
        row, = self._native_locked([(76, self._handles[group_index], 0, occurrence)])
        raw = row["payload"]
        if len(raw) not in ((32,) if self._algorithm == 0 else (64, 80)):
            self._backend.protocol_failure("complete native state inventory extent")
        words = struct.unpack("<" + "Q" * (len(raw) // 8), raw)
        mask = words[1]
        allowed = (0, 1) if self._algorithm == 0 else (0, 14, 30)
        actual_size = 32 if self._algorithm == 0 else (80 if mask == 30 else 64)
        incarnation = self._members[group_index][occurrence][1]
        if (words[0] != incarnation or mask not in allowed
                or row["value"] != int(mask != 0) or len(raw) != actual_size):
            self._backend.protocol_failure("native state identity, presence and exact mask")
        padded = words + (0,) * ((4 if self._algorithm == 0 else 10) - len(words))
        for field, name, scalar in self._field_layout:
            offset = 2 if self._algorithm == 0 else 2 * field
            stable, handle = padded[offset:offset + 2]
            if mask & (1 << field):
                if not stable:
                    self._backend.protocol_failure("real native state incarnation")
            elif stable or handle:
                self._backend.protocol_failure("absent native state pair must remain zero")
        return padded

    def _read_native_state_locked(self, group_index, occurrence, parameter):
        words = self._inventory_locked(group_index, occurrence)
        fields, handles = {}, [0, 0, 0, 0]
        _, _, shape, parameter_dtype, parameter_width = self._members[group_index][occurrence]
        for field, name, scalar in self._field_layout:
            if words[1] & (1 << field):
                row, = self._native_locked(
                    [(77, self._handles[group_index], 0, occurrence, field)]
                )
                offset = 2 if self._algorithm == 0 else 2 * field
                if words[offset + 1] not in (0, row["value"]):
                    self._backend.protocol_failure("state publication replaced a live capability")
                value = self._backend.published_state_locked(
                    row, words[offset], () if scalar else shape,
                    ((0, 4), (4, 8)) if scalar else ((parameter_dtype, parameter_width),)
                )
                if value is parameter or any(value is old for old in fields.values()):
                    self._backend.protocol_failure("native parameter/state node separation")
                fields[name] = value
                handles[0 if self._algorithm == 0 else field - 1] = value._handle
        again = self._inventory_locked(group_index, occurrence)
        if again[:2] != words[:2]:
            self._backend.protocol_failure("state mask changed during locked publication")
        for field, name, scalar in self._field_layout:
            if name in fields:
                offset = 2 if self._algorithm == 0 else 2 * field
                if again[offset:offset + 2] != (words[offset], fields[name]._handle):
                    self._backend.protocol_failure("whole state inventory/publication join")
        self._native_states[parameter] = words[1], tuple(handles)
        return fields

    def _refresh_group_locked(self, group_index):
        for parameter in self._unique_groups[group_index]:
            occurrence = self._locations[parameter][1]
            fields = self._read_native_state_locked(group_index, occurrence, parameter)
            if fields:
                self._state._merge_native(parameter, fields)
