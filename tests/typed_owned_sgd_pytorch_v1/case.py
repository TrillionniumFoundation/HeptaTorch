"""Execute the public step against unchanged independent actual Torch rows."""
import json


def make_case(parent, frontend, need, sha, words):
    class PublicStepCase(parent):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self.public_steps = []
            self.exact_state_comparisons = []

        def audit(self, label):
            super().audit(label)
            expected, = [row for row in self.reference["events"] if row["label"] == label]
            inventory = self.state_inventory[-1]["words"]
            need(inventory[1] in (0, 1), "canonical actual native state presence")
            observed = dict(state_entries=inventory[1], state_entry_exists=bool(inventory[1]),
                state_fields=([] if inventory[2] == 0 else ["momentum_buffer"]) if inventory[1] else None)
            wanted = {key: expected["relationships"][key] for key in observed}
            need(observed == wanted, (label, "exact independently observed Torch state dictionary", observed, wanted))
            need(not self.namespace_differences and not self.mismatches,
                 "new public entry must match actual state and every raw tensor image")
            self.exact_state_comparisons.append(dict(event=label, observed=observed, expected_actual_torch=wanted))

        def public_step(self, label, expected_error=None, readonly=False):
            before = self.owner(label + "-public-before")
            exchanges = []
            handle = self.optimizer
            expected_request = self.wire.packet([(72, handle, 1, 0, 0, 0, 0, 0)])

            def exchange(raw):
                need(type(raw) is bytes and raw == expected_request and not exchanges,
                     "the actual public frontend sends exactly one mode-1 command")
                response = self.session.exchange(raw)
                status, records = self.wire.parse(response)
                need(status == 0 and len(records) == 1 and records[0]["opcode"] == 72,
                     "native transport admitted this actual public step")
                exchanges.append(dict(request=raw, response=response, record=records[0]))
                return response

            api = frontend.OwnedSGDStep(exchange, handle)
            error = None
            outcome = None
            try:
                result = api.step()
                need(result is None, "successful public SGD.step returns None")
            except frontend.OptimizerTransportError:
                raise
            except RuntimeError as caught:
                error = dict(type=type(caught).__name__, message=str(caught))
                outcome = getattr(caught, "optimizer_result", None)
                need(outcome is not None and outcome.success is False,
                     "the public API raised the decoded native optimizer exception")
            need(len(exchanges) == 1, "exactly one actual native exchange per public call")
            call = exchanges[0]
            record = call["record"]
            expected_payload = [1, 0, 0, 0, 0, 0, 0, 0]
            if expected_error is not None:
                kind = 1 if self.sample["weight_decay_f32_bits"] else 2
                coefficient = self.sample["weight_decay_f32_bits" if kind == 1 else "lr_f32_bits"]
                expected_payload = [1, 1, 1, kind, 0, 0, self.sample["dtype"], coefficient]
                need(outcome is not None, "a caught native exception cannot be reported as None success")
            need(error == expected_error, (label, "actual Python RuntimeError class and message", error, expected_error))
            need(record["value"] == int(expected_error is None)
                 and words(record["payload"]) == expected_payload, "complete actual mode-1 outcome and exception location")
            after = self.owner(label + "-public-after")
            unchanged = before["length"] == after["length"] and before["bytes"] == after["bytes"]
            if readonly:
                need(unchanged, "a public all-None step preserves every complete Owner byte")
            self.calls.append(dict(label=label, frame=self.session.frames, expected_status=0, actual_status=0,
                request_sha256=sha(call["request"]), response_sha256=sha(call["response"]), commands=1,
                public_frontend_invoked=True, request_mode=1, whole_owner_unchanged=unchanged))
            self.public_steps.append(dict(label=label, request_sha256=sha(call["request"]),
                response_sha256=sha(call["response"]), transport_status=0,
                returned_none=error is None, raised=error, payload_words=expected_payload,
                observed_native_value=record["value"], complete_owner_unchanged=unchanged))

        def execute(self):
            self.setup()
            self.audit("initial")
            self.controls()
            self.public_step("initial-none-step", readonly=True)
            self.none_steps += 1
            self.audit("initial-none-step")
            self.install_gradient(0)
            self.audit("bound-0")
            expected = self.reference["step"]
            need(expected["status"] in ("succeeded", "raised"), "complete original actual step outcome")
            error = None if expected["status"] == "succeeded" else {key: expected[key] for key in ("type", "message")}
            if error is not None:
                self.call([self.sgd()], "preserved-legacy-atomic-refusal", error=7)
            bad = (229, 1, 99, self.tokens["parameter"], 0, 0, 0, 0)
            self.call([(72, self.optimizer, 1, 0, 0, 0, 0, 0), bad], "captured-then-late-protocol-error", error=7)
            self.public_step("first-attempt", expected_error=error)
            if error is None:
                self.updates += 1
                self.publish_buffer()
            self.audit("after-first-attempt")
            self.clear("cleanup-clear")
            self.public_step("none-after-clear-native-control", readonly=True)
            self.none_steps += 1
            self.drop_optimizer()
            self.reclaim()
            self.session.finish()
            self.closed = True
            self.save()
            need(len(self.events) == len(self.exact_state_comparisons) == 4
                 and len(self.public_steps) == 3 and self.none_steps == 2
                 and self.updates == int(error is None), "all original four actual events plus explicit native None control")
            return dict(id=self.sample["id"], status="PASS_PUBLIC_MODE1_STEP_AND_ACTUAL_TORCH_CASE",
                frames=self.session.frames, public_step_calls=3, actual_torch_events_compared=4,
                exact_actual_state_maps_compared=4, parameter_updates=self.updates,
                caught_runtime_errors=int(error is not None), none_gradient_steps=self.none_steps,
                reference_image_mismatches=0, reference_state_mismatches=0,
                exact_owner_refusals=self.refusals, owner_observations=len(self.owners),
                complete_reclamation=True, all_eight_tables_accounted=True,
                post_clear_none_is_separate_native_control=True)

        def save(self):
            super().save()
            for filename, value in (("public-steps.json", self.public_steps),
                                    ("actual-state-comparisons.json", self.exact_state_comparisons)):
                (self.output / filename).write_text(json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n")
    return PublicStepCase
