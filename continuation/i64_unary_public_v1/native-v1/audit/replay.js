async function replayUnaryNative(H, IO) {
    const inputPin = {"path":"continuation/i64_unary_public_v1/native-v1/audit/review-input.json","blob_sha":"f7bee462be41b3a932a43eefca8157ea89d037f3","bytes":9809,"sha256":"b22c1dfe8165c37df973f4469964f38f35be8a31a676795c78ae90970fbd1fd2"};
    const reviewerPin = {"path":"continuation/i64_unary_public_v1/native-v1/audit/review.js","blob_sha":"ed6b2d9238b2c4e06cb2120cde4de66449077241","bytes":15014,"sha256":"de80282f6459727dde7477f892fefd93162af044d3052c171eda547de5bb1513"};
    const findingPin = {"path":"continuation/i64_unary_public_v1/native-v1/audit/review-finding.json","blob_sha":"c98f7f3f1a4d89eac0add54e09f5949608d11407","bytes":93864,"sha256":"e8444970f1b680a010e01d30f3a67c22722458b8bbd5da5250bc9cbfc841db89"};
    const inputRaw = await IO.read(inputPin), reviewerRaw = await IO.read(reviewerPin);
    const I = JSON.parse(inputRaw), F = {};
    for (const pin of I.files) F[pin.path] = await IO.read(pin);
    const result = Function(reviewerRaw + ';return reviewUnaryNative')()(H, F, I);
    const actual = JSON.stringify(result, null, 2) + '\n';
    const saved = await IO.read(findingPin);
    if (actual !== saved) throw Error('entire sealed review result differs');
    return {result, complete_result_identity: H.identity(actual), whole_saved_result_equal: true};
}
