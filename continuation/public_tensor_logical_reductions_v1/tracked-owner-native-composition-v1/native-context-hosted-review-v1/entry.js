async function replayPublishedNativeContext(H, IO, G) {
  const input = {"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-hosted-review-v1/input.json","blob_sha":"354b6d7731e398e8999b647cc6d9c760e1aff714","bytes":26478,"sha256":"1ac17e5fdc7ce5cd547fc5f357e60fbdefff3f4ff610add482c1c9c94ce94f10"};
  const program = {"path":"continuation/public_tensor_logical_reductions_v1/tracked-owner-native-composition-v1/native-context-hosted-review-v1/replay.js","blob_sha":"a1916913e9f467832b673c8986128354885b89d9","bytes":38048,"sha256":"f55940ccc0fb682431854fef59965aab6c6eefec5d52b0e1c99e4b8249a92f19"};
  const seed = JSON.parse(await IO.read(input));
  const source = await IO.read(program);
  return await Function("return (" + source + ")")()(H, IO, G, seed);
}
