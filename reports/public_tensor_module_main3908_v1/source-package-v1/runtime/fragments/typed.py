    @staticmethod
    def _shape_words(shape):
        if type(shape) not in (tuple, list) or len(shape) > 4:
            raise ValueError("shape must contain zero through four dimensions")
        shape = tuple(shape)
        if any(type(size) is not int or size < 0 or size > 262144 for size in shape):
            raise ValueError("native low-rank dimensions are integers in 0..262144")
        count = 1
        for size in shape:
            count *= size
        if count > 16777216:
            raise ValueError("the native low-rank element-count bound is 16777216")
        return shape, count

    def _literal_command(self, raw, shape, code, requires_grad, command_count=1):
        shape, count = self._shape_words(shape)
        widths = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
        if code not in widths or type(requires_grad) is not bool:
            raise TypeError("original native dtype and boolean gradient flag required")
        if requires_grad and code not in (0, 4, 5, 6):
            raise RuntimeError("only floating native tensors can require gradients")
        if type(raw) is not bytes or len(raw) != count * widths[code]:
            raise ValueError("literal bytes must describe every typed native element")
        if type(command_count) is not int or not 1 <= command_count <= 16383:
            raise ValueError("native request command population")
        end = 32 + 64 * command_count
        if end + 64 + len(raw) > self._wire.MIB:
            raise ValueError("the complete native literal request must fit one MiB")
        config = struct.pack("<8Q", len(shape), int(requires_grad),
            *(shape + (0,) * (4 - len(shape))), end + 64, len(raw))
        return (97, code, self._wire.Payload(config + raw))

    def _logical_chunks_locked(self, value, fact):
        self._require_tensor(value)
        width, count = fact["dtype_width"], fact["numel"]
        step = (self._wire.MIB - 64) // width
        starts = range(0, count, step) if count else (0,)
        for start in starts:
            amount = min(step, count - start)
            record, = self._exchange_locked([(98, value._handle, start, amount)])
            self._postcondition(record["value"] == amount and len(record["payload"]) == amount * width,
                  "complete original public98 logical typed bytes")
            yield start, amount, record["payload"]

    def _to_bytes(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            result = b"".join(raw for unused, amount, raw in self._logical_chunks_locked(value, before))
            self._postcondition(len(result) == before["numel"] * before["dtype_width"]
                  and self._metadata_locked(value) == before,
                  "complete stable logical bytes, including signed zeros and native NaN words")
            return result

    def _from_bytes_locked(self, raw, shape, code, requires_grad):
        command = self._literal_command(raw, shape, code, requires_grad)
        record, = self._exchange_locked([command])
        result = self._adopt_locked(record)
        try:
            fact = self._metadata_locked(result)
            checked_shape, count = self._shape_words(shape)
            self._postcondition(fact["dtype_code"] == code and fact["shape"] == checked_shape
                  and fact["numel"] == count and fact["requires_grad"] == int(requires_grad)
                  and fact["is_leaf"] and fact["version"] == 0,
                  "one native literal frame creates an exact new leaf at Version0")
            result._matmul_operand = code == 0
            return result
        except BaseException as primary:
            try:
                result.close()
            except BaseException as cleanup:
                primary.add_note("typed literal wrapper cleanup also failed: " + repr(cleanup))
            raise

    def from_bytes(self, raw, shape, *, dtype=None, requires_grad=False):
        if type(raw) not in (bytes, bytearray, memoryview):
            raise TypeError("from_bytes requires a complete bytes-like literal")
        if type(requires_grad) is not bool:
            raise TypeError("requires_grad must be a bool")
        with self._lock:
            self._check_open()
            self._drain_locked()
            code = 0 if dtype is None else self._dtype_code(dtype)
            return self._from_bytes_locked(bytes(raw), shape, code, requires_grad)

    def _allocate_stage_locked(self, shape, code):
        # This private staging leaf is never registered in the destination Module.
        shape, count = self._shape_words(shape)
        commands = [self._wire.full(shape, 0, 0)]
        if code != 0:
            commands.extend([(60018, 1, 1, self._wire.reference(1), code, 1),
                             (41, self._wire.reference(1))])
        records = self._exchange_locked(commands)
        record = records[0 if code == 0 else 1]
        if code != 0:
            self._postcondition(records[2]["value"] == 1 and not records[2]["payload"],
                  "release only the private F32 staging predecessor")
        result = self._adopt_locked(record)
        try:
            fact = self._metadata_locked(result)
            self._postcondition(fact["dtype_code"] == code and fact["shape"] == shape
                  and fact["numel"] == count and not fact["requires_grad"] and fact["is_leaf"],
                  "native typed staging Storage with no differentiable history")
            return result
        except BaseException as primary:
            try:
                result.close()
            except BaseException as cleanup:
                primary.add_note("private staging creation cleanup also failed: " + repr(cleanup))
            raise

    def _write_stage_chunk_locked(self, stage, code, start, amount, raw):
        # All five commands are one original Owner transaction; temporary public
        # aliases are released before this frame publishes its final success.
        literal = self._literal_command(raw, (amount,), code, False, command_count=5)
        config = struct.pack("<10Q", 1, amount, 0, 0, 0, 1, 0, 0, 0, start)
        records = self._exchange_locked([literal,
            (111, stage._handle, self._wire.Payload(config), len(config)),
            (60200, 1, 1, self._wire.reference(2), self._wire.reference(1), 1),
            (41, self._wire.reference(2)), (41, self._wire.reference(1))])
        self._postcondition(records[2]["value"] == records[1]["value"] and not records[2]["payload"]
              and all(record["value"] == 1 and not record["payload"] for record in records[3:]),
              "native staging copy and exact temporary capability releases")

    def _as_strided(self, value, shape, strides, storage_offset=None):
        shape, unused = self._shape_words(shape)
        if type(strides) not in (tuple, list) or len(strides) != len(shape):
            raise ValueError("one explicit stride per native dimension")
        strides = tuple(strides)
        if any(type(stride) is not int or not 0 <= stride < 1 << 63 for stride in strides):
            raise ValueError("this native view accepts nonnegative integer strides")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            if storage_offset is None:
                storage_offset = self._metadata_locked(value)["storage_offset"]
            if type(storage_offset) is not int or not 0 <= storage_offset < 1 << 63:
                raise ValueError("native storage offset is a nonnegative element index")
            payload = struct.pack("<10Q", len(shape), *(shape + (0,) * (4 - len(shape))),
                *(strides + (0,) * (4 - len(shape))), storage_offset)
            record, = self._exchange_locked([(111, value._handle, self._wire.Payload(payload), len(payload))])
            result = self._adopt_locked(record)
            try:
                fact = self._metadata_locked(result)
                self._postcondition(fact["shape"] == shape and fact["strides"] == strides
                      and fact["storage_offset"] == storage_offset,
                      "native as_strided publishes its actual requested layout")
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("native view wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _view(self, value, shape):
        shape, count = self._shape_words(shape)
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            if self._metadata_locked(value)["numel"] != count:
                raise ValueError("view shape must preserve every native element")
            record, = self._exchange_locked([(17, value._handle, len(shape),
                *(shape + (0,) * (4 - len(shape))))])
            result = self._adopt_locked(record)
            try:
                self._postcondition(self._metadata_locked(result)["shape"] == shape,
                      "complete native view shape")
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("view wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _module_unary(self, value, operation):
        if operation not in (14, 15):
            raise ValueError("only the existing native sigmoid and tanh Module entries")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(3, operation, value._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("Module unary wrapper cleanup also failed: " + repr(cleanup))
                raise

    def mse_loss(self, value, target):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            self._require_tensor(target)
            record, = self._exchange_locked([(16, value._handle, target._handle)])
            result = self._adopt_locked(record)
            try:
                self._postcondition(self._metadata_locked(result)["shape"] == (), "native mean MSE returns a scalar")
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("MSE wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _zero_grad_values(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            record, = self._exchange_locked([(8, value._handle)])
            self._postcondition(record["value"] == 1 and not record["payload"],
                  "original native8 zero-gradient identity-preserving result")
            return None

