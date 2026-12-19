function replayMain3722NormalRetained(files) {
  const pins = {
  "identity.js": {
    "bytes": 2494,
    "sha256": "df6157fb5c58533df8e1d3212c5b3d78f74c41ca80e0397bb9f048e261906565"
  },
  "primitives.js": {
    "bytes": 8296,
    "sha256": "e4102cbbb70a990ac9c29010553f6b72c66ba99802e8d2e6652fad78e2b9670f"
  },
  "input.json": {
    "bytes": 2302665,
    "sha256": "b827965a7c79b772d0b7b4e648f330b9fffcdaec096a0b5f8c3bc21178554ef9"
  },
  "build.js": {
    "bytes": 16863,
    "sha256": "a756f7ae9d8d6af9e6a24e661067d200d38e3ea2c08c730905989bf8ca93be79"
  },
  "fragment.hepta": {
    "bytes": 103637,
    "sha256": "eaea988649cb182b0782c74a434bc4a1eda65a6e6f98d7c8b9d844ba78175e8c"
  },
  "source-review.json": {
    "bytes": 1085941,
    "sha256": "90b7652cae678f1b314cb6b5feb2072e29af8274ab987e670ac7faa6d87b8136"
  }
};
  if (!files || typeof files !== "object" || Array.isArray(files))
    throw new Error("normal retained replay: complete file map required");
  const identity = new Function(files["identity.js"])().identity;
  for (const [name, pin] of Object.entries(pins)) {
    if (typeof files[name] !== "string" ||
        JSON.stringify(identity(files[name])) !== JSON.stringify(pin))
      throw new Error("normal retained replay: complete file pin " + name);
  }
  const P = new Function(files["primitives.js"] +
    "\nreturn makeRetainProductionReviewPrimitives;")()(identity);
  const build = new Function(files["build.js"] +
    "\nreturn buildMain3722NormalRetained;")();
  const result = build(files["input.json"], identity, P);
  const report = JSON.stringify(result.report, null, 2) + "\n";
  if (result.complete_fragment !== files["fragment.hepta"])
    throw new Error("normal retained replay: complete generated fragment mismatch");
  if (report !== files["source-review.json"])
    throw new Error("normal retained replay: complete generated review mismatch");
  if (result.report.checks !== 5318 || result.report.replacement_count !== 30 ||
      result.report.addition_count !== 5 || result.report.whole_source_composed !== false ||
      result.report.HIA_VM_executed !== false || result.report.Python_executed !== false ||
      result.report.native_executed !== false || result.report.Torch_executed !== false ||
      result.report.qualification !== "HOLD")
    throw new Error("normal retained replay: exact source-only scope");
  return result;
}
