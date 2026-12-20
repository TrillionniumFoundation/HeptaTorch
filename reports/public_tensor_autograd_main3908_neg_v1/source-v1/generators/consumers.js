function deriveNegationConsumers(input, fixtureRaw, U) {
 const native="tests/public_tensor_autograd_main3908_frontend_v1/", reference="tests/public_tensor_autograd_main3908_reference_v1/";
 const output={},derivations={}; let path,raw,edits;
 function begin(p){path=p;raw=input[p];if(typeof raw!=="string")throw Error("missing source "+p);edits=[];}
 function edit(before,after,label){const at=raw.indexOf(before);if(at<0||raw.indexOf(before,at+1)>=0)throw Error("unique consumer edit "+path+" "+label);edits.push({label,offset:at,before,after});raw=raw.slice(0,at)+after+raw.slice(at+before.length);}
 function finish(){let inverse=raw;for(const e of [...edits].reverse()){if(inverse.slice(e.offset,e.offset+e.after.length)!==e.after)throw Error("inverse consumer");inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}if(inverse!==input[path])throw Error("whole inverse "+path);output[path]=raw;derivations[path]={complete_parent:input[path],complete_current:raw,parent_identity:U.identity(input[path]),current_identity:U.identity(raw),complete_edits:edits,whole_inverse_verified:true};}
 begin(native+"observe.py");
 edit('            elif op == "relu":\n', '            elif op == "neg":\n                c.need(action["method"] in ("operator", "method"), "fixed public neg interface")\n                value = (-objects[action["input"]] if action["method"] == "operator"\n                         else objects[action["input"]].neg())\n                objects[action["id"]] = value\n                tokens[action["id"]] = value._handle\n            elif op == "relu":\n',"real unary operator and method");
 edit("                del unselected\n                foreign.close()", '                del unselected\n                host_refusal("closed_neg_method", lambda: seed.neg(), RuntimeError, (runtime,))\n                host_refusal("closed_neg_operator", lambda: -seed, RuntimeError, (runtime,))\n                foreign.close()', "both closed neg calls preserve no-frame boundary");
 finish();
 begin(native+"readback.py");
 edit('            c.need(words[1] == 5 and words[2] in active and words[3:] == (0,) * 5,\n                   "the exact native F32 ReLU command")','            c.need(words[1] in (5, 6) and words[2] in active and words[3:] == (0,) * 5,\n                   "the exact native F32 ReLU or neg command")',"only actual operation6 added");
 edit('        elif op == "relu":\n','        elif op == "neg":\n            c.need(action["method"] in ("operator", "method"), "exact public neg interface")\n            record = cursor.take((3, 6, roles[action["input"]]), label)\n            handle = record["value"]\n            cursor.query(handle, action["expected"], label + "/neg-metadata")\n            roles[action["id"]] = tokens[action["id"]] = handle\n            live.add(handle)\n        elif op == "relu":\n',"complete unary request response and ownership interpretation");
 edit('    c.need(len(host) == 16, "all original and appended host boundaries")','    c.need(len(host) == 18, "all original and appended host boundaries")',"exact host boundary census");
 edit('    primary.take((41, unselected), "host/unselected-close")\n    secondary.take((41, foreign), "host/foreign-close")','    primary.take((41, unselected), "host/unselected-close")\n    for row in host[16:18]:\n        c.need(row["native_frames_before"] == row["native_frames_after"] == [primary.at],\n               "both closed neg interfaces send no native request")\n    secondary.take((41, foreign), "host/foreign-close")',"closed neg exact frame placement");
 edit('len(expected_raw_captures) == 220,\n           "all 220 whole observations, including every original capture")','len(expected_raw_captures) == 277,\n           "all 277 whole observations, including every original capture")',"all appended whole captures");
 edit("native_sessions=6, actual_complete_math_cases=64, actual_fixture_actions=816,\n        actual_native_refusals=12, actual_public_observations=440,","native_sessions=6, actual_complete_math_cases=80, actual_fixture_actions=1016,\n        actual_native_refusals=12, actual_public_observations=554,","complete double-image planned census");
 finish();
 begin(reference+"common.py");
 const oldFixture=JSON.parse(input[reference+"source-contract.json"]).fixture, newFixture=U.identity(fixtureRaw);
 edit('contract["fixture"]["sha256"] == "'+oldFixture.sha256+'"','contract["fixture"]["sha256"] == "'+newFixture.sha256+'"',"full same fixture SHA");
 edit('contract["fixture"]["bytes"] == '+oldFixture.bytes,'contract["fixture"]["bytes"] == '+newFixture.bytes,"full same fixture byte length");
 finish();
 const oldCommon=U.identity(input[reference+"common.py"]),newCommon=U.identity(output[reference+"common.py"]);
 for(const file of ["reference.py","read.py","run.py"]){
  begin(reference+file);
  const variable=file==="reference.py"?"_raw":"raw";
  edit('hashlib.sha256('+variable+').hexdigest() != "'+oldCommon.sha256+'"', 'hashlib.sha256('+variable+').hexdigest() != "'+newCommon.sha256+'"',"complete common source pin");
  if(file==="reference.py"){
   edit('            elif op == "relu":\n','            elif op == "neg":\n                C.need(action["method"] in ("operator", "method"), "fixed reference neg interface")\n                value = (-objects[action["input"]] if action["method"] == "operator"\n                         else objects[action["input"]].neg())\n                objects[action["id"]] = value\n            elif op == "relu":\n',"actual pinned Torch neg calls");
   edit('len(report["cases"]) == 32 and sum(len(row["actions"]) for row in report["cases"]) == 408','len(report["cases"]) == 40 and sum(len(row["actions"]) for row in report["cases"]) == 508',"complete case and action census");
   edit('len(report["captures"]) == 220 and len(exceptions) == 6','len(report["captures"]) == 277 and len(exceptions) == 6',"complete captures with old refusals");
   edit('complete_cases=32, complete_actions=408, complete_captures=220','complete_cases=40, complete_actions=508, complete_captures=277',"whole result census");
  }else if(file==="read.py"){
   edit('len(report["cases"]) == len(fixture["cases"]) == 32','len(report["cases"]) == len(fixture["cases"]) == 40',"complete case census");
   edit('len(captures) == report["complete_captures"] == 220','len(captures) == report["complete_captures"] == 277',"complete capture census");
   edit('report["complete_cases"] == 32 and report["complete_actions"] == 408','report["complete_cases"] == 40 and report["complete_actions"] == 508',"whole reported case/action census");
   edit('sum(len(row["actions"]) for row in report["cases"]) == 408','sum(len(row["actions"]) for row in report["cases"]) == 508',"independent action census");
   edit('captures=captures, cases=32, actions=408','captures=captures, cases=40, actions=508',"whole result census");
  }
  finish();
 }
 begin(native+"qualify.py");
 edit('current["actual_complete_math_cases"] == 64 and current["actual_fixture_actions"] == 816','current["actual_complete_math_cases"] == 80 and current["actual_fixture_actions"] == 1016',"both images complete cases/actions");
 edit('current["actual_public_observations"] == 440','current["actual_public_observations"] == 554',"both images full observation census");
 edit('len(refs) == 220','len(refs) == 277',"all reference captures");
 edit('len(captures) == 220','len(captures) == 277',"all native captures");
 edit('actual_native_observations=440, actual_reference_observations=220','actual_native_observations=554, actual_reference_observations=277',"complete comparison census");
 edit('original_baseline_cases=16, autograd_cases=64','original_baseline_cases=16, autograd_cases=80',"original baseline plus all forty per side");
 finish();
 return {files:output,derivations,fixture:newFixture,source_only:true};
}