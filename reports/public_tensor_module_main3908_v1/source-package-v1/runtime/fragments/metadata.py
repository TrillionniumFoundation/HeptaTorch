    def _metadata_locked(self, value):
        self._require_tensor(value)
        record, typed = self._exchange_locked([(13, value._handle, 0), (96, value._handle, 0)])
        payload = record["payload"]
        self._postcondition(record["value"] == value._handle and len(payload) == 128
              and len(typed["payload"]) == 32, "complete original public13/public96 metadata")
        words = struct.unpack("<16Q", payload)
        code, width, incarnation, leaf = struct.unpack("<4Q", typed["payload"])
        widths = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
        rank = words[0]
        self._postcondition(code in widths and width == widths[code] and typed["value"] == code
              and incarnation > 0 and leaf in (0, 1) and rank <= 4
              and words[2] in (0, 1) and words[14] % width == words[15] % width == 0
              and words[11] >> 32 and words[12] >> 32
              and (words[11] >> 24) & 255 == 2 and (words[12] >> 24) & 255 == 3,
              "native dtype, leaf, byte width and typed Storage/Version capabilities")
        shape, strides = tuple(words[3:3 + rank]), tuple(words[7:7 + rank])
        count = 1
        for size in shape:
            count *= size
        self._postcondition(count == words[1], "native shape and complete logical count agree")
        return dict(dtype_code=code, dtype_width=width,
                    dtype_provenance="original native public96 dtype and incarnation",
                    shape=shape, strides=strides, numel=words[1],
                    storage_offset=words[14] // width, storage_numel=words[15] // width,
                    storage=words[11], version_handle=words[12], version=words[13],
                    requires_grad=words[2], incarnation=incarnation, is_leaf=bool(leaf),
                    native_query_opcode=13, native_query=payload.hex(),
                    native_dtype_query=typed["payload"].hex())

    def _read_values(self, value, fact=None):
        # Convert native logical bytes for presentation only. Numerical kernels,
        # rounding, casting, updates and gradients remain in HIA.
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            fact = self._metadata_locked(value) if fact is None else fact
            values = []
            formats = {0: "f", 1: "?", 2: "q", 4: "d", 5: "e"}
            for unused, amount, raw in self._logical_chunks_locked(value, fact):
                if fact["dtype_code"] == 6:
                    values.extend(struct.unpack("<f", b"\x00\x00" + raw[i:i + 2])[0]
                                  for i in range(0, len(raw), 2))
                else:
                    values.extend(struct.unpack("<" + formats[fact["dtype_code"]] * amount, raw))
            self._postcondition(len(values) == fact["numel"], "all native typed logical elements presented")
            return values

    def linear(self, value, weight, bias=None):
        with self._lock:
            self._check_open()
            self._drain_locked()
            self._require_tensor(value)
            self._require_tensor(weight)
            if bias is not None:
                self._require_tensor(bias)
            record, = self._exchange_locked([(15, value._handle, weight._handle,
                                              0 if bias is None else bias._handle)])
            result = self._adopt_locked(record)
            try:
                self._metadata_locked(result)
                return result
            except BaseException as primary:
                try:
                    result.close()
                except BaseException as cleanup:
                    primary.add_note("linear wrapper cleanup also failed: " + repr(cleanup))
                raise

