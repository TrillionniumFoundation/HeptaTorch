"""Ordinary aten.slice_backward arguments, with finite-domain observations kept separate."""
OPERATOR_SCHEMA = "aten::slice_backward(Tensor grad_output, SymInt[] input_sizes, int dim, SymInt start, SymInt end, SymInt step) -> Tensor"
SHARED = "shared_public_argument_error"
DOMAIN = "native_rank64_domain_boundary"
STEP_DOMAIN = "native_step_times_canonical_stride_domain_boundary"
PROTOCOL_ONLY_NAMES = ()

def recipes(sample):
    shape = sample["input_sizes"]
    rank = len(shape)
    def row(name, native_status, expected_exception, relation=SHARED, **changes):
        args = {key: sample[key] for key in ("input_sizes", "dim", "start", "end", "step")}
        args.update(changes)
        return dict(name=name, arguments=args, native_status=native_status,
                    expected_exception=expected_exception, relation=relation)
    negative = shape[:]
    negative[0] = -1
    result = [
        row("positive-axis", 2, "IndexError", dim=rank),
        row("negative-axis", 2, "IndexError", dim=-rank-1),
        row("zero-step", 7, "RuntimeError", step=0),
        row("negative-step", 7, "RuntimeError", step=-1),
        row("negative-size", 7, "RuntimeError", input_sizes=negative),
        row("scalar-output-slice", 2, "IndexError", input_sizes=[], dim=0),
        row("rank65-finite-domain", 7, None, relation=DOMAIN, input_sizes=[1]*65, dim=0),
    ]
    grad = sample["input"]["shape"]
    if len(grad) > 1:
        result.append(row("gradient-rank-exceeds-output", 7, "RuntimeError",
                          input_sizes=[1], dim=0, start=0, end=1, step=1))
    if any(n != 1 for n in grad):
        result.append(row("broadcast-mismatch", 7, "RuntimeError",
                          input_sizes=[1]*max(1,len(grad)), dim=0, start=0, end=1, step=1))
    # Two output elements suffice. The requested step times the canonical axis
    # stride is 2**63, outside HIA's explicit signed-stride finite domain.
    # This new direct public observation has no native frame or claimed status.
    result.append(row("step-times-canonical-stride-domain", None, None,
                      relation=STEP_DOMAIN, input_sizes=[1,2], dim=0,
                      start=0, end=1, step=1<<62))
    return result

def coverage(samples):
    rows = [test for sample in samples for test in recipes(sample)]
    return dict(public_argument_observations=2*len(rows),
                shared_error_observations=2*sum(x["relation"]==SHARED for x in rows),
                rank65_domain_observations=2*sum(x["relation"]==DOMAIN for x in rows),
                step_stride_domain_observations=2*sum(x["relation"]==STEP_DOMAIN for x in rows),
                retained_native_public_refusal_frames=2*sum(x["native_status"] is not None for x in rows),
                transport_only_refusals_retained=0, transport_only_names=[],
                native_late_rollback_frames_retained=2*len(samples),
                native_stale_token_refusal_frames_retained=2*len(samples),
                noad_boundary_is_separate=True,
                rank65_equivalence_claimed=False, step_stride_equivalence_claimed=False)
