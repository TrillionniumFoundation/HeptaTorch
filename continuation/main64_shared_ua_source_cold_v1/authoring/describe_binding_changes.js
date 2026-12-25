function describeBoundSharedCold(H, before, after, allowed) {
  "use strict";
  const need = (x, m) => { if (!x) throw Error(m); };
  const canon = x => Array.isArray(x) ? x.map(canon) : x && typeof x === "object"
    ? Object.fromEntries(Object.keys(x).sort().map(k => [k, canon(x[k])])) : x;
  const same = (x, y) => JSON.stringify(canon(x)) === JSON.stringify(canon(y));
  const clone = x => JSON.parse(JSON.stringify(x));
  const definitions = text => {
    const matches = [...text.matchAll(/^def ([A-Za-z_]\w*)\(/gm)];
    const answer = {};
    for (let i = 0; i < matches.length; ++i) {
      const current = matches[i];
      need(!(current[1] in answer), "unique top-level Python definition");
      let stop = matches[i + 1]?.index ?? text.length;
      const guard = text.indexOf('\nif __name__ == "__main__":', current.index);
      if (guard >= 0 && guard < stop) stop = guard;
      answer[current[1]] = text.slice(current.index, stop);
    }
    return answer;
  };
  const program = (old, current, expectedChanged) => {
    let forward = old, inverse = current.raw;
    for (const row of current.edits) {
      need(forward.split(row.before).length - 1 === row.occurrences, "whole forward literal count " + row.label);
      forward = forward.split(row.before).join(row.after);
    }
    need(forward === current.raw, "entire forward program equality");
    for (const row of [...current.edits].reverse()) {
      need(inverse.split(row.after).length - 1 === row.occurrences, "whole inverse literal count " + row.label);
      inverse = inverse.split(row.after).join(row.before);
    }
    need(inverse === old, "entire inverse program equality");
    const left = definitions(old), right = definitions(current.raw);
    need(same(Object.keys(left), Object.keys(right)), "all original Python definition names and order");
    const changed = Object.keys(left).filter(k => left[k] !== right[k]);
    need(same(changed, expectedChanged), "only exact authorized complete definitions change");
    return {
      before: H.identity(old), after: H.identity(current.raw),
      complete_literal_edits: current.edits,
      complete_definitions: Object.keys(left).map(name => ({
        name, unchanged: left[name] === right[name],
        before: H.identity(left[name]), after: H.identity(right[name])
      })),
      changed_definition_names: changed,
      whole_forward_and_inverse_equal: true
    };
  };
  const json = (oldRaw, newRaw, names) => {
    const left = JSON.parse(oldRaw), right = JSON.parse(newRaw);
    need(JSON.stringify(left, null, 2) + "\n" === oldRaw &&
         JSON.stringify(right, null, 2) + "\n" === newRaw, "whole original and candidate canonical JSON");
    need(same(Object.keys(left), Object.keys(right)), "original complete top-level JSON key order");
    const changed = Object.keys(left).filter(k => !same(left[k], right[k]));
    need(changed.every(k => names.includes(k)), "only declared JSON fields change");
    const edits = changed.map(key => ({key, before: left[key], after: right[key]}));
    let forward = clone(left), inverse = clone(right);
    for (const e of edits) {
      need(same(forward[e.key], e.before), "whole JSON before value");
      forward[e.key] = clone(e.after);
    }
    for (const e of [...edits].reverse()) {
      need(same(inverse[e.key], e.after), "whole JSON inverse before value");
      inverse[e.key] = clone(e.before);
    }
    need(JSON.stringify(forward, null, 2) + "\n" === newRaw &&
         JSON.stringify(inverse, null, 2) + "\n" === oldRaw, "whole JSON forward and inverse byte equality");
    return {before: H.identity(oldRaw), after: H.identity(newRaw),
      complete_top_level_edits: edits,
      unchanged_top_level_fields: Object.keys(left).filter(k => !changed.includes(k)),
      whole_forward_and_inverse_equal: true};
  };
  return {
    Q: program(before.Q, after.Q, allowed.Qfunctions),
    controller: program(before.W, after.W, allowed.Wfunctions),
    preflight: program(before.PF, after.PF, allowed.PFfunctions),
    Qinput: json(before.Iraw, after.I.raw, allowed.Ifields),
    Winput: json(before.WIraw, after.WI.raw, allowed.WIfields)
  };
}
