const PROGRAM = {"path":"continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/review_successor.js","blob_sha":"e373d183b6c9932dc6186ab9eff9184cb484bea9","bytes":28562,"sha256":"1284e3ba51ea3fee6dc0849e23341e4238c59f2131b3bfdeaba902ca648d1bd9"};
const FINDING = {"path":"continuation/i64_tensor_power_v1/portable-root-seed-workflow-v1/complete-hosted-review.json","blob_sha":"39be4ea277dbd14148d5a503e083c8c88d8c8fd8","bytes":304750,"sha256":"bffbf24be6e18443b27d469c5cd47b84ed3bfbb9d266864fc742d829fa228869"};
async function replayRootSeedPower(IO, H) {
    async function whole(pin) {
        const value = await IO.read(pin);
        const raw = typeof value === "string" ? value : value.raw;
        const actual = H.identity(raw);
        if (["blob_sha", "bytes", "sha256"].some(key => actual[key] !== pin[key]))
            throw Error("complete immutable replay input: " + pin.path);
        return raw;
    }
    const program = await whole(PROGRAM);
    const result = await Function(program)()(whole, raw => H.identity(raw));
    const expected = await whole(FINDING);
    if (JSON.stringify(result, null, 2) + "\n" !== expected)
        throw Error("complete root-seed Power static review differs from sealed finding");
    return result;
}
return replayRootSeedPower;
