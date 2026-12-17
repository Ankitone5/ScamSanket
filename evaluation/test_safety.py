"""Regression checks for trusted HTTPS, batching, privacy and the live adapter."""
import json
import os
import ssl
import unittest
import urllib.error
from unittest.mock import patch

from src import brain, search


class IntegrationSafety(unittest.TestCase):
    def test_verified_transport(self):
        context = brain.tls_context()
        self.assertTrue(context.check_hostname)
        self.assertEqual(context.verify_mode, ssl.CERT_REQUIRED)
        self.assertGreater(context.cert_store_stats()["x509_ca"], 0)
        self.assertIsNone(brain.NoRedirect().redirect_request(None))

    def test_tls_failure_stops(self):
        err = ssl.SSLCertVerificationError()
        err.verify_code = 10
        with patch("src.brain.api_opener") as opener:
            opener.return_value.open.side_effect = urllib.error.URLError(err)
            with self.assertRaisesRegex(brain.ModelError, "verify code 10"):
                brain.embed(["fictional guide"], "fixture")
            self.assertEqual(opener.return_value.open.call_count, 1)

    def test_timeout_limits_and_redaction(self):
        for setting, expected in [("999", 120), ("0", 5), ("oops", 60)]:
            with patch.dict(os.environ, SCAMSANKET_TIMEOUT=setting), patch("src.brain.api_opener") as op:
                send = op.return_value.open
                send.side_effect = TimeoutError("sensitive body")
                with self.assertRaisesRegex(brain.ModelError, "TIMEOUT") as exc:
                    brain.embed(["private input"], "test-credential")
                self.assertEqual(send.call_args.kwargs["timeout"], expected)
                self.assertEqual(send.call_count, 1)
                for private in ("sensitive body", "private input", "test-credential"):
                    self.assertNotIn(private, str(exc.exception))

    def test_batch_request_and_order(self):
        with patch("src.brain.api_opener") as op:
            send = op.return_value.open
            reply = send.return_value.__enter__.return_value
            reply.read.return_value = b'{"data":[{"index":1,"embedding":[0,2]},{"index":0,"embedding":[3,4]}]}'
            self.assertEqual(brain.embed(["one", "two"], "fixture"), [[.6, .8], [0, 1]])
            req = send.call_args.args[0]
            self.assertEqual(req.get_header("User-agent"), "ScamSanket/1.0")
            self.assertEqual(json.loads(req.data), {"model":"param2-embedding","input":["one","two"]})

    def test_cosine_batch_boundaries_cache_masking(self):
        def vectors(texts, key, query):
            if query:
                return [brain.normalize([3, 4]) for _ in texts]
            return [brain.normalize([0, 2] if t == search.TEXTS[0] else [-3, 0]) for t in texts]
        with patch("src.brain.embed", side_effect=vectors) as send:
            engine = search.Engine("fixture")
            engine.size = 3
            ranks = engine.semantic(["phone 9876543210", "hello", "third", "fourth"])
            self.assertEqual(ranks[0][0], ("sim", .8))
            self.assertAlmostEqual(ranks[0][1][1], -.6)
            engine.semantic(["address x@y.invalid"])
            self.assertEqual([len(c.args[0]) for c in send.call_args_list], [3,3,2,3,1,1])
            self.assertEqual(send.call_args_list[3].args[0][0], "phone")
            self.assertEqual(send.call_args.args[0], ["address"])

    def test_dimension_change(self):
        engine = search.Engine("fixture")
        engine.docs = [[1, 0]] * len(search.IDS)
        with patch("src.brain.embed", return_value=[[1, 0, 0]]):
            with self.assertRaisesRegex(brain.ModelError, "Dimension mismatch"):
                engine.semantic(["sample"])

    def test_ambiguous_and_unrelated(self):
        self.assertEqual(search.choose([("remote", .75), ("receive", .74)], [.5, .02]), "none")
        self.assertEqual(search.choose([("tower", .18), ("power", .05)], [.5, .02]), "none")


class Consent(unittest.TestCase):
    def test_old_offline_tab_cannot_trigger_live_inference(self):
        import threading
        import urllib.request
        from src import server
        engine = search.Engine("fixture")
        engine.gates["param2"] = [.7, 0]
        client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with server.make_server(engine, 0) as app, patch("src.brain.embed") as embed:
            worker = threading.Thread(target=app.serve_forever, daemon=True)
            worker.start()
            try:
                url = f"http://127.0.0.1:{app.server_port}"
                for mode in (None, "offline", "live"):
                    headers = {"Origin":url, "X-ScamSanket":"local", "Content-Type":"application/json"}
                    if mode:
                        headers["X-ScamSanket-Mode"] = mode
                    req = urllib.request.Request(url+"/check", data=b'{"text":"example query"}', headers=headers)
                    if mode == "live":
                        embed.side_effect = brain.ModelError("Timeout")
                        with client.open(req, timeout=3) as response:
                            self.assertEqual(json.load(response)["result"], "none")
                        embed.assert_called_once()
                    else:
                        with self.assertRaises(urllib.error.HTTPError) as exc:
                            client.open(req, timeout=3)
                        self.assertEqual(exc.exception.code, 409)
                        embed.assert_not_called()
            finally:
                app.shutdown()
                worker.join()
