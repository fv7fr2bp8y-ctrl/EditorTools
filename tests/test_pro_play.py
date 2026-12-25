"""pro.py with Google Play faked: the main app and the two small apps that sell Pro.

Run: python3 -m unittest tests.test_pro_play -v   (from the repo root; no network, no Google)
"""
import sqlite3
import tempfile
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

from fastapi import FastAPI
from fastapi.testclient import TestClient

import pro

MAIN, SUBS, VERT = "editortools.online", "online.editortools.subtitles", "online.editortools.verticalvideo"


def iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).isoformat().replace("+00:00", "Z")


class FakePlay:
    """Answers subscriptionsv2 lookups: purchases[(package, token)] = (state, expiry_ts, product)."""

    def __init__(self):
        self.purchases, self.gets, self.acks = {}, [], []

    def get(self, url, headers=None, timeout=None):
        pkg = url.split("/applications/")[1].split("/")[0]
        tok = url.rsplit("/", 1)[1]
        self.gets.append((pkg, tok))
        r = mock.Mock()
        p = self.purchases.get((pkg, tok))
        if not p:
            r.status_code, r.text = 404, "not found"
            return r
        state, exp, product = p
        r.status_code = 200
        r.json.return_value = {"subscriptionState": state, "acknowledgementState": "ACKNOWLEDGEMENT_STATE_PENDING",
                               "lineItems": [{"productId": product, "expiryTime": iso(exp)}]}
        return r

    def post(self, url, headers=None, json=None, timeout=None):
        self.acks.append(url.split("/applications/")[1].split("/")[0])
        return mock.Mock(status_code=200)


class ProPlayTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.data = Path(self.dir.name)
        self.play = FakePlay()
        patches = [mock.patch.object(pro.requests, "get", self.play.get),
                   mock.patch.object(pro.requests, "post", self.play.post),
                   mock.patch.object(pro, "_google_auth", lambda: {})]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(self.dir.cleanup)
        app = FastAPI()
        app.include_router(pro.router)
        self.client = TestClient(app)

    def buy(self, pkg, tok, state="SUBSCRIPTION_STATE_ACTIVE", days=30, product=pro.PLAY_PRODUCT):
        self.play.purchases[(pkg, tok)] = (state, time.time() + days * 86400, product)

    def claim(self, tok, pkg=None):
        body = {"purchaseToken": tok}
        if pkg is not None:
            body["package"] = pkg
        return self.client.post("/pro/play/claim", json=body)

    def status(self, token):
        return self.client.get("/pro/status", headers={"x-pro-token": token}).json()

    def expire_check(self, token):
        with sqlite3.connect(pro.DB) as db:
            db.execute("UPDATE pro SET checked_at=0 WHERE token=?", (token,))

    # --- the two new apps ---
    def test_small_apps_claim_and_keep_their_package(self):
        pro.init(self.data)
        for pkg in (SUBS, VERT):
            tok = "tok-" + pkg
            self.buy(pkg, tok)
            r = self.claim(tok, pkg)
            self.assertEqual(r.status_code, 200, r.text)
            j = r.json()
            self.assertTrue(j["active"])
            self.assertEqual(self.play.gets[-1], (pkg, tok))  # asked Google about the right app
            self.assertEqual(self.play.acks[-1], pkg)          # and acknowledged it there
            self.assertEqual(self.status(j["token"])["package"], pkg)
            # The hourly recheck asks Google about the same app again.
            self.expire_check(j["token"])
            self.assertTrue(pro.is_pro(j["token"]))
            self.assertEqual(self.play.gets[-1], (pkg, tok))

    def test_same_purchase_twice_gives_same_token(self):
        pro.init(self.data)
        self.buy(VERT, "t1")
        a, b = self.claim("t1", VERT).json(), self.claim("t1", VERT).json()
        self.assertEqual(a["token"], b["token"])

    # --- the main app, old clients that send no package ---
    def test_main_app_without_package(self):
        pro.init(self.data)
        self.buy(MAIN, "m1")
        j = self.claim("m1").json()
        self.assertTrue(j["active"])
        self.assertEqual(self.play.gets[-1], (MAIN, "m1"))
        self.assertEqual(self.status(j["token"])["package"], MAIN)

    def test_purchase_listed_by_the_other_app_is_restored_under_its_seller(self):
        pro.init(self.data)
        self.buy(SUBS, "s1")
        r = self.claim("s1", VERT)  # both apps on one phone: Chrome listed the SUBS purchase inside VERT
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(self.play.acks, [SUBS])
        self.assertEqual(self.status(r.json()["token"])["package"], SUBS)
        self.assertEqual(self.claim("s1", SUBS).json()["token"], r.json()["token"])  # still one subscription

    def test_token_unknown_to_every_app_is_refused(self):
        pro.init(self.data)
        self.assertEqual(self.claim("nobody", VERT).status_code, 402)
        self.assertEqual({p for p, _ in self.play.gets}, {MAIN, SUBS, VERT})

    # --- unknown packages and products ---
    def test_unknown_package_is_refused_without_asking_google(self):
        pro.init(self.data)
        self.buy("com.evil.app", "x1")
        r = self.claim("x1", "com.evil.app")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.play.gets, [])
        for pkg in ("online.editortools.cleanaudio", "online.editortools.nopauses", "online.editortools.audiototext"):
            self.assertEqual(self.claim("x1", pkg).status_code, 400)

    def test_other_product_is_refused(self):
        pro.init(self.data)
        self.buy(SUBS, "p1", product="something_else")
        self.assertEqual(self.claim("p1", SUBS).status_code, 402)

    # --- expired / canceled ---
    def test_expired_subscription(self):
        pro.init(self.data)
        self.buy(VERT, "e1")
        tok = self.claim("e1", VERT).json()["token"]
        self.buy(VERT, "e1", state="SUBSCRIPTION_STATE_EXPIRED", days=-1)
        self.expire_check(tok)
        self.assertFalse(pro.is_pro(tok))
        self.assertFalse(self.status(tok)["active"])

    def test_canceled_but_paid_until_end_stays_active(self):
        pro.init(self.data)
        self.buy(SUBS, "c1", state="SUBSCRIPTION_STATE_CANCELED", days=5)
        j = self.claim("c1", SUBS).json()
        self.assertTrue(j["active"])
        self.buy(SUBS, "c1", state="SUBSCRIPTION_STATE_CANCELED", days=-1)
        self.expire_check(j["token"])
        self.assertFalse(pro.is_pro(j["token"]))

    def test_google_down_keeps_stored_state(self):
        pro.init(self.data)
        self.buy(VERT, "g1")
        tok = self.claim("g1", VERT).json()["token"]
        self.expire_check(tok)
        down = mock.Mock(status_code=500, text="boom")
        with mock.patch.object(pro.requests, "get", lambda *a, **k: down):
            self.assertTrue(pro.is_pro(tok))

    # --- an old pro.db from before this change ---
    def test_old_database_is_migrated_without_loss(self):
        old = self.data / "pro.db"
        now = int(time.time())
        with sqlite3.connect(old) as db:
            db.execute("""CREATE TABLE pro (
                token TEXT PRIMARY KEY, email TEXT, customer TEXT, subscription TEXT UNIQUE,
                status TEXT, period_end INTEGER, checked_at INTEGER, created_at INTEGER)""")
            db.execute("INSERT INTO pro VALUES ('old-play','', 'm-old','play:abc','active',?,0,?)", (now + 86400, now))
            db.execute("INSERT INTO pro VALUES ('old-stripe','a@b.c','cus_1','sub_1','active',?,?,?)",
                       (now + 86400, now, now))
        pro.init(self.data)
        pro.init(self.data)  # twice: the migration must be safe to repeat
        with sqlite3.connect(old) as db:
            rows = db.execute("SELECT token, email, customer, subscription, status, package FROM pro ORDER BY token").fetchall()
        self.assertEqual(rows, [("old-play", "", "m-old", "play:abc", "active", None),
                                ("old-stripe", "a@b.c", "cus_1", "sub_1", "active", None)])
        # The old Play row is rechecked against the main app.
        self.buy(MAIN, "m-old")
        self.assertTrue(pro.is_pro("old-play"))
        self.assertEqual(self.play.gets[-1], (MAIN, "m-old"))
        self.assertEqual(self.status("old-play")["package"], MAIN)
        # Stripe rows report no package (fresh check, no Stripe call).
        self.assertEqual(self.status("old-stripe")["package"], "")


if __name__ == "__main__":
    unittest.main()
