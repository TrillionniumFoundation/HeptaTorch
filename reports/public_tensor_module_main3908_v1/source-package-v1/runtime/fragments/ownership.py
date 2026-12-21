    # Module-state ownership extension; all flags come from public96/public13.
    def _typed_metadata_locked(self, value):
        self._require_tensor(value)
        record, = self._exchange_locked([(96, value._handle, 0)])
        self._postcondition(len(record["payload"]) == 32, "complete original public96 metadata")
        code, width, incarnation, leaf = struct.unpack("<4Q", record["payload"])
        widths = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
        self._postcondition(code in widths and width == widths[code] and record["value"] == code
              and incarnation > 0 and leaf in (0, 1),
              "native dtype, byte width, incarnation and actual leaf flag")
        return dict(dtype_code=code, dtype_width=width, incarnation=incarnation,
                    is_leaf=bool(leaf), native_dtype_query=record["payload"].hex())

    def _typed_metadata(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            return self._typed_metadata_locked(value)

    def _dtype_object(self, code):
        names = {0: "float32", 1: "bool", 2: "int64", 4: "float64",
                 5: "float16", 6: "bfloat16"}
        if code not in names:
            raise TypeError("unsupported native dtype code")
        return getattr(self._dtypes, names[code])

    def _dtype_code(self, dtype):
        for code in (0, 1, 2, 4, 5, 6):
            if dtype is self._dtype_object(code):
                return code
        raise TypeError("dtype must be an original native dtype object from this Runtime")

    def _parameter_into(self, result, data, requires_grad):
        if type(requires_grad) is not bool:
            raise TypeError("requires_grad must be a bool")
        if not isinstance(result, Tensor) or hasattr(result, "_runtime"):
            raise TypeError("Parameter construction needs one uninitialized native Tensor wrapper")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(data)
            before = self._metadata_locked(data)
            if requires_grad and before["dtype_code"] not in (0, 4, 5, 6):
                raise RuntimeError("only floating native Parameters can require gradients")
            records = self._exchange_locked([(19, data._handle),
                (90, self._wire.reference(1), int(requires_grad))])
            self._postcondition(records[1]["value"] == records[0]["value"] and not records[1]["payload"],
                  "native Parameter detach and leaf flag are one complete Owner frame")
            value = self._adopt_locked(records[0], instance=result)
            try:
                after = self._metadata_locked(value)
                unchanged = ("dtype_code", "dtype_width", "shape", "strides", "numel",
                             "storage_offset", "storage_numel", "storage", "version_handle", "version")
                self._postcondition(all(after[key] == before[key] for key in unchanged)
                      and after["is_leaf"] and after["requires_grad"] == int(requires_grad),
                      "Parameter shares original Storage/Version and is an actual native leaf")
                value._matmul_operand = after["dtype_code"] == 0
                value._grad_acquires = False
                return value
            except BaseException as primary:
                try:
                    value.close()
                except BaseException as cleanup:
                    primary.add_note("Parameter construction cleanup also failed: " + repr(cleanup))
                raise

    def _detach(self, value):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            before = self._metadata_locked(value)
            record, = self._exchange_locked([(19, value._handle)])
            result = self._adopt_locked(record)
            try:
                after = self._metadata_locked(result)
                unchanged = ("dtype_code", "dtype_width", "shape", "strides", "numel",
                             "storage_offset", "storage_numel", "storage", "version_handle", "version")
                self._postcondition(all(after[key] == before[key] for key in unchanged)
                      and after["is_leaf"] and after["requires_grad"] == 0,
                      "native detach makes a new leaf capability sharing Storage and Version")
                result._matmul_operand = after["dtype_code"] == 0
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("detach wrapper cleanup also failed: " + repr(cleanup))
                raise

    def _requires_grad(self, value, flag):
        if type(flag) is not bool:
            raise TypeError("requires_grad must be a bool")
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            if flag and self._typed_metadata_locked(value)["dtype_code"] not in (0, 4, 5, 6):
                raise RuntimeError("only floating native tensors can require gradients")
            record, = self._exchange_locked([(90, value._handle, int(flag))])
            self._postcondition(record["value"] == value._handle and not record["payload"],
                  "complete original public90 leaf requires-grad result")
            self._postcondition(self._metadata_locked(value)["requires_grad"] == int(flag),
                  "native requires-grad mutation is observable")
            return value

