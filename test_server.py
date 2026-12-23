"""python3 -m unittest test_server"""
import http.client
import json
import pickle
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from game import UNLOCKS, Refused
import saves
from game import BIG, Account
from server import Session, handler, mood

ORDER = dict(country="us", key="quad", supplier="redmesa", qty=100, mode="sea", term="fob", insured=True, trick="none")


class ServerTest(unittest.TestCase):
    def session(self, seed=1, unlocked=tuple(UNLOCKS)):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        save = Path(folder.name) / "unlocks.json"
        save.write_text(json.dumps(sorted(unlocked)))
        self.saved = save
        s = Session(seed, save)
        s.game.missing = set()
        return s

    def refused(self, session, name, body, text=""):
        with self.assertRaises(Refused) as e:
            session.post(name, body)
        self.assertIn(text, str(e.exception))

    def test_quote_is_what_you_pay_and_changes_nothing(self):
        s = self.session()
        order = {**ORDER, "insured": False}      # the game taxes the insurance on arrival, but not in the quote
        before = pickle.dumps(s.game)
        q = s.post("quote", order)
        self.assertEqual(before, pickle.dumps(s.game))
        self.assertIsNone(q["refused"])
        s.post("order", order)
        self.assertAlmostEqual(s.game.cash, q["cashAfter"])
        self.assertAlmostEqual(s.game.committed() + q["deposit"], q["total"])

    def test_all_my_cash_can_be_paid(self):
        s = self.session()
        most = s.post("quote", ORDER)["affordable"]
        self.assertLessEqual(s.post("quote", {**ORDER, "qty": most})["total"], s.game.cash)
        self.assertGreater(s.post("quote", {**ORDER, "qty": most + 1})["total"], s.game.cash)

    def test_quote_says_why_it_would_be_refused_and_warns(self):
        s = self.session()
        self.assertIn("RADAR", s.post("quote", {**ORDER, "qty": 5_000})["refused"])
        self.assertTrue(any("license" in w for w in s.post("quote", {**ORDER, "key": "car"})["warnings"]))
        self.refused(s, "quote", {**ORDER, "supplier": "lanqiao"}, "doesn't sell")

    def test_hides_what_the_player_does_not_know(self):
        s = self.session()
        v = s.view()
        self.assertEqual((v["dollar"], v["dashboard"], v["insights"]), (None, None, None))
        self.assertFalse([p for p in v["products"] if "share" in p or "demand" in p or "forecast" in p])
        self.assertNotIn("margin", json.dumps([v["forwarder"], v["forwarders"]]))
        self.assertEqual((v["sales"], v["talk"], v["categories"], v["studied"]), (None, None, None, []))
        self.assertFalse([p for p in v["products"] if p["bestMonth"] or p["season"]["months"]])
        s.post("analyst", {})
        v = s.view()
        self.assertIn("nothing to analyze", v["talk"][0]["text"])
        self.assertTrue(v["dollar"] and v["dashboard"] and len(v["categories"]) == 7)
        self.assertNotIn("share", v["products"][0])

    def test_skipping_weeks_stops_at_the_news(self):
        s = self.session()
        s.post("order", ORDER)
        s.post("next", {"weeks": 10})
        self.assertEqual({n["week"] for n in s.news}, {s.game.week})
        self.refused(s, "next", {"weeks": 11})
        self.assertFalse([n for n in s.news if "(release)" in n["text"]])

    def test_the_whole_game_can_be_shown(self):
        """Everything unlocked and hired, until the end, for a few seeds."""
        for seed in range(4):
            s = self.session(seed, UNLOCKS)
            g = s.game
            g.cash, g.radar = 5e7, 5
            s.post("team", dict(kind="manager", salary=20_000))
            s.post("team", dict(kind="salesmen", salesmen=5))
            s.post("room", {})
            s.post("forwarder", dict(key="omega"))
            s.post("analyst", dict(kind="omega"))
            s.post("supply", dict(what="hire"))
            seen = set()
            while not g.over and g.week < 180:
                if g.offer is not None:
                    s.post("offer", dict(accept=False))
                    continue
                if g.week % 6 == 0:
                    for key in ("quad", "notebook", "solar", "ecig"):
                        source = next((x for x in s.view()["suppliers"] if key in x["prices"]), None)
                        if source and g.week >= g.frozen:
                            body = {**ORDER, "key": key, "country": source["country"], "supplier": source["id"], "qty": 900,
                                    "trick": "disguise" if key == "ecig" else "none"}
                            if not s.post("quote", body)["refused"]:
                                s.post("order", body)
                for c in s.view()["clients"]:
                    if c["answer"] and g.week >= g.frozen:
                        s.post("client", dict(name=c["name"], accept=True))
                s.post("next", {"weeks": 1})
                v = s.view()
                json.dumps(v, allow_nan=False)
                seen |= {n["section"] for n in v["needs"]}
            self.assertTrue(seen)

    def test_the_analyst_talks_about_the_sales(self):
        s = self.session()
        s.post("analyst", {})
        st = s.game.stock["quad"]
        st.qty, st.cost = 5_000, 200
        for _ in range(26):
            s.game.sell()
            s.game.week += 1
        v = s.view()
        quad = next(p for p in v["products"] if p["key"] == "quad")
        self.assertEqual(len(quad["season"]["months"]), 12)
        self.assertEqual(sum(w["units"] for w in v["sales"][0]["weeks"]), 5_000 - st.qty)
        says = lambda: " ".join(x["text"] for x in s.view()["talk"])
        self.assertIn("standing still", says())
        st.price = 500
        self.assertIn("harder to sell", says())
        st.price, st.cost = 380, 390
        self.assertIn("less than they cost", says())
        st.qty = 0
        self.assertIn("nothing is on the way", says())
        self.assertLessEqual(len(s.view()["talk"]), 5)

    def test_only_the_analyst_says_what_the_partner_cant_sell(self):
        s = self.session()
        s.game.unlocked.add("solar")
        s.game.stock["solar"].qty = 50
        solar = lambda: next(p for p in s.view()["products"] if p["key"] == "solar")["difficulty"]
        self.assertEqual((solar()["now"], solar()["blocked"], solar()["level"]), (None, False, "hard"))
        s.game.analyst = True
        self.assertEqual((solar()["now"], solar()["blocked"]), (1, True))
        self.assertIn("can't sell Solar", s.view()["talk"][0]["text"])

    def test_consolidation_is_locked_at_first(self):
        s = self.session()
        s.game.unlocked = set()
        self.assertIn("4 shipments", s.view()["locks"]["consolidation"])

    def test_suppliers_and_prices_of_this_run(self):
        s = self.session()
        s.game.missing = {"tenrivers"}
        v = s.view()
        self.assertNotIn("tenrivers", [x["id"] for x in v["suppliers"]])
        self.assertIn("Not in the market yet", next(c["about"] for c in v["collection"] if c["key"] == "tenrivers"))
        self.assertEqual({c["key"]: c["review"] for c in v["countries"]}["mexico"], 52)
        self.assertEqual({c["key"]: c["review"] for c in v["countries"]}["argentina"], None)
        self.assertEqual(v["nextBatch"], 13)
        usual = s.game.products["quad"].price
        s.game.team, s.game.manager_salary = "manager", 20_000
        self.assertNotIn("harder", s.do_price(dict(key="quad", price=usual * 2)))
        self.assertIn("50% harder", s.do_price(dict(key="quad", price=usual * 2.5)))
        s.post("price", dict(key="quad", price=usual * 3))
        self.assertEqual(next(p for p in s.view()["products"] if p["key"] == "quad")["extra"], 1)

    def test_contracts_have_feelings(self):
        s = self.session()
        g = s.game
        c, a = g.clients[0], g.accounts.setdefault("quad", Account("quad", BIG["quad"], 10, 300, 0))
        g.week, c.until = 30, 60
        client = lambda: s.view()["clients"][0]["feeling"]
        customer = lambda: s.view()["customers"][0]["feeling"]
        self.assertEqual((client(), customer()), ("good", "joy"))
        c.paid, a.mood = 29, .6
        self.assertEqual((client(), customer()), ("joy", "bad"))
        g.upset(c, "was lost")
        a.mood = .3
        self.assertEqual((client(), customer()), ("upset", "upset"))
        g.week = 45
        self.assertEqual(client(), "info")           # calmer, but on probation
        g.lose_account("quad", "gave up")
        self.assertEqual(s.view()["gone"][0]["name"], BIG["quad"])
        g.week += 20
        self.assertEqual(s.view()["gone"], [])
        self.assertTrue(all(s.view()["clients"][0]["says"] for _ in range(3)))

    def test_warehouse(self):
        s = self.session()
        q = s.post("quote", {**ORDER, "qty": 1_200})
        self.assertAlmostEqual(q["volume"], 72)
        self.assertEqual(q["fits"], 1_000)
        self.assertTrue(any("waits at the port" in w for w in q["warnings"]))
        self.assertFalse(any("port" in w for w in s.post("quote", ORDER)["warnings"]))
        s.post("warehouse", {"what": "buy"})
        self.assertEqual((s.view()["warehouse"]["tier"], s.game.cash), (1, 90_000))
        self.refused(s, "warehouse", {"what": "rent"}, "clients")
        self.assertEqual(s.view()["products"][0]["difficulty"]["level"], "easy")

    def test_an_old_run_gets_a_warehouse_where_its_stock_fits(self):
        s = self.session()
        s.game.stock["quad"].qty = 10_000
        for name in ("warehouse", "km_space", "port"):
            delattr(s.game, name)
        saves.save(self.saved.with_name("run_browser.save"), s.game)
        self.assertEqual(Session(None, self.saved).game.warehouse, 2)

    def test_wallet_switch(self):
        s = self.session()
        self.assertIs(s.view()["wallet"]["pays"], True)
        s.post("wallet", {"pays": False})
        self.assertIs(s.view()["wallet"]["pays"], False)
        s.post("wallet", {"pays": True})
        self.assertIs(s.game.pay_with_dollars, True)

    def test_the_weights_are_a_secret(self):
        s = self.session()
        g = s.game
        g.cash, g.forwarder = 10**7, "km"
        s.post("analyst", {"kind": "km"})
        self.assertNotIn("weigh", json.dumps(s.view()))
        s.post("next", {"weeks": 1})
        v = s.view()
        self.assertEqual((v["analyst"], len(v["studied"]), v["nextStudy"]), ("km", 2, 53))
        self.assertIn("share", v["products"][0])
        self.assertTrue(all(0 < w["part"] < 1 for p in v["studied"] for w in p["weighs"]))

    def test_the_run_is_saved_after_every_move(self):
        s = self.session()
        s.post("order", ORDER)
        s.post("next", {"weeks": 3})
        again = Session(None, self.saved)
        self.assertTrue(again.view()["resumed"])
        self.assertEqual({**again.view(), "resumed": False}, s.view())
        s.post("next", {"weeks": 1})
        again.post("next", {"weeks": 1})
        self.assertEqual(again.view(), s.view())     # the same luck too
        fresh = Session(5, self.saved)               # a seed starts another one, and the old run is kept aside
        self.assertEqual((fresh.game.week, len(list(self.saved.parent.glob("run_browser.save.*.old")))), (0, 1))

    def test_a_broken_save_is_put_aside(self):
        self.session()
        run = self.saved.with_name("run_browser.save")
        for bad in (b"nonsense", pickle.dumps(eval)):        # and can't run code
            run.write_bytes(bad)
            s = Session(None, self.saved)
            self.assertEqual((s.game.week, s.resumed), (0, False))
            for old in run.parent.glob("*.old"):
                self.assertEqual(old.read_bytes(), bad)
                old.unlink()

    def test_a_save_of_an_older_version_still_opens(self):
        s = self.session()
        del s.game.legal_until, s.game.feats
        s.store()
        self.assertEqual(Session(None, self.saved).game.feats, set())

    def test_cards_come_when_the_run_is_over(self):
        s = self.session(unlocked=())
        s.game.received = 3
        s.post("next", {"weeks": 1})
        card = lambda: next(c for c in s.view()["collection"] if c["key"] == "china")
        self.assertEqual((card()["state"], json.loads(self.saved.read_text())), ("earned", []))
        self.refused(s, "new", {}, "End this run")
        s.post("quit", {})
        self.assertEqual((s.game.over, json.loads(self.saved.read_text())), ("quit", ["china"]))
        self.assertEqual(Session(None, self.saved).view()["over"], "quit")     # closing the page doesn't lose the cards
        s.post("new", {})
        self.assertEqual((s.game.week, card()["state"]), (0, "open"))
        self.assertNotIn("ohmbrook", [x["id"] for x in s.view()["suppliers"]])

    def test_consolidation(self):
        s = self.session()
        orders = [dict(country="us", key=k, supplier="redmesa", qty=50, insured=True, trick="none") for k in ("quad", "finewine")]
        q = s.post("groupQuote", dict(orders=orders))
        self.assertLess(q["freight"], q["full"])
        s.post("consolidate", dict(orders=orders))
        self.assertAlmostEqual(s.game.cash, q["cashAfter"])
        self.assertEqual(len(s.view()["groups"]), 1)

    def test_nonsense_is_refused(self):
        s = self.session(unlocked=())
        for name, body in (("order", {**ORDER, "qty": -5}), ("order", {**ORDER, "qty": True}), ("price", dict(key="quad", price=0)),
                           ("price", dict(key="ecig", price=10)), ("start", {}), ("dollars", dict(buy=True, usd=float("nan")))):
            self.refused(s, name, body)
        self.assertEqual(s.game.cash, 150_000)

    def test_only_its_own_page_can_play(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), None)
        port = server.server_port
        server.RequestHandlerClass = handler(self.session(), port)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

        def ask(method, path, headers=None, body=None):
            c = http.client.HTTPConnection("127.0.0.1", port)
            c.request(method, path, body, headers or {})
            status = c.getresponse().status
            c.close()
            return status
        kind = {"Content-Type": "application/json"}
        self.assertEqual(ask("POST", "/api/next", kind, "{}"), 200)
        self.assertEqual(ask("POST", "/api/next", {**kind, "Origin": "http://evil.example"}, "{}"), 403)
        self.assertEqual(ask("POST", "/api/next", {"Content-Type": "text/plain"}, "{}"), 403)
        self.assertEqual(ask("GET", "/api/state", {"Host": "evil.example"}), 403)
        self.assertEqual(ask("GET", "/../game.py"), 404)
        self.assertEqual(ask("POST", "/api/order", kind, "[]"), 400)
        self.assertEqual(ask("POST", "/api/order", kind, "nonsense"), 400)

    def test_moods(self):
        self.assertEqual(mood("Shipment #1 (200 Quad bike tires) delivered. Landed cost: 312.09 LC per unit."), "good")
        self.assertEqual(mood("Shipment #1 was robbed."), "bad")
        self.assertEqual(mood("BIG CUSTOMER LOST: A brand (Toys) gave up."), "bad")
        self.assertEqual(mood("Your partner now costs 3,300 LC per month."), "info")


if __name__ == "__main__":
    unittest.main()
