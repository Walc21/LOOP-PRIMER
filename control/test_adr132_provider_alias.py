"""ADR-132: a provider prefix and the name the gateway reports for it are one provider."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from article_loop.gateway_evidence import (
    luna_model_group, omniroute_identities, omniroute_reported_provider,
)
from article_loop.inference import InferenceConfigError, InferenceResult, ModelRegistry, provider_failure
from article_loop.inference_providers import validate_amkl_scope
from article_loop.omniroute_catalog import substitute, without_refused
from control.test_local_loopback_full_cycle import runner

EVIDENCE = {"reserved_cost_microunits": None, "quoted_cost_microunits": None}


def routing_for(producer, reviewer):
    selection = {**dict.fromkeys(runner.WORKER_ROLES, producer), **dict.fromkeys(runner.AMKL_REVIEW_ROLES, reviewer)}
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory).resolve() / "models.json"
        path.write_text(json.dumps(selection), encoding="utf-8")
        return runner._load_luna_models(path)


def target_for(routing, model):
    registry = ModelRegistry(routing, privacy_mode="scoped_remote")
    return next(target for target in registry.targets.values() if target.model == model)


def failure(target, served, upstream):
    result = InferenceResult("", 11, 7, 0, True, wall_time_seconds=1, finish_reason="stop",
                             served_model=served, served_upstream=upstream)
    return provider_failure(result, target, 12_000, EVIDENCE)


class ReportedProviderTests(unittest.TestCase):
    def test_only_the_proven_prefixes_are_renamed(self):
        for model, provider in (("agy/x", "antigravity"), ("antigravity/x", "antigravity"),
                                ("no-think/agy/x", "antigravity"), ("fb/x", "freebuff"), ("gld/x", "gitlab-duo"),
                                *((f"{prefix}/x", prefix) for prefix in (
                                    "chatgpt", "cu", "cx", "cxa", "cfp", "kg", "dva", "ddgw", "mmcode", "ollama"))):
            with self.subTest(model=model):
                self.assertEqual(omniroute_reported_provider(model), provider)

    def test_antigravity_reply_is_accepted_for_the_agy_prefix(self):
        """Reply observed on 2026-12-25 for `agy/gemini-helium-medium`."""
        routing, _ = routing_for("agy/gemini-helium-medium", "chatgpt/gpt-5.6-luna")
        target = target_for(routing, "agy/gemini-helium-medium")
        self.assertEqual(target.serving.reported_upstream, "antigravity")
        for upstream in ("antigravity", None):
            with self.subTest(upstream=upstream):
                self.assertIsNone(failure(target, "gemini-helium-medium", upstream))

    def test_another_provider_or_model_is_still_refused_for_the_agy_prefix(self):
        routing, _ = routing_for("agy/gemini-helium-medium", "chatgpt/gpt-5.6-luna")
        target = target_for(routing, "agy/gemini-helium-medium")
        for served, upstream in (
            *(("gemini-helium-medium", other) for other in ("chatgpt", "gemini", "freebuff", "antigravity2", "agy")),
            *((other, "antigravity") for other in (
                "gemini-helium-high", "agy/gemini-helium-medium", "gemini-4-neon-medium", "GEMINI-HELIUM-MEDIUM", None)),
        ):
            with self.subTest(served=served, upstream=upstream):
                self.assertEqual(failure(target, served, upstream), "PROVIDER_IDENTITY_MISMATCH")

    def test_chatgpt_prefix_is_unchanged(self):
        routing, _ = routing_for("agy/gemini-helium-medium", "chatgpt/gpt-5.6-luna")
        target = target_for(routing, "chatgpt/gpt-5.6-luna")
        self.assertEqual((target.serving.reported_upstream, target.independence_group), ("chatgpt", "gpt-5.6-luna"))
        self.assertIsNone(failure(target, "gpt-5.6-luna", "chatgpt"))
        for upstream in ("antigravity", "cx", "openai"):
            with self.subTest(upstream=upstream):
                self.assertEqual(failure(target, "gpt-5.6-luna", upstream), "PROVIDER_IDENTITY_MISMATCH")


class IndependenceTests(unittest.TestCase):
    def test_one_model_under_two_prefixes_cannot_produce_and_review(self):
        self.assertEqual(luna_model_group("agy/gemini-4-neon"), luna_model_group("antigravity/gemini-4-neon"))
        for pair in (("agy/gemini-4-neon", "antigravity/gemini-4-neon"),
                     ("antigravity/gemini-4-neon", "agy/gemini-4-neon")):
            with self.subTest(pair=pair), self.assertRaises(runner.LocalCycleError):
                routing_for(*pair)

    def test_distinct_models_of_one_provider_remain_independent(self):
        routing, _ = routing_for("agy/gemini-4-neon", "antigravity/claude-opus-5-5")
        self.assertEqual({target["independence_group"] for target in routing["targets"].values()},
                         {"antigravity:gemini-4-neon", "antigravity:claude-opus-5-5"})

    def test_substitution_treats_both_prefixes_as_one_provider(self):
        self.assertEqual(substitute("agy/gemini-4-neon-low", ["cx/gemini-4-neon-low", "antigravity/gemini-4-neon-high"]),
                         "antigravity/gemini-4-neon-high")
        self.assertEqual(without_refused(["agy/gemini-4-neon", "antigravity/gemini-4-neon-high", "cx/gpt-6-luna"],
                                         ["agy/gemini-4-neon"]), ["cx/gpt-6-luna"])


class FrozenPlanTests(unittest.TestCase):
    """A plan frozen before ADR-132 loads for audit and keeps its recorded refusal."""

    def test_raw_prefix_loads_but_the_reply_is_still_refused(self):
        routing, scope = routing_for("agy/gemini-helium-medium", "chatgpt/gpt-5.6-luna")
        for target in routing["targets"].values():
            if target["model"].startswith("agy/"):
                target["independence_group"] = "agy:gemini-helium-medium"
                target["serving"]["reported_upstream"] = "agy"
        target = target_for(routing, "agy/gemini-helium-medium")
        validate_amkl_scope(ModelRegistry(routing, privacy_mode="scoped_remote"), scope)
        self.assertEqual(failure(target, "gemini-helium-medium", "antigravity"), "PROVIDER_IDENTITY_MISMATCH")

    def test_group_and_expected_provider_cannot_be_mixed(self):
        self.assertEqual(set(omniroute_identities("agy/x")), {"agy", "antigravity"})
        self.assertEqual(omniroute_identities("chatgpt/gpt-6-luna-high"),
                         {"chatgpt": {"gpt-6-luna-high", "gpt-6-luna"}})
        original, _ = routing_for("agy/gemini-helium-medium", "chatgpt/gpt-5.6-luna")
        for group, reported in (("agy:gemini-helium-medium", "antigravity"),
                                ("antigravity:gemini-helium-medium", "agy"),
                                ("antigravity:gemini-helium-medium", "chatgpt")):
            routing = deepcopy(original)
            for target in routing["targets"].values():
                if target["model"].startswith("agy/"):
                    target["independence_group"] = group
                    target["serving"]["reported_upstream"] = reported
            with self.subTest(group=group, reported=reported), self.assertRaises(InferenceConfigError):
                ModelRegistry(routing, privacy_mode="scoped_remote")


if __name__ == "__main__":
    unittest.main()
