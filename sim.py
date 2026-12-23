"""Simulated players, to check the balance. Usage: python3 sim.py [runs]"""
import os
import statistics
import sys
from multiprocessing import Pool
from game import COMPETITORS, GROUP_MAX, UNLOCKS, VOLUME, WAREHOUSES, Game, Refused

SERVICE_CASH = 5             # shipments of a client that the simulated players want to be able to pay before signing
ENDINGS = ("sold", "bankrupt", "closed", "arrested", "retired")
LINE = ("quad", "notebook", "drink", "kit", "emoto", "car")
GREY = ("ecig", "pouch", "motor", "expired", "pesticide", "hair")
NEW = ("wine", "brake", "ceramic", "toy", "bearing", "solar", "finewine", "perfume", "precision", "oud", "tequila", "fries", "lentil",
       "dates")


def play(seed, products=LINE, tricks=None, forwarder="gsb", insured=True, team="manager",
         accept=True, weeks=10**6, sell_bad=False, big=True, unlocked=tuple(UNLOCKS), auto=None, group=False, careful=True, service=False, cap=None, markup=None):
    """Buys the products in order of preference and expands to the next ones as money allows.
    auto: Omega's analyst reorders what already sells. "rest" gives them time off, "push" never does.
    careful: stops importing what no longer has a margin.
    service: coordinates the shipments of every company that asks.
    markup: selling price of the sales manager compared to the market. Without it, a bit below.
    cap: stops selling prohibited products above this added market share.
    group: consolidates the orders of the week that come from the same country."""
    g = Game(seed, unlocked)
    tricks = tricks or {}
    best_share = best_year = 0

    def attempt(action, *args):
        try:
            action(*args)
        except Refused:
            pass

    while not g.over and g.week < weeks:
        if g.offer is not None:
            g.answer_offer(accept)
            continue
        if g.forwarder != forwarder and g.available(forwarder):
            g.hire_forwarder(forwarder)
        if g.forwarder == "omega" and g.cash > 250_000:
            attempt(g.hire_omega_analyst)
            attempt(g.hire_supply_analyst)
        if "kit" in products and g.radar and g.cash > 300_000 and not g.room:
            g.buy_room()
        if g.broken is not None and g.repair_due is None:
            attempt(g.call_repair)
        while g.oxidized:
            g.decide_oxidized(sell_bad)
        if g.team == "partner" and team != "partner" and g.cash > 250_000:
            g.hire_intersales()
        if team in ("manager", "bad manager") and g.team != "manager" and g.cash > 800_000:
            g.hire_manager(20_000 if team == "manager" else 5_000, 10)
        if g.team == "manager" and g.salesmen < 10 and g.cash > 100_000:
            g.set_salesmen(10)

        for key, a in list(g.proposals.items()):
            if big and a.price > g.stock[key].cost * 1.1:
                g.sign_customer(key)
        for key, a in list(g.accounts.items()):
            if a.asking:
                g.answer_discount(key, a.price * .95 > g.stock[key].cost * 1.15)

        attempt(g.accept_credit)
        for c in g.clients:
            if c.answer and g.week >= g.frozen:
                if not service:
                    g.refuse_client(c.name)
                elif g.cash - g.committed() > SERVICE_CASH * g.client_cost(c)[1] and g.client_price(c) * (1 + c.margin) > g.client_cost(c)[1]:
                    g.accept_client(c.name)      # enough money for what is always on the way
        attempt(g.inform)

        full = g.stored() + g.waiting() > .6 * g.capacity()
        if full and g.forwarder == "km" and not g.km_space:
            attempt(g.rent_km_space)
        elif full and g.warehouse < len(WAREHOUSES) - 1 and g.cash - g.committed() > 1.6 * WAREHOUSES[g.warehouse + 1][2]:
            g.buy_warehouse()
        space = g.capacity() - g.stored() - g.waiting()
        budget = g.cash - 25_000 - g.committed()
        week_orders = []
        for key in products:
            p, st = g.products[key], g.stock[key]
            g.set_price(key, g.market_price(key) * (markup if markup and g.team == "manager" else .88 if st.reach > 1.4 else .97))
            trick = tricks.get(key, "disguise" if p.prohibited else "none")
            if p.prohibited and cap and g.smuggled_share() > cap:
                g.set_price(key, g.market_price(key) * 5)
            countries = [c for c in p.fob if g.available(c) and g.suppliers(c, key)]
            if g.takeover or not g.available(key) or not countries or (p.cold and not g.room):
                continue
            if trick == "code" and any(s.product == key and s.state == "held" for s in g.shipments):
                attempt(g.request_license, key)      # got caught, it's the only way to release it
            if p.license and key not in g.licenses and trick != "code":
                if key not in g.pending_licenses and budget > 40_000:
                    g.request_license(key)
                    budget -= 6_000
                continue
            if auto and g.present() and st.history:
                continue             # the analyst takes care of it
            if g.cant_sell(key):
                continue             # it would only fill the warehouse
            country = min(countries, key=lambda c: g.quote(c, key, 1000, g.usual_mode(c), "fob", insured, trick)["unit"])
            if careful and g.doomed(key, g.travel_weeks(country, g.usual_mode(country)) + 1):
                continue             # the factory is cheaper
            fob = g.fob(country, key)
            power = g.sales()["power"] * g.appeal(key) * (1.6 if p.easy else min(st.reach * 1.2, 1.6))
            weekly = p.demand * power / (power + COMPETITORS)
            a = g.accounts.get(key)
            if a:                    # keep enough for the big customer
                weekly = a.qty + max(p.demand - a.qty, 0) * power / (power + COMPETITORS)
            cover = 11 if p.shelf else 16
            coming = sum(s.qty for s in g.shipments if s.product == key)
            if st.qty + coming > weekly * cover * .75:
                continue
            if key in g.legal_until and g.week + g.travel_weeks(country, g.usual_mode(country)) + 1 >= g.legal_until[key]:
                continue             # it would arrive prohibited
            unit = g.quote(country, key, 1000, g.usual_mode(country), "fob", insured, trick)["unit"]
            if careful and unit > g.market_price(key) * .85:
                continue             # new taxes ate the margin
            qty = int(min(weekly * cover - st.qty - coming, budget / unit, g.radar_left() / fob,
                          space / VOLUME[key] + min(st.qty + coming, weekly * 5)))
            if qty * fob < 4000:
                continue
            space -= qty * VOLUME[key]
            q = g.quote(country, key, qty, g.usual_mode(country), "fob", insured, trick)
            if group and not p.shelf and g.usual_mode(country) == "sea":
                week_orders.append(dict(country=country, key=key, qty=qty, insured=insured, trick=trick))
                budget -= q["total"]
                continue
            try:
                g.order(country, key, qty, g.usual_mode(country), insured=insured, trick=trick)
            except Refused:
                continue
            budget -= q["total"]
        for country in dict.fromkeys(o["country"] for o in week_orders):
            these = [o for o in week_orders if o["country"] == country]
            for start in range(0, len(these), GROUP_MAX):
                part = these[start:start + GROUP_MAX]
                attempt(lambda: g.consolidate(part) if len(part) > 1 else g.order(**part[0]))
        if auto and g.present():
            if auto == "rest" and g.stress > .6:
                g.rest()
                g.advance()
            else:
                g.delegate()
        else:
            g.advance()
        best_share = max(best_share, max(map(g.category_share, g.weights)))
        best_year = max(best_year, g.year_sales())
    return g, best_share, best_year


CASES = {
    "honest, top manager": {},
    "honest, Intersales": dict(team="intersales"),
    "honest, partner only": dict(team="partner"),
    "honest, 5K manager": dict(team="bad manager"),
    "no big customers, manager": dict(big=False),
    "old and new products": dict(products=LINE + NEW),
    "only new products": dict(products=NEW),
    "same, ignores margins": dict(products=NEW, careful=False),
    "honest, Tradexperts": dict(forwarder="tradexperts"),
    "honest, Omega": dict(forwarder="omega"),
    "Omega, analyst orders": dict(forwarder="omega", auto="rest"),
    "same, never rests": dict(forwarder="omega", auto="push"),
    "coordinates shipments": dict(service=True),
    "Omega, coordinates": dict(forwarder="omega", service=True),
    "ignores the factory": dict(careful=False),
    "consolidates orders": dict(group=True, products=LINE + NEW),
    "honest, K+M": dict(forwarder="km"),
    "first run, nothing unlocked": dict(unlocked=(), products=LINE + NEW),
    "honest, no insurance": dict(insured=False),
    "refuses every offer": dict(accept=False),
    "sells oxidized units": dict(sell_bad=True),
    "undervalues everything": dict(tricks={k: "value" for k in LINE}),
    "car tires as quad tires": dict(products=("car",) + tuple(k for k in LINE if k != "car"), tricks={"car": "code"}),
    "never buys the cold room": dict(products=tuple(k for k in LINE if k != "kit")),
    "only vehicles and parts": dict(products=("quad", "brake", "car", "ceramic", "emoto", "bearing")),
    "vehicles, then drinks": dict(products=("quad", "brake", "car", "ceramic", "emoto", "bearing", "wine", "drink", "finewine", "tequila")),
    "manager, 150% of the price": dict(markup=1.5),
    "manager, 200% of the price": dict(markup=2),
    "only quad tires": dict(products=("quad",)),
    "quad tires, then test kits": dict(products=("quad", "kit")),
    "only e-cigarettes": dict(products=("ecig",)),
    "every prohibited product": dict(products=GREY),
    "smuggles below 18%": dict(products=GREY + LINE, cap=.13),
    "quad tires, then noodles": dict(products=("quad", "noodle")),
}


def job(args):
    seed, kw = args
    g, share, year = play(seed, **kw)
    return g.over, g.week, g.value() if g.over == "retired" else g.score, share, year


if __name__ == "__main__":
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    print(f"{'strategy':28}{'sold':>6}{'bankrupt':>10}{'closed':>8}{'arrested':>10}{'retired':>9}{'weeks':>7}{'median result':>16}"
          f"{'median share':>14}{'median best year':>18}")
    with Pool(max(1, min(8, (os.cpu_count() or 2) - 2))) as pool:
        for name, kw in CASES.items():
            over, weeks, money, share, year = zip(*pool.map(job, [(i, kw) for i in range(runs)], chunksize=10))
            med = statistics.median
            print(f"{name:28}"
                  + "".join(f"{over.count(e) / runs:>{w}.0%}" for e, w in zip(ENDINGS, (6, 10, 8, 10, 9))) +
                  f"{med(weeks):>7.0f}{med(money):>16,.0f}"
                  f"{med(share):>14.0%}{med(year):>18,.0f}", flush=True)
