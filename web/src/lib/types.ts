import type { Mood } from './people'

// What server.py sends. A field with "?" only comes when the right analyst works for you.

export type Section = 'order' | 'market' | 'ships' | 'radar' | 'dashboard' | 'contracts' | 'company'
export type Mode = 'sea' | 'air' | 'land' | 'courier'

export interface Declaration { key: string; label: string; note: string }

export interface Product {
  key: string; name: string; cold: boolean; shelf: number; needsLicense: boolean; prohibited: boolean; legalUntil?: number | null
  /** How hard it is to sell. base: part of the sales lost with nobody to sell it, now: with who sells for you today, null: nobody knows yet why it doesn't sell. blocked: your partner can't sell it. */
  difficulty?: { level: 'water' | 'easy' | 'medium' | 'hard'; base: number; now: number | null; blocked?: boolean }
  /** Cubic meters of each unit, and units waiting at the port. */
  /** The usual selling price, the difficulty that your price adds (1: nobody buys), and the lowest and highest supplier price of each country. */
  usual?: number; extra?: number; range?: Record<string, [number, number]>
  volume?: number; port?: number; market: number
  /** How close you are to knowing its seasons. The 12 months only come when you do, compared to an average of 1. */
  season?: { weeks: number; need: number; months: number[] | null }
  courierMax: number | null; bestMonth: number | null; origins: Record<string, number | null>
  qty: number; cost: number; price: number; sold: number; trust: number; sellBy: number | null; mine: boolean; license: string
  factory: { opens: number; open: boolean; price: number | null; taken: number } | null
  declarations: Declaration[]
  share?: number; demand?: number; trend?: number | null; forecast?: number | null
}

export interface Supplier {
  id: string; name: string; country: string; deposit: number; minimum: number; delays: string; defects: string; loyalty: number
  prices: Record<string, number>
  /** The last change of each price, when there was one. */
  moves?: Record<string, number>
}

export interface Country { key: string; name: string; available: boolean; unlock: string; sea: number; land: number | null
  /** Week when its suppliers can change their prices, null if they never do. */
  review?: number | null }

export interface Shipment {
  id: number; product: string; name: string; qty: number; country: string; mode: Mode
  state: 'supplier' | 'warehouse' | 'transit' | 'customs' | 'held'
  supplier: string; carrier: string; ordered: number; arrives: number; release: number; due: number; deadline: number; insured: boolean
  group: number | null
}

export interface Group { id: number; country: string; state: string; due: number; asked: boolean; ready: number; total: number }
export interface Cargo { id: number; client: string; cargo: string; country: string; arrives: number; late: number; tell: boolean }

export interface Client {
  name: string; cargo: string; country: string; every: number; until: number; answer: number; lost: boolean; margin: number; upset: boolean; feeling: Mood; says: string
  cost?: number; pays?: number
}

export interface Customer {
  key: string; name: string; product: string; qty: number; price: number; cost: number; market: number; proposal: boolean
  expires: number; start: number; mood: number; asking: boolean; about: string; feeling: Mood; says: string
}

/** A big customer who left some weeks ago. */
export interface Goodbye { key: string; name: string; week: number; reason: string; says: string }

export interface Advice {
  key: string; name: string; abc: string; week: number; stock: number; coming: number; safety: number; point: number; country: string
  supplier: string; supplierName: string; wait: number | null; qty: number; unit: number; license: boolean; doomed: boolean
}

export interface Idea {
  key: string; name: string; supplier: string; supplierName: string; country: string; unit: number; margin: number
  license: boolean; perishable: boolean
}

export interface Government {
  key: string; name: string; side: 'left' | 'right'; tense: boolean; right: number | null; taxes: { name: string; rate: number }[]
}

export interface SalesWeek { week: number; units: number; value: number; market: number; left: number; cost: number }
export interface Sales { key: string; name: string; weeks: SalesWeek[] }
export interface Line { mood: 'good' | 'bad' | 'info'; key: string | null; text: string }

export interface News { id: number; week: number; text: string; mood: 'good' | 'bad' | 'info' }

/** Something that a run unlocks for the next ones. earned: in this run, so the card comes when it is over. */
export interface Card {
  key: string; kind: 'country' | 'product' | 'supplier' | 'service'; name: string; about: string; how: string; state: 'open' | 'earned' | 'locked'
  country: string | null; now: number; goal: number
}

/** Everything in cubic meters. */
export interface Warehouse {
  tier: number; tiers: { name: string; size: number; price: number }[]; stored: number; capacity: number; coming: number
  rented: boolean; rent: number; rentSize: number; portFee: number
  port: { name: string; qty: number; volume: number; fee: number }[]; goods: { key: string; name: string; qty: number; volume: number }[]
}

export interface GameState {
  week: number; cash: number; usd: number; over: null | 'sold' | 'bankrupt' | 'closed' | 'arrested' | 'retired' | 'quit'; score: number
  value: number | null; offer: number | null; lastOffer: boolean; frozen: number | null; committed: number; yearSales: number; salesCost: number
  /** pays: the dollars pay for suppliers and freight first. false: they are kept, and everything is paid in LC */
  wallet: { usd: number; cost: number; buy: number; sell: number; iof: number; pays?: boolean }
  dollar: number[] | null
  radar: {
    tier: number; limit: number | null; left: number | null; received: number; traded: number; coming: number; back: [number, number][]
    tiers: { limit: number | null; shipments: number; usd: number }[]
  }
  election: { left: number | null; next: number; length: number }
  invoice: { owed: number; week: number } | null
  countries: Country[]; products: Product[]; suppliers: Supplier[]; shipments: Shipment[]; groups: Group[]; cargos: Cargo[]
  clients: Client[]; customers: Customer[]
  oxidized: { name: string; qty: number; insured: boolean }[]
  forwarder: { key: string; name: string; monthly: boolean; until: number | null; credit: null | 'offered' | 'on' }
  forwarders: { key: string; name: string; about: string; monthly: boolean; available: boolean; unlock: string }[]
  team: { kind: 'partner' | 'intersales' | 'manager'; salary: number; salesmen: number }
  /** Week of the next batch of suppliers, and how far from the usual price who sells for you can go. */
  nextBatch?: number; pricing?: { start: number; stop: number }
  gone?: Goodbye[]; buyer?: string | null
  warehouse?: Warehouse
  room: { owned: boolean; broken: boolean; repairing: boolean }
  analyst: null | 'regular' | 'omega' | 'km'
  /** Your share of each category. How much each product counts is a secret, except for the ones in "studied". */
  categories?: { key: string; name: string; share: number }[] | null
  goal?: number; nextStudy?: number | null
  studied?: { key: string; name: string; weighs: { category: string; part: number }[] }[]
  supply: { senior: boolean; mood: string; back: number | null } | null
  supplyWait: number | null
  insights: { advice: Advice[]; ideas: Idea[] } | null
  dashboard: {
    governments: Government[]; noElections: string[]; closed: { name: string; until: number }[]
    laws: { name: string; rate: number; until: number }[]
  } | null
  sales?: Sales[] | null
  talk?: Line[] | null
  police: { share: number; limit: number; raids: number } | null
  courier: { left: number; limit: number; weeks: number; tax: number; kg: number; liters: number }
  collection?: Card[]
  /** What still has to be done to have them, or null. */
  locks?: Record<'wallet' | 'omega_analysts' | 'consolidation', string | null>
  /** resumed: the server started from a saved run. saved: false when the file couldn't be written. */
  resumed?: boolean; saved?: boolean; sales_total?: number
  costs: Record<'license' | 'licenseWeeks' | 'analyst' | 'omegaAnalyst' | 'kmAnalyst' | 'supply' | 'room' | 'energy' | 'repair' | 'buyout' | 'contractWeeks'
    | 'groupMax' | 'groupWeeks' | 'clientWeeks' | 'accountStart', number>
  needs: { section: Section; text: string }[]
  news: News[]
}

export interface Quote {
  goods: number; goodsUsd: number; freight: number | null; taxes: number | null; services: number; monthly: boolean; total: number; unit: number
  market: number; deposit: number; cashAfter: number; committed: number; affordable: number; weeks: number; warnings: string[]; volume?: number; free?: number; fits?: number
  refused: string | null
}

export interface GroupQuote { full: number; freight: number; cashAfter: number; deposit: number; warnings: string[]; refused: string | null }
