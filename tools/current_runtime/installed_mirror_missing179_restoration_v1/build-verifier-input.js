(function buildInput(files){
const map=Object.fromEntries(files.map(row=>[row.name,row.text]));
const parse=name=>JSON.parse(map[name]);
const actual=parse("current188a4-complete-actual.json");
return {
controller:map["restore-current179.py"],
from_current_census:parse("whole-inverse-from-current-census.json"),
from_historical_restorer:parse("whole-inverse-from-historical179.json"),
stage_header_edit:parse("stage-original-link-count-change.json"),
config:parse("configuration.json"),
original_H_text:map["current188a4-original-H.json"],
exact_request:parse("exact-intent.json").exact_request,
request_changes:parse("request-whole-inverse.json").changes,
Session_timeout_seconds:120,
historical_approval_text:map["historical179-original-approval.json"],
current_bodies:Object.fromEntries(Object.entries(actual.physical_texts).map(([n,r])=>[n,r.text])),
current_infos:actual.physical_independent_infos,
current_root_text:map["current188a4-root-closure.json"],
fresh:parse("fresh-readonly-prechecks.json").records
};
})