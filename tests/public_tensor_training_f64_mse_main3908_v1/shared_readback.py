"""Exact comparison for the separately added shared-Parameter training case."""


def compare_shared_linear(reference,cold_a,cold_b,exact_binding,original_reader):
    need=original_reader._need
    project=original_reader._projection
    need(reference["schema"]=="heptatorch.f64-mse.shared-linear-observation.v1"
         and reference["complete"] is True and reference["cleanup"]==[],
         "complete fixed reference shared-training observation")
    population=exact_binding["shared_population"]
    need(reference["complete_population"]==population
         and population["case_count"]==1 and len(population["cases"])==1,
         "exact separate one-case population")
    expected=reference["complete_observation"]
    case,=population["cases"]
    need(expected["ordinal"]==case["ordinal"]==0 and expected["id"]==case["id"]
         and expected["status"]=="OBSERVED_TWO_SHARED_PARAMETER_TRAINING_STEPS"
         and [x["ordinal"] for x in expected["complete_steps"]]==[0,1]
         and expected["default_before"]==expected["default_after"]=="torch.float32",
         "both complete fixed steps and scalar default")
    checks=[]
    for side,native in (("a",cold_a),("b",cold_b)):
        need(native["schema"]==reference["schema"] and native["complete"] is True
             and native["cleanup"]==[] and native["complete_population"]==population
             and native["native_source"]==exact_binding["source"]
             and native["native_image"]==exact_binding["native"],
             "same admitted source/image and complete shared-training result "+side)
        actual=native["complete_observation"]
        need([x["ordinal"] for x in actual["complete_steps"]]==[0,1],
             "complete native step order")
        for step in actual["complete_steps"]:
            need(step["retained_left_gradient"] is not None
                 and step["retained_right_gradient"] is not None
                 and step["shared_weight_gradient"] is not None
                 and step["shared_bias_gradient"] is not None,
                 "both nonleaf and shared leaf contributions are present")
            for name in ("weight","bias"):
                need(step["optimizer_state_after"][name]["step"]["dtype"]=="torch.float32"
                     and step["optimizer_state_after"][name]["step"]["shape"]==[],
                     "separate scalar step dtype")
        left,right=project(actual),project(expected)
        checks.append(dict(side=side,passed=left==right,
                           complete_actual=left,complete_expected=right))
    return dict(schema="heptatorch.f64-mse.shared-linear-comparison.v1",
        complete=True,passed=all(x["passed"] for x in checks),
        counts=dict(shared_reference_cases=1,native_per_cold=1,comparisons=2),
        complete_checks=checks,source=exact_binding["source"],native=exact_binding["native"],
        old21_population_changed=False,old135_or126_populations_replaced=False,
        numeric_tolerance_added=False,image_qualified=False)
