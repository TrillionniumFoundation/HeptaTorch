function createAbsoluteValueFixtures(parentRaw, U) {
  const parent = JSON.parse(parentRaw);
  if (parent.cases.length !== 40 || parent.host_rejections.length !== 18 ||
      parent.negation_extension.public_request.opcode !== 3 ||
      parent.negation_extension.public_request.operation !== 6)
    throw Error("exact finalized neg 40-case parent required");
  function clone(value) {
    if (value === null || typeof value !== "object") return value;
    if (Array.isArray(value)) return value.map(clone);
    return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, clone(item)]));
  }
  function tensor(shape, values, requires_grad) {
    let step = 1; const strides = [];
    for (const n of [...shape].reverse()) {strides.unshift(step); step *= n;}
    const result = {shape: [...shape], values: [...values], requires_grad,
      strides: values.length ? strides : (shape.length ? null : [])};
    if (values.some(value => value === 0)) {
      const raw = new Uint8Array(values.length * 4), view = new DataView(raw.buffer);
      values.forEach((value, i) => view.setFloat32(4 * i, value, true));
      result.values_binary32_hex = [...raw].map(value => value.toString(16).padStart(2, "0")).join("");
    }
    return result;
  }
  const create = (id, shape, values, grad) =>
    ({op: "create", id, shape: [...shape], values: [...values], requires_grad: grad,
      expected: tensor(shape, values, grad)});
  const abs = (id, input, method, shape, values, grad = true) =>
    ({op: "abs", id, input, method, expected: tensor(shape, values, grad)});
  const sum = (id, input, value) => ({op: "sum", id, input, expected: tensor([], [value], true)});
  const back = (root, seed = null, retain_graph = false) => ({op: "backward", root, seed, retain_graph});
  const grad = (id, target, shape, values) => ({op: "grad", id, target, expected: tensor(shape, values, false)});
  const absent = target => ({op: "grad", id: "absent-" + target, target, expected: null});
  const capture = (target, shape, values) => ({op: "capture", target, expected: tensor(shape, values, false)});
  const close = (...targets) => ({op: "close", targets});
  const same = (target, existing) => ({op: "same_grad", target, existing});
  const clear = (target, method = "assignment") => ({op: "clear", target, method});
  const cases = [
    {name: "abs_scalar_operator_and_method_shared_leaf", actions: [
      create("x", [], [-2.5], true), abs("method", "x", "method", [], [2.5]),
      abs("operator", "x", "operator", [], [2.5]),
      {op: "add", id: "loss", left: "method", right: "operator", expected: tensor([], [5], true)},
      back("loss"), grad("g", "x", [], [-2]), same("x", "g"), clear("x"), absent("x"),
      capture("g", [], [-2]), close("loss", "operator", "method", "x"),
      capture("g", [], [-2]), close("g")
    ]},
    {name: "abs_explicit_seed_zero_point_and_upstream_signs", actions: [
      create("x", [12], [0, -0, 0, -0, 2, -2, 2, -2, 2, -2, 0, -0], true),
      abs("y", "x", "method", [12], [0, 0, 0, 0, 2, 2, 2, 2, 2, 2, 0, 0]),
      create("seed", [12], [1, -1, -3, 4, 2, 3, -4, -5, 0, -0, -0, 0], false),
      back("y", "seed"), grad("g", "x", [12], [0, -0, -0, 0, 2, -3, -4, 5, 0, 0, -0, 0]),
      same("x", "g"), clear("x", "zero_grad"), absent("x"),
      capture("g", [12], [0, -0, -0, 0, 2, -3, -4, 5, 0, 0, -0, 0]),
      close("seed", "y", "x"),
      capture("g", [12], [0, -0, -0, 0, 2, -3, -4, 5, 0, 0, -0, 0]), close("g")
    ]},
    {name: "abs_rank2_saved_released_neg_intermediate", actions: [
      create("x", [2, 2], [-1.5, 2, -0.25, -4], true),
      {op: "neg", id: "first", input: "x", method: "operator",
        expected: tensor([2, 2], [1.5, -2, 0.25, 4], true)},
      abs("second", "first", "method", [2, 2], [1.5, 2, 0.25, 4]), sum("loss", "second", 7.75),
      {op: "forget", target: "first"}, {op: "collect"}, back("loss"),
      grad("g", "x", [2, 2], [-1, 1, -1, -1]), close("loss", "second", "x"),
      capture("g", [2, 2], [-1, 1, -1, -1]), close("g")
    ]},
    {name: "abs_rank3_shared_branch_retained_graph_accumulation", actions: [
      create("x", [1, 2, 2], [-1, 2, -3, 4], true),
      abs("y", "x", "operator", [1, 2, 2], [1, 2, 3, 4]),
      {op: "add", id: "shared", left: "y", right: "y", expected: tensor([1, 2, 2], [2, 4, 6, 8], true)},
      sum("loss", "shared", 20), back("loss", null, true),
      grad("g", "x", [1, 2, 2], [-2, 2, -2, 2]), back("loss"),
      grad("current", "x", [1, 2, 2], [-4, 4, -4, 4]), same("x", "current"),
      clear("x", "zero_grad"), absent("x"),
      capture("current", [1, 2, 2], [-4, 4, -4, 4]),
      close("loss", "shared", "y", "x"), capture("current", [1, 2, 2], [-4, 4, -4, 4]),
      close("current", "g")
    ]},
    {name: "abs_rank4_untracked_operator_method_and_idempotence", actions: [
      create("x", [1, 1, 2, 2], [-0, 0, -1, 2], false),
      abs("method", "x", "method", [1, 1, 2, 2], [0, 0, 1, 2], false),
      abs("operator", "x", "operator", [1, 1, 2, 2], [0, 0, 1, 2], false),
      abs("again", "operator", "method", [1, 1, 2, 2], [0, 0, 1, 2], false),
      absent("x"), absent("method"), absent("operator"), close("again", "operator", "method", "x")
    ]},
    {name: "abs_empty_backward", actions: [
      create("x", [2, 0], [], true), abs("y", "x", "method", [2, 0], []), sum("loss", "y", 0),
      back("loss"), grad("g", "x", [2, 0], []), same("x", "g"), close("loss", "y", "x"),
      capture("g", [2, 0], []), close("g")
    ]},
    {name: "abs_multiplication_loss_two_leaf_gradients", actions: [
      create("x", [2], [-1, 2], true), create("w", [2], [3, -4], true),
      {op: "mul", id: "product", left: "x", right: "w", method: "method",
        expected: tensor([2], [-3, -8], true)},
      abs("y", "product", "operator", [2], [3, 8]), sum("loss", "y", 11), back("loss"),
      grad("gx", "x", [2], [-3, 4]), grad("gw", "w", [2], [1, -2]), same("x", "gx"),
      close("loss", "y", "product", "w", "x"), capture("gx", [2], [-3, 4]),
      capture("gw", [2], [1, -2]), close("gx", "gw")
    ]},
    {name: "abs_after_matmul_retained_gradient_and_held_clear", actions: [
      create("a", [2, 2], [1, -1, -3, 4], true), create("b", [2, 2], [2, 0, 1, 3], true),
      {op: "matmul", id: "m", left: "a", right: "b", expected: tensor([2, 2], [1, -3, -2, 12], true)},
      {op: "retain_grad", target: "m"}, abs("y", "m", "method", [2, 2], [1, 3, 2, 12]),
      create("seed", [2, 2], [1, -2, 3, -4], false), back("y", "seed"),
      grad("gm", "m", [2, 2], [1, 2, -3, -4]), grad("ga", "a", [2, 2], [2, 7, -6, -15]),
      grad("gb", "b", [2, 2], [10, 14, -13, -18]), same("m", "gm"), clear("m"), absent("m"),
      capture("gm", [2, 2], [1, 2, -3, -4]), close("seed", "y", "m", "a", "b"),
      capture("gm", [2, 2], [1, 2, -3, -4]), capture("ga", [2, 2], [2, 7, -6, -15]),
      capture("gb", [2, 2], [10, 14, -13, -18]), close("gm", "ga", "gb")
    ]}
  ];
  const value = clone(parent);
  value.cases.push(...cases);
  value.host_rejections.push({name: "closed_abs_method", type: "RuntimeError"},
                            {name: "closed_abs_operator", type: "RuntimeError"});
  value.absolute_value_extension = {
    schema: "heptatorch.public.tensor-autograd-abs-extension.v1",
    complete_parent_fixture_identity: U.identity(parentRaw),
    original_case_count: 40, original_host_boundary_count: 18,
    original_case_objects_unchanged: true, original_number_tokens_preserve_negative_zero: true,
    appended_case_names: cases.map(row => row.name),
    appended_host_boundary_names: ["closed_abs_method", "closed_abs_operator"],
    public_request: {opcode: 3, operation: 26}, created_graph_kind: 54,
    domain: {dtype: "F32", ranks: [0, 1, 2, 3, 4], contiguous: true, storage_offset: 0,
      first_order_only: true, abs_result_admitted_as_matmul_operand: false,
      retain_grad_target: "existing admitted leaf or tracked matmul"},
    zero_point_convention: {
      mathematical_subgradient: 0,
      forward_both_input_zero_signs: "positive zero",
      finite_backward_zero_input: "upstream multiplied by positive zero, preserving upstream sign",
      complete_binary32_hex_for_all_new_zero_observations: true,
      actual_values_normalized: false,
      native_and_Torch_observation_still_required: true
    },
    native_executed: false, Torch_executed: false, lifecycle_execution_qualified: false
  };
  function stringify(item, level = 0) {
    if (item === null) return "null";
    if (typeof item === "number") {
      if (!Number.isFinite(item)) throw Error("finite abs fixture values only");
      return Object.is(item, -0) ? "-0.0" : JSON.stringify(item);
    }
    if (typeof item !== "object") return JSON.stringify(item);
    const pad = "  ".repeat(level), inner = pad + "  ";
    if (Array.isArray(item)) return item.length ? "[\n" + item.map(x => inner + stringify(x, level + 1)).join(",\n") + "\n" + pad + "]" : "[]";
    const keys = Object.keys(item);
    return keys.length ? "{\n" + keys.map(key => inner + JSON.stringify(key) + ": " + stringify(item[key], level + 1)).join(",\n") + "\n" + pad + "}" : "{}";
  }
  const raw = stringify(value) + "\n", parsed = JSON.parse(raw);
  if (stringify(parsed.cases.slice(0, 40)) !== stringify(parent.cases) ||
      stringify(parsed.host_rejections.slice(0, 18)) !== stringify(parent.host_rejections))
    throw Error("complete original case/host objects changed, including zero signs");
  const inverse = clone(parsed);
  inverse.cases.splice(40); inverse.host_rejections.splice(18); delete inverse.absolute_value_extension;
  if (stringify(inverse) + "\n" !== parentRaw) throw Error("complete fixture inverse differs");
  if (!Object.is(parsed.cases[41].actions[0].values[1], -0) ||
      !Object.is(parsed.cases[41].actions[4].expected.values[1], -0))
    throw Error("zero sign lost");
  return {raw, value, appended_cases: cases,
    parent_fixture: U.identity(parentRaw), current_fixture: U.identity(raw),
    complete_fixture_before: parentRaw, complete_fixture_after: raw,
    whole_fixture_inverse: true, source_only: true,
    counts: {cases: value.cases.length,
      actions: value.cases.reduce((n, row) => n + row.actions.length, 0),
      captures: value.cases.reduce((n, row) => n + row.actions.filter(x => x.expected !== undefined && x.expected !== null).length, 0) + 2,
      host_rejections: value.host_rejections.length,
      native_refusals: value.cases.flatMap(row => row.actions).filter(row => "native_status" in row).length,
      new_cases: cases.length, new_actions: cases.reduce((n, row) => n + row.actions.length, 0),
      new_captures: cases.reduce((n, row) => n + row.actions.filter(x => x.expected !== undefined && x.expected !== null).length, 0)},
    actual_native_executed: false, actual_Torch_executed: false};
}