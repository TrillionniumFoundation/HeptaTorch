"""Ordinary public aten.diagonal_backward arguments; rank65 is a declared finite-domain boundary."""
OPERATOR_SCHEMA = "aten::diagonal_backward(Tensor grad_output, SymInt[] input_sizes, int offset, int dim1, int dim2) -> Tensor"
SHARED = "shared_public_argument_error"
DOMAIN = "native_rank64_domain_boundary"
PROTOCOL_ONLY_NAMES = ()

def recipes(sample):
    shape = sample["input_sizes"]
    rank = len(shape)
    def row(name, native_status, expected_exception, relation=SHARED, **changes):
        args = {key: sample[key] for key in ("input_sizes", "offset", "dim1", "dim2")}
        args.update(changes)
        return dict(name=name, arguments=args, native_status=native_status,
                    expected_exception=expected_exception, relation=relation)
    negative = shape[:]
    negative[0] = -1
    result = [
        row("positive-axis", 2, "IndexError", dim1=rank),
        row("negative-axis", 2, "IndexError", dim1=-rank-1),
        row("identical-axes", 7, "RuntimeError", dim2=sample["dim1"]),
        row("normalized-identical-axes", 7, "RuntimeError", dim2=sample["dim1"] % rank-rank),
        row("negative-size", 7, "RuntimeError", input_sizes=negative),
        row("rank1-diagonal", 2, "RuntimeError", input_sizes=[1], dim1=0, dim2=0),
        row("rank65-finite-domain", 7, None, relation=DOMAIN, input_sizes=[1]*65, dim1=0, dim2=1),
    ]
    grad = sample["input"]["shape"]
    if len(grad) > 1:
        result.append(row("gradient-rank-exceeds-target", 7, "RuntimeError",
                          input_sizes=[1,1], offset=0, dim1=0, dim2=1))
    if any(n != 1 for n in grad):
        n = max(2, len(grad)+1)
        result.append(row("broadcast-mismatch", 7, "RuntimeError",
                          input_sizes=[1]*n, offset=0, dim1=n-2, dim2=n-1))
    return result

def coverage(samples):
    rows = [test for sample in samples for test in recipes(sample)]
    return dict(public_argument_observations=2*len(rows),
                shared_error_observations=2*sum(x["relation"] == SHARED for x in rows),
                rank65_domain_observations=2*sum(x["relation"] == DOMAIN for x in rows),
                retained_native_public_refusal_frames=2*len(rows),
                transport_only_refusals_retained=0, transport_only_names=[],
                native_late_rollback_frames_retained=2*len(samples),
                native_stale_token_refusal_frames_retained=2*len(samples),
                noad_boundary_is_separate=True, rank65_equivalence_claimed=False)
