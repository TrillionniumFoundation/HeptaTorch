    def tensor(self, data, *, dtype=None, requires_grad=False, shape=None):
        self._check_open()
        if type(requires_grad) is not bool:
            raise TypeError("requires_grad must be a bool")
        if dtype is None or dtype is self._dtypes.float32:
            # The entire original F32 constructor remains independently intact.
            return self._tensor_f32(data, dtype=dtype, requires_grad=requires_grad, shape=shape)
        code = self._dtype_code(dtype)

        def flatten(value):
            if type(value) in (bool, int, float):
                return (), [value]
            if type(value) not in (tuple, list):
                raise TypeError("literal tensor data must contain Python scalars, lists or tuples")
            if not value:
                return (0,), []
            child_shape, numbers = flatten(value[0])
            found = (len(value),) + child_shape
            if len(found) > 4:
                raise ValueError("this native literal entry accepts at most four dimensions")
            result = list(numbers)
            for child in value[1:]:
                current_shape, current = flatten(child)
                if current_shape != child_shape:
                    raise ValueError("literal tensor data must be rectangular")
                result.extend(current)
            return found, result

        inferred, flat = flatten(data)
        shape, count = self._shape_words(inferred if shape is None else shape)
        if count != len(flat):
            raise ValueError("shape must describe every literal element")
        if requires_grad and code not in (0, 4, 5, 6):
            raise RuntimeError("only floating native tensors can require gradients")
        with self._lock:
            self._check_open()
            self._drain_locked()
            if code in (1, 2, 4):
                fmt = {1: "?", 2: "q", 4: "d"}[code]
                values = [bool(x) for x in flat] if code == 1 else (
                    [int(x) for x in flat] if code == 2 else flat)
                raw = struct.pack("<" + fmt * count, *values)
                return self._from_bytes_locked(raw, shape, code, requires_grad)
            # Half/BFloat16 literal rounding is performed by native60018.
            # The F64 literal, conversion, optional leaf flag and release are
            #one original Owner frame; no caller observes a partially built
            #Parameter and the resulting leaf starts at Version0.
            raw = struct.pack("<" + "d" * count, *flat)
            command_count = 4 if requires_grad else 3
            commands = [self._literal_command(raw, shape, 4, False, command_count),
                (60018, 1, 1, self._wire.reference(1), code, 1)]
            if requires_grad:
                commands.append((90, self._wire.reference(2), 1))
            commands.append((41, self._wire.reference(1)))
            records = self._exchange_locked(commands)
            self._postcondition(records[-1]["value"] == 1 and not records[-1]["payload"],
                  "exact original F64 literal temporary release")
            if requires_grad:
                self._postcondition(records[2]["value"] == records[1]["value"] and not records[2]["payload"],
                      "native half leaf gradient flag belongs to the converted capability")
            result = self._adopt_locked(records[1])
            try:
                fact = self._metadata_locked(result)
                self._postcondition(fact["dtype_code"] == code and fact["shape"] == shape
                      and fact["numel"] == count and fact["requires_grad"] == int(requires_grad)
                      and fact["is_leaf"] and fact["version"] == 0,
                      "exact single-frame converted native literal leaf at Version0")
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("converted literal wrapper cleanup also failed: " + repr(cleanup))
                raise

