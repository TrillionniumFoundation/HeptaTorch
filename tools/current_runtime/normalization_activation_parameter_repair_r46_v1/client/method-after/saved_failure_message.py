    def _saved_failure_message(self):
        row = self._session.native.command(60135)
        if row.value == 0 and not row.payload:
            return None
        if row.value != 1 or len(row.payload) != 64:
            raise ProtocolError("invalid native Saved failure snapshot")
        rank, *words = struct.unpack("<8Q", row.payload)
        shape, expected, current, tag = words[:4], words[4], words[5], words[6]
        typed_operations = {
            3: "torch::autograd::CopyBackwards", 4: "Relu", 5: "AsStrided",
            6: None, 257: "Add", 258: "Sub", 259: "Mul", 260: "Div",
            262: "Neg", 263: "Sum", 264: "Mean", 273: "Clone",
            274: "Sum1", 275: "Mean1", 276: "Softmax", 277: "LogSoftmax", 320: "Hardsigmoid", 576: "Hardsigmoid", 278: "NativeLayerNormBackward0",
            281: "Mm", 307: "Pow",
            310: "Abs", 311: "Fill2", 312: "AsStrided", 313: "AsStrided"}
        if (rank > 4 or any(shape[rank:]) or expected == current
                or (tag not in (1, 2, 512, 534) and tag not in typed_operations)):
            raise ProtocolError("invalid native Saved failure metadata")
        if tag in (1, 2):
            dtype_name = "FloatTensor"
            operation = "Fill2" if tag == 1 else "AsStrided"
        elif tag == 576:
            if self.dtype is not float32:
                raise ProtocolError("invalid native Hardsigmoid Saved failure dtype")
            dtype_name = "FloatTensor"
            operation = "Hardsigmoid"
        elif tag in (512, 534):
            if self.dtype is not float32 and not (tag == 512 and self.dtype is float64):
                raise ProtocolError("invalid native LayerNorm Saved failure dtype")
            dtype_name = "FloatTensor"
            operation = None if tag == 512 else "NativeLayerNormBackward0"
        else:
            if self.dtype is float64 or (self.dtype is float32 and tag == 6):
                dtype_name = "DoubleTensor"
            elif self.dtype is float32 and tag in (276, 277):
                dtype_name = "FloatTensor"
            else:
                raise ProtocolError("invalid native typed Saved failure dtype")
            operation = typed_operations[tag]
        source = "" if operation is None else f", which is output 0 of {operation},"
        return (
            "one of the variables needed for gradient computation has been modified by an inplace operation: "
            f"[torch.{dtype_name} {shape[:rank]}]{source} "
            f"is at version {current}; expected version {expected} instead. "
            "Hint: enable anomaly detection to find the operation that failed to compute its gradient, "
            "with torch.autograd.set_detect_anomaly(True, check_nan=False).")
