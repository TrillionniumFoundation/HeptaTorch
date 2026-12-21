"""Literal wire execution shared with independent full physical replay; no host unary arithmetic."""
import struct
import common as binding
import f64_compare as compare

def session_classes(original):
    class EveryFrame:
        def exchange(self, request):
            if not hasattr(self, "frame_endpoints"):
                self.frame_endpoints = []
            before = self.owner()
            response = super().exchange(request)
            after = self.owner()
            def pin(owner):
                return dict(pointer=owner["pointer"], length=owner["length"], live=owner["live"],
                            **binding.identity(owner["bytes"]))
            self.frame_endpoints.append(dict(frame=len(self.frame_endpoints) + 1,
                before=pin(before), after=pin(after), request=binding.identity(request), response=binding.identity(response)))
            return response
    class Live(EveryFrame, original.Live):
        pass
    class Replay(EveryFrame, original.Replay):
        pass
    return Live, Replay

def execute(n, row, original):
    spec = row["spec"]
    generator, rng = n.begin()
    raw = struct.pack("<%dQ" % len(spec["storage_words"]), *spec["storage_words"])
    if spec["strides"] is None:
        source = n.create(4, spec["shape"], raw, False)
        handles = [source]
    else:
        backing = n.create(4, [len(spec["storage_words"])], raw, False)
        shape, strides = spec["shape"], spec["strides"]
        cfg = struct.pack("<10Q", len(shape), *shape, *([0] * (4 - len(shape))),
                          *strides, *([0] * (4 - len(shape))), spec["offset"])
        source = n.one(111, backing, n.wire.Payload(cfg), 80)["value"]
        handles = [source, backing]
    original_input, source_node = n.tensor(source)
    n.check("all actual Torch input metadata, logical and physical bytes", original_input, n.expected(row["input"]))
    command = (3, spec["unary_operation"], source)
    status, records, before, after = n.issue(n.wire.packet([command]))
    n.check("same actual Torch unary acceptance", status, 0)
    n.check("one unary response", [r["opcode"] for r in records], [3])
    n.check("all 84 input descriptor words unchanged", original.Memory(before["bytes"]).node(source),
            original.Memory(after["bytes"]).node(source))
    n.check("entire input storage and metadata unchanged", n.tensor(source)[0], original_input)
    result = records[0]["value"]
    actual, node = n.tensor(result)
    expected = n.expected(row["result"])
    metadata = lambda item: {key: value for key, value in item.items() if key not in ("logical", "storage")}
    n.check("every actual result metadata field", metadata(actual), metadata(expected))
    n.check("complete dense actual output storage", actual["storage"], actual["logical"])
    n.check("complete dense independent output storage", expected["storage"], expected["logical"])
    numerical = compare.compare_bytes(actual["logical"], expected["logical"])
    n.check("fresh Tensor Storage Version identities",
        [result != source, node[27] != source_node[27], node[28] != source_node[28]], [True] * 3)
    no_edges = (32,40,48,56,72,80,88,176,184,248,280,288,296,312,360,384,392,400,408,
                584,592,600,608,616,624,640,648,656,664)
    n.check("no AD Saved input or view-retention edges", [node[o // 8] for o in no_edges], [0] * len(no_edges))
    for handle in handles:
        n.one(41, handle)
    n.check("complete output survives releasing all inputs", n.tensor(result)[0], actual)
    n.one(41, result)
    n.end(generator, rng)
    return dict(index=row["index"], name=spec["name"], operation=spec["operation"], numerical=numerical,
        accepted=numerical["accepted"], lifecycle_complete=True, original_observer_methods_unchanged=True)

def summarize(results):
    by_operation = {}
    for saved in results:
        actual = saved.get("result")
        if actual is None:
            continue
        value = actual["numerical"]
        row = by_operation.setdefault(actual["operation"], dict(cases=0, elements=0, mismatch_elements=0,
            ulp_histogram={}, bitwise_histogram={"equal": 0, "different": 0}, reason_histogram={},
            NaN_sign_differences=0, NaN_payload_differences=0, NaN_quiet_bit_differences=0))
        row["cases"] += 1
        row["elements"] += value["elements"]
        row["mismatch_elements"] += len(value["mismatches"])
        for name in ("ulp_histogram", "bitwise_histogram", "reason_histogram"):
            for key, count in value[name].items():
                row[name][key] = row[name].get(key, 0) + count
        for name in ("NaN_sign_differences", "NaN_payload_differences", "NaN_quiet_bit_differences"):
            row[name] += value[name]
    return by_operation
