    def _metadata_native(self, *, physical=False):
        with self._session._gate:
            handle = self._session._handle(self)
            if self._rankn:
                return _rankn.metadata(self, handle, physical=physical)
            try:
                if physical:
                    meta = self._session.native.command(13, handle)
                    typed = self._session.native.command(96, handle, 6)
                else:
                    meta, typed = self._session.native.request([(13, handle), (96, handle, 0)])
            except NativeError as error:
                if error.status != 7:
                    raise
                result = _rankn.metadata(self, handle, physical=physical)
                self._rankn = True
                return result
            expected_typed_bytes = 40 if physical else 32
            if meta.value != handle or len(meta.payload) != 128 or len(typed.payload) != expected_typed_bytes:
                raise ProtocolError("incomplete native Tensor metadata")
            words = struct.unpack("<16Q", meta.payload)
            code, width, incarnation, leaf = struct.unpack("<4Q", typed.payload[:32])
            if physical:
                view = struct.unpack("<Q", typed.payload[32:])[0]
                if typed.value != code or view not in (0, 1) or (leaf == 2 and view != 1):
                    raise ProtocolError("invalid native physical dtype metadata")
            try:
                dtype = DType(code)
            except ValueError as error:
                raise ProtocolError("unsupported native dtype in Tensor client") from error
            rank, count, requires = words[:3]
            if rank > 4 or width != dtype.itemsize or not incarnation \
                    or requires not in (0, 1) or leaf not in (0, 1, 2) \
                    or (leaf == 2 and (dtype not in (float32, float64) or requires != 1)):
                raise ProtocolError("invalid native Tensor metadata")
            shape = tuple(x if x < (1 << 63) else x - (1 << 64)
                          for x in words[3:3 + rank])
            strides = words[7:7 + rank]
            # A failed native resize can retain cached numel after changing sizes.
            negative = any(x < 0 for x in shape)
            if (not negative and math.prod(shape) != count) or words[14] % width \
                    or (negative and count > 16777216):
                raise ProtocolError("inconsistent native shape or offset")
            metadata_type = _InvalidNoGradViewMetadata if leaf == 2 else TensorMetadata
            return metadata_type(shape, strides, count, dtype, bool(requires), bool(leaf),
                                 incarnation, *words[11:])
