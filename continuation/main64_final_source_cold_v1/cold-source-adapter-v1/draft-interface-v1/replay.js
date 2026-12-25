return async function runFinalObservingColdDraftReview(IO, H) {
    const reviewer = {"path":"continuation/main64_final_source_cold_v1/cold-source-adapter-v1/draft-interface-v1/review.js","blob_sha":"7e8069d0e03e71cb1489ccc937f390c05439571c","bytes":21616,"sha256":"23e6367d3636d6ad73655eda7266342dec0a01b911eea6662ea558a92a40ce2a"};
    const finding = {"path":"continuation/main64_final_source_cold_v1/cold-source-adapter-v1/draft-interface-v1/findings.json","blob_sha":"93880e4f02e8d227bc1793fa9057a56e39f0d71a","bytes":19824,"sha256":"5a9b39a0889da1cec49fa126b350bf24c611b40c9db4ad2472df5284cdcbdbac"};
    function sameIdentity(raw, pin) {
        const actual = H.identity(raw);
        return actual.blob_sha === pin.blob_sha && actual.bytes === pin.bytes
            && actual.sha256 === pin.sha256;
    }
    const source = await IO.read(reviewer);
    if (!sameIdentity(source, reviewer)) throw Error("complete fixed reviewer identity");
    const review = Function(source + ";return reviewFinalObservingColdDraft")();
    const observed = await review(IO, H);
    const expected = await IO.read(finding);
    if (!sameIdentity(expected, finding)) throw Error("complete sealed finding identity");
    if (JSON.stringify(observed, null, 2) + "\n" !== expected)
        throw Error("whole unbound Q draft finding differs");
    return observed;
};
