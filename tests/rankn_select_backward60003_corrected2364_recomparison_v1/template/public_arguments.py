"""Public tensor arguments corresponding to the retained native refusal records."""

OPERATOR_SCHEMA = "aten::select_backward(Tensor grad_output, SymInt[] input_sizes, int dim, SymInt index) -> Tensor"
SHARED = "shared_public_argument_error"
DOMAIN = "native_rank64_domain_boundary"
PROTOCOL_ONLY_NAMES = ("version2", "action2", "shape-before-floor", "shape-too-short")


def recipes(sample):
    shape = sample["input_sizes"]
    rank = len(shape)
    axis = sample["dim"] % rank
    size = shape[axis]

    def row(name, native_status, expected_exception, relation=SHARED, **changes):
        args = {key: sample[key] for key in ("input_sizes", "dim", "index")}
        args.update(changes)
        return dict(name=name, arguments=args, native_status=native_status,
                    expected_exception=expected_exception, relation=relation)

    zero = shape[:]
    zero[axis] = 0
    negative = shape[:]
    negative[0] = -1
    out = [
        row("positive-axis", 2, "IndexError", dim=rank),
        row("negative-axis", 2, "IndexError", dim=-rank - 1),
        row("positive-index", 2, "IndexError", index=size),
        row("negative-index", 2, "IndexError", index=-size - 1),
        row("selected-empty-axis", 2, "IndexError", input_sizes=zero, index=0),
        row("negative-shape", 7, "RuntimeError", input_sizes=negative),
        row("rank-zero", 7, "IndexError", input_sizes=[]),
        # HIA explicitly supports at most rank64. Torch's response beyond that
        # domain is captured verbatim, never counted as shared error parity.
        row("rank65", 7, None, relation=DOMAIN, input_sizes=[1] * 65),
    ]
    if sample["input"]["shape"]:
        out.append(row("gradient-rank-exceeds-target", 7, "RuntimeError",
                       input_sizes=[1], dim=0, index=0))
    return out


def coverage(samples):
    rows = [test for sample in samples for test in recipes(sample)]
    return dict(public_argument_observations=2 * len(rows),
                shared_error_observations=2 * sum(x["relation"] == SHARED for x in rows),
                rank65_domain_observations=2 * sum(x["relation"] == DOMAIN for x in rows),
                transport_only_refusals_retained=2 * len(samples) * len(PROTOCOL_ONLY_NAMES),
                transport_only_names=list(PROTOCOL_ONLY_NAMES),
                noad_boundary_is_separate=True)
