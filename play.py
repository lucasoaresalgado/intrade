"""Intrade prototype, playable in the terminal: python3 play.py [seed]"""
import sys
import saves
from game import (CATEGORIES, CLIENT_WEEKS, COUNTRIES, COURIER, COURIER_KG, COURIER_LIMIT, COURIER_LITERS, COURIER_TAX, COURIER_WEEKS, DODGE_CAUGHT, ELECTION_LENGTH, FORWARDERS, GROUP_FREIGHT, GROUP_MAX, GROUP_WEEKS, HOME, IOF, LAND_WEEKS, RADAR, RAID_SHARES, RADAR_RULES, SEA_WEEKS,
                  KM_RENT, KM_SPACE, MONTHS, PRICING, PORT_FEE, SELLING, TRICKS, WAREHOUSES, UNLOCKS, USD_SPREAD, Game, Refused)


def calendar(week):
    return f"Year {week // 52 + 1}, {MONTHS[week % 52 * 12 // 52]}, week {week % 52 + 1}"


RUN = saves.UNLOCKED.with_name("run_terminal.save")
HELP = """
  order       buy from a supplier          price       set a selling price
  next [n]    advance n weeks (default 1)  license     request an import license
  market      products, demand and share   radar       your import limit
  ships       shipments on the way         analyst     hire a data analyst (can't be fired)
  forwarder   change freight forwarder     team        change who sells for you
  room        buy a refrigerated room      repair      call someone to fix the room
  oxidized    decide about oxidized units  unlocks     what is still locked
  customers   big customers and contracts  insights    what and when to import (Omega)
  consolidate several orders in 1 shipment auto [n]    the analyst orders for you, 1 to 10 weeks
  catalog     what you can import          market all  products you don't sell yet too
  dashboard   governments, elections, taxes (needs a data analyst)
  dollar      graph (needs a data analyst), buy and sell dollars
  contracts   coordinate shipments of other companies
  inform      tell those companies about delays
  release     pay the tariff of a courier above the limit
  warehouse   space, buy a bigger one, rent Keller + Müller's
  giveup      end this run and see its cards
  help, quit (the run is saved after every command)
"""


def lc(x):
    return f"{x:,.0f} LC"


def money(x):
    return f"{x:,.2f}" if x < 100 else f"{x:,.0f}"


def ask(text, default=None):
    answer = input(f"{text}{f' [{default}]' if default is not None else ''}: ").strip().lower()
    return answer or (str(default) if default is not None else "")


def choose(title, options):
    print(title)
    keys = list(options)
    for i, k in enumerate(keys, 1):
        print(f"  {i}. {options[k]}")
    answer = ask("Number (empty to cancel)")
    if not answer.isdigit() or not 1 <= int(answer) <= len(keys):
        raise Refused("Cancelled.")
    return keys[int(answer) - 1]


def number(text, default=None, kind=int):
    try:
        value = kind(ask(text, default).replace(",", ""))
    except ValueError:
        raise Refused("That is not a number.") from None
    if not 0 < value < 1e12:
        raise Refused("The number must be positive.")
    return value


def products(g):
    return {k: p.name for k, p in g.products.items() if g.available(k)}


def status(g):
    limit = RADAR[g.radar]
    radar = "unlimited" if limit is None else f"USD {g.radar_left():,.0f} of {limit:,}"
    print(f"\n=== {calendar(g.week)} | {lc(g.cash)} | 1 USD = {g.usd:.2f} LC | RADAR left: {radar} | "
          f"{FORWARDERS[g.forwarder]['name']}")
    if g.dollars >= 1:
        print(f"    Dollar wallet: USD {g.dollars:,.0f}, bought at {g.dollar_cost:.2f} LC")
    if g.election() is not None:
        print(f"    ELECTIONS in {ELECTION_LENGTH - g.election()} weeks")
    if g.invoice:
        print(f"    Next invoice: about {lc(g.owed_estimate())} so far, on {g.when(g.next_bill())}")
    if g.week < g.frozen:
        print(f"    ACCOUNT FROZEN by the police until {g.when(g.frozen)}: no imports, contracts or dollars")
    for s in g.shipments:
        if s.due:
            print(f"    Shipment #{s.id} is waiting for {lc(s.due)} of tariff until {g.when(s.deadline)}: release")
    if any(x.tell for x in g.cargos):
        print("    Clients waiting for news about a delay: inform")
    if g.supply_analyst:
        print(f"    {'Senior s' if g.senior() else 'S'}upply chain analyst: " + (g.mood() if g.present() else f"resting until {g.when(g.absent)}"))


def market(g, everything=False):
    known = {k: name for k, name in products(g).items() if everything or g.stock[k].qty or any(g.stock[k].sold)
             or any(s.product == k for s in g.shipments) or k in g.accounts or k in g.proposals}
    if g.smuggled_share() or g.raids:
        limit = RAID_SHARES[min(g.raids, 2)]
        print(f"Prohibited products: {g.smuggled_share():.0%} of their markets, added up. " +
              (f"The police will ARREST you at {limit:.0%}" if g.raids >= 2 else f"The police comes at {limit:.0%}")
              + f" (raids so far: {g.raids})")
    if not known:
        print("You don't sell anything yet. See 'catalog' for ideas, or 'market all' for the whole market.")
        return
    print(f"It is {MONTHS[g.week % 52 * 12 // 52]}")
    print(f"{'product':28}{'stock':>7}{'cost':>10}{'price':>10}{'market':>10}{'sold/wk':>9}  license", end="")
    print((("     share" if g.km_analyst else "") + "  demand/wk  trend" + (" in 12 weeks" if g.km_analyst else "  in 8 weeks" if g.omega_analyst else "")) if g.analyst else "")
    for k, name in known.items():
        s, p = g.stock[k], g.products[k]
        lic = ("prohibited" if p.prohibited else "not needed" if not p.license else "ok" if k in g.licenses
               else "requested" if k in g.pending_licenses else "MISSING")
        if k in g.suspended and p.license:
            lic = f"until {g.when(g.suspended[k])}"
        sold = s.sold[-1] if s.sold else 0
        print(f"{name:28}{s.qty:>7}{money(s.cost):>10}{money(s.price):>10}{money(g.market_price(k)):>10}{sold:>9}  {lic:10}", end="")
        if g.analyst:
            half = len(s.market) // 2
            old, new = sum(s.market[:half]), sum(s.market[-half:]) if half else 0
            trend = f"{new / old - 1:+.0%}" if old else "-"
            print((f"{g.share(k):>10.0%}" if g.km_analyst else "") + f"{p.demand:>11,.0f}{trend:>7}", end="")
            if g.omega_analyst or g.km_analyst:
                ahead = g.forecast(k, 12 if g.km_analyst else 8)
                print(f"{'-' if ahead is None else format(ahead, ',.0f'):>12}", end="")
        if s.trust < 1:
            print(f"  customer trust {s.trust:.0%}, falling", end="")
        if g.plant and g.plant["key"] == k:
            print(f"  FACTORY: opens {g.when(g.plant['opens'])}" if not g.doomed(k) else
                  f"  FACTORY: sells for {money(g.plant['price'])}, took {g.plant['taken']:.0%} of your sales", end="")
        if g.overpriced(k):
            print("  NOBODY buys at this price" if g.overpriced(k) >= 1 else f"  your price makes it {g.overpriced(k):.0%} harder to sell", end="")
        print(f"  {'sells like water' if p.easy else SELLING.get(k, 'easy') + ' to sell'}" + (", your partner can't sell it" if g.analyst and g.cant_sell(k) else ""), end="")
        print(f"  sell by {g.when(s.batches[0][0])}" if s.batches else "")
    if g.analyst:
        print("Your share of each category: " + ", ".join(f"{name} {g.category_share(c):.0%}" for c, name in CATEGORIES.items()))
    for k in g.studied:
        print(f"  {g.products[k].name} weigh " + " and ".join(f"{part:.0%} of {CATEGORIES[c]}" for c, part in g.weight(k)))
    print(f"Sales in the last year: {lc(g.year_sales())}")
    for lot in g.oxidized:
        print(f"Waiting for your decision: {lot['qty']} oxidized {g.products[lot['key']].name}")
    if g.room:
        print("Refrigerated room: " + ("working" if g.broken is None else "BROKEN, technician on the way"
                                       if g.repair_due is not None else "BROKEN, call someone (repair)"))


def risk(chance):
    return "very low" if chance < .03 else "low" if chance < .08 else "medium" if chance < .15 else "HIGH"


def supplier_line(g, country, key, supplier):
    s = g.roster[supplier]
    line = (f"{s.name}: USD {g.fob(country, key, supplier):,.2f} each, {s.deposit:.0%} deposit, "
            f"delays {risk(g.lateness(supplier))}, defects {risk(s.defect)}")
    line += f", orders from USD {s.minimum:,}" if s.minimum else ""
    if round(g.moves.get((supplier, key), 0), 2):
        line += f", price {g.moves[supplier, key]:+.0%} in the last change"
    return line + (f", {g.loyalty(supplier):.0%} loyalty discount included" if g.loyalty(supplier) else "")


def price_news(g, country, key):
    low, high = g.price_range(key)
    fob = g.products[key].fob[country]
    print(f"Prices there go from USD {fob * low:,.2f} to {fob * high:,.2f}, and can change on {g.when(g.next_review(country))}." if g.next_review(country)
          else "Prices never change there.")


def catalog(g):
    """Everything you can import, and from where."""
    for k, name in products(g).items():
        p = g.products[k]
        best = g.best_months(k) if g.knows_season(k) else []
        notes = ["sells best in " + ", ".join(best) if best else "",
                 "license" if p.license else "", "refrigerated" if p.cold else "", "perishable" if p.shelf else "", "courier" if k in COURIER else "",
                 "PROHIBITED" if p.prohibited else ""]
        where = ", ".join(f"{COUNTRIES[c]} (locked)" if not g.available(c) else f"{COUNTRIES[c]} {g.fob(c, k):,.2f}" if g.suppliers(c, k)
                          else f"{COUNTRIES[c]} (nobody sells it now)"
                          for c in p.fob)
        print(f"  {name:28} sells for {money(g.market_price(k)):>7} LC | USD: {where} | "
              + ", ".join(n for n in notes if n))


def quantity(g, country, key, supplier, used=0):
    """used: USD of the other orders of a consolidation."""
    fob, minimum, left = g.fob(country, key, supplier), g.roster[supplier].minimum, g.radar_left() - used
    courier = key in COURIER and not used        # it doesn't use the RADAR limit
    if (minimum > left or fob > left) and not courier:
        raise Refused(f"Your RADAR limit has only USD {left:,.0f} left, not enough for {g.roster[supplier].name}. See 'radar'.")
    most = "" if left == float("inf") else f", your RADAR limit allows up to {int(left / fob):,}"
    most += f", an FDS package fits {g.courier_max(key):,}" if courier else ""
    qty = number(f"How many? (USD {fob:,.2f} each{most})")
    if qty * fob > left:
        print("  WARNING: over your RADAR limit, unless you declare less than the real value" + (" or use the FDS courier." if courier else "."))
    return qty


def declaration(g, key):
    p = g.products[key]
    if p.prohibited and g.forwarder == "km":
        raise Refused("Keller + Müller refuses prohibited products.")
    if p.prohibited:
        return choose("Prohibited product. Declaration:", {
            "disguise": f"Lie: declare as {p.fake_name} (more chance of yellow and red channel)",
            "none": "Tell the truth (automatic GREY CHANNEL: you lose the whole shipment)"})
    if g.forwarder == "km":
        return "none"                # they refuse the other options
    names = {k: v for k, v in TRICKS.items() if k != "disguise"}
    names["code"] += f" (declare as {p.fake_name})"
    if p.license and not g.licensed(key):
        names["code"] = (f"Wrong HS code: declare as {p.fake_name}, which needs no license. {DODGE_CAUGHT:.0%} chance of getting "
                         "caught: a small fine, and it gets stuck until you have the license")
    return choose("Declaration:", names)


def warnings(g, key):
    name = g.products[key].name
    if key in g.suspended:
        print(f"  WARNING: your license for {name} is suspended until {g.when(g.suspended[key])}.")
    if g.products[key].license and key not in g.licenses:
        print(f"  WARNING: {name} need an import license and you don't have it.")
    if g.taken(key) == 1:
        print(f"  WARNING: nobody buys {name} from you anymore because of the factory. It would become scrap.")
    elif g.plant and g.plant["key"] == key:
        print(f"  WARNING: the new factory {'sells' if g.doomed(key) else 'will sell'} {name} for less than this costs, "
              f"{'since' if g.doomed(key) else 'from'} {g.when(g.plant['opens'])}.")


def order(g):
    g.check_frozen()
    country = choose("Country:", {k: v for k, v in COUNTRIES.items() if g.available(k)})
    key = choose("Product:", {k: v for k, v in products(g).items() if country in g.products[k].fob and g.suppliers(country, k)})
    price_news(g, country, key)
    supplier = choose("Supplier:", {s: supplier_line(g, country, key, s) for s in g.suppliers(country, key)})
    p = g.products[key]
    if p.cold:
        print("Refrigerated product: " + ("more expensive freight." if g.room else "you need a refrigerated room first."))
    if p.shelf:
        print(f"Perishable: must be sold until {g.when(g.week + p.shelf)}, transit included.")
    qty = quantity(g, country, key, supplier)
    modes = {"sea": f"Maritime ({SEA_WEEKS[country]} weeks)", "air": "Airfreight (1 to 2 weeks, expensive)"}
    if country in LAND_WEEKS:
        modes["land"] = f"Truck ({LAND_WEEKS[country]} weeks, the cheapest, robbed more often)"
    if key in COURIER and qty > g.courier_max(key):
        print(f"(FDS won't take it: {g.package(key, qty)}, and one package goes up to {COURIER_KG} kg and {COURIER_LITERS} liters.)")
    elif key in COURIER:
        modes["courier"] = (f"FDS courier (1 to 2 weeks, cheap, one simplified tax of {COURIER_TAX:.0%}, rarely inspected, off the record. "
                            f"USD {g.courier_left():,.0f} left for these {COURIER_WEEKS} weeks)")
    mode = choose("Freight:", modes)
    courier = mode == "courier"
    if courier:
        print("You hire FDS directly, without your freight forwarder. On the record it has no commercial purpose and nothing to do")
        print("with your company: it doesn't use your RADAR limit or count for the next tier, and there's no insurance.")
    term = "fob" if courier else choose("Term:", {"fob": "FOB (you arrange freight)", "cif": "CIF (supplier arranges freight, insurance included)"})
    insured = not courier and term == "fob" and ask("Hire insurance? y/n", "y").startswith("y")
    trick = ("disguise" if p.prohibited else "none") if courier else declaration(g, key)
    q = g.quote(country, key, qty, mode, term, insured, trick, supplier)
    monthly = FORWARDERS[g.forwarder]["monthly"] and not courier
    if monthly:
        print(f"  goods {lc(q['goods'] * g.usd)} | freight and taxes about {lc(q['services'])}, on the next invoice")
    else:
        print(f"  goods {lc(q['goods'] * g.usd)} | freight {lc(q['freight'] * g.usd)} | taxes {lc(q['taxes'])}")
    print(f"  total {lc(q['total'])} = {q['unit']:,.2f} LC per unit (market price {money(g.market_price(key))})")
    print(f"  {lc(q['deposit'])} now, the rest {'of the goods ' if monthly else ''}on arrival at that day's exchange rate")
    if not courier or q["goods"] >= g.courier_left():
        warnings(g, key)             # nobody expects a license from a personal package
    if courier:
        if q["goods"] >= g.courier_left():
            print(f"  WARNING: your couriers would add up to more than USD {COURIER_LIMIT:,}. You will be FINED about {lc(q['goods'] * g.usd)}, go to")
            print(f"  yellow channel, and pay a tariff of about {lc(g.taxes(key, q['goods'], q['freight'], 'air', trick, country))} instead of these taxes to release it.")
        count = g.courier_count(key) + 1
        if g.suspicion(key, count):
            print(f"  WARNING: this is courier number {count} of {p.name}. {g.suspicion(key, count):.0%} chance of being confiscated, and customs never forgets.")
    if q["unit"] >= g.market_price(key):
        print("  WARNING: it costs MORE than the market price. You would lose money on every unit.")
    if ask("Confirm? y/n", "n").startswith("y"):
        s = g.order(country, key, qty, mode, term, insured, trick, supplier)
        print(f"Shipment #{s.id} expected on {g.when(s.arrives)}.")


def consolidate(g):
    if not any(x.asked for x in g.groups):
        g.check_frozen()
    waiting = {x.id: x for x in g.groups if x.asked}
    if waiting:
        group = waiting[choose("A supplier is late for:", {i: f"Consolidation #{i} from {COUNTRIES[x.country]}"
                                                           for i, x in waiting.items()})]
        for s in group.shipments:
            print(f"  {s.qty:,} {g.products[s.product].name}: "
                  + ("in the warehouse" if s.state == "warehouse" else f"expected there on {g.when(s.arrives)}"))
        pick = choose("What to do?", {"wait": "Wait for everything",
                                      "separate": "Ship each order separately, at full price",
                                      "ship": "Consolidate what is there and ship it. The late ones travel alone, at full price"})
        if pick != "wait":
            g.decide_group(group, pick)
            print("Done.")
        return
    g.check_unlocked("consolidation")
    country = choose("Consolidate maritime orders from:", {k: v for k, v in COUNTRIES.items() if g.available(k)})
    orders, total, full, used = [], 0, 0, 0
    while len(orders) < GROUP_MAX:
        try:
            key = choose(f"Product {len(orders) + 1} (cancel when you have them all):",
                         {k: v for k, v in products(g).items() if country in g.products[k].fob and g.suppliers(country, k)})
        except Refused:
            break
        supplier = choose("Supplier:", {s: supplier_line(g, country, key, s) for s in g.suppliers(country, key)})
        qty = quantity(g, country, key, supplier, used)
        used += qty * g.fob(country, key, supplier)
        orders.append(dict(country=country, key=key, qty=qty, supplier=supplier, trick=declaration(g, key)))
    if len(orders) < 2:
        raise Refused("You need at least 2 orders to consolidate.")
    insured = ask("Hire insurance? y/n", "y").startswith("y")
    factor = GROUP_FREIGHT[min(len(orders), 3)]
    for o in orders:
        o["insured"] = insured
        q = g.quote(country, o["key"], o["qty"], "sea", "fob", insured, o["trick"], o["supplier"])
        full += (q["freight"] - q["insurance"]) * g.usd
        total += q["deposit"]
        warnings(g, o["key"])
    print(f"  freight {lc(full * factor)} instead of {lc(full)} | {lc(total)} of deposits now")
    print(f"  Up to {GROUP_WEEKS} weeks to the warehouse, 1 to consolidate and {SEA_WEEKS[country]} at sea, if nobody is late.")
    print("  Everything clears customs together: one problem holds it all.")
    confirm("Confirm?")
    group = g.consolidate(orders)
    print(f"Consolidation #{group.id} is on.")


def late(x):
    return f"{x.late} week{'s' if x.late > 1 else ''}"


def ships(g):
    if not g.shipments and not g.cargos:
        print("Nothing on the way.")
    for x in g.cargos:
        print(f"  #{x.id} {x.client.cargo} of {x.client.name}: arrives {g.when(x.arrives)}"
              + (f", {late(x)} late" if x.late else "") + (" (inform them)" if x.tell else ""))
    for s in g.shipments:
        if s.due:
            print(f"  #{s.id} {s.qty} {g.products[s.product].name}: pay {lc(s.due)} of tariff before {g.when(s.deadline)} (release)")
            continue
        where = {"supplier": "on the way to the warehouse", "warehouse": "in the warehouse", "transit": f"arrives {g.when(s.arrives)}", "customs": f"in customs until {g.when(s.release)}",
                 "held": "HELD, waiting for a license"}[s.state]
        print(f"  #{s.id} {s.qty} {g.products[s.product].name} from {COUNTRIES[s.country]}: {where}"
              + (f" (consolidation #{s.group.id})" if s.group else ""))


def contracts(g):
    """Shipments you coordinate for other companies."""
    if not any(c.until or c.answer or c.lost for c in g.clients):
        print("No contracts now. Companies look for you after you receive a few shipments of your own.")
    for c in g.clients:
        recent = sum(w > g.week - 26 for w in c.problems)
        if c.lost:
            print(f"  {c.name}: will never hire you again")
        elif c.until:
            print(f"  {c.name}: {c.cargo} from {COUNTRIES[c.country]} by air every {c.every} weeks until {g.when(c.until)}, "
                  f"margin {c.margin:.0%}" + (", UPSET, one more problem and they leave" if recent else ""))
    for c in g.clients:
        if not c.answer:
            continue
        cost, pays = g.client_cost(c)[1], g.client_price(c) * (1 + c.margin)
        fwd = FORWARDERS[g.forwarder]
        print(f"PROPOSAL: {c.name}, {c.cargo} from {COUNTRIES[c.country]} by air every {c.every} weeks, for {CLIENT_WEEKS} weeks.")
        print(f"  Each shipment costs you about {lc(cost)} with {fwd['name']}, "
              f"{'on the next invoice' if fwd['monthly'] else 'when it leaves'} (you have {lc(g.cash)}).")
        print(f"  They pay about {lc(pays)} when it arrives, 1 or 2 weeks later: {lc(pays - cost)} for you. The products are theirs, you never pay for them.")
        print("  Cargo lost, robbed or 5 weeks late upsets them. Twice in 6 months and they never hire you again.")
        answer = ask(f"Accept? y/n, empty to decide until {g.when(c.answer)}")
        if answer[:1] == "y":
            g.accept_client(c.name)
            print("Signed. The first shipment leaves next week.")
        elif answer[:1] == "n":
            g.refuse_client(c.name)
            print("Refused. They may look for you again.")


def customers(g):
    if not g.accounts and not g.proposals:
        print("No big customers yet. " + (
            "Your partner can't bring them: hire Intersales or a sales manager (team)." if g.team == "partner"
            else "They show up when your product has a good customer base."))
    for k, a in g.accounts.items():
        when = f"starts {g.when(a.start)}" if g.week < a.start else f"satisfaction {a.mood:.0%}"
        print(f"  {a.name}: {a.qty:,} {g.products[k].name} per week at {money(a.price)} LC, {when}")
    for k, a in list(g.accounts.items()):
        if a.asking:
            print(f"{a.name} wants 5% off ({money(a.price)} -> {money(a.price * .95)} LC). Refusing can make them leave.")
            answer = ask("Accept the discount? y/n, empty to decide later")
            if answer[:1] in ("y", "n") and answer:
                stayed = g.answer_discount(k, answer.startswith("y"))
                print("They stay." if stayed else "They left.")
    for k, a in list(g.proposals.items()):
        cost = g.stock[k].cost
        print(f"PROPOSAL: {a.name} wants {a.qty:,} {g.products[k].name} per week at {money(a.price)} LC "
              f"(market {money(g.market_price(k))}, your cost {money(cost)}). Answer before {g.when(a.expires)}.")
        if ask("Sign? Deliveries start in 10 weeks. y/n", "n").startswith("y"):
            g.sign_customer(k)
            print("Signed.")


def warehouse(g):
    name, size, _ = WAREHOUSES[g.warehouse]
    print(f"{name}: {g.stored():,.0f} of {g.capacity():,} m³ used" + (f" (with {KM_SPACE:,} m³ of Keller + Müller)" if g.km_space else "")
          + f", and {g.waiting():,.0f} m³ on the way or at the port.")
    for x in g.port:
        print(f"  At the port: {x['qty']:,} {g.products[x['key']].name}, {lc(x['qty'] * x['unit'] * PORT_FEE)} per week")
    options = {}
    if g.warehouse < len(WAREHOUSES) - 1:
        new = WAREHOUSES[g.warehouse + 1]
        options["buy"] = f"{new[0]}, {new[1]:,} m³: {lc(new[2])}"
    if g.forwarder == "km":
        options["leave" if g.km_space else "rent"] = ("Leave" if g.km_space else "Rent") + f" Keller + Müller's warehouse, {KM_SPACE:,} m³: {lc(KM_RENT)} per month"
    if not options:
        return
    pick = choose("Change to:", options)
    {"buy": g.buy_warehouse, "rent": g.rent_km_space, "leave": g.leave_km_space}[pick]()
    print(f"You have {g.capacity():,} m³ now.")


def team(g):
    now = {"partner": "your partner", "intersales": "Intersales",
           "manager": f"a {g.manager_salary:,.0f} LC manager with {g.salesmen} salesmen"}[g.team]
    print(f"Sales are done by {now}: {lc(g.sales_cost())} per month.")
    if g.team == "partner":
        print("Changing means buying your partner out for 60,000 LC. He never comes back.")
    options = {"intersales": "Intersales (12,000 LC per month): sells faster, keeps customers during delays, brings big customers",
               "manager": "Sales manager (5,000 to 20,000 LC per month, you get what you pay for): brings big customers"}
    if g.team == "manager":
        options["salesmen"] = "Change the number of salesmen"
    pick = choose("Change to:", options)
    if pick == "intersales":
        confirm("Hire Intersales?")
        g.hire_intersales()
        return
    if pick == "manager":
        salary = number("Manager salary per month", 20_000)
        confirm("Hire this manager?")
        g.hire_manager(salary)
    total = ask("How many salesmen in total? (up to 10, 2,000 LC to hire each, then 3,000 LC per month)", g.salesmen)
    if not total.isdigit():
        raise Refused("That is not a number.")
    g.set_salesmen(int(total))


def dollar_graph(g, weeks=60, height=10):
    data = g.usd_history[-weeks:]
    low, high = min(data), max(data)
    step = (high - low) / (height - 1) or .01
    print(f"Dollar in the last {len(data)} weeks, in LC")
    for row in range(height - 1, -1, -1):
        dots = "".join("*" if round((x - low) / step) == row else " " for x in data)
        print(f"{low + row * step:7.2f} |{dots}")
    first = g.week - len(data) + 1
    print(f"{'':8}+{'-' * len(data)}")
    print(f"{'':9}{g.when(first)}" + f"{g.when(g.week)}".rjust(len(data) - len(f"{g.when(first)}")))
    year = g.usd_history[-52:]
    place = sum(x < g.usd for x in year) / len(year)
    print(f"Last year: from {min(year):.2f} to {max(year):.2f}, average {sum(year) / len(year):.2f}. "
          f"It was cheaper than now in {place:.0%} of the weeks.")
    print(f"Your president is {g.side[HOME]} wing, the dollar tends to {'rise' if g.side[HOME] == 'left' else 'fall'}.")


def dollar(g):
    if g.analyst:
        dollar_graph(g)
    else:
        print("A data analyst would show you how the dollar is moving.")
    print(f"1 USD = {g.usd:.2f} LC. You buy at {g.usd * (1 + USD_SPREAD):.2f} and sell at {g.dollar_sale():.2f}, after {IOF:.0%} of IOF.")
    print(("Suppliers and freight are paid with your dollars first." if g.pay_with_dollars else "You keep your dollars: suppliers and freight are paid in LC.")
          + " Taxes, salaries and Keller + Müller's invoice are in LC.")
    pick = choose("Dollars:", {"buy": f"Buy (you have {lc(g.cash)})", **({"sell": f"Sell (you have USD {g.dollars:,.0f})"} if g.dollars else {}),
                               "switch": "Pay suppliers and freight in LC, and keep your dollars" if g.pay_with_dollars else "Pay suppliers and freight with your dollars first"})
    if pick == "switch":
        g.pay_with_dollars = not g.pay_with_dollars
        print("Your dollars pay first now." if g.pay_with_dollars else "You keep your dollars and pay in LC now.")
        return
    if pick == "buy":
        most = max(0, int(g.cash / (g.usd * (1 + USD_SPREAD))))
        g.buy_dollars(number(f"How many dollars? (up to {most:,})", kind=float))
    else:
        usd = number("How many dollars?", int(g.dollars) or None, float)
        result = (g.dollar_sale() - g.dollar_cost) * usd
        confirm(f"You get {lc(usd * g.dollar_sale())}, a {'profit' if result >= 0 else 'LOSS'} of {lc(abs(result))}. Sell?")
        g.sell_dollars(usd)
    print(f"You have USD {g.dollars:,.0f} and {lc(g.cash)}.")


def dashboard(g):
    polls = g.polls()                # refused without a data analyst
    if polls:
        print(f"Elections in {ELECTION_LENGTH - g.election()} weeks. Only laws that help the trade pass until then.")
    else:
        print(f"Next election period: {g.when(g.next_election())}, {ELECTION_LENGTH} weeks long.")
    print(f"{'government':16}{'president':>12}{'relations':>12}{'polls':>16}  extra taxes on what you buy from there")
    for c, side in g.side.items():
        relation = "-" if c == HOME else "TENSE" if g.tense(c) else "good"
        poll = "-"
        if c in polls:
            right = polls[c]
            poll = f"{'right' if right >= .5 else 'left'} {max(right, 1 - right):.0%}"
        taxes = sorted(g.taxes_of[c].items(), key=lambda x: -x[1])
        text = ", ".join(f"{g.products[k].name} +{x:.0%}" for k, x in taxes[:4]) + (f" and {len(taxes) - 4} more" if len(taxes) > 4 else "")
        name = "Your country" if c == HOME else COUNTRIES[c]
        print(f"{name:16}{side + ' wing':>12}{relation:>12}{poll:>16}  {text or 'none'}{' (on all imports)' if c == HOME and text else ''}")
    print("No elections: " + ", ".join(v for k, v in COUNTRIES.items() if k not in g.side))
    print("Tense relations: prices 5% higher, more delays, more yellow and red channel.")
    shut = [(week, k) for k, week in g.closed.items() if week]
    if shut:
        print("Suppliers out of business: " + ", ".join(f"{g.roster[k].name} (until about {g.when(week)})" for week, k in sorted(shut)))
    if g.tariffs:
        print("Laws in force:")
        for week, key, x in sorted(g.tariffs):
            print(f"  {g.products[key].name}: import duty {x:+.0%} until {g.when(week)}")


def auto(g, weeks):
    """The analyst orders for you. Stops when something needs you."""
    if not 1 <= weeks <= 10:
        raise Refused("From 1 to 10 weeks.")
    for _ in range(weeks):
        before = g.attention()
        for e in g.delegate():
            print(f"  [{g.when(g.week)}] {e}")
        new = g.attention() - before
        if g.over or g.offer is not None or not g.supply_analyst:
            break
        if new:
            print("The analyst stopped: this one is for you to decide.")
            break
    if g.supply_analyst and g.mood() != "calm":
        print(f"The analyst looks {g.mood()}. (insights rest: {1 if g.senior() else 2} weeks of paid rest)")


def insights(g):
    if not g.supply_analyst:
        if g.forwarder != "omega":
            raise Refused("Omega Trading's clients can hire their supply chain analyst (forwarder).")
        confirm("Hire Omega's supply chain analyst for 6,000 LC per month?")
        g.hire_supply_analyst()
    rows = g.advice()
    if rows:
        print(f"{'product':28}{'ABC':>4}{'sold/wk':>9}{'stock':>8}{'coming':>8}{'safe stock':>12}{'order at':>10}  what to do")
    for r in rows:
        if r["doomed"]:
            todo = "don't import more, the new factory is cheaper"
        elif r["wait"] is None:
            todo = "no sales lately, don't import more"
        elif r["wait"]:
            todo = f"order in about {r['wait']} weeks"
        else:
            todo = f"ORDER NOW: {r['qty']:,} from {g.roster[r['supplier']].name} ({COUNTRIES[r['country']]}), about {money(r['unit'])} LC each"
        todo += " (you need a license)" if r["license"] else ""
        print(f"{g.products[r['key']].name:28}{r['abc']:>4}{r['week']:>9,.0f}{r['stock']:>8,}{r['coming']:>8,}"
              f"{r['safety']:>12,}{r['point']:>10,}  {todo}")
    ideas = g.opportunities()[:3]
    if ideas:
        print("Products worth a look:")
    for key, supplier, unit, margin in ideas:
        note = ", needs a license" if g.products[key].license and key not in g.licenses else ""
        note += ", perishable" if g.products[key].shelf else ""
        print(f"  {g.products[key].name} from {g.roster[supplier].name} ({COUNTRIES[g.roster[supplier].country]}): about {money(unit)} LC landed, "
              f"{margin:.0%} margin at the market price{note}")
    print("(Based on your own sales. It doesn't foresee new laws, delays or lost cargo.)")


def forwarder(g):
    about = {"gsb": "cheap at first, makes the most mistakes, doesn't follow the news",
             "tradexperts": "fewer mistakes, follows the news, refuses prohibited products",
             "omega": "as few mistakes as Tradexperts, accepts any declaration, has analysts for hire, doesn't follow the news",
             "km": "no mistakes, follows the news, refuses any misdeclaration. Pays freight, taxes and storage "
                   "for you and bills it all once a month (every 2 months after 15 shipments). Has its own airplanes, so airfreight costs less than half. Expensive, 3 months minimum"}
    if g.credit == "offered":
        print("Keller + Müller offers to send the invoice every 8 weeks instead of 4. More time to sell before paying, but each invoice is bigger.")
        if ask("Accept? y/n", "y").startswith("y"):
            g.accept_credit()
            return print(f"Done. The next invoice comes on {g.when(g.next_bill())}.")
    key = choose(f"You work with {FORWARDERS[g.forwarder]['name']}. Change to:",
                 {k: f"{f['name']}: {about[k]}" + ("" if g.available(k) else f" (LOCKED: {UNLOCKS[k].how})")
                  for k, f in FORWARDERS.items() if k != g.forwarder})
    g.hire_forwarder(key)
    print(f"You now work with {FORWARDERS[key]['name']}. Shipments on the way stay with the old one.")


def radar(g):
    coming = sum(s.declared for s in g.shipments)
    print(f"You received {g.received} shipments and traded USD {g.traded:,.0f} in total"
          + (f", with USD {coming:,.0f} more on the way." if coming else "."))
    if RADAR[g.radar] and g.radar_back():
        print("Your limit comes back 26 weeks after each order: "
              + ", ".join(f"USD {usd:,.0f} on {g.when(week)}" for week, usd in g.radar_back()[:4]) + ".")
    for tier, limit in enumerate(RADAR):
        name = "unlimited" if limit is None else f"USD {limit:,}"
        need = "" if tier <= g.radar else "{} shipments, USD {:,} traded".format(*RADAR_RULES[tier])
        print(f"  {'>' if tier == g.radar else ' '} {name:15} {need}")
    print("The upgrades are automatic, and free.")


def confirm(text):
    if not ask(f"{text} y/n", "n").startswith("y"):
        raise Refused("Cancelled.")


def run(g, command, args):
    if command == "order":
        order(g)
    elif command == "next":
        weeks = int(args[0]) if args and args[0].isdigit() else 1
        for _ in range(weeks):
            events = g.advance()
            for e in events:
                print(f"  [{g.when(g.week)}] {e}")
            if events or g.over or g.offer is not None:
                break                # stop so the player can react
    elif command == "auto":
        auto(g, int(args[0]) if args and args[0].isdigit() else 1)
    elif command == "contracts":
        contracts(g)
    elif command == "release":
        waiting = {s.id: f"#{s.id} {s.qty} {g.products[s.product].name}: {lc(s.due)}, before {g.when(s.deadline)}" for s in g.shipments if s.due}
        if not waiting:
            raise Refused("No shipment is waiting for a tariff.")
        g.release(choose("Pay the tariff of:", waiting))
        print("Paid. It should be released next week.")
    elif command == "inform":
        for x in g.inform():
            print(f"{x.client.name} knows that shipment #{x.id} arrives on {g.when(x.arrives)}, {late(x)} late.")
    elif command == "dollar":
        dollar(g)
    elif command == "dashboard":
        dashboard(g)
    elif command == "consolidate":
        consolidate(g)
    elif command == "market":
        market(g, args[:1] == ["all"])
    elif command == "catalog":
        catalog(g)
    elif command == "ships":
        ships(g)
    elif command == "price":
        key = choose("Product:", products(g))
        start, stop = PRICING[g.team]
        usual = g.products[key].price
        print(f"The usual price is {money(usual)}. It gets harder to sell above {money(usual * start)}, and nobody buys at {money(usual * stop)}.")
        g.set_price(key, number("New price in LC", round(g.stock[key].price, 2), float))
    elif command == "license":
        g.request_license(choose("License for (6,000 LC, 4 weeks):", products(g)))
    elif command == "radar":
        radar(g)
    elif command == "analyst":
        if g.forwarder == "omega" and not g.omega_analyst:
            pick = choose("Data analyst (you can't go back to having none):", {
                "omega": "Omega's: 8,000 LC per month, also forecasts the demand. Leaves if you leave Omega",
                **({} if g.analyst else {"regular": "Regular: 4,000 LC per month"})})
            g.hire_omega_analyst() if pick == "omega" else g.hire_analyst()
        elif g.forwarder == "km" and not g.km_analyst:
            pick = choose("Data analyst (you can't go back to having none):", {
                "km": "Keller + Müller's: 12,000 LC per month, the most precise, and studies 2 products every year. Leaves if you leave them",
                **({} if g.analyst else {"regular": "Regular: 4,000 LC per month"})})
            g.hire_km_analyst() if pick == "km" else g.hire_analyst()
        else:
            if g.analyst:
                raise Refused("You already have a data analyst.")
            confirm("4,000 LC per month, and you can't fire them. Hire?")
            g.hire_analyst()
        print("Hired.")
    elif command == "insights":
        if args[:1] == ["fire"]:
            confirm("Fire the supply chain analyst?")
            g.fire_supply_analyst()
        elif args[:1] == ["rest"]:
            g.rest()
            print(f"The analyst is resting until {g.when(g.absent)}, and will come back calmer.")
        else:
            insights(g)
    elif command == "oxidized":
        if not g.oxidized:
            raise Refused("You have no oxidized products.")
        lot = g.oxidized[0]
        name = g.products[lot["key"]].name
        choice = choose(f"{lot['qty']} oxidized {name}:", {
            "sell": "Sell them anyway (the demand for your product will only fall from now on)",
            "trash": "Throw them away" + (" (insured)" if lot["insured"] else " (no insurance)")})
        paid = g.decide_oxidized(choice == "sell")
        print(f"The insurance paid {lc(paid)}." if paid else "Done.")
    elif command == "customers":
        customers(g)
    elif command == "room":
        confirm("120,000 LC, plus 2,000 LC of energy per month. Buy?")
        g.buy_room()
    elif command == "warehouse":
        warehouse(g)
    elif command == "repair":
        g.call_repair()
        print("10,000 LC paid. The technician takes 1 or 2 weeks.")
    elif command == "team":
        team(g)
    elif command == "forwarder":
        forwarder(g)
    elif command == "unlocks":
        for k, m in UNLOCKS.items():
            print(f"  {g.title(k)}: " + ("unlocked" if g.available(k) else "done, yours when this run is over" if k in g.earned
                                        else f"{m.how} ({min(m.now(g), m.goal):,.0f} of {m.goal:,})"))
    elif command == "giveup":
        confirm(f"End this run, on {g.when(g.week)}?")
        g.give_up()
    else:
        print(HELP)


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else None
    old = saves.load(RUN) if seed is None else None
    if old:
        g = old[0]
    else:
        saves.put_aside(RUN)
        g = Game(seed, saves.unlocked(saves.UNLOCKED))
    print("INTRADE - you import, your partner sells. Try to build a company worth buying.")
    print("Welcome back, your run goes on. Type help to see the commands." if old else HELP)
    while not g.over:
        saves.save(RUN, g)
        status(g)
        try:
            if g.offer is not None:
                g.answer_offer(ask(f"Sell the company for {lc(g.offer)}? y/n", "n").startswith("y"))
                if g.over == "closed":
                    print(g.log[-1])
                elif not g.over:
                    print("You refused. They sell below cost now, and will be back with a lower offer.")
                continue
            words = ask(">").split()
            if words and words[0] in ("quit", "exit"):
                return
            run(g, words[0] if words else "help", words[1:])
        except Refused as e:
            print(e)
    print("\n" + {
        "sold": f"YOU WON! You sold the company for {lc(g.score)} on {g.when(g.week)}.",
        "bankrupt": f"GAME OVER. Bankrupt on {g.when(g.week)}.",
        "closed": f"GAME OVER. The company closed on {g.when(g.week)}, and you got nothing.",
        "arrested": f"GAME OVER. Arrested for smuggling on {g.when(g.week)}. You lost everything.",
        "quit": f"You ended this run on {g.when(g.week)}, with a company worth {lc(g.value())}.",
        "retired": f"RETIREMENT. You retire with a company worth {lc(g.value())}, but you never sold it.",
    }[g.over])
    saves.unlock(saves.UNLOCKED, g.earned)
    RUN.unlink(missing_ok=True)
    print("NEW CARDS for your next runs: " + ", ".join(g.title(k) for k in g.earned) if g.earned else "No new cards this time.")


if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print()
