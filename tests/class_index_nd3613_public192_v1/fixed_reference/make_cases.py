"""Freeze ordinary spatial class-index loss inputs without computing outputs."""
import json, math, struct
from pathlib import Path

FIELDS = ["dtype", "element_size", "shape", "strides", "numel", "storage_bytes",
          "storage_offset", "version", "requires_grad", "is_leaf", "is_view",
          "retains_grad", "logical_hex", "storage_hex"]

def word(x):
    return struct.unpack("<I", struct.pack("<f", x))[0]

def tensor(shape, values, dtype=0, requires=0, raw_words=False):
    assert len(values) == math.prod(shape)
    raw = b"".join(struct.pack("<I", x if raw_words else word(x)) if dtype == 0
                   else struct.pack("<q", x) for x in values)
    return dict(shape=shape, dtype=dtype, requires=requires, raw_hex=raw.hex())

def fixture(shape, weights=None, labels=None, ignore=-100):
    classes = shape[1]
    target_shape = shape[:1] + shape[2:]
    count = math.prod(target_shape)
    if labels is None:
        labels = [(i * 2 + i // 3) % classes for i in range(count)]
    values = [((i * 7 + i // 5) % 29 - 14) / 8 for i in range(math.prod(shape))]
    return dict(input=tensor(shape, values, requires=1),
                target=tensor(target_shape, labels, dtype=2),
                weight=tensor([classes], weights if weights is not None
                              else [(i + 1) / 2 for i in range(classes)]),
                ignore_index=ignore)

def plan():
    fixtures = {}
    fixtures["rank3_basic"] = fixture([2, 3, 4])
    fixtures["rank4_basic"] = fixture([2, 3, 2, 3])
    fixtures["single_class"] = fixture([2, 1, 3])
    fixtures["unit_spatial_axes"] = fixture([2, 4, 1, 1])
    fixtures["partly_ignored"] = fixture([2, 3, 3], labels=[0, -100, 2, 1, -100, 0])
    fixtures["all_ignored"] = fixture([2, 3, 2, 2], labels=[-100] * 8)
    fixtures["custom_ignore_class"] = fixture([2, 4, 3], labels=[0, 1, 2, 3, 1, 0], ignore=1)
    fixtures["empty_batch"] = fixture([0, 3, 2])
    fixtures["empty_spatial"] = fixture([2, 3, 0, 2])
    fixtures["cascade17"] = fixture([1, 3, 17])
    fixtures["cascade257"] = fixture([1, 3, 257])
    fixtures["signed_zero_seed"] = fixture([1, 3, 2, 2], weights=[1, -1, 0.5])
    fixtures["signed_weights"] = fixture([2, 3, 2, 2], weights=[1, -2, 0.5])
    fixtures["all_zero_weights"] = fixture([2, 3, 3], weights=[0, 0, 0])
    special = fixture([2, 3, 2, 2])
    special["input"] = tensor([2, 3, 2, 2],
        [0x7fc01234, 0xffc05678, 0x7f800000, 0xff800000,
         0, 0x80000000, 0x3f800000, 0xbf800000,
         0x3f000000, 0x7fc00001, 0x40000000, 0xc0000000] * 2,
        requires=1, raw_words=True)
    special["weight"] = tensor([3], [0x7f800000, 0x7fc0789a, 0xff800000], raw_words=True)
    fixtures["nonfinite_input_and_weights"] = special
    views = fixture([2, 3, 2, 3])
    views["target"] = dict(shape=[2, 2, 3], strides=[0, 0, 0], offset=1,
                           storage_count=3, dtype=2, requires=0,
                           raw_hex=struct.pack("<3q", 2, 1, 0).hex())
    views["weight"] = dict(shape=[3], strides=[2], offset=1, storage_count=7,
                           dtype=0, requires=0,
                           raw_hex=struct.pack("<7f", 99, 0.5, 98, 2, 97, -1, 96).hex())
    fixtures["target_stride0_weight_stride2"] = views
    assert len(fixtures) == 16
    cases = []
    for name, f in fixtures.items():
        assert len(f["input"]["shape"]) in (3, 4)
        for kernel in ("nll", "ce"):
            for weighted in (False, True):
                for reduction in (0, 1, 2):
                    shape = f["target"]["shape"] if reduction == 0 else []
                    if name == "signed_zero_seed":
                        values = [0x80000000 if i % 2 == 0 else 0 for i in range(math.prod(shape))]
                        seed = tensor(shape, values, raw_words=True)
                        grad_mode = "prezero"
                    else:
                        seed = tensor(shape, [((i * 3) % 7 - 3) / 4 for i in range(math.prod(shape))])
                        if reduction:
                            seed = tensor([], [0.75])
                        grad_mode = "clear_after_first" if name == "target_stride0_weight_stride2" else "none"
                    entry = "weighted_version2" if weighted else "unweighted_version1"
                    base_inputs = 2 + int(weighted) + int("strides" in f["target"])
                    if weighted:
                        base_inputs += int("strides" in f["weight"])
                    snapshots = 3 * base_inputs + 7 + int(grad_mode == "prezero")
                    cases.append(dict(name=f"{kernel}_{name}_{entry}_{reduction}", fixture=name,
                        kernel=kernel, weighted=weighted, entry=entry, reduction=reduction,
                        grad_mode=grad_mode, lifecycle="normal", cycles=2, seed=seed,
                        expect_forward_error=False, expect_backward_error=False,
                        expected_snapshot_count=snapshots))
    assert len(cases) == 192 and len({x["name"] for x in cases}) == 192
    return dict(schema="heptatorch.class-index-spatial.public192.plan.v1", cases=cases,
                fixtures=fixtures, original_tensor_fields=FIELDS,
                expected_case_count=192, expected_cycle_count=384,
                expected_snapshot_count=sum(x["expected_snapshot_count"] for x in cases),
                expected_outputs_computed=False, original96_recollected=False,
                original203_recollected=False,
                raw_word_policy="all F32 and I64 raw bytes exact, including NaN payload/sign and signed zero",
                scope="CPU F32 rank3/rank4 contiguous logits or log-probabilities; I64 spatial targets; optional constant F32 weights; class axis1; none/mean/sum; ignore_index; two ordinary public backwards",
                rank5_and_above_qualified=False, label_smoothing_qualified=False,
                old_fourteen_field_native_qualification=False)

if __name__ == "__main__":
    output = Path(__file__).with_name("cases.json")
    output.write_text(json.dumps(plan(), sort_keys=True, indent=2) + "\n")
    print(json.dumps({k: plan()[k] for k in ("expected_case_count", "expected_cycle_count", "expected_snapshot_count")}))
