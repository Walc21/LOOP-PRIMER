"""ADR-072: the gateway catalog is verified before preflight approval and before every reservation."""
import http.client
import json
import os
from unittest import TestCase, mock

from article_loop import inference_backends as backends
from article_loop.inference import InferenceBackendError, InferenceConfigError
from control.test_amkl_luna_20128 import LUNA_20128_MODELS
from control.test_amkl_luna_exploratory import ExploratoryTransportTests
from control.test_inference_providers import SECRET


class _Socket:
    def getpeername(self):
        return ("127.0.0.1", 20128)


class _Response:
    def __init__(self, status=200, body=b""):
        self.status, self._body = status, body

    def read(self, limit=-1):
        return self._body[:limit] if limit >= 0 else self._body

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False


def _catalog(models=LUNA_20128_MODELS):
    return json.dumps({"object": "list", "data": [{"id": model} for model in models]}).encode()


def _connection(*, connect=None, response=None, getresponse=None):
    seen = {"requests": []}

    class Connection:
        def __init__(self, host, port, timeout=None):
            seen["timeout"] = timeout
            self.sock, self.auto_open = None, 1

        def connect(self):
            if connect is not None:
                raise connect
            self.sock = _Socket()

        def request(self, method, path, headers=None):
            seen["requests"].append((method, path, dict(headers or {})))

        def getresponse(self):
            if getresponse is not None:
                raise getresponse
            return response

        def close(self):
            seen["closed"] = True

    return Connection, seen


class CatalogCheckTests(TestCase):
    def setUp(self):
        patch = mock.patch.dict(os.environ, {"OMNIROUTE_API_KEY": SECRET})
        patch.start()
        self.addCleanup(patch.stop)

    def check(self, **kwargs):
        connection, seen = _connection(**kwargs)
        with mock.patch.object(backends.http.client, "HTTPConnection", connection):
            return backends.inspect_luna_catalog(LUNA_20128_MODELS), seen

    def test_available_gateway_lists_both_pinned_models_with_an_authenticated_get(self):
        result, seen = self.check(response=_Response(200, _catalog()))
        self.assertEqual(result["catalog_status"], "listed")
        self.assertEqual(set(result["listed_models"]), set(LUNA_20128_MODELS))
        method, path, headers = seen["requests"][0]
        self.assertEqual((method, path), ("GET", "/v1/models"))
        self.assertEqual(headers["Authorization"], "Bearer " + SECRET)
        self.assertNotIn(SECRET, json.dumps(result))

    def test_connection_refused(self):
        result, _ = self.check(connect=ConnectionRefusedError())
        self.assertEqual(result["catalog_status"], "unreachable")

    def test_peer_that_closes_the_connection_without_a_response(self):
        result, _ = self.check(getresponse=http.client.RemoteDisconnected("closed"))
        self.assertEqual(result["catalog_status"], "unreachable")

    def test_timeout(self):
        result, seen = self.check(connect=TimeoutError())
        self.assertEqual(result["catalog_status"], "timeout")
        self.assertEqual(seen.get("timeout"), 4)

    def test_http_status_other_than_200(self):
        result, _ = self.check(response=_Response(503, b"{}"))
        self.assertEqual((result["catalog_status"], result["http_status"]), ("http_error", 503))

    def test_invalid_json(self):
        result, _ = self.check(response=_Response(200, b"<html>not json"))
        self.assertEqual(result["catalog_status"], "invalid_catalog")

    def test_catalog_that_echoes_the_credential_is_refused(self):
        result, _ = self.check(response=_Response(200, _catalog() + SECRET.encode()))
        self.assertEqual(result["catalog_status"], "invalid_catalog")

    def test_missing_model(self):
        for models in (LUNA_20128_MODELS[:1], LUNA_20128_MODELS[1:], ()):
            result, _ = self.check(response=_Response(200, _catalog(models)))
            self.assertEqual(result["catalog_status"], "missing_or_ambiguous_model")

    def test_missing_credential_never_opens_a_connection(self):
        connection, seen = _connection(response=_Response(200, _catalog()))
        with (mock.patch.dict(os.environ, {}, clear=True),
              mock.patch.object(backends.http.client, "HTTPConnection", connection)):
            result = backends.inspect_luna_catalog(LUNA_20128_MODELS)
        self.assertEqual(result["catalog_status"], "credential_missing")
        self.assertEqual(seen["requests"], [])


class _NoInferenceTests(ExploratoryTransportTests):
    """Reuses the Luna runtime fixture; the inherited transport tests are not repeated."""


for _name in [name for name in dir(ExploratoryTransportTests) if name.startswith("test_")]:
    setattr(_NoInferenceTests, _name, None)


class PreDispatchTests(_NoInferenceTests):
    def setUp(self):
        super().setUp()
        self.statuses = []
        patch = mock.patch.object(backends, "inspect_luna_catalog",
                                  side_effect=lambda models: {"catalog_status": self.statuses.pop(0)})
        patch.start()
        self.addCleanup(patch.stop)

    def reservations(self):
        return self.runtime.ledger._state_locked()["reservations"]

    def events(self, name):
        path = self.runtime.ledger.logger.log_dir
        return [line for file in path.glob("*.jsonl") for line in file.read_text().splitlines()
                if f'"event_type":"{name}"' in line]

    def test_available_gateway_reserves_and_dispatches_once(self):
        self.statuses = ["listed"]
        self.configure()
        self.runtime.execute(self.request_value, live=True)
        self.assertEqual(len(self.reservations()), 1)
        self.assertEqual(self.methods, ["POST"])
        self.assertEqual(self.events("gateway_unavailable"), [])

    def test_direct_start_can_post_without_catalog_when_selected(self):
        self.configure(direct_start=True, skip_luna_catalog=True)
        receipt = self.runtime.execute(self.request_value, live=True)["receipt"]
        self.assertEqual(self.methods, ["POST"])
        self.assertEqual(self.posts[0]["model"], "chatgpt/gpt-6-luna")
        self.assertEqual(receipt["model"], "chatgpt/gpt-6-luna")
        self.assertEqual(self.reservation()["status"], "RECONCILED")

    def test_historical_profile_cannot_skip_catalog(self):
        with self.assertRaisesRegex(InferenceConfigError, "requires direct-start OmniRoute Luna"):
            self.configure(skip_luna_catalog=True)

    def test_unavailable_gateway_opens_no_reservation_and_sends_nothing(self):
        for status in ("unreachable", "timeout", "http_error", "invalid_catalog",
                       "missing_or_ambiguous_model", "credential_missing"):
            with self.subTest(status=status):
                self.statuses = [status]
                self.configure()
                with self.assertRaises(InferenceBackendError) as raised:
                    self.runtime.execute(self.request_value, live=True)
                self.assertFalse(raised.exception.sent)
                self.assertIn("gateway_unavailable", str(raised.exception))
                self.assertEqual(self.reservations(), {})
                self.assertEqual((self.methods, self.posts), ([], []))
        self.assertTrue(self.events("gateway_unavailable"))

    def test_gateway_that_drops_between_preflight_and_dispatch_reserves_nothing(self):
        # The preflight (first answer) saw the gateway; the pre-dispatch check (second) does not.
        self.statuses = ["listed", "unreachable"]
        preflight = backends.inspect_luna_catalog(LUNA_20128_MODELS)
        self.assertEqual(preflight["catalog_status"], "listed")
        self.configure()
        with self.assertRaises(InferenceBackendError):
            self.runtime.execute(self.request_value, live=True)
        self.assertEqual(self.reservations(), {})
        self.assertEqual(self.posts, [])

    def test_no_retry_and_no_fallback_after_unavailability(self):
        self.statuses = ["unreachable", "listed"]
        self.configure()
        with self.assertRaises(InferenceBackendError):
            self.runtime.execute(self.request_value, live=True)
        self.assertEqual(self.statuses, ["listed"])  # exactly one check, nothing retried
        self.assertEqual(self.posts, [])


class PreflightGateTests(TestCase):
    def test_runner_preflight_is_not_ready_without_a_listed_catalog(self):
        import inspect
        from scripts import local_loopback_full_cycle as runner
        source = inspect.getsource(runner.preflight)
        self.assertIn('gateway["catalog_status"] == "listed"', source)
        self.assertIn("inspect_luna_catalog(_luna_models(registry))", source)
