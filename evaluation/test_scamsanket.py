"""Offline unit and loopback integration tests. No key is needed."""
import json
import math
import os
import threading
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch
from src import brain,measure,search,server
from src.catalogue import CARDS


class Kit(unittest.TestCase):
    def test_guide_coverage(self):
        self.assertEqual(len(set(search.IDS)),8)
        for c in CARDS:
            self.assertTrue(c['url'].startswith('https://'))
            for l in ['en','hi','mr']:
                self.assertEqual(len(c[l]),2)
                self.assertTrue(all(c[l]))

    def test_cases(self):
        rows=measure.cases()
        self.assertEqual(len(rows),60)
        for lang in ['en','hi','mr','hinglish']:
            part=[r for r in rows if r['lang']==lang and r['split']=='test']
            self.assertEqual(len(part),11)
            self.assertEqual(set(r['expected'] for r in part),set(search.IDS+['none']))

    def test_holdout_guard(self):
        with self.assertRaises(ValueError):
            measure.fit(measure.cases(),[],"keyword")

    def test_mask(self):
        s=search.mask("caller +91 99887 76655 abc.user@demo or https://example.invalid/x नमूना ६५४३२१ www.site.invalid")
        self.assertEqual(s,"caller or नमूना")

    def test_unicode(self):
        self.assertIn("बिजली",search.tokens("बिजली!"))
        self.assertNotEqual(search.tokens("पिन"),search.tokens("पान"))

    def test_no_clear_match(self):
        self.assertEqual(search.Engine().check("मुझे गाँव जाना है")["result"],"none")
        self.assertEqual(search.choose([("sim",.9),("tower",.9)],[.6,0]),"none")
        self.assertEqual(search.choose([("sim",.9),("tower",.89)],[.6,.03]),"none")

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            search.Engine().check("01234567   https://example.invalid")

    def test_reorder(self):
        result=brain.decode({"data":[{"index":1,"embedding":[3,4]},{"index":0,"embedding":[0,8]}]},2)
        self.assertEqual(result,[[0,1],[.6,.8]])

    def test_malformed(self):
        for payload in ({}, {"data":[]},{"data":[{"index":2,"embedding":[1]}]},
                        {"data":[{"embedding":[math.nan]}]}, {"data":[{"embedding":[0]}]}):
            with self.assertRaises(brain.ModelError):
                brain.decode(payload,1)
        with self.assertRaises(brain.ModelError):
            brain.decode({"data":[{"embedding":[1]},{"embedding":[1,2]}]},2)

    def test_endpoint_and_key(self):
        with patch.dict(os.environ,{"SCAMSANKET_AUTH":"bearer","SCAMSANKET_USE_INSTRUCTION":"1"}):
            with patch("src.brain.urllib.request.build_opener") as op:
                obj=op.return_value.open.return_value.__enter__.return_value
                obj.read.return_value=b'{"data":[{"embedding":[1,2]}]}'
                brain.embed(["question"],"temporary-fixture",query=True)
                r=op.return_value.open.call_args.args[0]
                self.assertEqual(r.full_url,brain.ENDPOINT)
                self.assertEqual(r.get_method(),"POST")
                self.assertEqual(json.loads(r.data),{"model":"param2-embedding","input":["question"]})
                self.assertEqual(r.get_header("Authorization"), "Bearer temporary-fixture")
                self.assertNotIn(b"temporary-fixture",r.data)

    def test_unauthorized(self):
        with patch("src.brain.urllib.request.build_opener") as op:
            op.return_value.open.side_effect=urllib.error.HTTPError(brain.ENDPOINT,401,"secret marker",{},None)
            with self.assertRaises(brain.ModelError) as ctx:
                brain.embed(["test"],"private-fixture")
            self.assertNotIn("secret",str(ctx.exception))
            self.assertEqual(op.return_value.open.call_count,1)

    def test_backoff(self):
        with patch("src.brain.urllib.request.build_opener") as op, patch("src.brain.time.sleep"):
            op.return_value.open.side_effect=urllib.error.HTTPError(brain.ENDPOINT,429,"rate limit",{},None)
            with self.assertRaises(brain.ModelError):
                brain.embed(["test"],"fixture")
            self.assertEqual(op.return_value.open.call_count,2)

    def test_missing_key(self):
        with self.assertRaises(brain.ModelError):
            brain.embed(["x"],"")

    def test_cached_document_vectors(self):
        def stub(batch,key,query):
            return [[1,0] if query or t==search.TEXTS[0] else [0,1] for t in batch]
        with patch("src.brain.embed",side_effect=stub) as f:
            e=search.Engine("fake")
            e.size=8
            e.gates["param2"]=[.1,.1]
            for i in range(2):
                response=e.check("This is a synthetic request.")
                self.assertEqual(response["result"],"sim")
            self.assertEqual(f.call_count,3)

    def test_live_error_not_keyword_substitution(self):
        with patch("src.brain.embed",side_effect=brain.ModelError("Offline")):
            e=search.Engine("fake")
            e.gates["param2"]=[.3,.02]
            self.assertEqual(e.check(search.TEXTS[1])["result"],"none")

    def test_offline_no_inference(self):
        with patch("src.brain.embed",side_effect=AssertionError):
            e=search.Engine()
            rows=measure.run_method(e,"keyword")
            self.assertEqual(e.metrics["keyword"]["n"],44)
            self.assertEqual(len(rows),60)
            self.assertEqual(e.check(search.TEXTS[2])["result"],"receive")

    def test_same_benchmark_and_app_decisions(self):
        e=search.Engine()
        for row in measure.run_method(e,"keyword"):
            self.assertEqual(row["predicted"],e.check(row["text"])["result"])


class DemoServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        e=search.Engine()
        measure.run_method(e,"keyword")
        cls.http=server.make_server(e,0)
        cls.thread=threading.Thread(target=cls.http.serve_forever,daemon=True)
        cls.thread.start()
        cls.url="http://127.0.0.1:%d"%cls.http.server_port
        cls.local=urllib.request.build_opener(urllib.request.ProxyHandler({}))

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.thread.join()

    def post(self,body,origin=None):
        req=urllib.request.Request(self.url+"/check",data=json.dumps(body).encode(),
            headers={"Origin":origin or self.url,"X-ScamSanket":"local","Content-Type":"application/json"})
        return self.local.open(req,timeout=3)

    def test_browser_assets(self):
        for path in ["/","/app.js","/styles.css","/info"]:
            with self.local.open(self.url+path,timeout=3) as r:
                self.assertEqual(r.status,200)
                self.assertEqual(r.headers["Cache-Control"],"no-store")
                self.assertNotIn(b"BHARATGEN_API_KEY",r.read())

    def test_sources_private(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.local.open(self.url+"/src/brain.py",timeout=3)
        self.assertEqual(ctx.exception.code,404)

    def test_local_search(self):
        with self.post({"text":search.TEXTS[0]}) as r:
            result=json.load(r)
            self.assertFalse(result['live'])
            self.assertEqual(result["result"],"sim")

    def test_wrong_origin(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.post({"text":"synthetic data"},"https://example.invalid")
        self.assertEqual(ctx.exception.code,403)

    def test_input_length(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.post({"text":"x"*551})
        self.assertEqual(ctx.exception.code,400)
