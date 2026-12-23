"""python3 -m unittest"""
import re
import unittest
from pathlib import Path
import game
from game import BIG, BUYERS, CATEGORIES, CLIENTS, NEW_NAMES, DIFFICULTY, SELLING, VOLUME, WAREHOUSES, PLACES, NO_ANALYST_CAP, SEA_WEEKS, SUPPLIERS, UNLOCKS, Account, Refused
from sim import play


def Game(seed=None, unlocked=tuple(UNLOCKS)):
    """With everything unlocked, and every supplier in the market, unless the test is about that."""
    g = game.Game(seed, unlocked)
    g.missing = set()
    return g


def strong_team(g):
    g.sales = lambda: dict(power=50, grow=1.03, lose=.96, top=1.6, firm=2.5, accounts=.5)


class Rules(unittest.TestCase):
    def test_same_seed_same_game(self):
        self.assertEqual(play(3, weeks=80)[0].cash, play(3, weeks=80)[0].cash)

    def test_analyst_comes_at_one_million(self):
        g = Game(1)
        g.total_sales = 999_999
        g.stock["quad"].qty = 500
        g.advance()
        self.assertTrue(g.analyst)

    def test_broken_room_ruins_only_cold_stock_unless_fixed(self):
        for fix in (True, False):
            g = Game(1)
            g.radar = 1
            g.buy_room()
            g.stock["kit"].qty = g.stock["quad"].qty = 5000
            g.broken = g.week
            if fix:
                g.call_repair()
            g.advance()
            g.advance()
            self.assertEqual(g.stock["kit"].qty > 0, fix)
            self.assertGreater(g.stock["quad"].qty, 0)

    def test_perishables_expire(self):
        g = Game(1)
        st = g.stock["drink"]
        st.qty, st.batches = 10**5, [[3, 60_000], [9, 40_000]]
        for _ in range(3):
            g.advance()
            self.assertEqual(st.qty, sum(q for _, q in st.batches))
        self.assertEqual(len(st.batches), 1)
        self.assertLessEqual(st.qty, 40_000)

    def test_cold_products_need_a_room(self):
        g = Game(1, ["kit"])
        with self.assertRaises(Refused):
            g.order("us", "kit", 10)
        with self.assertRaises(Refused):
            g.buy_room()             # needs the first RADAR upgrade
        g.radar = 1
        g.buy_room()
        g.order("us", "kit", 10)

    def lot(self):
        g = Game(1)
        g.oxidized.append(dict(key="notebook", qty=10, cost=30_000, insured=True, value=20_000))
        return g

    def test_oxidized_units_thrown_away_are_insured(self):
        g = self.lot()
        cash = g.cash
        self.assertEqual(g.decide_oxidized(False), 18_500)
        self.assertEqual(g.cash, cash + 18_500)
        self.assertEqual(g.stock["notebook"].trust, 1)

    def test_selling_oxidized_units_ends_the_demand(self):
        g = self.lot()
        g.decide_oxidized(True)
        st, before = g.stock["notebook"], 1
        for _ in range(60):
            g.cash, st.qty = 10**6, 1000
            g.advance()
            self.assertLessEqual(st.trust, before)
            before = st.trust
        self.assertEqual((st.trust, st.sold[-1]), (0, 0))
        self.assertEqual(g.stock["quad"].trust, 1)

    def test_refrigerated_transport_can_fail(self):
        failed = 0
        for seed in range(400):
            g = Game(seed, ["kit"])
            g.radar = 1
            g.buy_room()
            g.licenses.add("kit")
            g.order("us", "kit", 50, mode="air", insured=True)
            while g.shipments:
                g.advance()
                failed += any("refrigeration failed" in e for e in g.log)
        self.assertTrue(2 <= failed <= 28, failed)

    def test_gsb_messes_up_test_kits(self):
        mistakes = {}
        for forwarder in ("gsb", "tradexperts"):
            mistakes[forwarder] = 0
            for seed in range(200):
                g = Game(seed, ["kit"])
                g.radar, g.room, g.yellow, g.forwarder = 1, True, 1, forwarder
                g.licenses.add("kit")
                g.order("us", "kit", 50, mode="air")
                while g.shipments:
                    g.yellow = 1
                    g.advance()
                    mistakes[forwarder] += any("mistake made by" in e for e in g.log)
        self.assertGreater(mistakes["gsb"], 80)
        self.assertLess(mistakes["tradexperts"], 30)

    def agency_holds(self, key, trick="none", forwarder="gsb"):
        held = 0
        for seed in range(200):
            g = Game(seed, ["kit"])
            g.radar, g.room, g.forwarder = 1, True, forwarder
            g.licenses |= {"kit", "car"}
            g.order("us", key, 50, mode="air", trick=trick)
            while g.shipments:
                g.yellow = -1            # always green channel, even after the weekly drift
                g.advance()
                if any("found a document mistake" in e for e in g.log):
                    held += 1
                    self.assertTrue(1 <= g.shipments[0].release - g.week <= 2)
            self.assertEqual(g.permanent, 0)
        return held

    def test_agency_checks_licensed_products_on_green_channel(self):
        self.assertTrue(95 <= self.agency_holds("kit") <= 145)
        self.assertLess(self.agency_holds("kit", forwarder="tradexperts"), 25)
        self.assertTrue(8 <= self.agency_holds("car") <= 45)
        self.assertEqual(self.agency_holds("quad"), 0)
        self.assertEqual(self.agency_holds("car", trick="code"), 0)

    def test_three_mistakes_suspend_the_license(self):
        g = Game(1, ["kit"])
        g.radar, g.room = 1, True
        g.licenses.add("kit")
        g.mistakes["kit"] = [g.week, g.week]
        g.rng.random = lambda: .5        # GSB always fails on kits, nothing else happens
        g.yellow = -1
        first = g.order("us", "kit", 10, mode="air", insured=True)
        while "kit" not in g.suspended:
            g.advance()
        end = g.suspended["kit"]
        self.assertEqual(end, g.week + 8)
        second = g.order("us", "kit", 10, mode="air", insured=True)
        while g.week < end - 1:
            g.advance()
        self.assertNotIn(first, g.shipments)
        self.assertEqual(second.state, "held")
        g.advance()
        self.assertNotIn(second, g.shipments)
        self.assertTrue(g.licensed("kit"))

    def test_old_mistakes_are_forgotten(self):
        g = Game(1, ["kit"])
        g.radar, g.room, g.week = 1, True, 40
        g.licenses.add("kit")
        g.mistakes["kit"] = [1, 2]
        g.rng.random = lambda: .5
        g.order("us", "kit", 10, mode="air")
        for _ in range(4):
            g.advance()
        self.assertEqual((len(g.mistakes["kit"]), g.suspended), (1, {}))

    def test_sales_teams(self):
        g = Game(1)
        g.cash = 10**6
        partner = g.sales()
        g.hire_intersales()
        self.assertEqual(g.cash, 10**6 - 60_000)
        inter = g.sales()
        g.hire_manager(20_000, 8)
        self.assertEqual(g.cash, 10**6 - 60_000 - 16_000)    # the buyout is paid once
        good = g.sales()
        g.hire_manager(5_000)
        bad = g.sales()
        self.assertTrue(good["power"] > inter["power"] > partner["power"] > bad["power"])
        self.assertTrue(good["lose"] > inter["lose"] > partner["lose"] > bad["lose"])
        self.assertTrue(good["firm"] < bad["firm"])
        with self.assertRaises(Refused):
            g.hire_manager(4_000)
        with self.assertRaises(Refused):
            g.set_salesmen(11)

    def test_bad_managers_lose_salesmen(self):
        left = {}
        for salary in (5_000, 20_000):
            left[salary] = 0
            for seed in range(100):
                g = Game(seed)
                g.cash = 10**6
                g.hire_manager(salary, 10)
                for _ in range(12):
                    g.advance()
                left[salary] += 10 - g.salesmen
        self.assertGreater(left[5_000], 5 * left[20_000])

    def test_no_offer_without_the_yearly_sales(self):
        g = Game(1)
        g.analyst = True
        strong_team(g)
        for _ in range(60):
            g.cash, g.stock["noodle"].qty = 10**9, 10**6     # big share of a small market
            g.advance()
            self.assertIsNone(g.offer)
        self.assertGreater(g.share("noodle"), .45)
        self.assertLess(g.year_sales(), 60_000_000)

    def contract(self, seed=1):
        g = Game(seed)
        g.proposals["quad"] = Account("quad", "Factory", 200, 340, expires=4)
        g.sign_customer("quad")
        g.accounts["quad"].start = 0
        g.accounts["quad"].renew = 10**6
        return g

    def test_big_customer_is_served_first(self):
        g = self.contract()
        g.stock["quad"].qty = 200
        g.advance()
        self.assertEqual(g.revenue[-1], 200 * 340)
        self.assertEqual((g.stock["quad"].qty, g.stock["quad"].sold[-1]), (0, 200))
        self.assertEqual(g.accounts["quad"].mood, 1)

    def test_big_customer_leaves_without_deliveries(self):
        weeks = {}
        for salary in (5_000, 20_000):
            g = self.contract()
            g.cash = 10**7
            g.hire_manager(salary, 0)
            g.rng.random = lambda: .5
            while "quad" in g.accounts:
                g.advance()
            weeks[salary] = g.week
            self.assertGreater(g.away["quad"], g.week)
        self.assertLess(weeks[5_000], weeks[20_000])

    def test_oxidized_products_and_dumping_drive_big_customers_away(self):
        g = self.contract()
        g.stock["quad"].trust = .99
        g.advance()
        self.assertEqual(g.accounts, {})
        g = self.contract()
        g.takeover, g.next_offer, g.week, g.first_offer = True, 99, 3, 1
        g.advance()
        self.assertEqual(g.accounts, {})

    def test_discount_request(self):
        g = self.contract()
        g.accounts["quad"].renew = 1
        g.advance()
        self.assertTrue(g.accounts["quad"].asking)
        self.assertTrue(g.answer_discount("quad", True))
        self.assertAlmostEqual(g.accounts["quad"].price, 323)

    def test_refusing_the_last_offer_closes_the_company(self):
        g = Game(1)
        g.takeover, g.first_offer, g.offers_made, g.offer = True, 1000, 0, None
        refused = 1                      # the first offer
        while not g.over:
            g.advance()
            if g.offer is not None:
                g.answer_offer(False)
                refused += 1
        self.assertEqual((g.over, refused, g.score), ("closed", 4, 0))

    def test_retirement(self):
        g = Game(1)
        while not g.over:
            g.cash = 10**6
            g.advance()
        self.assertEqual((g.over, g.week, g.score), ("retired", 520, 0))

    def test_partner_never_brings_big_customers(self):
        for team in ("partner", "intersales"):
            came = False
            for seed in range(5):
                g = Game(seed)
                g.cash = 10**6
                if team == "intersales":
                    g.hire_intersales()
                for _ in range(95):                  # before the factory
                    g.cash, g.stock["quad"].qty = 10**6, 10**4
                    came |= any(e.startswith("BIG CUSTOMER") for e in g.advance())
            self.assertEqual(came, team == "intersales")

    def test_share_is_capped_without_analyst(self):
        g = Game(1)
        strong_team(g)
        for _ in range(60):
            g.total_sales = -10**12  # keep the automatic analyst away
            for k, s in g.stock.items():             # the police would come for the prohibited ones
                s.qty = 0 if g.products[k].prohibited else 10**6
            g.cash = 10**9
            g.advance()
            for k in g.stock:
                self.assertLessEqual(g.share(k), NO_ANALYST_CAP)
        self.assertIsNone(g.offer)

    def test_analyst_makes_the_ending_possible_and_offers_fall(self):
        g = Game(1)
        g.analyst = True
        strong_team(g)
        offers = []
        while len(offers) < 3:
            for k, s in g.stock.items():             # the police would come for the prohibited ones
                s.qty = 0 if g.products[k].prohibited else 10**4
            g.cash = 10**9
            g.advance()
            if g.offer is not None:
                offers.append(g.offer)
                g.answer_offer(False)
        self.assertEqual(offers, sorted(offers, reverse=True))
        self.assertLess(g.dumping, 1)

    def test_locks_and_refusals(self):
        g = Game(1, ())
        with self.assertRaises(Refused):
            g.order("china", "quad", 10)
        g = Game(1, ["china", "ecig"])
        with self.assertRaises(Refused):
            g.order("china", "ecig", 10, trick="value")          # disguised or the truth, nothing else
        with self.assertRaises(Refused):
            g.order("china", "quad", 10, trick="disguise")
        g.hire_forwarder("tradexperts")
        with self.assertRaises(Refused):
            g.order("china", "ecig", 10, trick="disguise")

    def test_unlicensed_cargo_is_held_until_licensed(self):
        for seed in range(50):
            g = Game(seed)
            s = g.order("us", "car", 50, mode="air")
            while s in g.shipments and s.state != "held":
                g.advance()
            self.assertEqual(s.state, "held")
            g.request_license("car")
            for _ in range(5):
                g.advance()
            self.assertEqual(g.received, 1)

    def km(self, seed=1):
        g = Game(seed, ["km"])
        g.hire_forwarder("km")
        g.rng.random = lambda: .5        # nothing goes wrong on the way
        g.yellow = -1
        return g

    def test_monthly_invoice(self):
        g = self.km()
        s = g.order("us", "quad", 100, mode="air")
        while g.shipments:
            g.advance()
        paid = sum(x for _, x in g.invoice)
        self.assertGreater(paid, 0)
        g.stock["quad"].price = 10**6        # nobody buys
        goods = s.cost - paid * (1 + .25 * s.guess)      # what you paid yourself
        while g.week % 4 != 3:
            g.advance()
        self.assertTrue(g.invoice)
        self.assertAlmostEqual(g.owed(), paid * 1.25)
        g.advance()
        self.assertEqual(g.invoice, [])
        self.assertTrue(any("sent the invoice" in e for e in g.log))
        self.assertAlmostEqual(g.stock["quad"].cost * 100, goods + paid * 1.25)

    def test_unpaid_invoice_lowers_the_company_value(self):
        g = self.km()
        g.cash = 10**6
        s = g.order("us", "quad", 100)
        before = g.value()
        g.invoice.append([s, 10_000])
        self.assertAlmostEqual(g.value(), before - 12_500)

    def test_invoice_can_bankrupt_you(self):
        g = self.km()
        s = g.order("us", "quad", 100)
        g.invoice.append([s, 10**6])
        while g.week < 4:
            self.assertIsNone(g.over)
            g.advance()
        self.assertEqual(g.over, "bankrupt")

    def test_km_contract_and_refusals(self):
        with self.assertRaises(Refused):
            Game(1, ()).hire_forwarder("km")             # locked
        g = self.km()
        for trick in ("code", "value", "quantity"):
            with self.assertRaises(Refused):
                g.order("us", "quad", 10, trick=trick)
        g.week = 11
        with self.assertRaises(Refused):
            g.hire_forwarder("gsb")
        g.week = 12
        g.hire_forwarder("gsb")

    def test_km_is_the_most_expensive_at_first_and_gsb_passes_tradexperts(self):
        def prices(g):
            out = {}
            for f in ("gsb", "tradexperts", "omega", "km"):
                g.forwarder = f
                out[f] = g.quote("us", "quad", 500, "sea", "fob", False, "none")["total"]
            return out
        g = Game(1)
        p = prices(g)
        self.assertTrue(p["gsb"] < p["tradexperts"] < p["omega"] < p["km"])
        g.gsb_margin *= 1.02 ** 36
        p = prices(g)
        self.assertGreater(p["gsb"], p["tradexperts"])

    def omega(self):
        g = Game(1)
        g.cash = 10**7
        with self.assertRaises(Refused):
            g.hire_supply_analyst()          # only for their clients
        g.hire_forwarder("omega")
        return g

    def test_omega_accepts_everything_with_few_mistakes(self):
        g = self.omega()
        g.order("us", "quad", 5000 // 30, trick="code")
        g.order("china", "ecig", 100, trick="disguise")
        self.assertLess(self.agency_holds("kit", forwarder="omega"), 25)

    def test_omega_analysts_leave_with_them(self):
        g = self.omega()
        g.hire_supply_analyst()
        g.hire_omega_analyst()
        g.hire_forwarder("gsb")
        self.assertEqual((g.analyst, g.omega_analyst, g.supply_analyst), (True, False, False))
        with self.assertRaises(Refused):
            g.advice()

    def test_abc(self):
        g = self.omega()
        for key, value in (("quad", 79), ("car", 14), ("drink", 7)):
            g.stock[key].history = [(1, value)]
        self.assertEqual(g.abc(), {"quad": "A", "car": "A", "drink": "B"})
        g.stock["quad"].history = [(1, 1000)]
        self.assertEqual(g.abc(), {"quad": "A", "car": "C", "drink": "C"})
        g.stock["quad"].history, g.stock["car"].history = [(1, 900)], [(1, 80)]
        self.assertEqual(g.abc(), {"quad": "A", "car": "B", "drink": "C"})

    def test_supply_advice(self):
        g = self.omega()
        g.hire_supply_analyst()
        g.products["quad"].season = ()
        g.stock["quad"].history = [(80, 1), (120, 1)] * 4        # mean 100, deviation 20
        g.stock["quad"].qty = 5000
        r = g.advice()[0]
        lead = SEA_WEEKS[r["country"]] + 1
        self.assertEqual(r["safety"], round(1.65 * 20 * lead ** .5))
        self.assertEqual(r["point"], 100 * lead + r["safety"])
        self.assertGreater(r["wait"], 30)
        g.stock["quad"].qty = 50
        r = g.advice()[0]
        self.assertEqual((r["wait"], r["qty"]), (0, r["point"] + 800 - 50))
        self.assertNotIn("quad", [x[0] for x in g.opportunities()])
        self.assertNotIn("ecig", [x[0] for x in g.opportunities()])

    def test_every_origin_has_a_supplier_and_a_price(self):
        g = Game(1)
        for key, p in g.products.items():
            for country in p.fob:
                self.assertTrue(g.suppliers(country, key), (country, key))
                self.assertTrue(.9 <= SUPPLIERS[g.regular_supplier(country, key)].price <= 1.1)
            self.assertTrue(p.prohibited or len(p.season) == 12, key)
        for k, s in SUPPLIERS.items():
            for key in s.sells:
                self.assertIn(s.country, g.products[key].fob, (k, key))

    def test_suppliers(self):
        g = Game(1, list(UNLOCKS))
        with self.assertRaises(Refused):
            g.order("china", "quad", 10, supplier="tenrivers")       # below their minimum
        with self.assertRaises(Refused):
            g.order("china", "quad", 10, supplier="redmesa")         # from another country
        self.assertLess(g.fob("china", "quad", "tenrivers"), g.fob("china", "quad", "lanqiao"))
        before = g.fob("china", "quad", "lanqiao")
        g.delivered_by["lanqiao"] = 300
        self.assertAlmostEqual(g.fob("china", "quad", "lanqiao"), before * .95)

    def test_bad_suppliers_cause_more_problems(self):
        problems = {}
        for supplier in ("vinalejana", "cuatrovientos"):
            problems[supplier] = 0
            for seed in range(300):
                g = Game(seed)
                g.order("argentina", "wine", 300, mode="air", supplier=supplier)
                while g.shipments:
                    problems[supplier] += any("shipped late" in e or "defects" in e for e in g.advance())
        self.assertGreater(problems["cuatrovientos"], 1.5 * problems["vinalejana"])

    def test_no_import_duty_from_mercosur(self):
        g = Game(1)
        self.assertLess(g.taxes("car", 1000, 100, "sea", country="argentina"), g.taxes("car", 1000, 100, "sea", country="us"))
        g.tariffs.append((99, "car", .2))
        self.assertAlmostEqual(g.duty("car", "argentina"), .2)

    def test_toys_sell_best_at_the_end_of_the_year(self):
        g = Game(1)
        self.assertGreater(min(g.season("toy", w) for w in range(40, 48)), 1.2)
        self.assertLess(g.season("toy", 17), 1)

    def group(self, n=2, **state):
        g = Game(1, list(UNLOCKS))
        g.cash, g.radar, g.yellow = 10**6, 5, -1
        g.rng.random = lambda: .5        # nothing goes wrong
        orders = [dict(country="china", key=k, qty=100, insured=True) for k in ("quad", "bearing", "brake")[:n]]
        return g, g.consolidate(orders), orders

    def test_consolidation_is_cheaper_and_counts_as_one_shipment(self):
        for n, factor in ((2, .75), (3, .65)):
            g, group, orders = self.group(n)
            for s, o in zip(group.shipments, orders):
                q = game.Game.quote(g, o["country"], o["key"], 100, "sea", "fob", True, "none")
                self.assertAlmostEqual(s.freight, (q["freight"] - q["insurance"]) * factor + q["insurance"])
            while g.shipments:
                g.yellow = -1
                g.advance()
            self.assertTrue(8 <= g.week <= 9, g.week)
            self.assertEqual(g.received, 1)
            for o in orders:
                self.assertTrue(g.stock[o["key"]].history or g.stock[o["key"]].qty)

    def test_consolidation_is_all_or_nothing(self):
        g = Game(1, list(UNLOCKS))
        before = g.cash
        with self.assertRaises(Refused):
            g.consolidate([dict(country="china", key="quad", qty=100), dict(country="china", key="quad", qty=10**6)])
        with self.assertRaises(Refused):
            g.consolidate([dict(country="china", key="quad", qty=100), dict(country="us", key="quad", qty=100)])
        self.assertEqual((g.cash, g.shipments, g.usage, g.groups), (before, [], [], []))

    def late_group(self):
        g, group, _ = self.group(3)
        group.shipments[2].arrives = 5
        g.advance()
        said = g.log + g.advance()
        self.assertTrue(any("didn't deliver" in e for e in said))
        return g, group

    def test_late_supplier_wait(self):
        g, group = self.late_group()
        while group.state == "collecting":
            g.advance()
        self.assertEqual((g.week, len(group.shipments)), (5, 3))

    def test_late_supplier_ship_what_is_there(self):
        g, group = self.late_group()
        late, freight = group.shipments[2], group.shipments[2].freight
        g.decide_group(group, "ship")
        self.assertEqual((group.state, len(group.shipments)), ("packing", 2))
        self.assertEqual((group.shipments[0].factor, late.factor, late.group, late.arrives), (.75, 1, None, 11))
        self.assertGreater(late.freight, freight)
        while g.shipments:
            g.advance()
        self.assertEqual(g.received, 2)

    def test_late_supplier_separate(self):
        g, group = self.late_group()
        g.decide_group(group, "separate")
        self.assertEqual(g.groups, [])
        self.assertEqual([(s.arrives, s.factor) for s in g.shipments], [(8, 1), (8, 1), (11, 1)])
        while g.shipments:
            g.advance()
        self.assertEqual(g.received, 3)

    def test_one_problem_holds_the_whole_consolidation(self):
        g = Game(1, list(UNLOCKS))
        g.cash, g.radar = 10**6, 5
        g.rng.random = lambda: .5
        g.consolidate([dict(country="china", key="quad", qty=100), dict(country="china", key="car", qty=100)])
        for _ in range(12):
            g.yellow = -1
            g.advance()
        self.assertEqual([s.state for s in g.shipments], ["customs", "held"])
        self.assertEqual(g.received, 0)
        g.request_license("car")
        for _ in range(5):
            g.advance()
        self.assertEqual((g.shipments, g.received), ([], 1))

    def test_bad_warehouses_lose_more(self):
        lost = {}
        for forwarder in ("gsb", "km"):
            lost[forwarder] = 0
            for seed in range(400):
                g = Game(seed, list(UNLOCKS))
                g.cash, g.radar, g.forwarder = 10**6, 5, forwarder
                g.consolidate([dict(country="china", key=k, qty=100) for k in ("quad", "bearing")])
                while g.groups:
                    lost[forwarder] += any("warehouse in" in e for e in g.advance())
        self.assertGreater(lost["gsb"], 10)
        self.assertLess(lost["km"], lost["gsb"] / 2)

    def auto(self, seed=1, stress=0.0):
        g = Game(seed, list(UNLOCKS))
        g.cash, g.radar = 3 * 10**6, 5
        g.hire_forwarder("omega")
        g.hire_supply_analyst()
        g.stress = stress
        for key in ("quad", "bearing", "brake", "solar"):
            g.stock[key].history = [(90, 9000), (110, 11000)] * 6
        return g

    def test_the_analyst_orders_for_you(self):
        g = self.auto()
        g.warehouse = 0
        self.assertTrue(any("no space" in e for e in g.delegate()))
        self.assertLessEqual(g.waiting(), 61)
        g = self.auto()
        g.warehouse = 3
        notes = g.delegate()
        self.assertGreaterEqual(len(g.shipments), 3)
        self.assertTrue(any("consolidated" in e for e in notes))
        for s in g.shipments:
            self.assertTrue(s.insured and s.mode == g.usual_mode(s.country) and s.trick == "none")
        first = len(g.shipments)
        g.delegate()
        self.assertLessEqual(len(g.shipments), first + 1)        # doesn't order everything again

    def test_the_analyst_does_not_import_at_a_loss(self):
        g = self.auto()
        g.tariffs.append((500, "brake", 2))
        notes = g.delegate()
        self.assertNotIn("brake", [s.product for s in g.shipments])
        self.assertTrue(any("costs more than it sells" in e for e in notes))

    def test_an_anxious_analyst_is_impulsive(self):
        def bought(stress):
            scared = air = 0
            for seed in range(60):
                g = self.auto(seed, stress)
                scared += any("did NOT order" in e for e in g.delegate())
                air += sum(s.mode == "air" for s in g.shipments)
            return scared, air
        calm, anxious = bought(0), bought(.9)
        self.assertEqual(calm, (0, 0))
        self.assertGreater(anxious[1], 5)
        self.assertGreater(anxious[0], 5)

    def test_problems_stress_the_analyst_until_they_quit(self):
        g = self.auto()
        g.worry(.5)
        self.assertEqual(g.mood(), "anxious")
        g.rest()
        self.assertEqual((g.stress, g.present()), (0, False))
        with self.assertRaises(Refused):
            g.delegate()
        for _ in range(2):
            g.advance()
        self.assertTrue(g.present())
        g.worry(1.5)
        g.advance()
        self.assertFalse(g.supply_analyst)
        with self.assertRaises(Refused):
            g.hire_supply_analyst()
        for _ in range(4):
            g.advance()
        g.hire_supply_analyst()
        self.assertEqual(g.mood(), "calm")

    def test_election_calendar(self):
        g = Game(1)
        weeks = []
        for g.week in range(260):
            if g.election() is not None:
                weeks.append(g.week)
        self.assertEqual(weeks, [*range(74, 82), *range(178, 186)])
        g.week = 90
        self.assertEqual(g.next_election(), 178)

    def test_elections_drop_bad_measures_and_only_pass_good_ones(self):
        for seed in range(15):
            g = Game(seed)
            start = dict(g.first_license)
            while g.week < 73:
                g.cash = 10**6
                g.advance()
            self.assertTrue(any(g.taxes_of.values()))
            g.tariffs.append((500, "quad", .2))
            g.products["quad"].license = True
            g.coming_laws = [(w, kind, "toy") for w in range(75, 82) for kind in ("tariff", "license")]
            while g.week < 81:
                g.cash = 10**6
                g.advance()
                self.assertFalse(any(g.taxes_of.values()))
                self.assertTrue(all(x < 0 for _, _, x in g.tariffs))
                for k, p in g.products.items():
                    self.assertLessEqual(p.license, start[k])
            g.advance()
            self.assertTrue(any("ELECTION RESULTS" in e for e in g.log))
            speech = [e for e in g.log if e.startswith("SPEECH")]
            self.assertEqual(len(speech), 1)
            self.assertIn(f"{g.side['home']} wing", speech[0])
            for _ in range(10):
                g.cash = 10**6
                g.advance()
            self.assertTrue(any(g.taxes_of.values()))

    def test_presidents_tax_different_things(self):
        g = Game(1)
        g.side["home"] = "right"
        g.president_taxes("home")
        self.assertEqual(set(g.taxes_of["home"]), {"wine", "finewine", "tequila", "ecig", "pouch", "cigarette", "medicine", "kit"})
        g.side["home"] = "left"
        g.president_taxes("home")
        taxes = g.taxes_of["home"]
        self.assertTrue(all(taxes[k] >= .10 for k in ("emoto", "car", "quad")))
        small = [x for x in taxes.values() if x <= .05]
        self.assertGreater(len(small), 5)
        g.side["mexico"] = "right"
        g.president_taxes("mexico")
        self.assertEqual(set(g.taxes_of["mexico"]), {"tequila"})         # only what they sell
        self.assertAlmostEqual(g.duty("tequila", "mexico"),
                               g.products["tequila"].ii + taxes.get("tequila", 0) + g.taxes_of["mexico"]["tequila"])

    def test_opposite_sides_make_trade_harder(self):
        g = Game(1)
        g.side.update(home="left", japan="left", germany="right")
        self.assertEqual([g.tense(c) for c in ("japan", "germany", "china", "dubai")], [False, True, False, False])
        price, late = g.fob("germany", "quad"), g.lateness("falkenrath")
        g.side["home"] = "right"
        self.assertAlmostEqual(price, g.fob("germany", "quad") * 1.05)
        self.assertGreater(late, g.lateness("falkenrath"))

    def test_laws_get_more_frequent(self):
        def laws(start):
            total = 0
            for seed in range(40):
                g = Game(seed)
                g.week = start
                for _ in range(26):
                    g.week += 1
                    before = len(g.coming_laws)
                    g.politics = lambda: None
                    g.log = []
                    g.new_law = lambda *a: None
                    g.laws()
                    total += max(len(g.coming_laws) - before, 0)
            return total
        self.assertGreater(laws(300), 3 * laws(1))

    def test_dashboard_needs_an_analyst(self):
        g = Game(1)
        with self.assertRaises(Refused):
            g.polls()
        g.hire_analyst()
        self.assertEqual(g.polls(), {})
        while g.week < 76:
            g.cash = 10**6
            g.advance()
        self.assertEqual(set(g.polls()), {"home", "canada", "france", "germany", "japan", "mexico"})
        self.assertEqual(g.polls(), g.polls())

    def test_senior_analyst(self):
        g = self.auto()
        notes = []
        for _ in range(30):
            self.assertFalse(g.senior())
            g.cash, g.stress = 10**7, 0
            notes += g.delegate()
        self.assertTrue(g.senior())
        self.assertTrue(any("SENIOR" in e for e in notes))
        g.stress = 0
        g.worry(.2)
        self.assertAlmostEqual(g.stress, .1)
        g.rest()
        self.assertEqual(g.absent, g.week + 1)
        g.fire_supply_analyst()
        g.hire_supply_analyst()
        self.assertFalse(g.senior())

    def test_suppliers_go_out_of_business(self):
        back = replaced = 0
        for seed in range(20):
            g = Game(seed, list(UNLOCKS))
            for g.week in range(1, 108):
                g.business()
            self.assertEqual(g.closed, {})           # not before the first election
            for g.week in range(108, 420):
                known = set(g.roster)
                g.log = []
                g.business()
                for k in g.products:
                    self.assertTrue(any(g.suppliers(c, k) for c in g.products[k].fob), k)
                if g.week in (108, 160, 212):
                    gone = [k for k, w in g.closed.items() if w == {108: 207, 160: 259, 212: 311}[g.week]]
                    self.assertTrue(3 <= len(gone) <= 5, gone)
                    s = g.roster[gone[0]]
                    with self.assertRaises(Refused):
                        g.order(s.country, s.sells[0], 5000, supplier=gone[0],
                                trick="disguise" if g.products[s.sells[0]].prohibited else "none")
                elif g.week in (207, 259):
                    self.assertFalse([k for k, w in g.closed.items() if w and w <= g.week])
                    replaced += len(set(g.roster) - known)
                    back += sum("is back" in e for e in g.log)
                for c in g.products:
                    g.best_source(c) if g.week % 40 == 0 else None
        self.assertGreater(min(back, replaced), 20)

    def test_replaced_suppliers_still_deliver_what_is_on_the_way(self):
        g = Game(1, list(UNLOCKS))
        g.rng.random = lambda: .6                    # always replaced, nothing else happens
        g.order("china", "quad", 100)
        g.closed["lanqiao"] = 3
        while g.shipments:
            g.yellow = -1
            g.advance()
        self.assertIn("lanqiao*", g.suppliers("china", "quad"))
        self.assertNotIn("lanqiao", g.suppliers("china", "quad"))
        self.assertEqual(g.received, 1)

    def test_trucks_only_from_argentina(self):
        g = Game(1)
        with self.assertRaises(Refused):
            g.order("us", "quad", 10, mode="land")
        q = {m: g.quote("argentina", "wine", 500, m, "fob", False, "none")["freight"] for m in ("land", "sea", "air")}
        self.assertTrue(q["land"] < q["sea"] < q["air"])
        weeks = {m: g.order("argentina", "wine", 10, mode=m).arrives for m in ("air", "land", "sea")}
        self.assertEqual(weeks, {"air": 1, "land": 2, "sea": 3})

    def test_radar_upgrades_by_itself(self):
        g = Game(1)
        g.received, g.traded, g.cash = 3, 29_000, 4_000
        g.advance()
        self.assertEqual(g.radar, 0)
        g.traded = 30_000
        self.assertTrue(any("RADAR UPGRADED" in e for e in g.advance()))
        self.assertEqual((g.radar, g.cash), (1, 4_000))

    def test_dollar_wallet_pays_first(self):
        g = Game(1)
        g.buy_dollars(1_000)
        self.assertAlmostEqual(g.cash, 150_000 - 1_000 * 5.4 * 1.01)
        g.usd, cash = 7.0, g.cash
        s = g.order("us", "quad", 100)               # USD 900 of deposit
        self.assertEqual((round(g.dollars, 6), g.cash), (100, cash))
        self.assertAlmostEqual(s.cost, 900 * 5.4 * 1.01)
        g.order("us", "quad", 100)
        self.assertEqual(g.dollars, 0)
        self.assertAlmostEqual(g.cash, cash - 800 * 7)
        with self.assertRaises(Refused):
            g.sell_dollars(1)
        with self.assertRaises(Refused):
            g.buy_dollars(10**6)

    def test_keep_the_dollars_and_pay_in_lc(self):
        g = Game(1)
        g.buy_dollars(1_000)
        g.pay_with_dollars, cash = False, g.cash
        s = g.order("us", "quad", 100)               # USD 900 of deposit
        self.assertAlmostEqual(g.dollars, 1_000)
        self.assertAlmostEqual(g.cash, cash - 900 * g.usd)
        self.assertAlmostEqual(s.cost, 900 * g.usd)
        owed = g.committed()
        g.pay_with_dollars = True
        self.assertAlmostEqual(owed - g.committed(), 1_000 * g.usd)
        g.pay_with_dollars, g.cash = False, 100
        with self.assertRaisesRegex(Refused, "keep your dollars"):
            g.order("us", "quad", 100)
        g.pay_with_dollars = True
        g.order("us", "quad", 100)
        self.assertAlmostEqual(g.dollars, 100)

    def test_selling_dollars_pays_iof(self):
        g = Game(1)
        g.buy_dollars(1_000)
        cash, g.usd = g.cash, 6.0
        g.sell_dollars(1_000)
        self.assertAlmostEqual(g.cash - cash, 1_000 * 6 * .99 * .92)
        self.assertEqual(g.dollars, 0)

    def test_dollars_are_sold_before_bankruptcy(self):
        g = Game(1)
        g.buy_dollars(20_000)
        g.cash = -40_000
        g.advance()
        self.assertIsNone(g.over)
        self.assertAlmostEqual(g.cash, 0, delta=1)
        self.assertGreater(g.dollars, 5_000)

    def test_failed_consolidation_gives_the_dollars_back(self):
        g = Game(1, list(UNLOCKS))
        g.buy_dollars(1_000)
        with self.assertRaises(Refused):
            g.consolidate([dict(country="china", key="quad", qty=100), dict(country="china", key="quad", qty=10**6)])
        self.assertAlmostEqual(g.dollars, 1_000)

    def test_politics_move_the_dollar(self):
        end = {"left": [], "right": []}
        for seed in range(60):
            g = Game(seed)
            while g.week < 73:
                g.cash = 10**6
                g.advance()
                self.assertTrue(2 <= g.usd <= 6)
            self.assertEqual(len(g.usd_history), 74)
            end[g.side["home"]].append(g.usd)
        mean = {k: sum(v) / len(v) for k, v in end.items()}
        self.assertGreater(mean["left"], 5.3)
        self.assertLess(mean["right"], 4.6)

    def factory_game(self):
        g = Game(1)
        g.analyst = True
        strong_team(g)
        g.week = 95
        g.stock["quad"].history = [(100, 38_000)]
        g.stock["notebook"].history = [(10, 5_000)]
        g.stock["ecig"].history = [(10**4, 10**6)]           # prohibited, no factory for it
        g.stock["quad"].qty = 10**6
        g.factory_test = [g.advance() for _ in range(8)]
        return g

    def test_factory_takes_the_product_in_ten_weeks(self):
        g = self.factory_game()
        self.assertTrue(any("FACTORY" in e for e in g.factory_test[0]))
        self.assertEqual((g.plant["key"], g.plant["opens"], g.taken("quad")), ("quad", 104, 0))
        for n in range(1, 11):
            self.assertEqual(g.stock["quad"].qty > 0, True)
            g.cash = 10**6
            g.advance()
            self.assertAlmostEqual(g.taken("quad"), n / 10)
            self.assertLess(g.plant["price"], g.landed("quad") * .86)
        self.assertEqual((g.week, g.stock["quad"].sold[-1], g.stock["quad"].qty), (113, 0, 0))
        g.stock["quad"].qty = 50                     # it never comes back, even cheaper
        g.set_price("quad", 1)
        g.advance()
        self.assertEqual((g.stock["quad"].sold[-1], g.stock["quad"].qty), (0, 0))

    def test_factory_opens_even_if_nobody_sells_the_product_to_you(self):
        g = self.factory_game()
        g.suppliers = lambda country, key: []
        g.advance()
        self.assertAlmostEqual(g.plant["price"], .7 * g.market_price("quad"))

    def test_meeting_the_factory_price_keeps_the_sales_at_a_loss(self):
        g = self.factory_game()
        g.advance()
        for _ in range(12):
            g.cash = 10**6
            g.set_price("quad", g.plant["price"])
            g.advance()
        self.assertAlmostEqual(g.taken("quad"), .1)
        self.assertGreater(g.stock["quad"].sold[-1], 0)
        self.assertLess(g.stock["quad"].price, g.landed("quad"))

    def test_factory_ends_the_big_customer_contract(self):
        g = self.factory_game()
        g.accounts["quad"] = Account("quad", "A big one", 100, 300, 0, 0, 999)
        sent = []
        for _ in range(9):
            g.cash = 10**6
            g.advance()
            if "quad" in g.accounts:
                sent.append(g.supply("quad")[0])
        self.assertEqual(sent, [90, 80, 70, 60, 50, 40, 30, 20, 10])
        g.advance()
        self.assertNotIn("quad", g.accounts)

    def coordination(self, seed=1, roll=.99):
        g = Game(seed)
        g.received = 3
        for c in g.clients:
            c.calls = 999
        c = g.clients[0]
        c.calls = 1
        g.advance()
        self.assertTrue(c.answer)
        g.accept_client(c.name)
        g.rng.random = lambda: roll
        g.advance()
        return g, c, g.cargos[0]

    def test_coordination_pays_the_costs_plus_the_margin(self):
        g, c, x = self.coordination()
        self.assertEqual((g.radar_left(), g.received), (50_000, 3))
        self.assertGreater(x.bill * (1 + c.margin), x.cost)
        self.assertIn(x.arrives - g.week, (1, 2))
        while x in g.cargos:
            g.advance()
        self.assertTrue(any(f"paid {x.bill * (1 + c.margin):,.0f}" in e for e in g.log))
        self.assertEqual((g.received, g.traded, c.problems), (3, 0, []))

    def test_not_informing_costs_the_margin(self):
        for tell in (True, False):
            g, c, x = self.coordination()
            x.arrives = g.week + 1
            g.rng.random, g.rng.randint = lambda: .12, lambda a, b: a    # not lost, 4 weeks late
            g.week += 1
            g.move_cargo(x)
            self.assertEqual((x.late, bool(x.tell), c.problems), (4, True, []))
            if tell:
                self.assertEqual(g.inform(), [x])
                with self.assertRaises(Refused):
                    g.inform()
            cash = g.cash
            while x in g.cargos:
                g.week += 1
                g.move_cargo(x)
            self.assertAlmostEqual(g.cash - cash, x.bill * (1 + c.margin * tell))

    def test_two_problems_in_six_months_lose_the_client_forever(self):
        for gap, lost in ((25, True), (26, False)):
            g, c, x = self.coordination()
            g.upset(c, "was robbed")
            self.assertFalse(c.lost)
            g.week += gap
            g.upset(c, "was robbed")
            self.assertEqual(c.lost, lost)
        g, c, x = self.coordination()
        c.problems = [g.week]
        x.arrives = g.week
        g.rng.random = lambda: 0
        g.move_cargo(x)
        self.assertTrue(c.lost and x not in g.cargos)
        for _ in range(60):
            g.cash = 10**6
            g.advance()
        self.assertFalse(c.answer or c.until)

    def test_refused_clients_come_back_later(self):
        g = Game(1)
        g.received = 3
        c = g.clients[0]
        c.calls = 1
        g.advance()
        g.refuse_client(c.name)
        with self.assertRaises(Refused):
            g.accept_client(c.name)
        while not c.answer:
            g.cash = 10**6
            g.advance()
        self.assertEqual(g.week, 27)

    def test_monthly_forwarder_bills_the_coordinated_shipments(self):
        g = Game(1, ["km"])
        g.received = 3
        for c in g.clients:
            c.calls = 1
        g.hire_forwarder("km")
        g.advance()
        for c in g.clients:
            g.accept_client(c.name)
        cash = g.cash
        g.advance()
        self.assertEqual((len(g.cargos), len(g.invoice), g.cash), (5, 5, cash))     # nothing to pay yet
        owed = g.owed()
        self.assertAlmostEqual(owed, 1.25 * sum(x for _, x in g.invoice))
        g.bill()
        self.assertEqual(g.invoice, [])
        self.assertAlmostEqual(g.cash, cash - owed)

    def test_only_keller_muller_has_cheap_airfreight(self):
        def freight(fwd, mode):
            g = Game(1, list(UNLOCKS))
            g.forwarder = fwd
            return g.quote("us", "quad", 1000, mode, "fob", False, "none")["freight"], g.client_cost(g.clients[0])[0]
        for other in ("gsb", "tradexperts", "omega"):
            self.assertLess(freight("km", "air")[0], freight(other, "air")[0] / 2)
            self.assertLess(freight("km", "air")[1], freight(other, "air")[1] / 2)
        self.assertGreater(freight("km", "air")[0], freight("km", "sea")[0])

    def test_keller_muller_offers_credit_after_15_shipments(self):
        g = Game(1, list(UNLOCKS))
        g.count_credit("gsb")
        g.hire_forwarder("km")
        for _ in range(15):
            g.count_credit("km")
        self.assertIsNone(g.credit)
        g.count_credit("km")
        self.assertEqual((g.credit, g.next_bill()), ("offered", 4))
        g.accept_credit()
        self.assertEqual(g.next_bill(), 8)
        s = g.order("us", "quad", 100)
        g.invoice.append([s, 1_000])
        for week in range(1, 9):
            g.week = week
            g.monthly() if week % 4 == 0 else None
            self.assertEqual(bool(g.invoice), week < 8)
        g.week = g.contract_until
        g.hire_forwarder("gsb")
        self.assertIsNone(g.credit)

    def test_real_shipments_count_for_the_credit(self):
        g = Game(1, list(UNLOCKS))
        g.hire_forwarder("km")
        g.rng.random = lambda: .99
        g.order("us", "quad", 100, mode="air")
        g.consolidate([dict(country="china", key="quad", qty=300), dict(country="china", key="notebook", qty=5)])
        while g.shipments:
            g.cash, g.yellow = 10**6, -1
            g.advance()
        self.assertEqual((g.received, g.km_shipments), (2, 2))

    def raid(self, cash=100_000, raids=0, roll=.99, dollars=500.0, **shares):
        """One visit of the police, with these market shares (%)."""
        g = Game(1, list(UNLOCKS))
        g.cash, g.dollars, g.raids = cash, dollars, raids
        for k in ("quad", *shares):
            g.stock[k].qty = 70
        for k, share in shares.items():
            g.stock[k].sold, g.stock[k].market = [share] * 8, [100] * 8
        g.rng.random = lambda: roll
        g.police()
        return g

    def test_truth_about_prohibited_products_is_grey_channel(self):
        for key, country in (("ecig", "china"), ("pouch", "canada"), ("expired", "argentina"), ("motor", "china")):
            g = Game(1, list(UNLOCKS))
            g.rng.random = lambda: .99               # the best luck
            g.order(country, key, 50, mode="air", supplier=None)
            while g.shipments:
                g.yellow = -1
                g.advance()
            self.assertTrue(any("GREY CHANNEL" in e for e in g.log))
            self.assertEqual((g.stock[key].qty, g.received, g.offenses), (0, 0, 1))
        g = Game(1, list(UNLOCKS))
        g.rng.random = lambda: .99
        g.consolidate([dict(country="china", key="quad", qty=100), dict(country="china", key="hair", qty=100)])
        while g.shipments:
            g.advance()
        self.assertEqual((g.stock["quad"].qty, g.received), (0, 0))
        for forwarder in ("km", "tradexperts"):
            g.forwarder = forwarder
            for trick in ("none", "disguise"):
                with self.assertRaises(Refused):
                    g.order("china", "hair", 100, trick=trick)

    def test_courier_limits(self):
        g = Game(1, list(UNLOCKS))
        with self.assertRaises(Refused):
            g.order("china", "quad", 10, mode="courier")         # too big
        with self.assertRaises(Refused):
            g.order("china", "ecig", 601, mode="courier", trick="disguise")      # doesn't fit in the package
        s = g.order("china", "ecig", 600, mode="courier", trick="disguise")
        self.assertEqual((s.arrives, s.formal, g.couriers), (1, False, [(0, s.goods, "ecig")]))

    def test_courier_package_is_limited_by_weight_and_size(self):
        g = Game(1)
        fits = {k: g.courier_max(k) for k in ("ecig", "pouch", "expired", "hair", "cigarette", "perfume", "oud", "medicine")}
        self.assertEqual(fits, dict(ecig=600, pouch=1500, expired=200, hair=250, cigarette=80, perfume=85, oud=85, medicine=100))
        self.assertIn("108 kg and take 180 liters", g.package("hair", 900))

    def test_courier_is_cheaper_than_air(self):
        g = Game(1, list(UNLOCKS))
        for key, country in (("ecig", "china"), ("perfume", "france"), ("medicine", "france"), ("cigarette", "us")):
            trick = "disguise" if g.products[key].prohibited else "none"
            air, courier = (g.quote(country, key, 100, m, "fob", False, trick) for m in ("air", "courier"))
            self.assertLess(courier["freight"], air["freight"] / 2)
            self.assertLess(courier["taxes"], air["taxes"])
            self.assertAlmostEqual(courier["taxes"], (courier["goods"] + courier["freight"]) * g.usd * .35)

    def test_couriers_have_nothing_to_do_with_the_company(self):
        for forwarder in ("gsb", "tradexperts", "omega", "km"):
            g = Game(1, list(UNLOCKS))
            if forwarder != "gsb":
                g.hire_forwarder(forwarder)
            g.usage = [(0, 50_000)]                          # no RADAR limit left
            g.rng.random = lambda: .99
            s = g.order("china", "ecig", 500, mode="courier", trick="disguise", insured=True)     # nobody refuses it
            self.assertEqual((s.insured, s.freight, g.usage), (False, 500 * .3 * 2 + 40, [(0, 50_000)]))
            for _ in range(3):
                g.advance()
            self.assertEqual((s.state, g.received, g.traded, g.km_shipments, g.invoice), ("delivered", 0, 0, 0, []))
            for trick in ("code", "value", "quantity"):
                with self.assertRaises(Refused):
                    g.order("france", "medicine", 10, mode="courier", trick=trick)

    def test_formal_couriers_go_on_the_record(self):
        g, s = self.formal_courier()
        self.assertEqual(g.usage, [(0, s.declared)])
        g.release(s.id)
        g.advance()
        self.assertEqual((g.received, g.traded), (1, s.declared))

    def test_couriers_sum(self):
        g = Game(1, list(UNLOCKS))
        ship = lambda country, key, qty: g.order(country, key, qty, mode="courier", trick="disguise").formal
        self.assertFalse(ship("china", "ecig", 500))         # USD 1,500
        self.assertAlmostEqual(g.courier_left(), 1_500)
        self.assertFalse(ship("argentina", "expired", 200))  # USD 1,000
        self.assertTrue(ship("argentina", "expired", 100))   # another country and product, the same sum
        g.week = 3
        self.assertTrue(ship("china", "ecig", 10))
        g.week = 7
        self.assertEqual(g.courier_left(), 3_000)

    def formal_courier(self):
        g = Game(1, list(UNLOCKS))
        g.licenses.add("medicine")
        g.rng.random = lambda: .99
        g.couriers = [(0, 2_500, "oud")]
        s = g.order("france", "medicine", 100, mode="courier")
        cash, before = g.cash, s.cost
        g.customs([s])
        self.assertAlmostEqual(cash - g.cash, s.goods * g.usd)                   # the fine, the tariff comes later
        self.assertAlmostEqual(s.due, g.taxes("medicine", s.goods, s.freight, "air", "none", "france"))
        self.assertTrue(any("yellow channel" in e for e in g.log))
        self.assertIn(("tariff", s.id), g.attention())
        return g, s

    def test_courier_above_the_limit_pays_a_tariff(self):
        g, s = self.formal_courier()
        cash, due = g.cash, s.due
        g.release(s.id)
        self.assertAlmostEqual(cash - g.cash, due)
        with self.assertRaises(Refused):
            g.release(s.id)
        g.advance()
        self.assertEqual((s.state, g.received), ("delivered", 1))

    def test_unpaid_tariff_loses_the_courier(self):
        g, s = self.formal_courier()
        g.advance()
        self.assertIn(s, g.shipments)
        g.advance()
        self.assertEqual((g.shipments, g.received, g.stock["medicine"].qty), ([], 0, 0))

    def test_suspicion_grows_with_the_couriers_and_never_goes_away(self):
        g = Game(1, list(UNLOCKS))
        for n, chance in ((1, 0), (5, 0), (6, .3), (9, .3), (10, .7), (15, .7), (16, 1), (40, 1)):
            self.assertEqual(g.suspicion("ecig", n), chance)
            self.assertEqual(g.suspicion("medicine", n), 0)
        for before, week, roll, lost in ((4, 60, 0, False), (5, 60, .29, True), (5, 60, .31, False), (9, 60, .69, True),
                                         (15, 60, .99, True), (15, 400, .99, True), (5, 400, .29, True)):
            g = Game(1, list(UNLOCKS))
            g.couriers = [(30, 100, "ecig")] * before + [(30, 100, "hair")] * 20
            g.week = week
            s = g.order("china", "ecig", 100, mode="courier", trick="disguise")
            g.yellow, g.rng.random = -9, lambda: roll
            cash = g.cash
            g.customs([s])
            self.assertEqual(any("CONFISCATED" in e for e in g.log), lost, (before, week, roll))
            if lost:
                self.assertEqual((g.cash, g.shipments), (cash, []))

    def test_couriers_are_overlooked(self):
        for mode, color in (("courier", "green"), ("air", "yellow")):
            g = Game(1, list(UNLOCKS))
            s = g.order("china", "ecig", 500, mode=mode, trick="disguise")
            g.yellow, g.rng.random = .10, lambda: .2         # 10% + 20% of yellow for a prohibited product
            g.customs([s])
            self.assertTrue(any(f"{color} channel" in e for e in g.log))

    def test_courier_skips_the_license_on_green_channel(self):
        for mode, held in (("courier", False), ("air", True)):
            g = Game(1, list(UNLOCKS))
            g.rng.random = lambda: .99
            s = g.order("france", "medicine", 100, mode=mode)
            g.customs([s])
            self.assertEqual(s.state == "held", held)

    def test_wrong_code_gets_around_the_license(self):
        for yellow in (-1, 5):                               # the channel doesn't matter
            for roll, caught in ((.39, True), (.41, False)):
                g = Game(1)
                s = g.order("us", "car", 50, mode="air", trick="code")
                g.yellow, g.rng.random = yellow, lambda: roll
                cash, taxes = g.cash, g.taxes("car", s.goods, s.freight, "air", "code", "us")
                g.customs([s])
                fine = 1_000 + .01 * s.goods * g.usd if caught else 0
                self.assertAlmostEqual(cash - g.cash, taxes + fine)
                self.assertEqual((s.state == "held", g.offenses, g.permanent), (caught, 0, 0))
                if caught:
                    g.licenses.add("car")
                    g.advance()
                    self.assertEqual(s.state, "delivered")

    def test_wrong_code_with_a_license_follows_the_normal_rules(self):
        g = Game(1)
        g.licenses.add("car")
        s = g.order("us", "car", 50, mode="air", trick="code")
        g.yellow, g.rng.random = 5, lambda: .3
        g.customs([s])
        self.assertEqual(g.offenses, 1)

    def test_added_shares_bring_the_police(self):
        for raids, shares, cash, count in ((0, (14, 15), 100_000, 0), (0, (15, 15), 70_000, 1), (1, (22, 22), 100_000, 1),
                                           (1, (23, 22), 50_000, 2), (2, (25, 24), 100_000, 2)):
            g = self.raid(raids=raids, pouch=shares[0], motor=shares[1])
            self.assertAlmostEqual(g.cash, cash)
            self.assertEqual((g.raids, g.over), (count, None))
        self.assertEqual(self.raid(raids=2, pouch=25, motor=25).over, "arrested")
        self.assertEqual(self.raid(raids=2, pouch=25, motor=24, roll=0).over, None)      # reported, not arrested
        self.assertEqual(self.raid(raids=2, cigarette=90).over, None)                    # legal
        self.assertAlmostEqual(self.raid(-10_000, raids=1, ecig=50).cash, -15_000)

    def test_arrest_ends_the_game(self):
        g = Game(1, list(UNLOCKS))
        g.raids, g.smuggled_share = 2, lambda: .5
        g.advance()
        self.assertEqual((g.over, g.score), ("arrested", 0))
        with self.assertRaises(Refused):
            g.advance()

    def test_police_raid(self):
        g = self.raid(100_000, ecig=30)
        self.assertEqual(g.smuggled_share(), 0)
        self.assertEqual((g.stock["ecig"].qty, g.stock["quad"].qty, g.dollars), (0, 70, 0))
        self.assertAlmostEqual(g.cash, 70_000)
        self.assertAlmostEqual(self.raid(-10_000, ecig=30).cash, -13_000)
        c = g.clients[0]
        c.answer = 99
        for action in (lambda: g.order("us", "quad", 100), lambda: g.accept_client(c.name), lambda: g.buy_dollars(10)):
            with self.assertRaises(Refused):
                action()
        g.week = 3
        with self.assertRaises(Refused):
            g.order("us", "quad", 100)
        g.week = 4
        g.order("us", "quad", 100)
        g.accept_client(c.name)

    def test_contract_shipments_wait_for_the_frozen_account(self):
        g, c, x = self.coordination()
        c.leaves, g.frozen = g.week + 1, g.week + 4
        while len([y for y in g.cargos if y is not x]) == 0:
            g.advance()
        self.assertEqual(g.week, g.frozen)

    def test_only_smugglers_are_reported(self):
        for share, caught in ((.25, True), (.1, False)):
            g = Game(1)
            g.stock["ecig"].sold, g.stock["ecig"].market = [share * 100] * 8, [100] * 8
            for _ in range(80):
                g.police()
            self.assertEqual(any("reported you" in e for e in g.log), caught)
            self.assertEqual(any("RUMOR" in e for e in g.log), caught)

    def test_radar_needs_shipments_and_trade(self):
        g = Game(1)
        g.cash = 10**6
        for received, traded in ((3, 29_999), (2, 30_000)):
            g.received, g.traded = received, traded
            with self.assertRaises(Refused):
                g.upgrade_radar()
        g.received, g.traded = 30, 4_000_000
        for tier in range(1, 6):
            g.upgrade_radar()
            self.assertEqual((g.radar, UNLOCKS["km"].now(g) >= 90), (tier, tier >= 3))
        self.assertEqual(g.radar_left(), float("inf"))

    def test_lost_cargo_gives_the_radar_limit_back(self):
        lost = 0
        for seed in range(60):
            g = Game(seed)
            s = g.order("us", "quad", 1000)
            self.assertEqual(g.radar_left(), 20_000)
            self.assertEqual(g.radar_back(), [(26, 30_000)])
            while s in g.shipments:
                g.cash = 10**6
                g.advance()
            arrived = g.received == 1
            self.assertEqual((g.radar_left(), g.traded), (20_000, 30_000) if arrived else (50_000, 0))
            lost += not arrived
        self.assertGreater(lost, 2)

    def test_undervalued_trade_counts_less(self):
        g = Game(1)
        g.rng.random = lambda: .5
        g.yellow = -1
        g.order("us", "quad", 100, mode="air", trick="value")
        while g.shipments:
            g.advance()
        self.assertEqual((g.received, g.traded), (1, 1500))

    def test_misdeclaring_is_cheaper(self):
        g = Game(1)
        q = lambda t: g.quote("us", "car", 100, "sea", "fob", True, t)["total"]
        for trick in ("code", "value", "quantity"):
            self.assertLess(q(trick), q("none"))

    def test_seasons_are_learned_by_selling(self):
        g = Game(1)
        st = g.stock["toy"]
        st.qty, st.cost = 10**6, 200
        g.products["toy"].license = False
        for _ in range(25):
            g.sell()
            self.assertFalse(g.knows_season("toy"))
        st.qty = 0                   # weeks without sales don't count
        g.sell()
        self.assertFalse(g.knows_season("toy"))
        st.qty, g.log = 10**6, []
        g.sell()
        self.assertTrue(g.knows_season("toy"))
        self.assertIn("SEASONS UNLOCKED", " ".join(g.log))
        self.assertIn(g.best_months("toy")[0], " ".join(g.log))
        self.assertFalse(g.knows_season("quad"))

    def test_sales_are_recorded_every_week(self):
        g = Game(1)
        g.stock["quad"].qty, g.stock["quad"].cost = 60, 200
        for g.week in range(1, 60):
            g.sell()
        records = g.stock["quad"].records
        self.assertEqual([r[0] for r in records], list(range(8, 60)))       # one year, also the weeks without stock
        self.assertEqual(records[-1][4], 0)
        self.assertEqual(g.stock["car"].records, [])

    def test_category_weights(self):
        g, other = Game(1), Game(2)
        legal = {k for k, p in g.products.items() if not p.prohibited}
        self.assertEqual(set(PLACES), legal)
        self.assertEqual(g.weights, Game(1).weights)
        self.assertNotEqual(g.weights, other.weights)
        for key, (main, second) in PLACES.items():
            if second:
                self.assertLess(g.weights[second][key], g.weights[main][key])
        for c, weights in g.weights.items():
            self.assertGreater(sum(k in weights for k, x in PLACES.items() if x[0] == c), 1)
            for k in weights:                # every product with the same share: the category has it too
                g.stock[k].sold, g.stock[k].market = [30] * 8, [100] * 8
            self.assertAlmostEqual(g.category_share(c), .3)
        g = Game(1)
        g.weights["tech"] = {"notebook": 3, "solar": 1}
        g.stock["notebook"].sold, g.stock["notebook"].market = [40] * 8, [100] * 8
        self.assertAlmostEqual(g.category_share("tech"), .3)

    def test_the_offer_needs_a_category(self):
        for share, offer in ((.46, True), (.44, False)):
            g = Game(1)
            g.analyst, g.week, g.revenue = True, 60, [2_000_000] * 52
            g.category_share = lambda c: share if c == "food" else 0
            g.multinational()
            self.assertEqual(g.offer is not None, offer)

    def test_two_products_are_studied_every_year(self):
        g = Game(1)
        g.study()
        self.assertEqual(g.studied, [])          # nobody to do it
        g.forwarder, g.cash = "omega", 10**7
        g.hire_supply_analyst()
        g.stock["wine"].sold = [5]
        g.study()
        self.assertEqual((len(g.studied), g.studied[0]), (2, "wine"))
        self.assertIn("of Drinks", " ".join(g.log))
        g.week = 51
        g.study()
        self.assertEqual(len(g.studied), 2)
        g.supply_analyst, g.forwarder, g.week = False, "km", 52
        g.study()
        self.assertEqual(len(g.studied), 2)
        g.hire_km_analyst()
        g.study()
        self.assertEqual(len(set(g.studied)), 4)
        self.assertIn("Keller + Müller's data analyst", g.log[-1])

    def test_km_analyst(self):
        g = Game(1)
        g.cash = 10**7
        self.assertRaises(Refused, g.hire_km_analyst)
        g.forwarder = "km"
        g.hire_km_analyst()
        self.assertEqual(g.cash, 10**7 - 12_000)
        self.assertRaises(Refused, g.hire_km_analyst)
        g.hire_forwarder("gsb")
        self.assertTrue(g.analyst and not g.km_analyst)

    # ---- what each run unlocks
    def test_milestones_only_count_in_the_next_run(self):
        g = Game(1, ())
        g.received = 3
        self.assertIn("MILESTONE: Receive 3 shipments", " ".join(g.advance()))
        self.assertIn("china", g.earned)
        self.assertFalse(g.available("china"))
        self.assertNotIn("MILESTONE: Receive 3", " ".join(g.advance()))      # only once
        self.assertTrue(Game(1, g.earned).available("china"))
        self.assertNotIn("china", Game(1, g.earned).earned)

    def test_every_milestone_can_be_reached(self):
        g = Game(1, ())
        g.received, g.traded, g.total_sales, g.cash, g.radar = 20, 300_000, 3_000_000, 600_000, 3
        g.week, g.omega_weeks, g.raids, g.room = 90, 26, 1, True
        g.licenses, g.feats = set(list(g.products)[:4]), {"cheated", "threw away"}
        for s in g.stock.values():
            s.weeks_sold = 20
        g.delivered_by = {k: 20 for k in SUPPLIERS}
        g.shipments = [None] * 4
        g.earn()
        self.assertEqual(set(g.earned), set(UNLOCKS))
        self.assertTrue(all(g.title(k) for k in UNLOCKS))
        self.assertFalse(any(m.now(Game(1, ())) >= m.goal for m in UNLOCKS.values()))

    def test_locked_suppliers_never_leave_a_product_without_one(self):
        g = Game(1, [k for k, m in UNLOCKS.items() if m.kind != "supplier"])
        for key, p in g.products.items():
            for country in p.fob:
                self.assertTrue(g.suppliers(country, key), (country, key))
        g = Game(1, ())
        self.assertNotIn("ohmbrook", g.suppliers("us", "quad"))
        with self.assertRaises(Refused):
            g.order("us", "quad", 200, supplier="ohmbrook")
        g = Game(1, ["ohmbrook"])
        g.roster["ohmbrook*"], g.closed["ohmbrook"] = g.roster["ohmbrook"], None
        self.assertIn("ohmbrook*", g.suppliers("us", "quad"))

    def test_locked_services(self):
        g = Game(1, ["omega"])
        g.cash = 10**7
        for act in (lambda: g.buy_dollars(100), lambda: g.hire_forwarder("km")):
            self.assertRaisesRegex(Refused, "Still locked", act)
        g.hire_forwarder("omega")
        self.assertRaisesRegex(Refused, "Still locked", g.hire_omega_analyst)
        self.assertRaisesRegex(Refused, "Still locked", g.hire_supply_analyst)
        g.advance()
        self.assertEqual(g.omega_weeks, 1)

    def test_locked_products_dont_count_in_the_category(self):
        g = Game(1, ())
        g.stock["quad"].sold, g.stock["quad"].market = [50], [100]
        g.stock["car"].sold, g.stock["car"].market = [50], [100]
        self.assertAlmostEqual(g.category_share("vehicles"), .5)
        self.assertLess(Game(1).weight("quad")[0][1], g.weight("quad")[0][1])

    def test_giving_up_ends_the_run_with_its_milestones(self):
        g = Game(1, ())
        g.received = 3
        g.give_up()
        self.assertEqual((g.over, g.earned), ("quit", ["china"]))
        self.assertRaises(Refused, g.give_up)

    # ---- prohibited products that a president allows for some weeks
    def elections(self, seed=1, unlocked=tuple(UNLOCKS)):
        g = Game(seed, unlocked)
        g.week, g.cash = 73, 10**7
        g.advance()
        return g

    def test_presidents_allow_prohibited_products(self):
        counts = set()
        for seed in range(40):
            g = self.elections(seed)
            counts.add(len(g.legal_until))
            self.assertEqual(set(g.legal_until.values()), {74 + 8 + 8})
            for k in g.grey_zone:
                self.assertEqual(g.products[k].prohibited, k not in g.legal_until)
        self.assertEqual(counts, {1, 2, 3, 4})
        self.assertFalse(self.elections(1, ()).legal_until)          # not before you unlock them
        while g.week < 89:
            g.advance()
        self.assertTrue(g.legal_until)
        self.assertIn("PROHIBITED AGAIN", " ".join(g.advance()))
        self.assertTrue(all(g.products[k].prohibited for k in g.grey_zone))
        self.assertFalse(g.legal_until)

    def test_legal_ones_are_normal_products(self):
        g = self.elections()
        key = next(iter(g.legal_until))
        g.hire_forwarder("tradexperts")
        country = next(iter(g.products[key].fob))
        g.order(country, key, 100, mode="air")
        self.assertRaises(Refused, g.order, country, key, 100, trick="disguise")
        self.assertRaises(Refused, g.request_license, key)
        self.assertIsNone(g.best_source(key))        # the analyst doesn't risk it

    def test_the_police_only_counts_what_was_sold_prohibited(self):
        g = self.elections()
        key = next(iter(g.legal_until))
        st = g.stock[key]
        st.sold, st.market = [50] * 8, [100] * 8
        self.assertEqual(g.smuggled_share(), 0)
        g.week = g.legal_until[key]
        g.ban_again()
        st.sold[-1] = 0                              # the first week after the ban
        self.assertEqual(g.smuggled_share(), 0)
        g.week += 1
        st.sold = [50] * 8
        self.assertAlmostEqual(g.smuggled_share(), .5 * 2 / 8)

    def test_what_arrives_after_the_ban_is_seized(self):
        g = self.elections()
        key = next(iter(g.legal_until))
        g.week = g.legal_until[key] - 1
        s = g.order(next(iter(g.products[key].fob)), key, 100, mode="air")
        for _ in range(3):
            g.advance()
        self.assertNotIn(s, g.shipments)
        self.assertEqual(g.stock[key].qty, 0)

    # ---- warehouse
    def test_what_doesnt_fit_waits_at_the_port_and_pays(self):
        g = Game(1)
        self.assertEqual(set(VOLUME), set(g.products))
        self.assertEqual(g.store("quad", 1_500, 100), 500)           # 60 cubic meters are 1,000 tires
        self.assertEqual((g.stock["quad"].qty, g.stock["quad"].cost, g.port[0]["qty"]), (1_000, 100, 500))
        cash = g.cash
        g.stock["quad"].qty -= 200
        g.move_in()
        self.assertEqual((g.stock["quad"].qty, g.port[0]["qty"]), (1_000, 300))
        self.assertAlmostEqual(g.cash, cash - 300 * 100 * .02)
        g.cash = 100_000
        g.buy_warehouse()
        self.assertEqual((g.cash, g.port, g.stock["quad"].qty), (40_000, [], 1_300))
        self.assertRaises(Refused, g.buy_warehouse)          # not enough cash
        g.cash = 10**7
        g.buy_warehouse()
        g.buy_warehouse()
        self.assertEqual(g.capacity(), 4_000)
        self.assertRaises(Refused, g.buy_warehouse)          # there are only 4
        self.assertEqual(sorted(x[1] for x in WAREHOUSES), [x[1] for x in WAREHOUSES])

    def test_a_delivery_without_space(self):
        g = Game(1)
        g.rng.random = lambda: .5
        g.store("car", 750, 10)
        g.cash = 10**7
        s = g.order("us", "quad", 100, mode="air")
        while s in g.shipments:
            events = g.advance()
        self.assertIn("NO SPACE", " ".join(events))

    def test_km_warehouse(self):
        g = Game(1)
        self.assertRaises(Refused, g.rent_km_space)          # only for their clients
        g.forwarder = "km"
        g.rent_km_space()
        self.assertEqual((g.cash, g.capacity()), (148_500, 1_560))
        self.assertEqual(g.store("quad", 2_000, 10), 0)
        self.assertRaises(Refused, g.leave_km_space)         # it isn't empty
        g.analyst = g.km_analyst = True
        self.assertRaises(Refused, g.hire_forwarder, "gsb")
        self.assertEqual((g.forwarder, g.km_analyst), ("km", True))      # nothing changed
        g.stock["quad"].qty = 900
        g.hire_forwarder("gsb")
        self.assertEqual(g.capacity(), 60)

    def test_perishables_expire_at_the_port_too(self):
        g = Game(1)
        g.store("drink", 5_000, 1, expires=3)
        self.assertEqual((g.stock["drink"].batches, g.port[0]["qty"]), ([[3, 4_000]], 1_000))
        g.week = 3
        g.expire()
        self.assertEqual((g.stock["drink"].qty, g.port), (0, []))

    # ---- how hard it is to sell
    def test_who_sells_takes_the_difficulty_away(self):
        g = Game(1)
        self.assertEqual({SELLING.get(k, "easy") for k in g.products if k not in g.grey_zone}, set(DIFFICULTY))
        hard = lambda: round(g.difficulty("emoto"), 3)
        self.assertEqual((hard(), g.difficulty("car"), g.difficulty("quad"), g.difficulty("ecig")), (1, .25, 0, 0))
        g.team = "intersales"
        self.assertEqual(hard(), .225)
        g.team = "manager"
        self.assertEqual(hard(), .225)               # alone, without a team
        g.salesmen = 5
        self.assertEqual(hard(), 0)

    def test_hard_products_sell_less(self):
        def sold(team, salesmen=0):
            total = 0
            for seed in range(15):
                g = Game(seed)
                power = g.sales()
                g.sales, g.team, g.salesmen = (lambda: power), team, salesmen        # only the difficulty changes
                g.stock["solar"].qty = 10**6
                g.sell()
                total += g.stock["solar"].sold[-1]
            return total
        self.assertLess(sold("partner"), sold("intersales"))
        self.assertLess(sold("intersales"), sold("manager", 5))

    def test_every_legal_product_has_seasons(self):
        g = Game(1)
        for k, p in g.products.items():
            self.assertEqual(bool(p.season), k not in g.grey_zone, k)
            if p.season:
                self.assertGreater(max(abs(x - 1) for x in p.season), .34, k)
                self.assertAlmostEqual(sum(p.season) / 12, 1, delta=.04, msg=k)
                self.assertTrue(g.best_months(k), k)

    def test_the_partner_cant_sell_hard_products_and_the_analyst_notices(self):
        g = Game(1)
        g.stock["solar"].qty = 500
        for _ in range(10):
            g.sell()
        self.assertEqual((g.stock["solar"].qty, sum(g.stock["solar"].sold)), (500, 0))
        self.assertNotIn("DATA ANALYST", " ".join(g.log))        # nobody sees it without an analyst
        g.analyst = True
        g.sell()
        g.sell()
        self.assertEqual(sum("CAN'T SELL Solar panels" in e for e in g.log), 1)
        g.team = "intersales"
        for _ in range(5):
            g.sell()
        self.assertLess(g.stock["solar"].qty, 500)
        self.assertEqual(g.noticed, set())

    def test_a_bigger_share_sells_easier(self):
        g = Game(1)
        g.team = "intersales"
        before = g.difficulty("car"), g.appeal("car"), g.appeal("quad")
        for k in ("car", "quad", "ecig"):
            g.stock[k].sold, g.stock[k].market = [20], [100]
        self.assertAlmostEqual(g.difficulty("car"), before[0] / 2)
        self.assertGreater(g.appeal("car"), before[1])
        self.assertAlmostEqual(g.appeal("quad"), 1.125)
        self.assertEqual(g.appeal("ecig"), 1)
        g.stock["car"].sold = [90]
        self.assertEqual((g.difficulty("car"), g.appeal("car")), (0, 1.25))
        g.team, g.stock["solar"].sold, g.stock["solar"].market = "partner", [90], [100]
        self.assertEqual(g.appeal("solar"), 0)

    def test_consolidation_is_unlocked_by_a_run(self):
        g = Game(1, ())
        orders = [dict(country="us", key="quad", qty=60), dict(country="us", key="quad", qty=60)]
        with self.assertRaisesRegex(Refused, "locked"):
            g.consolidate(orders)
        g.shipments = [None] * 4
        g.earn()
        self.assertIn("consolidation", g.earned)
        Game(1, ["consolidation"]).consolidate(orders)

    # ---- calendar and companies
    def test_weeks_go_from_1_to_52(self):
        g = Game(1)
        self.assertEqual((g.when(0), g.when(51), g.when(52)), ("week 1", "week 52", "week 1 of year 2"))
        g.week = 60
        self.assertEqual((g.when(52), g.when(103), g.when(51), g.when(104)), ("week 1", "week 52", "week 52 of year 1", "week 1 of year 3"))
        self.assertIn("week 39 of year 2", UNLOCKS["km"].how)

    def test_every_company_has_a_logo_and_every_contract_a_person(self):
        web = Path(__file__).with_name("web") / "src" / "lib"
        logos = re.findall(r"^  '([^']+)': \['", (web / "logos.ts").read_text(), re.M)
        people = dict(re.findall(r"'([^']+)': \{ who: '(\w+)'", (web / "people.ts").read_text()))
        signs = {*BIG.values(), *(c[0] for c in CLIENTS)}
        names = [*(s.name for s in SUPPLIERS.values()), *(n for c in NEW_NAMES.values() for n in c), *signs, *BUYERS.values()]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(sorted(logos), sorted(names))
        self.assertEqual(set(people), signs)
        self.assertEqual(len(set(people.values())), len(signs))
        self.assertEqual(set(BIG), {k for k, p in Game(1).products.items() if p.big})
        self.assertEqual(set(BUYERS), set(CATEGORIES))

    def test_the_buyer_has_a_name(self):
        g = Game(1)
        g.analyst, g.week, g.revenue = True, 60, [2_000_000] * 52
        g.category_share = lambda c: .5 if c == "drinks" else 0
        g.multinational()
        self.assertEqual(g.buyer, BUYERS["drinks"])
        self.assertIn(f"{g.buyer} offers", g.log[-1])
        g.answer_offer(False)
        self.assertIn(f"{g.buyer} starts dumping", " ".join(g.log))

    def test_a_customer_who_left_is_remembered_for_some_weeks(self):
        g = Game(1)
        g.accounts["quad"] = Account("quad", BIG["quad"], 10, 300, 0)
        g.lose_account("quad", "gave up")
        self.assertEqual((g.goodbyes[0]["name"], g.accounts), (BIG["quad"], {}))

    # ---- suppliers of each run, and prices
    def test_every_run_has_other_suppliers(self):
        starts = set()
        for seed in range(40):
            for unlocked in (tuple(UNLOCKS), ()):
                g = game.Game(seed, unlocked)
                pool = g.pool()
                self.assertTrue(g.missing)
                self.assertLessEqual(len(g.missing), .5 * len(pool))
                for k in g.products:
                    self.assertTrue(not g.available(k) or any(g.suppliers(c, k) for c in g.products[k].fob if g.available(c)), k)
                for c in game.COUNTRIES:
                    self.assertTrue(not g.available(c) or any(g.trading(k) for k in pool if g.roster[k].country == c), c)
                if unlocked:
                    starts.add(frozenset(g.missing))
        self.assertGreater(len(starts), 35)
        with self.assertRaisesRegex(Refused, "isn't in the market yet"):
            s = next(iter(g.missing))
            g.order(g.roster[s].country, g.roster[s].sells[0], 5000, supplier=s)

    def test_new_suppliers_come_every_3_months_but_never_all(self):
        came = 0
        for seed in range(30):
            g = game.Game(seed, tuple(UNLOCKS))
            for g.week in range(1, 300):
                before = set(g.missing)
                g.newcomers()
                arrived = before - g.missing
                came += len(arrived)
                self.assertTrue(not arrived or g.week % 13 == 0 and len(arrived) <= 3)
            self.assertTrue(g.missing)
        self.assertGreater(came, 30 * 5)

    def test_supplier_prices_change_when_each_country_does(self):
        weeks = dict(us=26, china=26, dubai=26, japan=26, germany=13, france=13, mexico=52, canada=None, argentina=None)
        g, up, down = Game(3), 0, 0
        for g.week in range(1, 521):
            before = {(k, x): g.level(k, x) for k, s in g.roster.items() for x in s.sells}
            g.reprice()
            for (k, x), old in before.items():
                new, every = g.level(k, x), weeks[g.roster[k].country]
                if new != old:
                    self.assertTrue(every and g.week % every == 0, (k, g.week))
                    low, high = g.price_range(x)
                    self.assertTrue(low <= new <= high)
                    up, down = up + (new > old), down + (new < old)
        self.assertTrue(.5 < up / down < 2, (up, down))
        self.assertEqual({c for (k, _) in g.prices for c in [g.roster[k].country]}, {c for c, w in weeks.items() if w})

    def test_price_news_are_only_about_what_you_trade(self):
        g = Game(1)
        g.week = 26
        g.reprice()
        self.assertEqual(g.log, [])
        g.stock["quad"].qty = 5
        for g.week in range(52, 520, 26):
            g.reprice()
        self.assertTrue(g.log)
        self.assertTrue(all(e.startswith("SUPPLIER PRICES CHANGED: Quad bike tires from") and "Notebooks" not in e for e in g.log))

    def test_unreliable_suppliers_are_cheaper_and_later(self):
        for a in SUPPLIERS.values():
            for b in SUPPLIERS.values():
                if a.country == b.country and set(a.sells) & set(b.sells) and a.late > b.late + .05:
                    self.assertLess(a.price, b.price, (a.name, b.name))

    def test_a_high_price_makes_it_harder_to_sell(self):
        g = Game(1)
        usual = g.products["quad"].price
        def extra(x):
            g.set_price("quad", usual * x)
            return round(g.overpriced("quad"), 3)
        g.team, g.manager_salary, g.salesmen = "manager", 20_000, 10
        self.assertEqual([extra(x) for x in (.5, 1, 2, 2.5, 3, 9)], [0, 0, 0, .5, 1, 1])
        g.team = "partner"
        self.assertEqual([extra(x) for x in (1, 1.5, 2)], [0, .5, 1])

        def sold(x):
            total = 0
            for seed in range(30):
                g = Game(seed)
                g.team, g.manager_salary, g.salesmen, g.analyst = "manager", 20_000, 10, True
                g.stock["quad"].qty, g.stock["quad"].reach = 10**6, 1
                g.set_price("quad", usual * x)
                g.sell()
                total += g.stock["quad"].sold[-1]
            return total
        units = [sold(x) for x in (.7, 1, 1.5, 2, 2.5, 3)]
        self.assertEqual(units, sorted(units, reverse=True))
        self.assertEqual(units[-1], 0)
        self.assertGreater(units[-2], 0)


if __name__ == "__main__":
    unittest.main()
