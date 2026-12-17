"""Offline checks for the saved public benchmark and the local privacy boundary."""
import json
import threading
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch

from src import brain, evidence, measure, search, server


class PublicDemos(unittest.TestCase):
    @unittest.skipUnless((measure.OUT / "param2.csv").exists(), "No live evaluation on disk")
    def test_replay_uses_no_api_and_matches_sources(self):
        with patch.object(brain, "embed", side_effect=AssertionError("Unexpected API call")):
            report = evidence.load()
            self.assertEqual(len(report["examples"]), report["metrics"]["param2"]["n"])
            for x in report["examples"]:
                self.assertEqual(x["keyword"], search.keywords(x["text"]))
                if "param2" in x:
                    self.assertEqual({i for i,_ in x["param2"]}, set(search.IDS))
                    self.assertEqual(x["result"], search.choose(x["param2"], report["metrics"]["param2"]["gate"]))

    def test_demo_cases_cover_four_inputs(self):
        rows = evidence.samples()
        self.assertEqual(len(rows), 8)
        for topic in ("tower", "receive"):
            self.assertEqual({x["lang"] for x in rows if x["expected"]==topic}, {"en","hi","mr","hinglish"})

    def test_incompatible_evidence_hidden(self):
        with patch.object(evidence, "signature", return_value="stale"):
            self.assertIsNone(evidence.available())

    def test_live_keeps_full_order(self):
        engine = search.Engine("test-only")
        engine.gates["param2"] = [.5, .01]
        ordered = search.ranking([v/10 for v in range(len(search.IDS))])
        with patch.object(engine, "semantic", return_value=[ordered]) as call:
            r = engine.check("Fictional caller १२३४५६ a@example.invalid https://demo.invalid")
            call.assert_called_once_with(["Fictional caller"])
            self.assertEqual(r["param2"], ordered)
            self.assertEqual(r["keyword"],search.keywords("Fictional caller"))
            self.assertEqual(r["result"],search.choose(ordered,engine.gates["param2"]))
            self.assertNotIn("Fictional caller",json.dumps(r))


class Boundary(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = search.Engine("fixture-only-key")
        cls.engine.gates["param2"] = [.5, .01]
        cls.http = server.make_server(cls.engine, 0)
        cls.worker = threading.Thread(target=cls.http.serve_forever,daemon=True)
        cls.worker.start()
        cls.url = "http://127.0.0.1:%s" % cls.http.server_port
        cls.client = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.worker.join()

    def test_private_resources_inaccessible(self):
        for path in ("/.env","/.env.example","/evaluation/param2.csv","/../main.py","/src/brain.py","/dist/"):
            with self.assertRaises(urllib.error.HTTPError) as cm:
                self.client.open(self.url+path,timeout=4)
            self.assertEqual(cm.exception.code,404)

    def test_headers_and_no_browser_storage(self):
        for path in ("/","/app.js","/insights.js","/info"):
            with self.client.open(self.url+path,timeout=4) as response:
                body = response.read()
                self.assertIn("default-src 'self'",response.headers["Content-Security-Policy"])
                self.assertEqual(response.headers["Cache-Control"],"no-store")
                self.assertIn("camera=()",response.headers["Permissions-Policy"])
                self.assertIn("microphone=()",response.headers["Permissions-Policy"])
                for token in (b"fixture-only-key",b"localStorage",b"indexedDB",b"sessionStorage",b"getUserMedia",b"navigator.contacts"):
                    self.assertNotIn(token,body)

    def test_missing_mode_and_wrong_origin_rejected(self):
        headers = {"Content-Type":"application/json","X-ScamSanket":"local","Origin":self.url}
        with patch.object(brain,"embed",side_effect=AssertionError("Unconfirmed call")) as embed:
            for changes,status in [({},409),({"X-ScamSanket-Mode":"live","Origin":"https://example.invalid"},403),
                                   ({"X-ScamSanket-Mode":"live","Content-Type":"text/plain"},415),
                                   ({"X-ScamSanket-Mode":"live","Host":"example.invalid"},403)]:
                req = urllib.request.Request(self.url+"/check",data=b'{"text":"example demand"}',headers={**headers,**changes})
                with self.assertRaises(urllib.error.HTTPError) as cm:
                    self.client.open(req,timeout=4)
                self.assertEqual(cm.exception.code,status)
            embed.assert_not_called()

    def test_live_boundary_masks_and_does_not_cache_text(self):
        raw = "fictional-marker address@unit.invalid 987654321"
        before = evidence.RANKS.read_bytes() if evidence.RANKS.exists() else None
        req = urllib.request.Request(self.url+"/check",data=json.dumps({"text":raw}).encode(),
            headers={"Content-Type":"application/json","Origin":self.url,"X-ScamSanket":"local","X-ScamSanket-Mode":"live"})
        with patch.object(self.engine,"semantic",return_value=[search.ranking([.1]*len(search.IDS))]) as call:
            with self.client.open(req,timeout=4) as response:
                body = response.read()
            call.assert_called_once_with(["fictional-marker"])
            self.assertNotIn(b"fictional-marker",body)
            self.assertEqual(len(json.loads(body)["param2"]),len(search.IDS))
        with self.client.open(self.url+"/info",timeout=4) as info:
            self.assertNotIn(b"fictional-marker",info.read())
        self.assertEqual(before,evidence.RANKS.read_bytes() if evidence.RANKS.exists() else None)
