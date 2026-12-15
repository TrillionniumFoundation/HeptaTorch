"""Exact original60006 arguments, with candidate-domain controls kept separate."""
OPERATOR_SCHEMA = "aten::select_scatter(Tensor self, Tensor src, int dim, SymInt index) -> Tensor"
SHARED = "shared_public_argument_error"
DOMAIN = "outside_candidate_finite_domain"


def recipes(fixtures, sample):
    rows = []
    for original in fixtures.refusals(sample):
        rows.append(dict(original=original, name=original["name"],
                         arguments={key: original[key] for key in ("dim", "index", "src_role")},
                         native_status=original["status"], relation=SHARED,
                         expected_exception="RuntimeError" if original["name"] == "source-rank-mismatch" else "IndexError"))
    return rows


def control(sample):
    category = sample["category"]
    assert category in ("public-argument-error", "valid-input-outside-candidate-domain",
                        "outside-candidate-dtype-domain")
    shared = category == "public-argument-error"
    expected = None
    if shared:
        expected = "IndexError" if (sample["id"].endswith("selected-axis-empty") or
                                    sample["id"].endswith("rank0-base")) else "RuntimeError"
    return dict(name=sample["id"], arguments={"dim": sample["dim"], "index": sample["index"], "src_role": "src"},
                native_status=sample["status"], original_category=category,
                relation=SHARED if shared else DOMAIN, expected_exception=expected,
                candidate_domain_parity_claimed=shared)


def population(fixtures):
    return [(False, row, order) for row in fixtures.cases() for order in fixtures.RELEASE_ORDERS] + [
        (True, row, order) for row in fixtures.controls() for order in fixtures.CONTROL_RELEASE_ORDERS]


def stages(sample, order, is_control):
    base = ["base-created", "inputs-created"]
    if not is_control:
        base += ["scattered", "source-mutated", "output-mutated"]
    return base + ["survivors-after-" + role for role in order.split("_")[:-1]]


def coverage(fixtures):
    accepted, controls = fixtures.cases(), fixtures.controls()
    shared_controls = sum(control(row)["relation"] == SHARED for row in controls)
    errors = sum(len(recipes(fixtures, row)) for row in accepted) * len(fixtures.RELEASE_ORDERS)
    return dict(accepted_recipes=len(accepted), accepted_lifecycles=2 * len(accepted),
                separate_control_recipes=len(controls), separate_control_lifecycles=2 * len(controls),
                accepted_public_error_observations=errors,
                shared_control_error_observations=2 * shared_controls,
                shared_public_error_observations=errors + 2 * shared_controls,
                outside_candidate_domain_observations=2 * (len(controls) - shared_controls),
                retained_native_late_rollback_frames=2 * (len(accepted) + len(controls)),
                retained_native_stale_refusals=2 * (3 * len(accepted) + 2 * len(controls)),
                domain_controls_are_not_required_to_raise=True,
                noad_boundary_is_separate=True, all17_fields_are_literal=True,
                Version_exceptions=0, raw_byte_normalization=False)
