The game can be played in the terminal (`python3 play.py`) or in the browser (`python3 server.py`). The visual interface is described in [docs/interface.md](docs/interface.md).

# 1. Concept

Tycoon international trade game where you start an importation company and try to make a living through the months. It's heavily inspired on gamedev tycoon and has specific international trade knowledge.

# 2. Mechanics

You will deal with all the technical aspects of the import, while your friend/associate will deal with marketing/sales. First you will choose a type of product to start with, on the selection screen each option has score bars of investment, margin, taxes and complexity.
When selecting the product you will be contacting your freight fowarder which is the only one who informs you about the shipments data, including status, costs of the operation, legal requirements, and the technical proccess.

## Calendar

One turn is one week. Weeks go from 1 to 52 every year, and a run has up to 10 years. The game only says the year when it isn't the current one: "week 12", or "week 3 of year 2".

## The companies

Every company has an invented name and its own logo: the suppliers, the ones that replace them, the big customers, the companies whose shipments you coordinate, and the 7 multinationals (one for each category) that may want to buy yours.

The companies you sign with also have a person who speaks for them, and shows how they feel:
- *Big customers:* very happy from 95% of satisfaction, happy from 80%, worried from 50%, and upset below that. Who leaves says goodbye, and stays in the contracts for 8 weeks
- *Shipments you coordinate:* very happy for 3 weeks after a cargo arrives, worried while nobody tells them about a delay, and upset for 8 weeks after a problem. After that they are calm, but on probation until 6 months have passed

## 2.1 Evolution

Like on a regular company, you will evolve, make more money and choices of improvement can be made.

## Employees and Third Party Companies

Every employee and third party company can be fired and re-hired, with two exceptions: the data analyst can't be fired, and your partner of sales and marketing won't come back if you fire him. After 1 year that you fire him, he will be working with a competitor of what you were importing at the time, if you stay with the same kind of product your sales willbe harmed, if not, you will not be affected.

### Sales and Marketing

Initially, your friend/associate does your sales and marketing, he's consistant, but there are better ones out there. He is the cheapest you can get, but his cost increases each 6 months and the sales performance are stable but don't grow much over time.
You can fire him and hire a better  sales/marketing team, but you'll have to buy him out which is a big cost and he will never return to the company, differently from every other worker or third party company 

*Sales options*

1. *Partner:* where you start. The cheapest, consistent, but doesn't grow much.
2. *Intersales:* a third party company with a fixed monthly price (12,000 LC). They sell faster and negotiate better with the customers when there are cargo delays, so you keep more of them while you have no stock.
3. *Sales manager + team of salesmen:* the best and most expensive solution. You choose how much to pay the manager, from 5,000 to 20,000 LC per month, and how many salesmen to hire (3,000 LC per month each, up to 10).

The manager's salary defines his performance:
- *Customer retention:* a bad manager loses customers when there are delays and can't build a big customer base
- *Price increases:* a good manager can charge above the market and lose fewer sales
- *Team management:* a bad manager loses salesmen to other companies, and you have to hire again

Letting your partner go for any of the other options means buying him out. Intersales, managers and salesmen can be fired and re-hired anytime.

*How sales work*

- Each product category has a monthly demand, which grows or shrinks over time.
- You share that demand with competitors. Your part of it is your *market share*.
- *Categories:* the share that counts is the one of a category, not of a product. There are 7: vehicles and parts, electronics and energy, industrial supplies, food, drinks, health and beauty, leisure and convenience. Your share of a category is the average of your shares of its products, and some weigh much more than others. Some products are in two categories: a main one, and a secondary one where they weigh less
- *The weights are a secret:* they change every game and the player is never told, with one exception: once a year, Omega's supply chain analyst or Keller + Müller's data analyst finds out how much 2 products weigh. What you sell comes first
- Your sales depend on the demand, your price compared to the competitors, the performance of your sales/marketing team and the stock you have available.
- You set any price you want: lower prices sell faster, higher prices give more margin and fewer sales.
- *High prices add to the difficulty of the sale*, and how far you can go compared to the usual price depends on who sells for you. Between the two limits it gets harder little by little:

| Who sells | Harder to sell above | Nobody buys at |
| --- | --- | --- |
| Partner | 100% | 200% |
| Intersales | 150% | 250% |
| Sales manager | 200% | 300% |

- Unsold stock costs storage, and running out of stock gives sales to the competitors.

*Big customers*

Really big customers (example: a supermarket chain for beverages, a meat company for food safety test kits). One of them is enough to sustain the company, but they are harder to retain than the common ones.
- They only come after you hire Intersales or a sales manager, your partner can't bring them. You also need a customer base for the product, and the better the sales team, the more often they come
- They sign a contract for a fixed volume every week (12% to 20% of the market) at a price 5% to 15% below it. Deliveries start 10 weeks after signing, so there's time to import
- They are served first, and their volume counts for your market share
- *Satisfaction:* falls each week you don't deliver everything. If it reaches 0% they leave, and it takes 1 year for another one to look for you for that product
- *Discount:* every 6 months they ask for 5% off. If you refuse, they may leave
- *Competitors:* can take them from you at any time, even if you do everything right
- They leave immediately if you sell oxidized products, and go to the multinational when it starts dumping
- Prohibited products don't have big customers

A good sales team makes them more patient, less likely to leave when you refuse a discount and harder for the competitors to take.

*Coordination contracts*

The "good" way of making extra money: it's honest and steady, but earns less than the grey zone (misdeclaration and prohibited products), which is quick money that usually ends in fines and bankruptcy.

5 companies look for you, at different times, after you receive 3 shipments. They want you to coordinate their international shipments for 6 months, and you can accept or refuse (a refused company comes back after 6 months, one whose contract ended comes back sooner).
- Your freight fowarder does the logistics. The cargo isn't yours, so it doesn't use your RADAR limit or count for the next tier
- Everything goes by air and arrives in 1 or 2 weeks, if there are no problems. You only pay the operational cost, never the products
- You pay the fowarder when the cargo leaves (Keller + Müller: on the monthly invoice). When it arrives, the customer pays the normal market price of that airfreight plus a margin of 8% to 14%. The cheaper your fowarder, the more you keep, so Keller + Müller's airplanes make this a lot more profitable
- *Money on the way:* you only get paid when the cargo arrives, so signing everything without spare money is risky
- *Informing:* when a shipment is delayed you have 2 weeks (or until it arrives) to tell the customer. If you forget, they don't pay your margin
- *Upset customers:* cargo lost (1%), robbed (4%) or 5 or more weeks late. If it happens 2 times in 6 months, they never hire you again. The insurance pays back what you spent on lost cargo, except for 1,500 LC

*Data analyst*

Sales and Marketing can hire a data analyst for 4,000 LC per month. The analyst unlocks a default dashboard with:
- your market share per category (which products are in it, and how much they weigh, is a secret)
- the growing demands per product category
- predictions of demand for the next months (they can be wrong, and don't foresee legal changes)
- graphs of your sales: value per week, sales by product, margin, market share and weeks without stock

In the visual interface the analyst is a character, who comments on your sales when you open the Market: what ran out, what doesn't sell, prices out of the market, what is growing.

*Seasons:* nobody knows from the start in which months a product sells best. You learn it by selling: after 26 weeks with sales of a product (they don't need to be in a row), its best months are unlocked. The analyst also shows the 12 months in a graph. The seasons follow the real imports, but are stronger: in some month every legal product sells at least about 35% more or less than its average.

*Mid-tier data analyst (Omega Trading)*

While you work with Omega Trading, you can hire their data analyst for 8,000 LC per month. It replaces the regular one, and also forecasts the demand of each product 8 weeks ahead. If you leave Omega, a regular one takes the place.

*Senior data analyst (Keller + Müller)*

While you work with Keller + Müller, they offer an in-house senior data analyst for 12,000 LC per month, 3x the price of the regular one. He replaces the regular analyst, and his dashboard is way more precise and detailed:
- predictions are more accurate and reach further ahead
- your market share is also shown per product, not only per category
- a market study every year: how much 2 products weigh in their categories

Without an analyst you only see your own sales, stock and money.

The regular data analyst is hired automatically when the company reaches 1,000,000 LC in total sales, if you haven't hired one before.

You can't fire the data analyst, so hiring one is a permanent cost. You can only upgrade from the regular to the senior one. If you stop working with Keller + Müller, the senior analyst leaves with them and a regular one takes his place.

You can't win the game without a data analyst: your market share can't reach 45% until you hire one.

### Freight fowarder

*How they charge:* the freight fowarder's margin is always inside the price of the shipment. You only see the final price, never the margin, and freight rates change every week, so you never truly know how much they are making.

*Starting margins (hidden from the player, to be tuned):* GSB 8% of the freight, growing 2% per month. Tradexperts 14% of the freight, fixed. Omega Trading 18% of the freight, fixed. Keller + Müller 25% of the whole monthly invoice, fixed.

*GSB* - Your first freight fowarder is GSB which is a small company composed by the surnames of the partners Goldlust Swartzman and Brudermüller
- reliable
- don't follow the news
- make the most mistakes of all three freight fowarders
- mess up the documents of food safety test kits very often (about 60% of the shipments), because the product is too complex for them
- won't improve the shipment costs or efficiency by suggesting new strategies
- Their margin starts as the smallest of the three but increases each month, and can reach and surpass the other two
- they will give you the most attention of them all.
- pay by shipment

*Tradexperts* - Medium sized american freight fowarder
- reliable
- follow the news
- make less mistakes than GSB
- improve shipment costs or efficiency by suggesting new strategies
- Their margin is higher than GSB, but won't change over time
- They have several clients, you won't be the priority
- pay by shipment

*Omega Trading*
- flexible like GSB: accepts any kind of misdeclaration, including prohibited products
- make as few document mistakes as Tradexperts
- don't follow the news
- Their margin is higher than Tradexperts and won't change over time
- pay by shipment
- have a mid-tier data analyst for hire
- have a supply chain analyst for hire (6,000 LC per month, can be fired, only while you work with them), who tells you:
  - what to import: products you sell, and new ones with good margins
  - when to import: the stock level at which you should order again, and how much
  - the safe stock of each product, from how much your sales vary and how long the shipment takes
  - can do the orders for you while you pass 1 to 10 weeks at once. The predictions are never exact
  - ABC analysis: A are the products that make the first 80% of your sales, B up to 95%, C the rest

*The nerves of the supply chain analyst*

The analyst is a little anxious. Lost, late, damaged or held cargo, bad channels, new laws and doing your job for many weeks cause stress, and quiet weeks bring it down.
- Calm: orders close to what is needed, and consolidates orders from the same country
- Anxious: worse predictions, orders too much, uses expensive airfreight, or gets scared and doesn't order
- Too stressed: quits, and Omega takes 4 weeks to have another one for you
- You can give 2 weeks of paid rest, but without advice or orders in that time
- After doing your orders for 30 weeks in total, the analyst is promoted to senior: half of the stress, half of the mistakes, and only 1 week of rest

When something only you can decide comes up (offers, big customers, oxidized products, late suppliers, a broken room, no money), the analyst stops and calls you.

*Keller + Müller*
- reliable
- follow the news
- don't make mistakes
- improve shipment costs and effiency automatically by using secure strategies, will suggest trade-off strategies with big gains and risks
- The most expensive when you hire them, and you won't pay by shipment: they pay the freight, import taxes and storage of every shipment for you, then charge the full value of the month plus their margin on a single monthly invoice
- It works as a short-term credit, but a big invoice can bankrupt you. Until it arrives, the cost of your products is only an estimate
- *Credit extension:* after delivering more than 15 shipments for you (contracts count too), they offer to send the invoice every 8 weeks instead of 4. It ends if you leave them
- Minimum contract of 3 months
- They have their own airplanes: their airfreight costs about half of what the others charge (still more than maritime)
- The price is their downside: it only pays off with high-margin operations, so you can't sustain it in the early game


## Warehouse

Every product takes space, in cubic meters: a quad bike tire 0.06, an electric motorcycle 1.2, a perfume 0.0008. You start with a garage and invest to grow, one tier at a time.

| Tier | Space | Price |
|---|---|---|
| Garage | 60 m³ | yours from the start |
| Small warehouse | 250 m³ | 60,000 LC |
| Big warehouse | 1,000 m³ | 250,000 LC |
| Distribution center | 4,000 m³ | 900,000 LC |

- *No space:* what doesn't fit waits at the port, for 2% of its cost per week, and comes in as you sell. You can't sell what is at the port, and perishables expire there too
- *Keller + Müller's warehouse:* their clients can rent 1,500 m³ more for 1,500 LC per month. It is filled after yours is full. You can only stop renting it, or leave Keller + Müller, when it is empty
- *Supply chain analyst:* only orders what will fit, and says when there is no space

## Money and currencies

- The company's money is the *LC* (local coin). Sales, taxes, salaries, storage and fines are in LC.
- Suppliers and international freight are paid in *Dollar (USD)* or *Euro (EUR)*.
- Exchange rates change every day, so the cost of an order in LC can change between placing it and paying for it.
- *Dollar wallet:* you can buy dollars when the quote is good, and sell them (the bank keeps 1% each way, and selling pays 8% of IOF). Suppliers and freight are paid with your dollars first, and with LC when they run out. A switch keeps your dollars instead: everything is paid in LC, until you turn it back. If you run out of LC, the bank sells your dollars.
- *Politics:* with a left wing president in your country the dollar slowly rises, up to 6 LC, with a right wing one it slowly falls, down to 2 LC in the best cases.
- *Graph:* the data analyst shows how the dollar moved in the last year.

## Home country

The home country follows the Brazilian import system, simplified.

*Import authorization (RADAR):* limits how much you can import every 6 months. You start on the lowest tier, and the upgrades are automatic as the company grows and free. Each tier needs a number of shipments received and a total value traded (what was declared on the shipments received), both are needed:

| Limit every 6 months | Shipments received | Total traded |
|---|---|---|
| USD 50,000 | start | start |
| USD 150,000 | 3 | USD 30,000 |
| USD 400,000 | 6 | USD 150,000 |
| USD 1,000,000 | 12 | USD 500,000 |
| USD 2,500,000 | 20 | USD 1,500,000 |
| unlimited | 30 | USD 4,000,000 |

Each order uses the limit for 26 weeks. Cargo that is lost, robbed or destroyed before the customs gives its part of the limit back, because it was never imported.

*Classification:* every product has an HS code (NCM), which defines its taxes and whether it needs a license.

*Taxes:*
- *II:* import duty, depends on the HS code. Zero for most Argentine products (Mercosur)
- *IPI:* tax on industrialized products
- *PIS/COFINS:* federal contributions on imports
- *ICMS:* state tax, calculated on top of the other taxes
- *AFRMM:* charge over maritime freight only
- *Siscomex fee:* small fixed fee per declaration

*Licenses:* some products need approval from an agency before shipping:
- *ANVISA:* medicine, cosmetics, culture media
- *MAPA:* meat, live animals, rice, beverages, food safety test kits
- *INMETRO:* tires and other products with mandatory certification
- *ANATEL:* cellphones and other wireless devices
- *IBAMA:* products with environmental control
- *Army:* guns and other controlled products

*Agency document check:* the agency checks the documents of every shipment of a product that needs a license, whatever the channel, even green. If the freight fowarder made a mistake, the cargo is held for 1 to 2 weeks and you pay a fine and storage. It doesn't increase the yellow and red channel odds, because it's not the Federal Revenue. After 3 mistakes on the same product within 6 months, the agency suspends your license for that product for 8 weeks, and everything that arrives in this period is held until the suspension ends. A product declared with the wrong HS code doesn't go through this check, unless you're caught.

*Prohibited products:* some products can't be imported legally (eletronic cigarettes, nicotine pouches, used car motors, expired medication, toxic pesticides and unregulated hair growth products). The only way to bring them is to try to bypass the prohibition by misdeclaring them. These shipments have by default +20% chance of yellow channel and +10% chance of red channel, added to the current odds.

*Clearance:* shipment arrives -> import declaration is registered -> taxes are paid -> channel is selected (green, yellow, red or grey) -> cargo is released. Storage is charged for each day the cargo waits.

## Misdeclaration

On every shipment you can declare the truth or ask the freight fowarder and supplier to misdeclare. It's always the player's choice, and different from a document error, which is an accident.

*Ways to misdeclare:*
- *Wrong HS code:* declare a similar product with less taxes or no license (example: car tires as quad bike tires)
  - *To get around a license you don't have:* in a formal shipment, whatever the channel, there's a 40% chance of getting caught. The only downside is a small fine (1,000 LC + 1% of the goods), and you need the license to release the cargo. There are no missing taxes to pay, it doesn't count as an offense and doesn't change the odds of the channels
- *Undervaluing:* declare a lower price to pay less taxes. Suspicious prices call attention: +10% chance of yellow channel
- *Wrong quantity:* declare fewer items than what was shipped
- *Telling the truth about a prohibited product:* automatic grey channel. The whole shipment is seized, including the legal orders consolidated with it
- *Disguised product:* declare a prohibited product as a similar allowed one (example: eletronic cigarettes as eletronic accessories)

*Getting caught, by channel:*
- *Green:* never caught, you keep the savings (except when a wrong HS code hides a license you don't have, see above)
- *Yellow:* can be caught on the documents. Wrong HS code, undervaluing and disguised product are the most exposed
- *Red:* the auditor opens the cargo. Wrong HS code, wrong quantity and disguised product are almost always caught
- *Grey:* always caught, you lose the whole shipment

*Penalties:*
- *Wrong HS code, undervaluing or wrong quantity:* pay the missing taxes plus a fine, and storage while the cargo is held
- *Missing license:* the cargo is retained and you can't get it without the license, plus a fine
- *Prohibited product:* you lose the cargo and pay a fine

*Consequences:*
- Being caught counts as a document error, so it raises the yellow and red channel odds
- Every time you're caught, the next penalties are bigger

*How each freight fowarder reacts:*
- *GSB:* accepts it, but their mistakes make it easier to be caught
- *Omega Trading:* accepts everything, including prohibited products
- *Tradexperts:* accepts small cases, warns you about the risk and refuses prohibited products
- *Keller + Müller:* always refuses

## 2.2 Levels

*There are 2 kinds of natural difficulty increase*

- *probabilistically* each week

- *legal* each three months


## Probabilistic Difficult Increase

*How the odds of each channel change:*

*Yellow Channel:* Yellow channel is documents audit. It starts with 10% odds, which drift randomly by 1% to 2% each week, up or down. Each time the FR Auditor (Federal Revenue) sees document errors, there's a fixed and permanent 5% increase of yellow and red channel odds (red channel overrides yellow channel if both are selected). The drift can't take the odds below the sum of these permanent increases, therefore after the first error it will never reach 0% again

*Red Channel:* Red channel is physical goods audit, starts with 0% odds and will only increase if the auditor finds document errors (prohibited products are the exception, they always add 10%). If the auditor finds issues with the physical product, they will retain it for further inspection (for about 5 days) and you will pay fines and storage while this happens, after that the cargo is released

*Grey Channel:* the chances of grey channel starts on 0% and increases by 1% every red channel you go through. Grey channel can only happen if document errors are found on yellow channel first. If the grey channel is selected you will lose the whole shipment. The exception is a prohibited product declared as what it is: it always goes to the grey channel

## Legal Difficult Increase

There's a new or changed law each three months, announced 4 weeks before by the freight fowarders who follow the news. Every 30 weeks, the chance of one more law in any week goes up by 3% (0% at first, 3% from week 30, 6% from week 60...).

### The factory

It happens once per game. In week 45 of year 2, a multinational starts building a factory in your country, for the legal product you sell the most (in LC). In week 1 of year 3 it starts selling, 15% below the cheapest way of importing that product.
- You lose 10% of your sales of that product every week, big customers included. After 10 weeks nobody buys it from you anymore, and what is left becomes scrap
- If you meet their price, you stop losing sales, but lose money on each import operation. It's useful to get rid of the stock. What they already took doesn't come back, and they lower the price when importing gets cheaper

### Elections

Your country, Canada, France, Germany, Japan and Mexico elect a left or right wing president every 2 years. The election period is the 8 weeks in the middle of the year (the first one is in week 23 of year 2). The other countries always stay the same.

- *When it starts:* extra tariffs, president taxes and new license demands are dropped
- *During the 8 weeks:* only laws that help the trade pass (lower duties, no more license)
- *Results:* the new president of your country makes a speech, which hints at the taxes and the relations to come
- *After the results:* each new president announces their taxes in 2 to 10 weeks

*Right wing president:* 10% to 20% more tax on alcohol, nicotine, pharmaceuticals and food safety test kits.

*Left wing president:* 2% to 5% more tax on a lot of products, and 10% to 20% on motorcycles, car tires and quad bike tires (and cars, when they are in the game).

The president of your country taxes everything you import, the others tax only what you buy from them.

*Relations:* when the president of your country and the other one are from opposite sides, the trade gets harder: 5% higher prices, more delays and more yellow and red channel.

*Dashboard:* with a data analyst you see the governments, relations, taxes and laws in force, and the polls during the election period. Omega's data analyst reads the polls better.


*Random events that can happen at anytime during the gameplay*

- *Barrier:* Measures countries do for various reasons, the most commoon being to protect the domestic market or state a political position

### Cumulative and expirable effects (can take from 3 months to 1 year to expire)

*Tariffs Barrier:* Charge extra tariffs on imports (example: US increases the import tax on japanese motorcycle parts)

*Non Tariff Barrier:* forbid or increase the complexity of an operation to destimulate the importation (example: japan requires an official license and test results of imported rice because of a desease)

### Non Cumulative effects

*Damaged Cargo:* 70% chance of losing from 5% to 30% of the cargo, 20% chance of losing 31% to 60%, 10% chance of losing 100% (If the insurance is hired on the shipment, it will cover the loss, but not every loss is worth activating the insurance because the activation costs money as well)

*Lost Cargo:* 7% chance of happening on maritime freight, 5% chance of happening on land freight

*Robbed Cargo:* 10% chance of happening on land freight, 5% chance of happening on maritime freight

*Delays:* Airfreight: 60% chance of 3 to 7 days delay, Maritime: 3% chance of 3 to 5 weeks delay 

*Refrigeration failure:* only for refrigerated products, 6% chance on maritime freight, 3% chance on airfreight. The whole cargo arrives bad (covered by the insurance)

*Oxidation:* only for eletronics on maritime freight (notebooks, cellphones, eletric motorcycles, eletronic cigarettes, etc), 8% chance. From 20% to 100% of the units arrive oxidized, and you choose what to do with them:
- *Throw them away:* you lose the units, and the insurance covers it if you hired it
- *Sell them anyway:* people will buy for the price, but from there the demand for your product can only decrease, until there's no one willing to buy it from you

## Countries

*Countries you import from*

*China:* low product price, high freight cost, low margin, reliable

*US:* high product price, medium freight cost, medium margin, medium reliability

*Germany:* high product price, medium freight cost, high margin, low reliability

*Dubai:* high product price, medium-high freight cost, high margin, medium reliability

*France:* medium product price, medium freight cost, high margin, low reliability

*Canada:* medium product price, medium freight cost, medium margin, reliable

*Mexico:* low product price, low freight cost, low margin, low reliability

*Argentina:* low product price, low freight cost, medium margin, medium reliability

*Japan:* high product price, high freight cost, high margin, reliable

## Products

*What you can import*

*For all countries:* Car parts, motorcycle parts, cosmetics, notebooks, cellphones, furniture, cars, car tires, quad bike tires, clothes, lab equipment, forklifts, culture media, medicine, beverages, food safety test kits

*China:* eletronic cigarettes, drones, noodles, rice, gingko biloba, eletric motorcycles, eletric cars, smart watches, used car motors, nicotine pouches, cigarettes, unregulated hair growth products

*US:* guns, books, cyberdecks, eletric motorcycles, eletric cars, whisky, rare comic books, airplane parts, eletronic cigarettes, nicotine pouches, cigarettes, toxic pesticides, videogame consoles

*Canada:* nicotine pouches, cigarettes

*Germany:* military clothes, weiss beer, parachutes, nicotine gum, coffee dust

*Dubai:* Luxury phones, Boats, helicopters, airplanes, perfume

*Argentina:* Premium Bovine Meat, Live stock, premium wine, nicotine pouches, expired medication

*France:* Premium ingredients, wine, perfume, premium dresses

*Japan:* rare playcards, rare action figures, noodles, sake, prepared fish, live fishes, videogame consoles, portable videogame consoles

### Sale difficulty

How hard it is to sell a product, whatever its import is like:

| Difficulty | Products | Sales lost with your partner | With Intersales, or a manager alone | With a manager and 5 salesmen |
|---|---|---|---|---|
| *Sells like water* | the prohibited ones | none | none | none |
| *Easy* | quad bike tires, beverages, noodles, brake kits, lentils, medicines, cigarettes | none | none | none |
| *Medium* | car tires, notebooks, toys, Argentine wine, frozen fries, bearings, designer perfume, dates | 25% | 12.5% | none |
| *Hard* | electric motorcycles, test kits, solar panels, precision bearings, premium brake kits, fine wine, tequila, Arabian perfume | *all: your partner can't sell them* | 22.5% | none |

A manager takes away half of the difficulty alone, and each salesman takes 1/5 of the rest. The percentages are of your selling power, against the competitors. The prohibited products also sell without a customer base and have no seasons. All the others have seasons.

*What your partner can't sell:* the hard products only fill the warehouse until you hire Intersales or a sales manager. Nobody tells you this at first. The data analyst notices it, warns you once in the news, and repeats it in the Market while there is stock. With an analyst, the order screen also warns you before you buy.

*The more you sell, the easier it gets:* the difficulty of a product falls as your share of its market grows, and is gone at 40%. At that share your selling power for it is also 25% bigger, because everybody knows you. This works for easy products too, but not for the prohibited ones, and it doesn't help your partner with the hard ones.

### Product difficulty

Prohibited (grey market) products have better margins than common ones and are very easy to sell: demand is high from the first day, without building a customer base. The legal way to get close to those margins is to import more complex products. Regular cigarettes are legal and have a good margin, but need a license and pay huge taxes.

*Refrigerated (example: food safety test kits):* crazy margins and a big, stable market, because every food company needs them to test for allergens, bacteria, fungi, etc. But transport and storage must be refrigerated.
- You need to buy a refrigerated room before ordering (120,000 LC, available after the first RADAR upgrade), and pay its energy every month
- Refrigerated freight is more expensive
- The room can break, and you need to call someone to fix it, which costs about 10,000 LC. If it takes too long, you lose all the refrigerated stock
- The refrigerated transport can also fail, and the products arrive already bad. Insurance covers this loss

*Perishable (example: beverages):* very good margin, but the sales team must sell everything before the limit date. The time in transit and customs also counts, so airfreight can be worth it. What isn't sold until the date is lost.

*Hard with no upside (example: noodles):* perishable and low margin. Not every difficult product is a good deal, and the player has to find that out.

## Suppliers

Each country has its own suppliers, all with invented names (`suppliers.py`). When you order, you choose between them:
- *Price:* compared to the average of the country
- *Delays:* chance of shipping 1 to 3 weeks late (up to 5 with the worst ones)
- *Defects:* chance of 5% to 30% of the units coming bad. You lose them, insurance doesn't cover it
- *Minimum order and deposit:* cheap suppliers ask for more of both
- *Loyalty:* 1% off for every 3 orders delivered by the same supplier, up to 5%

*Each run has its own market:* 25% to 45% of the suppliers you could have aren't there when a run starts, and which ones changes every time. Every 3 months there's a 70% chance of a batch of 1 to 3 of them arriving, but there's always somebody missing. Every product and every open country always has at least one supplier.

*Reliability:* suppliers that aren't reliable are cheaper. They ship late more often, and the worst ones up to 5 weeks late instead of 3.

*Price changes:* each supplier can raise, lower or keep the price of each product, 3% to 20% at a time, when its country does it:
- *Every 3 months:* France and Germany
- *Every 6 months:* Dubai, Japan, United States and China
- *Every year:* Mexico
- *Never:* Canada and Argentina

Each product has a lowest and a highest supplier price, 20% to 35% around the average of the country (more for the products that move more in real life). The order screen shows both, and when the next change can come.

*Out of business:* every year, starting 6 months after the first election (week 5 of year 3), 3 to 5 suppliers close. What is already on the way still arrives. They only come back at the end of the next year, or a new supplier takes their place, with other conditions and no loyalty discount. A product never loses all of its suppliers.

## Real data

`trade_data.json` is made by `extract_data.py` from real public data, and the game works offline with it:
- *MDIC Comex Stat:* the price per tonne that each country really sold for in 2025 sets the supplier prices of the products added from it. Ten years of monthly imports set the seasons (example: toys sell best at the end of the year) and how far the supplier prices can go
- *Banco Central (PTAX):* how much the dollar moves every day
- *World Bank (Brent, CC BY 4.0):* how much the freight rates move

Market prices, demands and tax rates are tuned for the game, they are not real.

## Order consolidation

Unlocked by a run (see Unlockables). The supply chain analyst also needs it to consolidate.

You can group maritime orders from the same country in a single shipment, to pay less freight (about 25% less with 2 orders, 35% with 3 or more).

1. Each supplier sends the cargo to the warehouse of the freight fowarder (or their partner) in that country, which takes 1 to 2 weeks. Some are late.
2. All the orders must arrive there before the consolidation, which takes 1 more week.
3. Everything travels and clears customs as one shipment: one problem holds all the cargo. It also counts as one shipment for the RADAR tiers.

*Late supplier:* you choose between waiting, shipping the orders separately, or consolidating what is already there and shipping it. In the last case the late order travels alone, at full price.

*Warehouse:* part of the cargo can be lost there (5% to 20% of one order, covered by the insurance), depending on how organized and trustworthy the warehouse is. The reliability of the country also changes the odds.
- *GSB's partner:* 8% chance
- *Tradexperts' partner:* 4% chance
- *Omega Trading's partner:* 5% chance
- *Keller + Müller's own warehouse:* 1% chance

Perishable products keep getting older while they wait.

## Shipment terms

EXW, FOB, CPT, CIF, DAP

*Modals:*

- *Airfreight:* 1 to 2 weeks, 5x the price of maritime (less than 3x with Keller + Müller)
- *Courier:* 1 to 2 weeks, only for small and light products (eletronic cigarettes, nicotine pouches, expired medication, hair growth products, cigarettes, perfumes and medicines) with less than USD 3,000 of products (without the freight)
  - *Weight and size:* each shipment is one package of up to 30 kg and 120 liters (about 60 x 50 x 40 cm). FDS refuses anything that doesn't fit, so light and small products are the most viable. What fits in one package: 600 eletronic cigarettes, 1,500 nicotine pouches, 200 boxes of expired medication, 250 hair growth products, 80 cartons of cigarettes, 85 perfumes or 100 boxes of medicines. You can send more packages, but each one counts for the sum and for the suspicion
  - *The couriers sum:* customs adds up everything you brought by courier in the last 4 weeks, from any supplier or country, and the total has to be below USD 3,000. Splitting an order in many small ones doesn't help
  - *Informal:* you hire the courier company, *FDS*, directly, not your freight fowarder. On the record it has no commercial purpose and nothing to do with your company, so:
    - it doesn't use your RADAR limit, and doesn't count as a shipment or as value traded for the next tier
    - your fowarder doesn't know about it: no margin, no document mistakes, no refusals (Keller + Müller and Tradexperts can't refuse a prohibited product they never see), and it's never on a monthly invoice
    - there's no insurance and nothing to choose on the declaration
  - The freight is less than half of the airfreight, with almost no fixed cost
  - Simplified taxes: a single 35% on products and freight, whatever the product, instead of all the others
  - Overlooked by customs: the chances of yellow and red channel are 20% of the normal ones, and on green channel nobody asks for the import license
  - *Above the limit:* it stops being informal, and goes on the record of your company (it uses the RADAR limit and counts for the next tier). The courier that takes the sum to USD 3,000 or more is treated as a formal import. You are fined 100% of the value of the products, it always goes to yellow channel (with the import license and the risk of being caught lying), and you have 2 weeks to pay a tariff (the normal airfreight taxes) to release it. If you don't pay, you lose it for good
  - *Suspicion:* each prohibited product can come 5 times by courier without problems beyond the normal odds. After that you are under suspicion for that product until the end of the game: customs opens part of the packages, and confiscates what it finds for good: 30% from the 6th on, 70% from the 10th on, and 100% from the 16th on
- *Maritime:* the time depends on the country
- *Land (only from Argentina):* trucks take 2 weeks and the maritime way 3. It's 30% cheaper than maritime, but it's robbed more often and can be stopped at the border for 1 week (10% chance)

## Unlockables

Like in a roguelike, each game is a *run*, and what you do in a run unlocks things for the next ones. Countries, products, suppliers, Omega Trading, Omega's analysts, Keller + Müller and the dollar wallet are cards. Each card has a milestone, and it has to be reached inside one run.

- *During the run:* the news says that you reached a milestone. What it unlocks can't be used yet
- *When the run is over*, for any reason, you get the cards face down, and turn them. They work from the next run on, forever
- You can end a run whenever you want, and still get its cards
- *Always open:* the United States and Argentina, GSB and Tradexperts, the regular data analyst, at least one supplier for each product of each country, and 6 products: quad bike tires, car tires, notebooks, beverages, Argentine wine and lentils
- What is locked doesn't exist in that run: it doesn't count in the market share of the category, and new laws don't talk about it

| Card | Milestone |
|---|---|
| **Countries** | |
| China | Receive 3 shipments |
| Mexico | Get your first RADAR upgrade |
| Canada | Get 2 import licenses |
| Germany | Receive 10 shipments |
| France | Sell 1,000,000 LC in total |
| Dubai | Trade USD 300,000 in total |
| Japan | Receive 20 shipments |
| **Products** | |
| Eletric motorcycles | Reach the USD 150,000 RADAR tier |
| Brake kits | Sell car tires for 10 weeks |
| Premium brake kits | Sell brake kits for 20 weeks |
| Solar panels | Sell notebooks for 20 weeks |
| Bearings (box) | Sell 4 different products |
| Precision bearings (box) | Sell bearings for 20 weeks |
| Noodles | Sell beverages for 10 weeks |
| Frozen fries (box) | Receive 5 orders from Argentina |
| Dates (5 kg) | Sell lentils for 20 weeks |
| Fine wine (6 bottles) | Sell Argentine wine for 15 weeks |
| Tequila (6 bottles) | Sell fine wine for 15 weeks |
| Toys (box) | Get 3 import licenses |
| Medicines (box) | Get 4 import licenses |
| Designer perfume | Have 500,000 LC in cash |
| Arabian perfume | Sell designer perfume for 15 weeks |
| Food safety test kits | Buy a refrigerated room (after the first RADAR upgrade) |
| Cigarettes (carton) | Reach the end of the first elections, in week 31 of year 2 |
| The grey zone | Get away with a misdeclaration |
| **Suppliers** | |
| Ohmbrook Surplus | Receive 5 orders from the United States |
| Candlewick Biosupply | Sell food safety test kits for 15 weeks |
| Ten Rivers Factory Group | Receive 10 orders from China |
| Voltpanda Devices | Receive 20 orders from China |
| Jade Kettle Foods | Sell noodles for 10 weeks |
| Brightox Quality Works | Throw away oxidized units instead of selling them |
| Rust Dragon Salvage | Get raided by the police |
| Zahnwerk Nordtal | Receive 5 orders from Germany |
| Golden Dhow General Trading | Receive 5 orders from Dubai |
| Soindoux Génériques | Sell medicines for 15 weeks |
| Caves du Coteau Vert | Receive 5 orders from France |
| Rivesaline Parfums | Receive 10 orders from France |
| Northfork Pulses | Receive 5 orders from Canada |
| Tres Comales Export | Receive 5 orders from Mexico |
| Bodegas Cuatro Vientos | Receive 10 orders from Argentina |
| **Services** | |
| Dollar wallet | Trade USD 50,000 in total |
| Omega Trading | Sell 3,000,000 LC in total |
| Consolidated shipments | Have 4 shipments on the way at the same time |
| Omega's analysts | Work with Omega Trading for 26 weeks |
| Keller + Müller | Reach week 39 of year 2, or the USD 1,000,000 RADAR tier |

The grey zone opens all the prohibited products at once.

*Legal for some weeks:* after you unlock the prohibited products, in every election period the current president allows from 1 to 4 of them, to get votes. The ban is back 2 months (8 weeks) after the elections. Meanwhile they are normal products: any forwarder brings them, with honest documents, and the police doesn't count them. What is still on the way when the ban comes back is prohibited again, and seized if it was declared as what it is. What you sell from that week on counts for the police, but what you sold before doesn't. The supply chain analyst never orders them.

*Saving:* the run is saved after every move, and goes on from there when the game is opened again. There is only one save, so nothing can be undone.

## End game

1. *Market share:* the game enters its last phase when you have at least 45% of market share in one category of products and sold at least 60,000,000 LC in the last year. Both are needed: no company will buy you with only one of them. You need a data analyst for this phase to start, because without one your market share stays below 45%.
2. *Offer:* a multinational offers to buy your company to use it for distribution. If you accept, the game ends.
3. *Dumping:* if you refuse, they sell the same product below cost to harm your operation. Your sales and margins fall and you start losing money.
4. *Lower offers:* they come back with new offers, each one lower than the last, to buy you out of your loss. The fourth offer is the last one: if you refuse it, the company closes and you get nothing.

*Retirement:* the game lasts 10 years. If you haven't sold the company until then, you retire. It's an ending, but not a win.

There's no way out of this phase, you can't compete with a multinational giant. The first offer is the best one, and the final decision is when to sell. If you run out of money before selling, the company goes bankrupt.

The final score is based on the sale price.

*Police (the end game of the prohibited products):* selling prohibited products never leads to an offer from the multinational. What counts is your market share of each prohibited product, added up (10% of one and 15% of another = 25%):

| Police | Always comes at | You lose |
|---|---|---|
| 1st raid | 30% | 30% of your LC |
| 2nd raid | 45% | 50% of your LC |
| after 2 raids | 50% | you are arrested, and the game ends with nothing |

- *Reported:* from 20% on, a competitor can also report you before those limits. The chance is 3% on the first week and grows 3% each week. It counts as a raid, but never gets you arrested. Selling less makes the risk go down
- *Every raid:* the police takes all the prohibited products in stock and all the dollars in your wallet. With a negative balance, the debt grows by the same 30% or 50%
- *Frozen account:* for 4 weeks you can't import, sign contracts, send contract shipments or buy dollars. What was already on the way still arrives
- After a raid your share of those markets starts again from zero

## Gameplay Example

Super Imports was founded by kevin (importer) and dave (marketng/sales). Kevin decided to start importing car tires and quad bike tires from US, because the HS code for quad bike tires has less taxes than car tires and don't require import license.
Kevin said to the freight fowarder and supplier to declare all tires as quad bike tires on the docs, they did and every maritime shipment arrived on green channel for weeks forward. One shipment went wrong and entered on Yellow channel, the auditor saw the description of one of the invoice items as car tire, because of that, you were fined and couldn't  get the products because you didn't have the import license for that.

Because of that, you send another order to import a quarter of what you did to go by airfreight. The booking was delayed by 2 days, but in about one week and a half the tires arrived. On the next shipments Kevin ordered only quad bike tires so he didn't lose the cargo again.
after 3 months, Kevin changed suppliers and the new one informed him that the government decided to end the license of importation for car tires, because o that, Kevin started importing both again declaring them the right way.

A year after that, he had enough money to import eletric cars from china, so he did that. A month after, the government decided to put the license need for both kinds of tires.
