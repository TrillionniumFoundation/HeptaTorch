function constructorRelationVerifier(contractRaw, profileRaw, transitionRaw, sha256) {
  "use strict";
  const need = (ok, message) => { if (!ok) throw new Error(message); };
  need(sha256(contractRaw) === "0a2f4d699a7c4269b15edfc17f4e798d84357aeb281516861d93feaed8402840", "complete original contract");
  need(sha256(profileRaw) === "1e5e8db18a2e9a7bc4b98ac1063a427eb0e60613781962371dacafc76414529f", "complete original published profile");
  need(sha256(transitionRaw) === "08ce9c057886ff43329e227a08c948d202661f38379ead700713c0e86e7733e3", "complete unchanged original transition");
  const contract = JSON.parse(contractRaw), profile = JSON.parse(profileRaw);
  const names = [...new Set([...contract.constructor_names, ...contract.viewinfo_root_names, ...Object.keys(contract.expected_helpers)])].sort();
  const keys = object => Object.keys(object).sort();
  const sameKeys = (a, b) => JSON.stringify(keys(a)) === JSON.stringify(keys(b));
  const namesEqual = (object, list) => JSON.stringify(keys(object)) === JSON.stringify([...list].sort());
  const copy = value => JSON.parse(JSON.stringify(value));
  const originals = {
    published: profile.function_pins,
    historical: contract.body_pins,
    helpers: contract.expected_helpers,
    reverses: contract.required_reverse_edits,
    numerical_qualification_transferred: false
  };
  need(names.length === 27 && contract.constructor_names.length === 20
    && contract.viewinfo_root_names.length === 6 && keys(contract.expected_helpers).length === 2
    && keys(contract.required_reverse_edits).length === 3, "exact original domain census");

  function verify(input) {
    need(input.numerical_qualification_transferred === false, "source relations carry no numerical qualification");
    need(namesEqual(input.historical, names), "all and only the canonical27 names");
    need(sameKeys(input.helpers, contract.expected_helpers), "exact two original helper names");
    need(sameKeys(input.reverses, contract.required_reverse_edits), "all three original reverse-edit names");
    let direct = 0, reversed = 0, added = 0;
    const relations = [];
    for (const name of names) {
      const old = input.historical[name];
      need(old === contract.body_pins[name], "exact whole canonical body pin: " + name);
      if (Object.hasOwn(input.helpers, name)) {
        need(!Object.hasOwn(input.published, name), "new helper is absent from the original published profile: " + name);
        need(input.helpers[name] === contract.expected_helpers[name] && input.helpers[name] === old,
          "new helper matches its original independent pin: " + name);
        relations.push({name, relation: "new_canonical800_helper", canonical_sha256: old});
        added++;
      } else if (Object.hasOwn(input.reverses, name)) {
        const inverse = input.reverses[name], original = contract.required_reverse_edits[name];
        need(Object.hasOwn(input.published, name), "published constructor exists: " + name);
        need(inverse.exact_whole_body_inverse === true, "whole reverse-edit proof required: " + name);
        need(inverse.observed_sha256 === old && inverse.observed_sha256 === original.observed_sha256,
          "inverse starts at the actual canonical body: " + name);
        need(inverse.inverse_sha256 === input.published[name] && inverse.inverse_sha256 === original.inverse_sha256,
          "inverse ends at the original published body: " + name);
        relations.push({name, relation: "original_complete_reverse_edit", canonical_sha256: old, published_sha256: input.published[name]});
        reversed++;
      } else {
        need(Object.hasOwn(input.published, name) && input.published[name] === old,
          "unchanged whole published body: " + name);
        relations.push({name, relation: "unchanged_published_body", canonical_sha256: old, published_sha256: input.published[name]});
        direct++;
      }
    }
    need(direct === 22 && reversed === 3 && added === 2, "22 unchanged plus 3 inverse plus 2 new helpers");
    need(contract.viewinfo_root_names.every(name => input.published[name] === input.historical[name]),
      "all six published ViewInfo pins retain their exact subject");
    return {canonical_bodies: 27, published_selected_bodies: 25, unchanged_published_bodies: direct,
      original_reverse_edits: reversed, new_helpers: added, unchanged_published_ViewInfo_bodies: 6, relations};
  }

  function controls() {
    const accepted = verify(copy(originals)), rejected = [];
    const wrong = "0".repeat(64);
    const reject = (label, change) => {
      const input = copy(originals); change(input);
      let reason;
      try { verify(input); } catch (error) { reason = String(error.message); }
      need(reason !== undefined, "mutation incorrectly admitted: " + label);
      rejected.push({label, rejected: true, reason});
    };
    for (const name of names) reject("corrupt canonical body " + name, x => { x.historical[name] = wrong; });
    for (const name of names.filter(name => Object.hasOwn(originals.published, name)))
      reject("corrupt published body " + name, x => { x.published[name] = wrong; });
    for (const name of keys(originals.helpers)) {
      reject("invent previously published helper " + name, x => { x.published[name] = x.helpers[name]; });
      reject("omit new helper " + name, x => { delete x.helpers[name]; });
    }
    for (const name of keys(originals.reverses)) {
      reject("corrupt inverse source " + name, x => { x.reverses[name].observed_sha256 = wrong; });
      reject("corrupt inverse destination " + name, x => { x.reverses[name].inverse_sha256 = wrong; });
      reject("disable whole inverse " + name, x => { x.reverses[name].exact_whole_body_inverse = false; });
      reject("omit required inverse " + name, x => { delete x.reverses[name]; });
    }
    reject("add unbound canonical function", x => { x.historical.unbound_extra = wrong; });
    reject("add unbound reverse edit", x => { x.reverses.unbound_extra = copy(x.reverses.linear); });
    reject("add unbound helper", x => { x.helpers.unbound_extra = wrong; });
    reject("omit canonical helper", x => { delete x.historical.linear_bias_output_version; });
    reject("transfer source admission to numerical qualification", x => { x.numerical_qualification_transferred = true; });
    return {schema: "heptatorch.constructor-published-canonical-relations.v1",
      status: "PASS_PINNED_PUBLISHED25_CANONICAL27_RELATIONS_AND_REJECTIONS",
      accepted, rejected, rejected_controls: rejected.length,
      full_original_contract_sha256: sha256(contractRaw),
      full_original_profile_sha256: sha256(profileRaw),
      full_original_transition_sha256: sha256(transitionRaw),
      actual_HIA_bodies_parsed: false, original_body_inverse_executed: false,
      original33_source_gate_executed: false, native_executed: false, Torch_executed: false,
      numerical_qualification_transferred: false, full_pytorch_rewrite_complete: false};
  }
  return {verify, controls};
}
if (typeof module !== "undefined") module.exports = constructorRelationVerifier;
