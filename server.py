"""Intrade in the browser: python3 server.py [seed] [--port 8765] [--save file]
Shows the game of game.py to the interface in web/. The rules are all there, none here."""
import argparse
import copy
import json
import re
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from game import (ACCOUNT_START, ANALYST_SALARY, CARRIERS, CATEGORIES, CLIENT_MEMORY, CLIENT_WEEKS, CONTRACT_WEEKS, COUNTRIES, COURIER, COURIER_KG,
                  COURIER_LIMIT, COURIER_LITERS, COURIER_TAX, COURIER_WEEKS, DODGE_CAUGHT, ELECTION_LENGTH, FORWARDERS, GROUP_FREIGHT,
                  GROUP_MAX, GROUP_WEEKS, HOME, IOF, LAND_WEEKS, KM_ANALYST_SALARY, LICENSE_FEE, LICENSE_WEEKS, MAX_OFFERS, OMEGA_ANALYST_SALARY, RADAR,
                  RADAR_RULES, RAID_SHARES, REPAIR_COST, ROOM_ENERGY, ROOM_PRICE, SEA_WEEKS, SEASON_WEEKS, WIN_SHARE, SUPPLY_SALARY, TRICKS, UNLOCKS, USD_SPREAD,
                  BUYOUT, SUPPLIERS, DIFFICULTY, BUYERS, GOODBYE, NEW_BATCH, PRICE_REVIEW, PRICING, KM_RENT, KM_SPACE, PORT_FEE, SELLING, VOLUME, WAREHOUSES, Game, Refused)
import saves
from play import risk

DIST = Path(__file__).with_name("web") / "dist"
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml",
         ".woff2": "font/woff2", ".json": "application/json", ".png": "image/png"}
ABOUT = {"gsb": "Cheap at first, makes the most mistakes, doesn't follow the news.",
         "tradexperts": "Fewer mistakes, follows the news, refuses prohibited products.",
         "omega": "As few mistakes as Tradexperts, accepts any declaration and has analysts for hire. Doesn't follow the news.",
         "km": "No mistakes, follows the news, refuses any misdeclaration. Pays freight, taxes and storage for you and bills it all once "
               "a month. Has its own airplanes, so airfreight costs less than half. Expensive, 3 months minimum."}
SERVICES = {"consolidation": "Several orders from one country in a single shipment, with up to 35% less freight.",
            "wallet": "Buy dollars when they are cheap, and pay your suppliers with them later.",
            "omega": "A forwarder that accepts any declaration and makes few mistakes.",
            "omega_analysts": "A data analyst with forecasts, and a supply chain analyst who orders for you.",
            "km": "A forwarder that never makes mistakes, pays first and bills you later."}
UPSET_WEEKS = 8              # how long a client stays angry about a problem
LINES = {                    # what the people of the companies say
    "hello": ("We heard that you know your way around customs. Shall we work together?", "Our last forwarder left us waiting. We hope you are different.",
              "We need somebody we can trust with our cargo."),
    "joy": ("It arrived in perfect order. You made my week!", "Everybody here is talking about you. Thank you!", "Ha! On time again. I won a bet because of you."),
    "good": ("All good on our side. Keep it up!", "It's nice to work with people who do what they say.", "No complaints, and I always have some."),
    "waiting": ("Where is our shipment? Nobody tells us anything.", "Hello? We are still waiting for news.", "My boss asks about it every hour. What do I say?"),
    "careful": ("We haven't forgotten what happened. One more like that and we are done.", "We are watching every shipment now.", "Let's say that you are on probation."),
    "upset": ("This is unacceptable! Do you know what this cost us?", "I had to explain THIS to my boss. Me!", "I'm trying to stay calm. It isn't working!"),
    "gone": ("Lose this number. We will never hire you again.", "You had two chances. Goodbye!", "I tell everybody about you. Nothing nice."),
    "offer": ("We like your product. We would take it every week, if the price is right.", "Let's sign something long. I hate looking for suppliers.",
              "Our customers keep asking for this. Can you deliver every week?"),
    "soon": ("The shelves are ready. We are waiting for the first delivery!", "It's signed! Don't make me regret it.", "Counting the weeks. See you soon!"),
    "discount": ("We buy a lot from you. A small discount would be fair, don't you think?", "Your competitors call me every day, you know?", "5% off, and I stop bothering you."),
    "short": ("Boxes were missing again. Is everything all right there?", "We had to tell some customers to come back later.", "I ordered more than that, didn't I?"),
    "failed": ("Our shelves are EMPTY because of you!", "Every week less! Is this a joke?", "One more week like this, and we buy from somebody else!"),
    "left": ("We are done here. Don't call us.", "It could have been so good. Goodbye!", "We found somebody better. It wasn't hard."),
}
# the game's messages name the commands of the terminal, which don't exist here
KM_FORECAST = 12             # weeks ahead that Keller + Müller's analyst sees
COMMANDS = re.compile(r" \((?:consolidate|release|inform|forwarder|contracts|customers|repair|oxidized)\)")
BAD = ("bankrupt", "lost", "LOST", "robbed", "damaged", "CONFISCATED", "FINED", "fined", "BROKE", "QUIT", "PROHIBITED AGAIN", "NO SPACE", "CAN'T SELL", "POLICE", "RUMOR", "LAW CHANGED", "goes up",
       "delayed", "shipped late", "stopped at the border", "is held", "red channel", "GREY", "grey channel", "OUT OF BUSINESS", "thrown away",
       "arrived bad", "FACTORY", "harder", "new taxes", "found", "dumping", "tired of waiting", "unusable", "defect", "oxidized")
GOOD = ("MILESTONE", "LEGAL FOR NOW", "MARKET STUDY", "UNLOCKED", "UPGRADED", "approved", "arrived", "delivered", "green channel", "BIG CUSTOMER:", "offers", "insurance paid", "goes down", "no longer need",
        "easier", "fixed", "SENIOR", "CREDIT", "NEW SUPPLIER", "back in business", "ended", "is free again", "in stock")


def mood(text):
    return "bad" if any(w in text for w in BAD) else "good" if any(w in text for w in GOOD) else "info"


TEAMS = {"partner": "your partner", "intersales": "Intersales", "manager": "a sales manager"}


def finite(x):
    return None if x == float("inf") else x


# ---- what the player can see

def selling_level(g, key):
    """A high price moves the product up to the next levels of difficulty."""
    levels, extra = ("water", "easy", "medium", "hard"), g.overpriced(key)
    own = levels.index("water" if g.products[key].easy else SELLING.get(key, "easy"))
    return levels[min(3, own + (extra > 0) + (extra > .4))]


def product_view(g, key):
    p, s = g.products[key], g.stock[key]
    known = g.knows_season(key)
    month = max(range(12), key=lambda m: p.season[m]) if p.season and known else None
    out = dict(
        key=key, name=p.name, cold=p.cold, shelf=p.shelf, needsLicense=p.license, prohibited=p.prohibited, market=g.market_price(key),
        courierMax=g.courier_max(key) if key in COURIER else None,
        bestMonth=month + 1 if month is not None and p.season[month] > 1.15 else None,
        season=dict(weeks=min(s.weeks_sold, SEASON_WEEKS), need=SEASON_WEEKS, months=list(p.season or (1,) * 12) if known and g.analyst else None),
        origins={c: g.fob(c, key) if g.available(c) and g.suppliers(c, key) else None for c in p.fob},
        qty=s.qty, cost=s.cost, price=s.price, sold=s.sold[-1] if s.sold else 0, trust=s.trust,
        sellBy=s.batches[0][0] if s.batches else None,
        mine=bool(s.qty or any(x["key"] == key for x in g.port) or any(s.sold) or any(x.product == key for x in g.shipments) or key in g.accounts or key in g.proposals),
        license=("prohibited" if p.prohibited else f"suspended until {g.when(g.suspended[key])}" if key in g.suspended and p.license
                 else "not needed" if not p.license else "ok" if key in g.licenses
                 else f"arrives {g.when(g.pending_licenses[key])}" if key in g.pending_licenses else "missing"),
        factory=dict(opens=g.plant["opens"], open=g.doomed(key), price=g.plant["price"] if g.doomed(key) else None,
                     taken=g.plant["taken"]) if g.plant and g.plant["key"] == key else None,
        usual=p.price, extra=g.overpriced(key), range={c: [p.fob[c] * x for x in g.price_range(key)] for c in p.fob if c in PRICE_REVIEW},
        difficulty=dict(level=selling_level(g, key), now=None if g.cant_sell(key) and not g.analyst else g.difficulty(key), blocked=g.analyst and g.cant_sell(key), base=0 if p.easy else DIFFICULTY[SELLING.get(key, "easy")]),
        volume=VOLUME[key], port=sum(x["qty"] for x in g.port if x["key"] == key), legalUntil=g.legal_until.get(key), declarations=declarations(g, key))
    if g.analyst:
        half = len(s.market) // 2
        old, new = sum(s.market[:half]), sum(s.market[-half:]) if half else 0
        out.update(demand=p.demand, trend=new / old - 1 if old else None)
    if g.km_analyst:                 # only they know the share of each product. The one that counts is of the category
        out.update(share=g.share(key), forecast=g.forecast(key, KM_FORECAST))
    elif g.omega_analyst:
        out["forecast"] = g.forecast(key)
    return out


def declarations(g, key):
    p = g.products[key]
    if p.prohibited:
        return [dict(key="disguise", label=f"Lie: declare as {p.fake_name}", note="More chance of yellow and red channel."),
                dict(key="none", label="Tell the truth", note="Automatic grey channel: you lose the whole shipment.")]
    out = [dict(key="none", label=TRICKS["none"], note="")]
    if g.forwarder != "km":          # they refuse the other options
        dodge = p.license and not g.licensed(key)
        out += [dict(key="code", label=f"Wrong HS code: declare as {p.fake_name}",
                     note=f"It needs no license. {DODGE_CAUGHT:.0%} chance of getting caught: a small fine, and it gets stuck until you have the "
                          "license." if dodge else "Lower taxes. If customs finds out, you are fined."),
                dict(key="value", label=TRICKS["value"], note="Uses less of your RADAR limit and pays less taxes. The low price attracts attention."),
                dict(key="quantity", label=TRICKS["quantity"], note="Uses less of your RADAR limit and pays less taxes. Usually only found when they open it.")]
    return out


def supplier_view(g, id):
    s = g.roster[id]
    return dict(id=id, name=s.name, country=s.country, deposit=s.deposit, minimum=s.minimum, delays=risk(g.lateness(id)), defects=risk(s.defect),
                loyalty=g.loyalty(id), prices={k: g.fob(s.country, k, id) for k in s.sells if g.available(k)},
                moves={k: g.moves[id, k] for k in s.sells if round(g.moves.get((id, k), 0), 2)})


def shipment_view(g, s):
    return dict(id=s.id, product=s.product, name=g.products[s.product].name, qty=s.qty, country=s.country, mode=s.mode, state=s.state,
                supplier=g.roster[s.supplier].name, carrier=CARRIERS[s.forwarder]["name"], ordered=s.ordered, arrives=s.arrives,
                release=s.release, due=s.due, deadline=s.deadline, insured=s.insured, group=s.group.id if s.group else None)


def dashboard_view(g):
    polls = g.polls()
    rows = []
    for c, side in g.side.items():
        taxes = sorted(g.taxes_of[c].items(), key=lambda x: -x[1])
        rows.append(dict(key=c, name="Your country" if c == HOME else COUNTRIES[c], side=side, tense=g.tense(c), right=polls.get(c),
                         taxes=[dict(name=g.products[k].name, rate=x) for k, x in taxes]))
    return dict(governments=rows, noElections=[v for k, v in COUNTRIES.items() if k not in g.side],
                closed=[dict(name=g.roster[k].name, until=w) for k, w in g.closed.items() if w],
                laws=[dict(name=g.products[k].name, rate=x, until=w) for w, k, x in sorted(g.tariffs)])


def sales_view(g):
    """Everything sold in the last year, week by week."""
    return [dict(key=k, name=g.products[k].name, weeks=[dict(zip(("week", "units", "value", "market", "left", "cost"), r)) for r in s.records])
            for k, s in g.stock.items() if any(r[1] for r in s.records)]


def talk(g):
    """What the data analyst says when you come in: the problems first. Only uses what the analyst already shows you."""
    bad, good, info, gone = [], [], [], []
    recent = {k: s.records[-4:] for k, s in g.stock.items() if any(r[1] for r in s.records)}
    stuck = [k for k, s in g.stock.items() if s.qty and g.cant_sell(k)]
    alert = [dict(mood="bad", key=stuck[0], text=f"Our partner can't sell {some([g.products[k].name for k in stuck], 3)}. They only take space in the warehouse. "
                  "We need Intersales or a sales manager for them.")] if stuck else []
    if not recent:
        return alert or [dict(mood="info", key=None, text="Hello, boss! I have nothing to analyze yet. Bring something to sell, and I'll show you the numbers.")]
    total = {k: sum(r[2] for r in g.stock[k].records[-12:]) for k in recent}
    for k in sorted(recent, key=total.get, reverse=True):
        s, name = g.stock[k], g.products[k].name
        say = lambda where, text, key=k: where.append(dict(mood="bad" if where is bad else "good" if where is good else "info", key=key, text=text))
        coming = [x for x in g.shipments if x.product == k]
        pace = sum(r[1] for r in recent[k]) / len(recent[k])
        if g.doomed(k):
            say(bad, f"The new factory is taking our {name} customers. I would sell what is left and stop importing them.")
            continue
        if g.cant_sell(k):
            continue
        if not s.qty and total[k]:
            first = min((x.arrives for x in coming if x.state == "transit"), default=None)
            if first is not None:
                say(bad, f"We have no {name} left, and the next ones only arrive on {g.when(first)}. Our customers are buying from the others.")
            elif coming:
                say(bad, f"We have no {name} left. The next ones are not on the way to us yet.")
            else:
                gone.append(k)
        elif s.qty and pace:
            cover = s.qty / pace
            lead = min((g.travel_weeks(c, g.usual_mode(c)) for c in g.products[k].fob if g.available(c) and g.suppliers(c, k)), default=None)
            if s.price < s.cost:
                say(bad, f"We sell {name} for less than they cost us. Each unit loses {s.cost - s.price:,.0f} LC.")
            if lead is not None and cover < lead + 1 and not coming:
                say(bad, f"The {name} last about {max(1, round(cover))} more weeks, and a new order takes at least {lead}. It's time to buy.")
            elif cover > 26:
                say(info, f"At this pace we have {name} for {cover:,.0f} weeks. That is money standing still in the warehouse.")
        ratio = s.price / g.market_price(k)
        extra = g.overpriced(k)
        if s.qty and extra >= 1:
            say(bad, f"NOBODY buys {name} at {s.price / g.products[k].price:.0%} of the usual price. Lower it, or they stay in the warehouse forever.")
        elif s.qty and extra:
            say(bad if extra > .3 else info, f"Our price makes {name} harder to sell: {s.price / g.products[k].price:.0%} of the usual one. For {TEAMS[g.team]}, it gets harder above {PRICING[g.team][0]:.0%}.")
        elif s.qty and ratio > 1.05:
            say(info, f"Our {name} cost {ratio - 1:.0%} more than the market price. Some customers go to the others because of it.")
        elif s.qty and ratio < .9:
            say(info, f"We sell {name} {1 - ratio:.0%} below the market. There is room for a better price.")
        records = s.records
        if len(records) >= 8:
            before, now = sum(r[1] for r in records[-8:-4]), sum(r[1] for r in records[-4:])
            if before and now and s.qty and abs(now / before - 1) >= .15:
                up = now > before
                say(good if up else bad, f"{name}: we sold {abs(now / before - 1):.0%} {'more' if up else 'less'} than in the 4 weeks before.")
        left = SEASON_WEEKS - s.weeks_sold
        if 0 < left <= 8:
            say(info, f"Sell {name} for {left} more week{'s' if left > 1 else ''}, and I'll know in which months they sell best.")
        elif left <= 0:
            ahead = g.season(k, g.week + 10) / g.season(k)
            if ahead > 1.15:
                say(good, f"In about 10 weeks the {name} season is {ahead - 1:.0%} stronger than now. Order early to have stock for it.")
            elif ahead < .85:
                say(info, f"The {name} season gets {1 - ahead:.0%} weaker in the next 10 weeks. Careful with big orders.")
    if gone:
        names = [g.products[k].name for k in gone[:3]] + ([f"{len(gone) - 3} more"] if len(gone) > 3 else [])
        names = " and ".join([", ".join(names[:-1]), names[-1]] if len(names) > 1 else names)
        bad.insert(0, dict(mood="bad", key=gone[0], text=f"Out of stock, and nothing is on the way: {names}. Every week without stock makes customers forget us."))
    share, lead = max((g.category_share(c), c) for c in CATEGORIES)
    if share >= .2:
        good.insert(0, dict(mood="good", key=None, text=f"We already have {share:.0%} of the {CATEGORIES[lead]} market! At {WIN_SHARE:.0%}, {BUYERS[lead]} could want to buy us."))
    elif share >= .03:
        info.append(dict(mood="info", key=None, text=f"Our best category is {CATEGORIES[lead]}, with {share:.0%}. More products of the same category would help, and some count much more than others."))
    everything = sum(total.values())
    top = max(total, key=total.get)
    if everything and len(total) > 1 and total[top] > .6 * everything:
        info.append(dict(mood="info", key=top, text=f"{g.products[top].name} make {total[top] / everything:.0%} of our sales. If something happens to them, we are in trouble."))
    lines = (alert + bad[:3] + good[:2] + info)[:5]
    return lines or [dict(mood="good", key=None, text="Everything is in order, boss. No surprises in the numbers this week.")]


def insights_view(g):
    if not g.present():
        return None
    return dict(
        advice=[{**{k: r[k] for k in ("key", "abc", "week", "stock", "coming", "safety", "point", "country", "supplier", "wait", "qty", "unit", "license", "doomed")},
                 "name": g.products[r["key"]].name, "supplierName": g.roster[r["supplier"]].name} for r in g.advice()],
        ideas=[dict(key=k, name=g.products[k].name, supplier=s, supplierName=g.roster[s].name, country=g.roster[s].country, unit=unit, margin=margin,
                    license=g.products[k].license and k not in g.licenses, perishable=bool(g.products[k].shelf))
               for k, s, unit, margin in g.opportunities()[:3]])


def needs(g):
    """What waits for a decision: [(section, text)]."""
    out = [("ships", f"Pay the tariff of shipment #{s.id} before {g.when(s.deadline)}, or lose it") for s in g.shipments if s.due]
    out += [("market", f"Decide about {x['qty']:,} oxidized {g.products[x['key']].name}") for x in g.oxidized]
    if g.broken is not None and g.repair_due is None:
        out.append(("company", "The refrigerated room is broken: call a technician"))
    out += [("ships", f"Consolidation #{x.id} is waiting for a late supplier") for x in g.groups if x.asked]
    if any(x.tell for x in g.cargos):
        out.append(("ships", "Clients are waiting for news about a delay"))
    out += [("contracts", f"{a.name} wants a contract, answer before {g.when(a.expires)}") for a in g.proposals.values()]
    out += [("contracts", f"{a.name} wants a 5% discount") for a in g.accounts.values() if a.asking]
    out += [("contracts", f"{c.name} wants you to coordinate its shipments, answer before {g.when(c.answer)}") for c in g.clients if c.answer]
    if g.credit == "offered":
        out.append(("company", "Keller + Müller offers to bill every 8 weeks"))
    return [dict(section=section, text=text) for section, text in out]


def how(key):
    return UNLOCKS[key].how if key in UNLOCKS else ""


def some(names, most):
    return ", ".join(names[:most]) + (f" and {len(names) - most} more" if len(names) > most else "")


def card_view(g, key):
    """A card of the collection: what it is, what has to be done to get it and how far this run got."""
    m, country = UNLOCKS[key], None
    if m.kind == "country":
        about = f"Sells {some([p.name.split(' (')[0].lower() for k, p in g.products.items() if key in p.fob and k not in g.grey_zone], 4)}."
    elif m.kind == "supplier":
        s = SUPPLIERS[key]
        country = s.country
        price = f"{abs(1 - s.price):.0%} {'cheaper' if s.price < 1 else 'more expensive'}" if s.price != 1 else "Normal prices"
        about = f"{COUNTRIES[country]}. {price}, {risk(s.late).lower()} risk of delays, {risk(s.defect).lower()} of defects" + (
            f", orders from USD {s.minimum:,}." if s.minimum else ".")
    elif key == "ecig":
        about = f"Quick money, until the police comes: {some([g.products[k].name.split(' (')[0].lower() for k in g.grey_zone], 2)}."
    elif m.kind == "product":
        p = g.products[key]
        about = f"From {', '.join(COUNTRIES[c] for c in p.fob)}. Sells for about {p.price:,.0f} LC."
    else:
        about = SERVICES[key]
    if m.kind == "supplier" and g.available(key) and key in g.missing:
        about += " Not in the market yet in this run."
    state = "open" if g.available(key) else "earned" if key in g.earned else "locked"
    return dict(key=key, kind=m.kind, name=g.title(key), about=about, how=m.how, state=state, country=country,
                now=min(int(m.now(g)), int(m.goal)), goal=int(m.goal))


def view(g, news):
    fwd = FORWARDERS[g.forwarder]
    return dict(
        week=g.week, cash=g.cash, usd=g.usd, over=g.over, score=g.score, value=g.value() if g.over in ("retired", "quit") else None,
        offer=g.offer, lastOffer=g.offer is not None and g.offers_made == MAX_OFFERS - 1, frozen=g.frozen if g.week < g.frozen else None,
        committed=g.committed(), yearSales=g.year_sales(), salesCost=g.sales_cost(),
        wallet=dict(usd=g.dollars, cost=g.dollar_cost, buy=g.usd * (1 + USD_SPREAD), sell=g.dollar_sale(), iof=IOF, pays=g.pay_with_dollars),
        dollar=g.usd_history[-60:] if g.analyst else None,
        radar=dict(tier=g.radar, limit=RADAR[g.radar], left=finite(g.radar_left()), received=g.received, traded=g.traded,
                   coming=sum(s.declared for s in g.shipments), back=g.radar_back() if RADAR[g.radar] else [],
                   tiers=[dict(limit=x, shipments=RADAR_RULES[i][0] if i else 0, usd=RADAR_RULES[i][1] if i else 0) for i, x in enumerate(RADAR)]),
        election=dict(left=ELECTION_LENGTH - g.election() if g.election() is not None else None, next=g.next_election(), length=ELECTION_LENGTH),
        invoice=dict(owed=g.owed_estimate(), week=g.next_bill()) if g.invoice else None,
        countries=[dict(key=c, name=name, available=g.available(c), unlock=how(c), sea=SEA_WEEKS[c], land=LAND_WEEKS.get(c), review=g.next_review(c))
                   for c, name in COUNTRIES.items()],
        products=[product_view(g, k) for k in g.products if g.available(k)],
        suppliers=[supplier_view(g, k) for k, s in g.roster.items() if g.trading(k) and g.available(s.country)],
        nextBatch=g.week - g.week % NEW_BATCH + NEW_BATCH, pricing=dict(zip(("start", "stop"), PRICING[g.team])),
        shipments=[shipment_view(g, s) for s in g.shipments],
        groups=[dict(id=x.id, country=x.country, state=x.state, due=x.due, asked=x.asked, ready=sum(s.state == "warehouse" for s in x.shipments),
                     total=len(x.shipments)) for x in g.groups],
        cargos=[dict(id=x.id, client=x.client.name, cargo=x.client.cargo, country=x.client.country, arrives=x.arrives, late=x.late, tell=bool(x.tell))
                for x in g.cargos],
        clients=[client_view(g, c) for c in g.clients if c.until or c.answer or c.lost],
        customers=[customer_view(g, k, a, False) for k, a in g.accounts.items()] + [customer_view(g, k, a, True) for k, a in g.proposals.items()],
        gone=[dict(x, says=words(g, x["name"], "left")) for x in g.goodbyes if x["week"] > g.week - GOODBYE], buyer=g.buyer,
        oxidized=[dict(name=g.products[x["key"]].name, qty=x["qty"], insured=x["insured"]) for x in g.oxidized],
        forwarder=dict(key=g.forwarder, name=fwd["name"], monthly=fwd["monthly"], until=g.contract_until if g.week < g.contract_until else None, credit=g.credit),
        forwarders=[dict(key=k, name=f["name"], about=ABOUT[k], monthly=f["monthly"], available=g.available(k), unlock=how(k))
                    for k, f in FORWARDERS.items()],
        team=dict(kind=g.team, salary=g.manager_salary, salesmen=g.salesmen),
        warehouse=dict(tier=g.warehouse, tiers=[dict(name=n, size=size, price=price) for n, size, price in WAREHOUSES], stored=g.stored(), capacity=g.capacity(),
                       coming=sum(s.qty * VOLUME[s.product] for s in g.shipments), rented=g.km_space, rent=KM_RENT, rentSize=KM_SPACE, portFee=PORT_FEE,
                       port=[dict(name=g.products[x["key"]].name, qty=x["qty"], volume=x["qty"] * VOLUME[x["key"]], fee=x["qty"] * x["unit"] * PORT_FEE) for x in g.port],
                       goods=[dict(key=k, name=g.products[k].name, qty=s.qty, volume=s.qty * VOLUME[k]) for k, s in g.stock.items() if s.qty]),
        room=dict(owned=g.room, broken=g.broken is not None, repairing=g.repair_due is not None),
        analyst="km" if g.km_analyst else "omega" if g.omega_analyst else "regular" if g.analyst else None,
        supply=dict(senior=g.senior(), mood=g.mood(), back=None if g.present() else g.absent) if g.supply_analyst else None,
        supplyWait=g.absent if not g.supply_analyst and g.week < g.absent else None,
        insights=insights_view(g) if g.supply_analyst else None,
        dashboard=dashboard_view(g) if g.analyst else None,
        sales=sales_view(g) if g.analyst else None, talk=talk(g) if g.analyst else None,
        categories=[dict(key=c, name=name, share=g.category_share(c)) for c, name in CATEGORIES.items() if g.weighed(c)] if g.analyst else None,
        goal=WIN_SHARE, nextStudy=max(g.next_study, g.week + 1) if g.supply_analyst or g.km_analyst else None,
        studied=[dict(key=k, name=g.products[k].name, weighs=[dict(category=CATEGORIES[c], part=part) for c, part in g.weight(k)]) for k in g.studied],
        police=dict(share=g.smuggled_share(), limit=RAID_SHARES[min(g.raids, 2)], raids=g.raids) if g.smuggled_share() or g.raids else None,
        courier=dict(left=g.courier_left(), limit=COURIER_LIMIT, weeks=COURIER_WEEKS, tax=COURIER_TAX, kg=COURIER_KG, liters=COURIER_LITERS),
        collection=[card_view(g, k) for k in UNLOCKS], sales_total=g.total_sales,
        locks={k: None if g.available(k) else how(k) for k in ("wallet", "omega_analysts", "consolidation")},
        costs=dict(license=LICENSE_FEE, licenseWeeks=LICENSE_WEEKS, analyst=ANALYST_SALARY, omegaAnalyst=OMEGA_ANALYST_SALARY, kmAnalyst=KM_ANALYST_SALARY, supply=SUPPLY_SALARY,
                   room=ROOM_PRICE, energy=ROOM_ENERGY, repair=REPAIR_COST, buyout=BUYOUT, contractWeeks=CONTRACT_WEEKS, groupMax=GROUP_MAX,
                   groupWeeks=GROUP_WEEKS, clientWeeks=CLIENT_WEEKS, accountStart=ACCOUNT_START),
        needs=needs(g), news=news)


def client_view(g, c):
    out = dict(name=c.name, cargo=c.cargo, country=c.country, every=c.every, until=c.until, answer=c.answer, lost=c.lost, margin=c.margin,
               upset=any(w > g.week - CLIENT_MEMORY for w in c.problems))
    if c.answer:
        out.update(cost=g.client_cost(c)[1], pays=g.client_price(c) * (1 + c.margin))
    out["feeling"] = ("upset" if c.lost or c.problems and c.problems[-1] > g.week - UPSET_WEEKS else "info" if c.answer
                      else "bad" if any(x.client is c and x.tell for x in g.cargos) else "info" if out["upset"] else "joy" if c.paid > g.week - 3 else "good")
    out["says"] = words(g, c.name, "gone" if c.lost else "upset" if out["feeling"] == "upset" else "hello" if c.answer else "waiting" if out["feeling"] == "bad"
                        else "careful" if out["upset"] else out["feeling"])
    return out


def words(g, name, about):
    """What the person of a company says. It changes now and then, and nobody says the same."""
    lines = LINES[about]
    return lines[(sum(map(ord, name)) + g.week // 4) % len(lines)]


def customer_view(g, key, a, proposal):
    return dict(key=key, name=a.name, product=g.products[key].name, qty=a.qty, price=a.price, cost=g.stock[key].cost, market=g.market_price(key),
                proposal=proposal, expires=a.expires, start=a.start, mood=a.mood, asking=bool(a.asking), about=g.products[key].big, feeling=(f := "info" if proposal else "upset" if a.mood < .5 else "bad" if a.mood < .8
                else "info" if a.asking or g.week < a.start else "joy" if a.mood >= .95 else "good"),
                says=words(g, a.name, "offer" if proposal else "discount" if a.asking and f == "info" else "soon" if f == "info" else "failed" if f == "upset" else "short" if f == "bad" else f))


# ---- orders

def arguments(o):
    return dict(country=str(o["country"]), key=str(o["key"]), qty=whole(o["qty"]), supplier=str(o["supplier"]), insured=bool(o.get("insured")),
                trick=str(o.get("trick", "none")))


def whole(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not 0 <= x < 1e12:
        raise Refused("That is not a valid number.")
    return int(x)


def amount(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not 0 < x < 1e12:
        raise Refused("The number must be positive.")
    return float(x)


def attempt(g, act):
    """Plays on a copy: (the copy, why it was refused)."""
    trial = copy.deepcopy(g)
    try:
        act(trial)
    except Refused as e:
        return trial, str(e).replace(" See 'radar'.", "")
    return trial, None


def product_warnings(g, key):
    name, out = g.products[key].name, []
    if key in g.suspended:
        out.append(f"Your license for {name} is suspended until {g.when(g.suspended[key])}.")
    elif g.products[key].license and key not in g.licenses:
        out.append(f"{name} need an import license and you don't have it.")
    if g.analyst and g.cant_sell(key):       # without an analyst, you find out when nothing sells
        out.append(f"Your partner can't sell {name}. They stay in the warehouse until you hire Intersales or a sales manager.")
    if g.taken(key) == 1:
        out.append(f"Nobody buys {name} from you anymore because of the factory. It would become scrap.")
    elif g.plant and g.plant["key"] == key:
        out.append(f"The new factory {'sells' if g.doomed(key) else 'will sell'} {name} for less than this costs, "
                   f"{'since' if g.doomed(key) else 'from'} {g.when(g.plant['opens'])}.")
    return out


def quote(g, o):
    a, mode, term = arguments(o), str(o["mode"]), str(o["term"])
    key, country, courier, monthly = a["key"], a["country"], mode == "courier", FORWARDERS[g.forwarder]["monthly"] and o["mode"] != "courier"
    if key not in g.products or country not in g.products[key].fob or a["supplier"] not in g.suppliers(country, key):
        raise Refused("That supplier doesn't sell this product right now.")
    if a["qty"] < 1:
        raise Refused("Order at least 1 unit.")
    cost = lambda n: g.quote(country, key, n, mode, term, a["insured"], a["trick"], a["supplier"])
    q, one, two = cost(a["qty"]), cost(1)["total"], cost(2)["total"]
    trial, refused = attempt(g, lambda t: t.order(**a, mode=mode, term=term))
    warnings, formal = [], courier and q["goods"] >= g.courier_left()
    if not courier or formal:
        warnings += product_warnings(g, key)     # nobody expects a license from a personal package
    if formal:
        tariff = g.taxes(key, q["goods"], q["freight"], "air", a["trick"], country)
        warnings.append(f"Your couriers would add up to more than USD {COURIER_LIMIT:,}. You will be fined about {q['goods'] * g.usd:,.0f} LC, go to yellow "
                        f"channel, and pay a tariff of about {tariff:,.0f} LC to release it.")
    if courier and g.suspicion(key, g.courier_count(key) + 1):
        warnings.append(f"This is courier number {g.courier_count(key) + 1} of {g.products[key].name}. "
                        f"{g.suspicion(key, g.courier_count(key) + 1):.0%} chance of being confiscated, and customs never forgets.")
    if key in g.legal_until and g.week + g.travel_weeks(country, mode) + 1 >= g.legal_until[key]:
        warnings.append(f"{g.products[key].name} are only legal until {g.when(g.legal_until[key])}. This may arrive after that, and be seized.")
    if g.products[key].prohibited and a["trick"] == "none":
        warnings.append("Telling the truth about a prohibited product loses the whole shipment.")
    size, free = a["qty"] * VOLUME[key], g.capacity() - g.stored() - g.waiting()
    if size > max(free, 0) + 1e-9:
        warnings.append(f"It takes {size:,.0f} m³, and your warehouse has {max(free, 0):,.0f} m³ free counting what is on the way. Unless you sell enough "
                        f"until then, the rest waits at the port for {PORT_FEE:.0%} of its cost per week.")
    if q["unit"] >= g.market_price(key):
        warnings.append("It costs more than the market price. You would lose money on every unit.")
    after = g.cash - g.committed() - q["total"]
    if after < 0 and not refused:
        warnings.append(f"With everything on the way, you would still need {-after:,.0f} LC to pay it all. Will you sell enough until it arrives?")
    return dict(goods=q["goods"] * g.usd, goodsUsd=q["goods"], freight=None if monthly else q["freight"] * g.usd, taxes=None if monthly else q["taxes"],
                services=q["services"], monthly=monthly, total=q["total"], unit=q["unit"], market=g.market_price(key), deposit=q["deposit"],
                cashAfter=trial.cash, committed=g.committed(), affordable=max(0, int((g.cash - (2 * one - two)) / (two - one))),
                volume=size, free=free, fits=max(0, int(free / VOLUME[key] + 1e-6)), weeks=g.travel_weeks(country, mode), warnings=warnings, refused=refused)


def group_quote(g, orders):
    orders, rows, warnings = [arguments(o) for o in orders], [], []
    for a in orders:
        if a["key"] not in g.products or a["supplier"] not in g.suppliers(a["country"], a["key"]) or a["qty"] < 1:
            raise Refused("Choose a product, a supplier and a quantity for every order.")
        q = g.quote(a["country"], a["key"], a["qty"], "sea", "fob", a["insured"], a["trick"], a["supplier"])
        rows.append((q["freight"] - q["insurance"]) * g.usd)
        warnings += product_warnings(g, a["key"])
    trial, refused = attempt(g, lambda t: t.consolidate(orders))
    return dict(full=sum(rows), freight=sum(rows) * GROUP_FREIGHT[min(len(orders), 3)], cashAfter=trial.cash, deposit=g.cash - trial.cash,
                warnings=list(dict.fromkeys(warnings)), refused=refused)


# ---- actions: each one returns a message, or None

class Session:
    """One run at a time. It is saved after everything the player does, and goes on from there when the server starts."""
    def __init__(self, seed, save):
        self.save, self.run, self.lock = save, save.with_name("run_browser.save"), threading.Lock()
        self.resumed = self.trouble = False
        old = saves.load(self.run) if seed is None else None
        if old:
            (self.game, self.news), self.resumed = old, True
        else:
            saves.put_aside(self.run)    # with a seed, the run you had is kept in another file
            self.start(seed)
        self.store()

    def start(self, seed=None):
        self.game, self.news = Game(seed, saves.unlocked(self.save)), []

    def store(self):
        try:
            if self.game.over:
                saves.unlock(self.save, self.game.earned)
            saves.save(self.run, self.game, self.news)
            self.trouble = False
        except OSError as e:             # a full disk doesn't stop the game, but the player has to know
            print(f"Couldn't save the game: {e}")
            self.trouble = True

    def tell(self, events):
        for text in events:
            text = COMMANDS.sub("", text)
            self.news.append(dict(id=len(self.news) + 1, week=self.game.week, text=text, mood=mood(text)))

    def view(self):
        return dict(view(self.game, self.news[-200:]), resumed=self.resumed, saved=not self.trouble)

    def turn(self, weeks, step):
        """Stops when something happens, so the player can react."""
        g = self.game
        if not 1 <= weeks <= 10:
            raise Refused("From 1 to 10 weeks.")
        for _ in range(weeks):
            before = g.attention()
            events = step()
            self.tell(events)
            if g.over or g.offer is not None or self.stop(events, before):
                break

    def do_next(self, a):
        self.stop = lambda events, before: bool(events)
        self.turn(whole(a.get("weeks", 1)), self.game.advance)

    def do_auto(self, a):
        g = self.game
        self.stop = lambda events, before: not g.supply_analyst or bool(g.attention() - before)
        self.turn(whole(a["weeks"]), g.delegate)

    def do_order(self, a):
        s = self.game.order(**arguments(a), mode=str(a["mode"]), term=str(a["term"]))
        return f"Shipment #{s.id} ordered, expected on {self.game.when(s.arrives)}."

    def do_consolidate(self, a):
        return f"Consolidation #{self.game.consolidate([arguments(o) for o in a['orders']]).id} is on."

    def do_group(self, a):
        group = next((x for x in self.game.groups if x.id == a["id"]), None)
        if group is None or a["choice"] not in ("separate", "ship"):
            raise Refused("That consolidation isn't waiting.")
        self.game.decide_group(group, a["choice"])
        return "Done."

    def do_price(self, a):
        self.known(a["key"])
        self.game.set_price(a["key"], amount(a["price"]))
        g, extra = self.game, self.game.overpriced(a["key"])
        return f"New price of {g.products[a['key']].name}: {a['price']:,.2f} LC." + (
            " Nobody buys at this price!" if extra >= 1 else f" It is {extra:.0%} harder to sell at this price." if extra else "")

    def do_license(self, a):
        self.known(a["key"])
        self.game.request_license(a["key"])
        return f"License requested. It arrives in {LICENSE_WEEKS} weeks."

    def known(self, key):
        if key not in self.game.products or not self.game.available(key):
            raise Refused("You can't trade that product yet.")

    def do_analyst(self, a):
        g = self.game
        {"omega": g.hire_omega_analyst, "km": g.hire_km_analyst}.get(a.get("kind"), g.hire_analyst)()
        return "Data analyst hired."

    def do_supply(self, a):
        g, what = self.game, a["what"]
        if what == "hire":
            g.hire_supply_analyst()
            return "Supply chain analyst hired."
        if what == "rest":
            g.rest()
            return f"The analyst is resting until {self.game.when(g.absent)}, and will come back calmer."
        if what == "fire":
            g.fire_supply_analyst()
            return "The supply chain analyst left."
        raise Refused("Unknown request.")

    def do_forwarder(self, a):
        if a["key"] not in FORWARDERS:
            raise Refused("Unknown freight forwarder.")
        self.game.hire_forwarder(a["key"])
        return f"You now work with {FORWARDERS[a['key']]['name']}. Shipments on the way stay with the old one."

    def do_credit(self, a):
        self.game.accept_credit()
        return f"Done. The next invoice comes on {self.game.when(self.game.next_bill())}."

    def do_team(self, a):
        g = self.game
        if a["kind"] == "intersales":
            g.hire_intersales()
            return "Intersales sells for you now."
        if a["kind"] == "manager":
            g.hire_manager(whole(a["salary"]))
            return "The sales manager started."
        g.set_salesmen(whole(a["salesmen"]))
        return f"You have {g.salesmen} salesmen."

    def do_warehouse(self, a):
        g = self.game
        if a["what"] == "buy":
            g.buy_warehouse()
            return f"You moved into the {WAREHOUSES[g.warehouse][0].lower()}, with {WAREHOUSES[g.warehouse][1]:,} m³."
        if a["what"] == "rent":
            g.rent_km_space()
            return "Keller + Müller's warehouse is yours to use, after yours is full."
        if a["what"] == "leave":
            g.leave_km_space()
            return "You don't rent Keller + Müller's warehouse anymore."
        raise Refused("Unknown request.")

    def do_room(self, a):
        self.game.buy_room()
        return "You have a refrigerated room."

    def do_repair(self, a):
        self.game.call_repair()
        return "The technician takes 1 or 2 weeks."

    def do_oxidized(self, a):
        paid = self.game.decide_oxidized(a["sell"] is True)
        return f"The insurance paid {paid:,.0f} LC." if paid else "Done."

    def do_customer(self, a):
        self.game.sign_customer(a["key"])
        return f"Signed. Deliveries start in {ACCOUNT_START} weeks."

    def do_discount(self, a):
        return "They stay." if self.game.answer_discount(a["key"], a["accept"] is True) else "They left."

    def do_client(self, a):
        if a["accept"] is True:
            self.game.accept_client(a["name"])
            return "Signed. The first shipment leaves next week."
        self.game.refuse_client(a["name"])
        return "Refused. They may look for you again."

    def do_inform(self, a):
        return "Informed: " + ", ".join(f"{x.client.name} (#{x.id}, {self.game.when(x.arrives)})" for x in self.game.inform()) + "."

    def do_release(self, a):
        self.game.release(a["id"])
        return "Paid. It should be released next week."

    def do_dollars(self, a):
        usd = amount(a["usd"])
        if a["buy"] is True:
            self.game.buy_dollars(usd)
            return f"You bought USD {usd:,.0f}."
        self.game.sell_dollars(usd)
        return f"You sold USD {usd:,.0f}."

    def do_wallet(self, a):
        self.game.pay_with_dollars = a["pays"] is True
        return "Your dollars pay for suppliers and freight first." if a["pays"] is True else "You keep your dollars, and pay everything in LC."

    def do_offer(self, a):
        before = len(self.game.log)
        self.game.answer_offer(a["accept"] is True)
        self.tell(self.game.log[before:])

    def do_quit(self, a):
        self.game.give_up()

    def do_new(self, a):
        if not self.game.over:
            raise Refused("End this run first.")
        seed = a.get("seed")
        self.start(None if seed is None else whole(seed))

    def post(self, name, a):
        with self.lock:
            if name == "quote":
                return quote(self.game, a)
            if name == "groupQuote":
                return group_quote(self.game, a["orders"])
            act = getattr(self, f"do_{name}", None)
            if act is None:
                raise Refused("Unknown request.")
            if self.game.over and name != "new":
                raise Refused("The game is over.")
            if self.game.offer is not None and name not in ("offer", "new", "quit"):
                raise Refused("Answer the offer first.")
            before = len(self.game.log)
            message = act(a)
            if name not in ("next", "auto", "offer", "new"):     # an action can also make news
                self.tell(self.game.log[before:])
            self.resumed = False
            self.store()
            return dict(message=message, state=self.view())


def handler(session, port):
    class Handler(BaseHTTPRequestHandler):
        hosts = {f"localhost:{port}", f"127.0.0.1:{port}"}

        def allowed(self):
            """Only this page: other sites open in the browser can't play for you."""
            origin = self.headers.get("Origin")
            return self.headers.get("Host") in self.hosts and (origin is None or origin.removeprefix("http://") in self.hosts)

        def send(self, status, body, kind="application/json"):
            body = body if isinstance(body, bytes) else json.dumps(body, allow_nan=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = self.path.split("?")[0]
            if not self.allowed():
                return self.send(403, dict(error="Not allowed."))
            if path == "/api/state":
                with session.lock:
                    return self.send(200, session.view())
            file = (DIST / ("index.html" if path == "/" else path.lstrip("/"))).resolve()
            if file.is_relative_to(DIST.resolve()) and file.is_file():
                return self.send(200, file.read_bytes(), TYPES.get(file.suffix, "application/octet-stream"))
            if path == "/":
                return self.send(503, b"The interface isn't built yet. Run: cd web && npm install && npm run build", "text/plain; charset=utf-8")
            self.send(404, dict(error="Not found."))

        def do_POST(self):
            if not self.allowed() or self.headers.get_content_type() != "application/json" or not self.path.startswith("/api/"):
                return self.send(403, dict(error="Not allowed."))
            try:
                size = int(self.headers.get("Content-Length", 0))
                if size > 100_000:
                    return self.send(413, dict(error="Too big."))
                data = json.loads(self.rfile.read(size) or b"{}")
                self.send(200, session.post(self.path.removeprefix("/api/"), data))
            except Refused as e:
                self.send(400, dict(error=str(e)))
            except (KeyError, TypeError, ValueError, AttributeError):
                self.send(400, dict(error="That request doesn't make sense."))

        def log_message(self, *args):
            pass
    return Handler


def main():
    parser = argparse.ArgumentParser(description="Intrade in the browser")
    parser.add_argument("seed", nargs="?", type=int)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--save", type=Path, default=saves.UNLOCKED, help="file with what you unlocked. The run is saved next to it")
    a = parser.parse_args()
    server = ThreadingHTTPServer(("127.0.0.1", a.port), handler(Session(a.seed, a.save), a.port))
    print(f"Intrade is on http://localhost:{a.port} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
