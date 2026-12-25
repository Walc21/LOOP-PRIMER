"""ADR-128: live catalog classification, alias resolution and pre-plan substitution."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock
from unittest.mock import Mock, patch

from article_loop import inference_backends as backends
from article_loop.gateway_evidence import luna_model_group, omniroute_model_parts, omniroute_served_models
from article_loop.maintenance_harness import authorized, policy
from article_loop.omniroute_catalog import classify, context_limits, resolve_selection, substitute, without_refused
from control.test_adr072_gateway_availability import SECRET, _connection, _Response
from control.test_local_loopback_full_cycle import runner
from scripts import loop_primer_terminal as terminal

ROWS = [
    {"id": "chatgpt/gpt-6-luna"}, {"id": "chatgpt/gpt-6-luna-high"}, {"id": "chatgpt/gpt-5.6-luna"},
    {"id": "chatgpt/gpt-6-sol"}, {"id": "cx/gpt-6-luna"}, {"id": "codex/gpt-6-luna", "parent": "cx/gpt-6-luna"},
    {"id": "gpt-6-luna", "parent": "codex/gpt-6-luna"},
    {"id": "cfp/zai-org/glm-5.2"}, {"id": "kg/nvidia/nemotron:free"},
    {"id": "cu/opus"}, {"id": "cursor/opus", "parent": "cu/opus"},
    {"id": "no-think/cu/opus"}, {"id": "no-think/cursor/opus", "parent": "cu/opus"},
    {"id": "auto/best"}, {"id": "cu/auto-cost"}, {"id": "dva/adaptive"}, {"id": "kg/kilo-auto/free"},
    {"id": "kg/openrouter/free"}, {"id": "local-rodizio", "owned_by": "combo"},
    {"id": "codex/image", "type": "image"}, {"id": "x/embed", "type": "embedding"},
    {"id": "x/veo", "output_modalities": ["video"]}, {"id": "x/twice"}, {"id": "x/twice"},
]


class CatalogTests(unittest.TestCase):
    def test_every_provider_is_selectable_and_aliases_point_to_the_reported_prefix(self):
        catalog = classify(ROWS)
        self.assertEqual(catalog["models"], [
            "chatgpt/gpt-6-luna", "chatgpt/gpt-6-luna-high", "chatgpt/gpt-5.6-luna", "chatgpt/gpt-6-sol",
            "cx/gpt-6-luna", "cfp/zai-org/glm-5.2", "kg/nvidia/nemotron:free", "cu/opus", "no-think/cu/opus"])
        self.assertEqual(catalog["aliases"], {
            "codex/gpt-6-luna": "cx/gpt-6-luna", "gpt-6-luna": "cx/gpt-6-luna",
            "cursor/opus": "cu/opus", "no-think/cursor/opus": "no-think/cu/opus"})
        self.assertEqual(catalog["excluded"], {"ambiguous": 2, "non_text": 3, "dynamic_or_unsupported": 6})

    def test_parent_cycle_terminates(self):
        classify([{"id": "a/x", "parent": "b/x"}, {"id": "b/x", "parent": "a/x"}])

    def test_identity_of_nested_and_no_think_models(self):
        self.assertEqual(omniroute_model_parts("cfp/zai-org/glm-5.2"), ("cfp", "zai-org/glm-5.2"))
        self.assertEqual(omniroute_model_parts("no-think/cu/opus"), ("cu", "opus"))
        self.assertEqual(omniroute_served_models("no-think/cu/opus-high"), {"opus-high", "opus"})
        self.assertEqual(luna_model_group("cfp/zai-org/glm-5.2"), "cfp:zai-org:glm-5.2")
        self.assertNotEqual(luna_model_group("no-think/cu/opus"), luna_model_group("cu/opus"))
        for dynamic in ("auto/best", "cu/auto-cost", "kg/kilo-auto/free", "no-think/auto/x", "no-think/opus", "opus"):
            with self.subTest(model=dynamic), self.assertRaises(ValueError):
                omniroute_model_parts(dynamic)

    def test_frozen_route_expects_the_provider_the_gateway_reports(self):
        selection = {role: "cfp/zai-org/glm-5.2" for role in runner.WORKER_ROLES}
        selection.update({role: "no-think/cu/opus" for role in runner.AMKL_REVIEW_ROLES})
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory).resolve() / "models.json"
            path.write_text(json.dumps(selection), encoding="utf-8")
            routing, _ = runner._load_luna_models(path)
        reported = {target["model"]: target["serving"]["reported_upstream"] for target in routing["targets"].values()}
        self.assertEqual(reported, {"cfp/zai-org/glm-5.2": "cfp", "no-think/cu/opus": "cu"})
        runner.ModelRegistry(routing, privacy_mode="scoped_remote")


class GatewayListingTests(unittest.TestCase):
    def test_listing_uses_one_get_and_never_returns_the_credential(self):
        connection, seen = _connection(response=_Response(200, json.dumps({"data": ROWS}).encode()))
        with patch.object(backends.http.client, "HTTPConnection", connection):
            report = backends.list_luna_models(SECRET)
        self.assertEqual((report["catalog_status"], len(report["models"])), ("listed", 9))
        self.assertEqual([request[:2] for request in seen["requests"]], [("GET", "/v1/models")])
        self.assertEqual(seen["timeout"], 15)
        self.assertNotIn(SECRET, json.dumps(report))

    def test_alias_and_non_text_models_are_refused_before_dispatch(self):
        for model in ("cursor/opus", "codex/image"):
            connection, _ = _connection(response=_Response(200, json.dumps({"data": ROWS}).encode()))
            with (self.subTest(model=model), patch.object(backends.http.client, "HTTPConnection", connection),
                  mock.patch.dict(backends.os.environ, {"OMNIROUTE_API_KEY": SECRET})):
                self.assertEqual(backends.inspect_luna_catalog((model,))["catalog_status"],
                                 "missing_or_ambiguous_model")


class ContextWindowTests(unittest.TestCase):
    """ADR-133: the plan uses the window the gateway reports for each model."""

    def test_smallest_positive_figure_wins_and_unusable_ones_are_left_out(self):
        rows = [{"id": "a/x", "context_length": 400000, "max_input_tokens": 272000},
                {"id": "a/y", "context_length": 1048576},
                {"id": "a/z", "context_length": None, "max_input_tokens": True}, {"id": "a/w", "context_length": 0},
                {"id": "a/other", "context_length": 5}]
        self.assertEqual(context_limits(rows, ("a/x", "a/y", "a/z", "a/w")),
                         {"a/x": 272000, "a/y": 1048576})


class RefusalTests(unittest.TestCase):
    """Bodies observed on 2026-12-25, one call per provider."""

    def detail(self, status, message, code=None):
        body = {"error": {"message": message, **({"code": code} if code else {})}}
        return backends._luna_http_detail(status, json.dumps(body).encode())

    def test_provider_without_setup_or_login_is_not_a_gateway_key_problem(self):
        for status, message, code in (
            (503, "[503]: Codex app-server transport is not configured (missing url or token)",
             "codex_app_server_unconfigured"),
            (503, "[503]: Devin agentic bridge is not configured: set DEVIN_AGENTIC_HOME", "devin_bridge_not_configured"),
            (503, "[503]: Cloudflare Playground needs Playwright and its Chromium browser.", "HTTP_503"),
            (503, "[503]: DuckDuckGo AI Chat needs the browser pool", "service_unavailable"),
            (401, "[401]: MiniMax gateway rejected the request (401): auth profile not found", "invalid_api_key"),
        ):
            with self.subTest(message=message):
                self.assertEqual(self.detail(status, message, code), "gateway_provider_unavailable")

    def test_relayed_missing_model_is_a_model_refusal(self):
        for message in ("[ollama/qwen3.5:2b] [404]: model 'qwen3.5:2b' not found (reset after 2m)",
                        "[cursor/gpt-5.6-luna-low] [404]: Cursor model not found: AI Model Not Found"):
            with self.subTest(message=message):
                self.assertEqual(self.detail(404, message), "gateway_model_rejected")

    def test_gateway_key_and_transient_failures_keep_their_meaning(self):
        self.assertEqual(self.detail(401, "Authentication required", "AUTH_002"), "http_401_auth_rejected")
        self.assertEqual(self.detail(503, "[503]: upstream overloaded"), "http_503_provider_error")

    def test_unavailable_provider_asks_for_models_and_leaves_the_list(self):
        error = runner._terminal_gateway_rejection("gateway_provider_unavailable", model="cxa/gpt-6-luna", sent=True)
        self.assertEqual(error.correction, {"field": "models", "models": ["cxa/gpt-6-luna"], "after_dispatch": True,
                                            "provider_unavailable": True})
        models = ["cxa/gpt-6-luna", "cxa/gpt-6-sol", "no-think/cxa/x", "cx/gpt-6-luna"]
        remaining = without_refused(models, (), {"cxa/gpt-6-luna"})
        self.assertEqual(remaining, ["cx/gpt-6-luna"])
        self.assertEqual(substitute("cxa/gpt-6-luna", remaining), "cx/gpt-6-luna")


class SubstitutionTests(unittest.TestCase):
    def test_order_is_same_family_then_same_provider_then_other_provider(self):
        available = ["cx/gpt-6-luna", "chatgpt/gpt-5.6-luna", "chatgpt/gpt-6-luna-low", "chatgpt/gpt-6-luna-high"]
        lost = "chatgpt/gpt-6-luna-xhigh"
        self.assertEqual(substitute(lost, available), "chatgpt/gpt-6-luna-high")
        self.assertEqual(substitute(lost, available[:2]), "chatgpt/gpt-5.6-luna")
        self.assertEqual(substitute(lost, available[:1]), "cx/gpt-6-luna")
        self.assertIsNone(substitute(lost, ["cfp/zai-org/glm-5.2"]))

    def test_refusal_drops_the_family_at_that_provider_but_absence_does_not(self):
        models = ["chatgpt/gpt-6-luna", "chatgpt/gpt-6-luna-low", "cx/gpt-6-luna", "chatgpt/gpt-6-sol"]
        self.assertEqual(without_refused(models, {"chatgpt/gpt-6-luna"}), models[2:])
        self.assertEqual(without_refused(models[1:], {"chatgpt/gpt-6-luna"}), models[1:])

    def test_rival_family_is_never_used_even_from_another_provider(self):
        available = ["chatgpt/gpt-5.6-luna-high", "cx/gpt-5.6-luna", "chatgpt/gpt-6-sol"]
        self.assertEqual(substitute("chatgpt/gpt-6-luna", available, rivals=["cx/gpt-5.6-luna"]), "chatgpt/gpt-6-sol")

    def test_selection_keeps_what_exists_renames_aliases_and_preserves_independence(self):
        choices = {"W1": "cursor/opus", "W2": "chatgpt/gpt-9", "W3": "chatgpt/gpt-9",
                   "J1": "chatgpt/gpt-5.6-luna", "J2": "gone/unique"}
        catalog = classify(ROWS)
        resolved, replaced, lost = resolve_selection(choices, catalog["models"], catalog["aliases"],
                                                     (("W1", "W2", "W3"), ("J1", "J2")))
        self.assertEqual((resolved["W1"], resolved["J1"]), ("cu/opus", "chatgpt/gpt-5.6-luna"))
        self.assertEqual(resolved["W2"], resolved["W3"])
        self.assertIn(resolved["W2"], ("chatgpt/gpt-6-luna", "chatgpt/gpt-6-sol"))
        self.assertEqual(replaced, {"W2": "chatgpt/gpt-9", "W3": "chatgpt/gpt-9"})
        self.assertEqual((lost, resolved["J2"]), (("J2",), "gone/unique"))


class TerminalCatalogTests(unittest.TestCase):
    def setUp(self):
        self.screen = Mock()
        self.screen.getmaxyx.return_value = (30, 110)

    def test_live_catalog_replaces_the_versioned_list(self):
        report = {"catalog_status": "listed", "models": ["cu/opus"], "aliases": {"cursor/opus": "cu/opus"}}
        with patch.object(terminal, "list_luna_models", return_value=report), patch.object(terminal, "draw"):
            self.assertEqual(terminal.load_catalog(self.screen, runner.ROOT, "k"),
                             (["cu/opus"], {"cursor/opus": "cu/opus"}, True, "k"))

    def test_refused_key_is_asked_again_and_outage_falls_back_with_a_notice(self):
        reports = [{"catalog_status": "http_error", "http_status": 401, "models": []},
                   {"catalog_status": "unreachable", "models": []}]
        with (patch.object(terminal, "list_luna_models", side_effect=reports) as listing,
              patch.object(terminal, "draw"), patch.object(terminal, "notice") as notice,
              patch.object(terminal, "ask_key", return_value="second")):
            models, aliases, live, key = terminal.load_catalog(self.screen, runner.ROOT, "first")
        self.assertEqual([call.args[0] for call in listing.call_args_list], ["first", "second"])
        self.assertEqual((len(models), aliases, live, key), (62, {}, False, "second"))
        self.assertIn("offline", str(notice.call_args))

    def test_typed_alias_is_renamed_and_unknown_model_is_refused(self):
        models = ["cu/opus", "chatgpt/gpt-6-luna"]
        choices = {role: models[role in runner.AMKL_REVIEW_ROLES] for role in terminal.ROLE_IDS}
        self.screen.get_wch.side_effect = ["m", "m", "\n"]
        with (patch.object(terminal, "draw") as draw,
              patch.object(terminal, "field", side_effect=["cursor/opus", "cu/inexistente"])):
            result = terminal.pick_models(self.screen, models, choices, aliases={"cursor/opus": "cu/opus"}, live=True)
        self.assertEqual(result["W11"], "cu/opus")
        self.assertEqual(models, ["cu/opus", "chatgpt/gpt-6-luna"])
        self.assertIn("não oferece cu/inexistente", str(draw.call_args))

    def test_replacement_is_visible(self):
        models = ["cu/opus", "chatgpt/gpt-6-luna"]
        choices = {role: models[role in runner.AMKL_REVIEW_ROLES] for role in terminal.ROLE_IDS}
        self.screen.get_wch.side_effect = ["\n"]
        with patch.object(terminal, "draw") as draw:
            terminal.pick_models(self.screen, models, choices, live=True, replaced={"W11": "cu/perdido"})
        self.assertIn("trocado: era cu/perdido", str(draw.call_args))


class MaintenanceModelTests(unittest.TestCase):
    def test_plan_freezes_the_default_or_its_substitute(self):
        default = runner.maintenance_harness.MODEL
        self.assertEqual(terminal.maintenance_arguments([default]), ["--maintenance"])
        self.assertEqual(terminal.maintenance_arguments(["chatgpt/gpt-6-luna"]),
                         ["--maintenance", "--maintenance-model", "chatgpt/gpt-6-luna"])
        self.assertEqual(terminal.maintenance_arguments(["cu/opus"]), [])
        self.assertTrue(authorized({"maintenance": policy("cu/opus")}))
        for value in (None, {**policy(), "model": "auto/best"}, {**policy(), "model": None},
                      {**policy(), "calls_per_attempt": 2}):
            self.assertFalse(authorized({"maintenance": value}))


if __name__ == "__main__":
    unittest.main()
