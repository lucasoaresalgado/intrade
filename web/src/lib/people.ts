// The people of the game, drawn by code at 64x64, in layers: background, hair behind, body, head, face, hair in front.
// The light always comes from the top left. The dark tones go to purple and the light ones to yellow, like the sunset.

export const SIZE = 64
/** joy and upset are the strong ones: laughing and jumping, red and shaking the head. */
export type Mood = 'good' | 'bad' | 'info' | 'joy' | 'upset'
export interface Pose {
  mood: Mood
  /** 0 open, 1 half closed, 2 closed */
  lids: number
  /** 0 closed, 1 a bit open, 2 open */
  mouth: number
  gaze: number
  /** How many pixels the body and the head go down with the breathing. */
  body: number
  head: number
  /** How many pixels the head goes to the side, to say no. */
  turn?: number
  /** Time in seconds, for the background and what moves alone. */
  time: number
}

type Point = [number, number]
type Hair = 'cap' | 'bun' | 'slick' | 'side' | 'curly' | 'bob' | 'tail' | 'short' | 'quiff' | 'afro' | 'long' | 'bald' | 'chef' | 'helmet'
type Clothes = 'suit' | 'hoodie' | 'sweater' | 'plaid' | 'vest' | 'apron'
interface Look {
  skin: string; hair: string; style: Hair; eyes: string; clothes: Clothes; cloth: string; shirt: string; tie?: string
  back: [string, string, string]
  /** Half of the width of the head, and how wide the jaw is, from 0 to 1. */
  wide: number; jaw: number
  glasses?: string; round?: boolean; tinted?: boolean; beard?: 'full' | 'stubble' | 'moustache'; lips?: string; lashes?: boolean
  headset?: boolean; earring?: string; tired?: boolean; old?: boolean; pencil?: boolean; pin?: string; cap?: string; freckles?: boolean
}

export const PEOPLE = {
  gsb: { skin: '#d99a6c', hair: '#4a2f28', style: 'cap', eyes: '#6b4a2b', clothes: 'vest', cloth: '#e2683c', shirt: '#8e9ab8', back: ['#23406f', '#2f5a94', '#4a86bd'], wide: 12.5, jaw: 0.74, beard: 'stubble', cap: '#f0b02e' },
  tradexperts: { skin: '#b9744c', hair: '#3a2230', style: 'bun', eyes: '#3f7a52', clothes: 'suit', cloth: '#2b7a7c', shirt: '#f3ead8', back: ['#17434f', '#1f6468', '#3f9184'], wide: 11.5, jaw: 0.56, lips: '#b8434a', lashes: true, headset: true, earring: '#ffd76b' },
  omega: { skin: '#e6b48c', hair: '#23233c', style: 'slick', eyes: '#7a4fb0', clothes: 'suit', cloth: '#5b3a8c', shirt: '#241c38', tie: '#f2ab27', back: ['#2b1b52', '#4a2b7c', '#7a45a8'], wide: 11.8, jaw: 0.62, glasses: '#f2ab27', tinted: true },
  km: { skin: '#eebd9a', hair: '#b9bfcc', style: 'side', eyes: '#4b83b8', clothes: 'suit', cloth: '#2c3a63', shirt: '#f5f0e2', tie: '#a5303c', back: ['#5a2f2a', '#87503a', '#b98045'], wide: 12.2, jaw: 0.72, glasses: '#d9a441', round: true, beard: 'moustache', old: true, pin: '#ffd76b' },
  analyst: { skin: '#efb78b', hair: '#8a4f2c', style: 'curly', eyes: '#3f8a5c', clothes: 'hoodie', cloth: '#3f9a52', shirt: '#f3ead8', back: ['#173f44', '#1f6257', '#3d9270'], wide: 12.2, jaw: 0.64, glasses: '#2a2745', freckles: true },
  omegaAnalyst: { skin: '#f0c39c', hair: '#2a2140', style: 'bob', eyes: '#5a4632', clothes: 'suit', cloth: '#7a4fb0', shirt: '#f3ead8', back: ['#232a63', '#3a4596', '#6677c4'], wide: 11.6, jaw: 0.56, glasses: '#e05a7c', round: true, lips: '#c8525c', lashes: true },
  kmAnalyst: { skin: '#dba27c', hair: '#8d93a8', style: 'bun', eyes: '#4a7a5c', clothes: 'suit', cloth: '#3a4a78', shirt: '#f5f0e2', back: ['#4f2a2c', '#7c4a3c', '#ad7a4a'], wide: 11.6, jaw: 0.6, glasses: '#c8323a', round: true, lips: '#a8404c', lashes: true, earring: '#ffd76b', pin: '#ffd76b' },
  supply: { skin: '#f3c4a2', hair: '#c4582c', style: 'tail', eyes: '#3f7f96', clothes: 'sweater', cloth: '#d79a2b', shirt: '#f3ead8', back: ['#472a55', '#6b3b68', '#9a5a78'], wide: 11.6, jaw: 0.58, lips: '#cf6a5c', lashes: true, tired: true, pencil: true, freckles: true },
  partner: { skin: '#c98557', hair: '#33241f', style: 'short', eyes: '#5a3a22', clothes: 'plaid', cloth: '#b8383c', shirt: '#f3ead8', back: ['#5b2c1f', '#94502a', '#cf8a3c'], wide: 12.8, jaw: 0.76, beard: 'full' },
  intersales: { skin: '#f2bf93', hair: '#e0a63a', style: 'quiff', eyes: '#2f8fe0', clothes: 'suit', cloth: '#c8415a', shirt: '#f7f0df', tie: '#2f8fe0', back: ['#1c4f7c', '#2a7fae', '#5fb6cf'], wide: 12, jaw: 0.7 },
  manager: { skin: '#84503a', hair: '#2a1c26', style: 'afro', eyes: '#4a2c1c', clothes: 'suit', cloth: '#7c2843', shirt: '#f3ead8', back: ['#54331c', '#8f6024', '#d09a35'], wide: 11.8, jaw: 0.6, lips: '#a33c46', lashes: true, earring: '#ffd76b', pin: '#ffd76b' },
  // the suppliers of the cards, at home
  ohmbrook: { skin: '#e0a47c', hair: '#6b4a36', style: 'cap', eyes: '#4b6a8a', clothes: 'plaid', cloth: '#3f6a8c', shirt: '#e8dcc4', back: ['#4a2f28', '#7c4a30', '#b8783c'], wide: 12.9, jaw: 0.8, beard: 'full', cap: '#7a8a4a' },
  candlewick: { skin: '#8c5a40', hair: '#1f1a2c', style: 'bun', eyes: '#4a3226', clothes: 'suit', cloth: '#e8ecf0', shirt: '#7fc4c0', back: ['#1c4a52', '#2f7a78', '#6fbfae'], wide: 11.5, jaw: 0.56, glasses: '#2a2745', lips: '#a33c46', lashes: true, pencil: true },
  tenrivers: { skin: '#eec39a', hair: '#1c1a2a', style: 'short', eyes: '#3a2a22', clothes: 'vest', cloth: '#c83a3a', shirt: '#e8dcc4', back: ['#5a1c24', '#9a2f30', '#dc7a3c'], wide: 12.6, jaw: 0.72 },
  voltpanda: { skin: '#f3cfa8', hair: '#35d0c0', style: 'quiff', eyes: '#2a2440', clothes: 'hoodie', cloth: '#22263c', shirt: '#f3ead8', back: ['#141a3c', '#23407c', '#35a0c0'], wide: 11.7, jaw: 0.56, headset: true, earring: '#35d0c0' },
  jadekettle: { skin: '#eab98c', hair: '#c4c8d0', style: 'bun', eyes: '#3a2a22', clothes: 'sweater', cloth: '#3f9a72', shirt: '#f3ead8', back: ['#1c4434', '#2f7452', '#7ab874'], wide: 12, jaw: 0.64, lips: '#b8564a', lashes: true, old: true, earring: '#7ad8a0' },
  brightox: { skin: '#f0c8a0', hair: '#2a1f30', style: 'side', eyes: '#3a2a22', clothes: 'suit', cloth: '#d8a030', shirt: '#fff8e8', tie: '#a5303c', back: ['#6a3a14', '#b8701c', '#f2c050'], wide: 12, jaw: 0.68, glasses: '#d9a441', pin: '#ffffff' },
  rustdragon: { skin: '#c98d62', hair: '#3a2420', style: 'slick', eyes: '#a04028', clothes: 'vest', cloth: '#7a4a34', shirt: '#4a4a5a', back: ['#2a1a1c', '#5c2c22', '#a04a28'], wide: 12.8, jaw: 0.8, beard: 'stubble', glasses: '#8a8a9a', tinted: true, earring: '#c0c4cc' },
  zahnwerk: { skin: '#f2c8ac', hair: '#d8b468', style: 'bob', eyes: '#4b83b8', clothes: 'vest', cloth: '#3a4658', shirt: '#d8dce4', back: ['#1f2733', '#3c4a5c', '#8a98a8'], wide: 11.8, jaw: 0.64, lips: '#b8564a', lashes: true, pencil: true },
  goldendhow: { skin: '#b57a50', hair: '#1f1a24', style: 'slick', eyes: '#5a3a22', clothes: 'suit', cloth: '#f0e8d8', shirt: '#fffaf0', back: ['#5a3a1c', '#a87428', '#f0c860'], wide: 12.2, jaw: 0.7, beard: 'full', pin: '#ffd76b' },
  soindoux: { skin: '#f2cdb0', hair: '#a8502c', style: 'curly', eyes: '#4a8a6a', clothes: 'suit', cloth: '#f0f0f4', shirt: '#7fb4e0', back: ['#233a6a', '#3f68a8', '#9cc4ec'], wide: 11.8, jaw: 0.58, freckles: true, tired: true, lips: '#c8525c', lashes: true },
  coteauvert: { skin: '#e2a682', hair: '#7a7a84', style: 'side', eyes: '#5a6a3a', clothes: 'plaid', cloth: '#6a2c4c', shirt: '#f3ead8', back: ['#2a3a1c', '#5a7230', '#b8b050'], wide: 12.6, jaw: 0.76, beard: 'moustache', old: true },
  rivesaline: { skin: '#6e4632', hair: '#1c1624', style: 'afro', eyes: '#3a2418', clothes: 'suit', cloth: '#d86a94', shirt: '#fff0f0', back: ['#4a1c4a', '#8c3a78', '#e08ab0'], wide: 11.6, jaw: 0.56, lips: '#d0405c', lashes: true, earring: '#ffd76b' },
  northfork: { skin: '#f0c4a4', hair: '#c88a3c', style: 'cap', eyes: '#4b83b8', clothes: 'plaid', cloth: '#c0392f', shirt: '#f3ead8', back: ['#1f3f34', '#3a6a4a', '#d8a850'], wide: 12.6, jaw: 0.74, beard: 'full', cap: '#c0392f' },
  trescomales: { skin: '#bd7a50', hair: '#241a20', style: 'tail', eyes: '#3a2418', clothes: 'sweater', cloth: '#2f9a8c', shirt: '#f3ead8', back: ['#5a2440', '#a83c50', '#f09048'], wide: 11.8, jaw: 0.6, lips: '#c83a44', lashes: true, earring: '#ff7a3c' },
  cuatrovientos: { skin: '#dba27c', hair: '#4a3024', style: 'curly', eyes: '#4a6a8a', clothes: 'sweater', cloth: '#5c84b0', shirt: '#f3ead8', back: ['#23406f', '#4a7ab0', '#a8d0e8'], wide: 12.3, jaw: 0.7, beard: 'stubble' },
  // who signs for the big customers
  c_quad: { skin: '#c98d62', hair: '#3a2420', style: 'helmet', eyes: '#5a3a22', clothes: 'vest', cloth: '#d8a030', shirt: '#4a5a3c', back: ['#2c3a24', '#4f6a34', '#a8b04a'], wide: 12.6, jaw: 0.76, beard: 'stubble', cap: '#f0782c' },
  c_car: { skin: '#a5694a', hair: '#2a1a1c', style: 'cap', eyes: '#3a2418', clothes: 'plaid', cloth: '#3f7a3c', shirt: '#f3ead8', back: ['#1f3a28', '#3a6a3c', '#8ab85a'], wide: 11.8, jaw: 0.6, lips: '#b8434a', lashes: true, cap: '#3a8a4c', earring: '#ffd76b' },
  c_notebook: { skin: '#f3cfa8', hair: '#5a3ab8', style: 'bob', eyes: '#3a2a22', clothes: 'hoodie', cloth: '#2f9ab8', shirt: '#fff8e8', back: ['#2a1450', '#5a2ca0', '#a868e0'], wide: 11.6, jaw: 0.56, glasses: '#f2ab27', round: true, lips: '#c8525c', lashes: true },
  c_emoto: { skin: '#8c5a40', hair: '#f2b42c', style: 'quiff', eyes: '#4a2c1c', clothes: 'sweater', cloth: '#2a2a34', shirt: '#ffd04a', back: ['#1c4a6a', '#3a94c0', '#ffd04a'], wide: 11.8, jaw: 0.62, headset: true },
  c_cigarette: { skin: '#dba27c', hair: '#a8a4a0', style: 'slick', eyes: '#6a4a2a', clothes: 'suit', cloth: '#6a4028', shirt: '#e8dcc4', tie: '#c8582c', back: ['#2a1a1c', '#5a3424', '#b8703c'], wide: 12.2, jaw: 0.7, beard: 'moustache', old: true, tired: true },
  c_kit: { skin: '#e8b08c', hair: '#6a3420', style: 'bald', eyes: '#4b6a8a', clothes: 'apron', cloth: '#b82c38', shirt: '#f4f0ea', back: ['#4a1c24', '#8c3a3c', '#e0988c'], wide: 13.2, jaw: 0.84, beard: 'full' },
  c_drink: { skin: '#f2c8a4', hair: '#e8b04a', style: 'curly', eyes: '#2f7ae0', clothes: 'apron', cloth: '#2f6ac8', shirt: '#fff4cc', back: ['#1c3a7a', '#3f78c8', '#ffd86a'], wide: 12, jaw: 0.62, lips: '#cf6a5c', lashes: true, freckles: true },
  c_noodle: { skin: '#eab98c', hair: '#1c1a2a', style: 'chef', eyes: '#3a2a22', clothes: 'apron', cloth: '#f4f0ea', shirt: '#d8442c', back: ['#5a1c14', '#b8402c', '#f8a050'], wide: 12.7, jaw: 0.76, beard: 'moustache' },
  c_wine: { skin: '#b5744c', hair: '#1f1622', style: 'long', eyes: '#3a2418', clothes: 'sweater', cloth: '#1f8a94', shirt: '#fff4e0', back: ['#1c4a5c', '#2f94a0', '#ffd890'], wide: 11.6, jaw: 0.58, lips: '#c8485c', lashes: true, earring: '#ff9a4a' },
  c_finewine: { skin: '#eebd9a', hair: '#4a3a34', style: 'slick', eyes: '#4a7a5c', clothes: 'suit', cloth: '#7a1f3c', shirt: '#fff8ea', tie: '#f0c86a', back: ['#2a1420', '#5a1f34', '#c89a4a'], wide: 11.9, jaw: 0.64, pin: '#f0c86a' },
  c_perfume: { skin: '#f7d3bc', hair: '#e87a9c', style: 'bun', eyes: '#4a8a9a', clothes: 'suit', cloth: '#f4e4e8', shirt: '#f0a0b8', back: ['#6a2c54', '#c0688c', '#ffc8d8'], wide: 11.3, jaw: 0.54, lips: '#d8405c', lashes: true, earring: '#fff0f0', pin: '#fff0f0' },
  c_oud: { skin: '#754a34', hair: '#241626', style: 'afro', eyes: '#c88a2c', clothes: 'suit', cloth: '#0f6a70', shirt: '#ffd05a', back: ['#0f2c3a', '#14606a', '#e0b040'], wide: 11.6, jaw: 0.56, lips: '#a83c6c', lashes: true, earring: '#ffd05a' },
  c_solar: { skin: '#f3c8ac', hair: '#d8a050', style: 'helmet', eyes: '#3f8ac0', clothes: 'sweater', cloth: '#e8ecf0', shirt: '#ffffff', back: ['#2c5a78', '#5aa0c4', '#d0ecf8'], wide: 12.5, jaw: 0.74, beard: 'full', cap: '#f4f4f0' },
  c_bearing: { skin: '#d09468', hair: '#7a3420', style: 'helmet', eyes: '#4a6a3a', clothes: 'vest', cloth: '#f07a2c', shirt: '#3a4458', back: ['#26262c', '#5a4a2c', '#d8a428'], wide: 11.8, jaw: 0.62, lips: '#b8564a', lashes: true, cap: '#ffc93c', freckles: true },
  c_precision: { skin: '#e8bc9c', hair: '#d0d0d8', style: 'cap', eyes: '#4b83b8', clothes: 'suit', cloth: '#26406c', shirt: '#dce4f0', tie: '#c8323a', back: ['#14244a', '#30589c', '#90bce8'], wide: 12.1, jaw: 0.68, beard: 'moustache', old: true, cap: '#26406c', pin: '#ffd76b' },
  c_toy: { skin: '#f0c39c', hair: '#e0409c', style: 'curly', eyes: '#30a0c0', clothes: 'hoodie', cloth: '#ffc93c', shirt: '#30b8e0', back: ['#3a2a7a', '#7a4ac8', '#58d0e8'], wide: 11.9, jaw: 0.6, glasses: '#30b8e0', round: true, freckles: true, lips: '#e0508c', lashes: true },
  c_brake: { skin: '#9a6040', hair: '#241a1c', style: 'short', eyes: '#3a2418', clothes: 'vest', cloth: '#1f8088', shirt: '#c8ccd4', back: ['#143c44', '#24747c', '#7ac8c0'], wide: 12.6, jaw: 0.76, beard: 'stubble', tired: true, pencil: true },
  c_ceramic: { skin: '#f0c4a4', hair: '#d8282c', style: 'quiff', eyes: '#3a2a3a', clothes: 'hoodie', cloth: '#1c1c26', shirt: '#d8282c', back: ['#1a0c14', '#6a1420', '#e8403c'], wide: 11.7, jaw: 0.58, glasses: '#c8ccd8', tinted: true, earring: '#e8ecf4', lips: '#8c2c3c' },
  c_tequila: { skin: '#c4875c', hair: '#2a1f34', style: 'long', eyes: '#c8862c', clothes: 'plaid', cloth: '#5a3a8c', shirt: '#f3ead8', back: ['#1c0f34', '#44246c', '#e09a3c'], wide: 12.3, jaw: 0.7, beard: 'full', earring: '#ffb84a' },
  c_lentil: { skin: '#dca884', hair: '#e4dcd4', style: 'bun', eyes: '#5a7a4a', clothes: 'apron', cloth: '#8a4a28', shirt: '#f0d8a8', back: ['#4a2418', '#94552c', '#f0c060'], wide: 12.2, jaw: 0.66, lips: '#b8564a', lashes: true, old: true, glasses: '#8a5a30', round: true },
  c_fries: { skin: '#e4ac80', hair: '#1a1826', style: 'quiff', eyes: '#3a6a9a', clothes: 'apron', cloth: '#e8483c', shirt: '#fff8e8', back: ['#14466a', '#2f94c8', '#ffe08a'], wide: 12.3, jaw: 0.72, beard: 'stubble' },
  c_medicine: { skin: '#efbe98', hair: '#3a5a2c', style: 'tail', eyes: '#2f8a5c', clothes: 'suit', cloth: '#f0f4f2', shirt: '#8ad8a8', back: ['#14442c', '#2a8a58', '#b8e8b0'], wide: 11.6, jaw: 0.58, glasses: '#2a2745', lips: '#cf6a5c', lashes: true, pencil: true, pin: '#3fbf70' },
  c_dates: { skin: '#80503a', hair: '#7a9a3c', style: 'long', eyes: '#5a7a2c', clothes: 'sweater', cloth: '#c89050', shirt: '#f3ead8', back: ['#2c3a1c', '#5f7a30', '#d8c070'], wide: 11.7, jaw: 0.58, freckles: true, lips: '#a8504c', lashes: true, earring: '#8ad05a' },
  // and for the companies whose shipments you coordinate
  aurora: { skin: '#e0a684', hair: '#4a2c28', style: 'bob', eyes: '#6a4a2a', clothes: 'suit', cloth: '#f4f4f8', shirt: '#6ac0c8', back: ['#7a2c3c', '#d8685c', '#ffc890'], wide: 11.6, jaw: 0.58, lips: '#c8485c', lashes: true, tired: true, pin: '#d8485c' },
  trigal: { skin: '#cf8f64', hair: '#e8e0d0', style: 'cap', eyes: '#4a6a8a', clothes: 'plaid', cloth: '#c88a2c', shirt: '#f3ead8', back: ['#2a4a24', '#6a8a34', '#f0d060'], wide: 12.8, jaw: 0.78, beard: 'full', old: true, cap: '#e8c878' },
  brisamar: { skin: '#a86a48', hair: '#1f1a2c', style: 'short', eyes: '#2f8ac0', clothes: 'suit', cloth: '#1c5a9c', shirt: '#c8f0f4', back: ['#0f3a5c', '#1f7aa0', '#7ae0e0'], wide: 11.7, jaw: 0.6, headset: true, lips: '#b8485c', lashes: true, earring: '#7ae0e0' },
  ferrovia: { skin: '#eeb894', hair: '#8a4a28', style: 'cap', eyes: '#5a4a3a', clothes: 'suit', cloth: '#7a2424', shirt: '#f3ead8', tie: '#e0b040', back: ['#3a2c28', '#7a5a44', '#d8b080'], wide: 12.8, jaw: 0.78, beard: 'moustache', cap: '#8c2c2c', pin: '#ffd76b' },
  kitanda: { skin: '#6a4230', hair: '#1c1420', style: 'afro', eyes: '#3a2418', clothes: 'hoodie', cloth: '#20a878', shirt: '#ffe45a', back: ['#0f4438', '#1f8a64', '#e8dc50'], wide: 12.1, jaw: 0.68, glasses: '#ffe45a', beard: 'stubble' },
} satisfies Record<string, Look>

export type Person = keyof typeof PEOPLE
/** Who speaks for each company that you can have a contract with. */
export const CONTACTS: Record<string, { who: Person; name: string }> = {
  'Trilha Brava Quads': { who: 'c_quad', name: 'Nilo' }, 'Jatobá Pneus': { who: 'c_car', name: 'Tereza' }, 'Lumiko Eletro': { who: 'c_notebook', name: 'Aiko' },
  'Zunido Entregas': { who: 'c_emoto', name: 'Davi' }, 'Tabacaria Brasa Velha': { who: 'c_cigarette', name: 'Olavo' }, 'Frigorífico Três Cutelos': { who: 'c_kit', name: 'Bento' },
  'Supermercados Girassol Azul': { who: 'c_drink', name: 'Celeste' }, 'Restaurantes Panela Torta': { who: 'c_noodle', name: 'Gil' }, 'Mercados Vila Caiçara': { who: 'c_wine', name: 'Iara' },
  'Hotéis Solar do Araçá': { who: 'c_finewine', name: 'Augusto' }, 'Cosméticos Flor de Nácar': { who: 'c_perfume', name: 'Pérola' }, 'Magazine Pavão Dourado': { who: 'c_oud', name: 'Safira' },
  'Energia Vento Norte': { who: 'c_solar', name: 'Erik' }, 'Máquinas Ferrabraz': { who: 'c_bearing', name: 'Dora' }, 'Oficina Asa Firme': { who: 'c_precision', name: 'Otto' },
  'Brinquedos Pião Maluco': { who: 'c_toy', name: 'Fifi' }, 'Oficinas Mão na Roda': { who: 'c_brake', name: 'Zeca' }, 'Garagem Relâmpago Rubro': { who: 'c_ceramic', name: 'Rubi' },
  'Bares Coruja Boêmia': { who: 'c_tequila', name: 'Nico' }, 'Empório Grão de Ouro': { who: 'c_lentil', name: 'Jurema' }, 'Burgers Topete': { who: 'c_fries', name: 'Elvio' },
  'Farmácias Boa Folha': { who: 'c_medicine', name: 'Lia' }, 'Empório Raiz Viva': { who: 'c_dates', name: 'Flora' },
  'Hospital Santa Aurora': { who: 'aurora', name: 'Helena' }, 'Trigal Dourado Seeds': { who: 'trigal', name: 'Sebastião' }, 'Brisamar Telecom': { who: 'brisamar', name: 'Marina' },
  'Ferrovia Vale Alto': { who: 'ferrovia', name: 'Anselmo' }, 'Kitanda Eletro': { who: 'kitanda', name: 'Kito' },
}
export const ANALYSTS = {
  regular: { who: 'analyst', title: 'Data analyst' }, omega: { who: 'omegaAnalyst', title: "Omega's data analyst" },
  km: { who: 'kmAnalyst', title: "Keller + Müller's data analyst" },
} as const satisfies Record<string, { who: Person; title: string }>

// colors, as 0xRRGGBB
export const hex = (c: string) => parseInt(c.slice(1), 16)
export const mix = (a: number, b: number, t: number) => {
  const part = (s: number) => Math.round(((a >> s) & 255) * (1 - t) + ((b >> s) & 255) * t) << s
  return part(16) | part(8) | part(0)
}
const SHADE = 0x2a1540, LIGHT = 0xfff0b8, INK = 0x1a1230
/** Six tones, from the darkest to the lightest. The base is the fourth. */
const ramp = (c: string | number) => {
  const b = typeof c === 'string' ? hex(c) : c
  // a dark color shines in its own tone, a light one goes to yellow
  const part = (s: number) => (b >> s) & 255
  const glow = Math.min(2.1, 255 / Math.max(part(16), part(8), part(0)))
  const own = [16, 8, 0].reduce((c, s) => c | (Math.min(255, Math.round(part(s) * glow + 8)) << s), 0)
  const shine = mix(own, LIGHT, Math.min(1, (part(16) * 0.3 + part(8) * 0.6 + part(0) * 0.1) / 190) ** 2)
  return [mix(b, SHADE, 0.7), mix(b, SHADE, 0.46), mix(b, SHADE, 0.23), b, mix(b, shine, 0.3), mix(b, shine, 0.62)]
}

class Layer {
  px = new Int32Array(SIZE * SIZE).fill(-1)
  set(x: number, y: number, c: number) {
    if (x >= 0 && y >= 0 && x < SIZE && y < SIZE) this.px[y * SIZE + x] = c
  }
  get = (x: number, y: number) => (x >= 0 && y >= 0 && x < SIZE && y < SIZE ? this.px[y * SIZE + x] : -1)
  /** Text drawing: each letter is a color of the key, a dot is nothing. */
  stamp(x: number, y: number, rows: string[], key: Record<string, number>) {
    rows.forEach((row, j) => [...row].forEach((c, i) => c in key && this.set(x + i, y + j, key[c])))
  }
  fill(inside: (x: number, y: number) => boolean, tones: number[], light: (x: number, y: number) => number) {
    for (let y = 0; y < SIZE; y++)
      for (let x = 0; x < SIZE; x++) if (inside(x, y)) this.set(x, y, tones[Math.max(0, Math.min(5, Math.floor(light(x, y) * 6)))])
  }
  /** Darkens the border, less on the side of the light. */
  edge(dark: number, soft = dark) {
    const old = this.px.slice()
    const has = (x: number, y: number) => y >= SIZE || (x >= 0 && y >= 0 && x < SIZE && old[y * SIZE + x] >= 0)
    for (let y = 0; y < SIZE; y++)
      for (let x = 0; x < SIZE; x++) {
        if (!has(x, y)) continue
        if (!has(x + 1, y) || !has(x, y + 1)) this.set(x, y, dark)
        else if (!has(x - 1, y) || !has(x, y - 1)) this.set(x, y, soft)
      }
  }
}

/** A closed curve that passes through all the points. */
function blob(points: Point[]) {
  const line: Point[] = []
  const n = points.length
  for (let i = 0; i < n; i++) {
    const [a, b, c, d] = [-1, 0, 1, 2].map((k) => points[(i + k + n) % n])
    for (let k = 0; k < 8; k++) {
      const t = k / 8
      const at = (j: 0 | 1) => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t)
      line.push([at(0), at(1)])
    }
  }
  return (x: number, y: number) => {
    let inside = false
    for (let i = 0, j = line.length - 1; i < line.length; j = i++) {
      const [ax, ay] = line[i], [bx, by] = line[j]
      if (ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax) inside = !inside
    }
    return inside
  }
}
const oval = (cx: number, cy: number, rx: number, ry: number) => (x: number, y: number) => ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1

const CX = 31.5, TOP = 14, CHIN = 46, TURN = 2      // the faces look a bit to the right, where the text is

function headWidth(look: Look, y: number) {
  const t = (y - TOP) / (CHIN - TOP)
  if (t < 0 || t > 1) return -1
  if (t < 0.42) return look.wide * Math.sqrt(1 - ((0.42 - t) / 0.42) ** 2.3)
  const u = (t - 0.42) / 0.58
  return look.wide * (1 - (1 - look.jaw) * u ** 1.9) * Math.sqrt(1 - u ** 7)
}

/** Strands that leave from a point, with a band of shine. */
const strands = (cx: number, cy: number, many: number, shine: number) => (x: number, y: number) => {
  const a = Math.atan2(y - cy, x - cx), r = Math.hypot(x - cx, y - cy)
  return 0.5 - (x - CX) * 0.011 - (y - 22) * 0.008 + 0.1 * Math.sin(a * many + r * 0.25) + 0.24 * Math.exp(-(((r - shine) / 1.7) ** 2)) * (a < -0.7 ? 1 : 0.3)
}

const BACK: Partial<Record<Hair, Point[]>> = {
  bun: [[24, 13], [23, 6], [30, 2], [38, 5], [40, 12], [45, 20], [44, 34], [20, 34], [19, 20]],
  bob: [[31, 9], [44, 13], [48, 25], [48, 40], [45, 46], [36, 46], [26, 46], [18, 46], [15, 39], [16, 24], [20, 13]],
  tail: [[30, 9], [43, 12], [49, 14], [55, 21], [55, 34], [51, 45], [47, 40], [48, 29], [44, 24], [42, 36], [21, 36], [18, 22], [21, 12]],
  long: [[31, 8], [44, 12], [49, 23], [51, 38], [54, 52], [50, 63], [13, 63], [9, 52], [12, 38], [14, 23], [19, 12]],
  afro: [[31, 3], [43, 5], [51, 13], [53, 25], [49, 36], [42, 40], [21, 40], [14, 35], [10, 25], [12, 13], [20, 5]],
}
const SIDES: Point[][] = [[[19, 22], [18, 31], [20, 33], [22, 29], [22, 22]], [[43, 22], [45, 30], [44, 33], [42, 29], [41, 22]]]
const FRONT: Record<Hair, Point[][]> = {
  chef: SIDES, helmet: SIDES,
  bald: [[[19, 25], [17, 29], [18, 34], [20, 35], [21, 30], [21, 26]], [[44, 25], [46, 29], [45, 34], [43, 35], [42, 30], [42, 26]]],
  long: [[[31, 9], [42, 12], [47, 21], [48, 34], [47, 43], [44, 38], [43, 26], [38, 19], [31, 15], [26, 20], [21, 26], [20, 38], [16, 43], [15, 33], [16, 21], [21, 12]]],
  cap: [[[19, 22], [18, 31], [20, 33], [22, 29], [22, 22]], [[43, 22], [45, 30], [44, 33], [42, 29], [41, 22]]],
  bun: [[[31, 10], [40, 12], [45, 20], [45, 31], [43, 29], [42, 23], [36, 18], [30, 17], [24, 22], [21, 27], [20, 34], [17, 27], [19, 17], [24, 11]]],
  slick: [[[32, 9], [41, 11], [46, 18], [45, 29], [43, 26], [42, 20], [35, 18], [28, 18], [21, 21], [20, 28], [18, 29], [17, 20], [22, 12]]],
  side: [[[27, 10], [36, 8], [44, 12], [47, 20], [46, 30], [43, 28], [43, 22], [38, 20], [30, 19], [25, 16], [22, 21], [21, 29], [18, 30], [17, 21], [20, 14]]],
  curly: [[[23, 9], [28, 5], [34, 7], [40, 5], [44, 10], [48, 14], [47, 21], [48, 28], [44, 30], [43, 23], [39, 19], [36, 22], [32, 18], [28, 22], [25, 19], [21, 24], [20, 31], [16, 28], [16, 21], [14, 16], [19, 12]]],
  bob: [[[31, 9], [42, 12], [47, 22], [47, 35], [44, 33], [43, 24], [39, 24], [33, 23], [27, 24], [22, 24], [20, 34], [17, 36], [16, 23], [21, 13]]],
  tail: [[[31, 9], [41, 11], [46, 19], [45, 30], [43, 25], [39, 19], [33, 16], [30, 23], [25, 24], [21, 26], [20, 36], [18, 34], [17, 21], [22, 12]]],
  short: [[[31, 9], [41, 11], [46, 18], [45, 29], [43, 28], [42, 21], [37, 18], [31, 19], [25, 18], [21, 21], [20, 29], [18, 29], [17, 19], [22, 11]]],
  quiff: [[[20, 14], [24, 7], [32, 2], [42, 3], [48, 9], [44, 13], [46, 19], [45, 28], [43, 26], [42, 19], [35, 18], [27, 18], [22, 20], [20, 28], [18, 28], [17, 20]]],
  afro: [[[31, 8], [42, 11], [46, 20], [46, 30], [43, 25], [40, 19], [34, 17], [28, 17], [23, 20], [20, 26], [18, 31], [17, 20], [21, 11]]],
}
const curls = (x: number, y: number) => 0.42 - (x - CX) * 0.012 - (y - 20) * 0.01 + 0.17 * Math.sin(x * 1.15 + Math.sin(y * 0.9) * 1.6) * Math.cos(y * 1.05 + Math.sin(x * 0.7))

interface Layers { back: Layer; body: Layer; head: Layer; top: Layer }
const cache = new Map<string, Layers>()

/** What doesn't change with the expression. Drawn once. */
function layers(who: Person): Layers {
  const ready = cache.get(who)
  if (ready) return ready
  const look: Look = PEOPLE[who]
  const skin = ramp(look.skin), hair = ramp(look.hair), cloth = ramp(look.cloth), shirt = ramp(look.shirt)
  const out = { back: new Layer(), body: new Layer(), head: new Layer(), top: new Layer() }
  const hairLight = look.style === 'curly' || look.style === 'afro' ? curls : strands(look.style === 'side' ? 24 : 31, look.style === 'quiff' ? 22 : 24, look.style === 'slick' ? 13 : 9, 10)

  // hair behind the head
  if (BACK[look.style]) {
    out.back.fill(blob(BACK[look.style]!), hair, (x, y) => hairLight(x, y) - 0.13)
    out.back.edge(mix(hair[0], INK, 0.55), hair[0])
  }

  // body: shoulders, neck and clothes
  const b = out.body
  const shoulders = blob([[31, 47], [41, 50], [52, 53], [59, 59], [61, 74], [31, 80], [2, 74], [4, 59], [11, 53], [22, 50]])
  const fold = (x: number, y: number) => 0.62 - (x - 20) * 0.0085 - (y - 50) * 0.012 - (Math.abs(x - 13 - (y - 56) * 0.3) < 0.8 && y > 57 ? 0.2 : 0) - (Math.abs(x - 51 + (y - 56) * 0.3) < 0.8 && y > 57 ? 0.2 : 0)
  b.fill(shoulders, look.clothes === 'apron' ? shirt : cloth, look.clothes === 'plaid' ? (x, y) => fold(x, y) + (x % 8 < 2 ? -0.18 : 0) + ((y + 1) % 7 < 2 ? -0.18 : 0) + (x % 8 === 5 || y % 7 === 3 ? 0.12 : 0)
    : look.clothes === 'sweater' ? (x, y) => fold(x, y) + ((x + (y % 4 < 2 ? 0 : 1)) % 3 === 0 ? -0.13 : 0.03) : fold)
  b.edge(mix(cloth[0], INK, 0.5), look.clothes === 'apron' ? shirt[0] : cloth[0])
  const neck = (x: number, y: number) => y > 40 && y < 55 && Math.abs(x - CX) < (look.lashes ? 5.2 : 6.6)
  const collar = (deep: number) => (x: number, y: number) => y >= 49 && Math.abs(x - CX) < (deep - y) * 0.62
  if (look.clothes === 'suit' || look.clothes === 'vest' || look.clothes === 'plaid') {
    b.fill(collar(look.clothes === 'plaid' ? 62 : 74), shirt, (x, y) => 0.72 - (x - 26) * 0.02 - Math.max(0, 54 - y) * 0.06)
  }
  b.fill(neck, skin, (x, y) => 0.5 - (x - CX) * 0.04 - (y < 51 ? 0.24 : 0.02))
  if (look.clothes === 'apron') {
    // two straps, and the bib with a pocket
    for (const side of [-1, 1]) for (let y = 49; y < 57; y++) for (let k = 0; k < 3; k++) b.set(Math.round(CX + side * (9.5 + (y - 49) * 0.25) + k - 1), y, k === 2 ? cloth[1] : cloth[side < 0 ? 4 : 3])
    b.fill((x, y) => y >= 56 && Math.abs(x - CX) < 14.5, cloth, (x, y) => 0.74 - (x - 22) * 0.012 - (y === 56 ? -0.2 : 0) - (Math.abs(x - CX) > 13.4 ? 0.25 : 0) - (y === 60 && Math.abs(x - CX) < 6 ? 0.3 : 0))
  }
  if (look.clothes === 'suit') {
    if (look.tie) {
      const tie = ramp(look.tie)
      b.fill((x, y) => y >= 54 && Math.abs(x - CX) < (y < 57 ? 3 - (y - 54) * 0.5 : 1.3 + (y - 57) * 0.28), tie, (x, y) => 0.66 - (x - 30) * 0.08 - ((x + y) % 5 === 0 ? 0.2 : 0) - (y === 57 ? 0.3 : 0))
    }
    // collar of the shirt and lapels
    for (const side of [-1, 1]) {
      for (let y = 49; y < 57; y++) for (let k = 0; k < 4 - Math.abs(y - 52) * 0.5; k++) b.set(Math.round(CX + side * (7.4 - (y - 49) * 0.55 - k)), y, k === 0 ? shirt[2] : side < 0 ? shirt[5] : shirt[4])
      for (let y = 52; y < SIZE; y++) {
        const x = Math.round(CX + side * Math.max(1, 13.5 - (y - 50) * 0.75))
        const wide = y < 57 ? 5 : 4
        for (let k = 0; k <= wide; k++) b.set(x + side * k, y, k === 0 || k === wide ? cloth[1] : side < 0 ? cloth[4] : cloth[3])
      }
    }
  } else if (look.clothes === 'hoodie') {
    b.fill((x, y) => y > 47 && y < 57 && Math.abs(Math.hypot((x - CX) / 1.45, y - 47) - 7.6) < 2.1, cloth, (x, y) => 0.75 - (x - CX) * 0.018 - Math.abs(y - 52) * 0.05)
    for (const x of [26, 37]) for (let y = 55; y < 63; y++) b.set(x, y, y > 60 ? shirt[2] : shirt[5])
  } else if (look.clothes === 'sweater') {
    b.fill((x, y) => y > 45 && y < 54 && Math.abs(x - CX) < 8.2, cloth, (x, y) => 0.68 - (x - CX) * 0.03 - (x % 2 ? 0.16 : 0) - (y === 53 ? 0.3 : 0))
  } else if (look.clothes === 'vest') {
    // reflective vest, open on a shirt
    for (let y = 50; y < SIZE; y++)
      for (let x = 0; x < SIZE; x++) {
        if (b.get(x, y) < 0) continue
        const d = Math.abs(x - CX)
        if (d > 11 + (y - 50) * 0.04 && d < 15.2) b.set(x, y, x < CX ? 0xf6f0c0 : 0xd8cf9a)
        if (Math.abs(d - 11) < 0.6) b.set(x, y, cloth[1])
      }
  }
  if (look.clothes === 'plaid' || look.clothes === 'vest')
    for (const side of [-1, 1]) for (let y = 48; y < 57; y++) for (let k = 0; k < 5 - Math.abs(y - 52) * 0.6; k++) {
      const tone = look.clothes === 'plaid' ? cloth : shirt
      b.set(Math.round(CX + side * (8.6 - (y - 48) * 0.6 - k)), y, k === 0 ? tone[1] : side < 0 ? tone[5] : tone[4])
    }
  if (look.pin) b.stamp(46, 58, ['ab', 'bc'], { a: 0xfff3c0, b: hex(look.pin), c: ramp(look.pin)[2] })

  // head and ears
  const h = out.head
  const light = (x: number, y: number) => {
    const w = Math.max(1, headWidth(look, y)), side = (x - CX - ((y - 31) / 5) ** 2 * 0.35) / look.wide
    return 0.68 - side * 0.2 - Math.max(0, (x - CX) / w - 0.55) * 0.75 - Math.max(0, y - 38) * 0.012 - Math.max(0, 19 - y) * 0.02
  }
  h.fill(oval(CX - look.wide - 0.3, 32, 2.6, 4), skin, () => 0.6)
  h.fill(oval(CX + look.wide + 0.3, 32, 2.3, 4), skin, () => 0.36)
  h.set(Math.round(CX - look.wide - 0.6), 32, skin[1]); h.set(Math.round(CX - look.wide - 0.6), 33, skin[2])
  h.fill((x, y) => Math.abs(x - CX) <= headWidth(look, y), skin, light)
  h.edge(mix(skin[0], INK, 0.35), skin[1])
  const F = CX + TURN
  // cheeks, nose, and the shadow of the hair on the forehead
  for (const [x, w] of [[F - 9, 4], [F + 6, 3]]) for (let k = 0; k < w; k++) for (let j = 0; j < 2; j++) {
    const now = h.get(Math.round(x + k), 36 + j)
    if (now >= 0 && Math.abs(x + k - CX) < headWidth(look, 36) - 1) h.set(Math.round(x + k), 36 + j, mix(now, 0xe0503c, look.old ? 0.16 : 0.2))
  }
  h.stamp(Math.round(F) - 2, 31, ['..l..', '..ld.', '..ld.', '.llm.', '.lldd', '.k.kd'], { l: skin[4], m: skin[3], d: skin[2], k: skin[1] })
  h.set(Math.round(F), 35, skin[5])
  if (look.freckles) for (const [x, y] of [[-7, 35], [-5, 36], [-6, 37], [5, 35], [6, 37], [4, 36]]) h.set(Math.round(F + x), y, skin[2])
  if (look.old) {
    for (const x of [-6, -5, -4, -1, 0, 1, 2, 4, 5]) h.set(Math.round(F + x), 22, skin[2])
    h.set(Math.round(F - 5), 39, skin[2]); h.set(Math.round(F - 6), 40, skin[2]); h.set(Math.round(F + 5), 39, skin[2]); h.set(Math.round(F + 6), 40, skin[1])
  }
  if (look.beard === 'full' || look.beard === 'stubble') {
    const full = look.beard === 'full'
    const area = (x: number, y: number) => {
      const d = Math.abs(x - CX - 0.5), w = headWidth(look, y) + (full ? 0.8 : -0.5)
      return Math.abs(x - CX) <= w && y >= 33 && (d > 10.4 - Math.max(0, y - 35) * 0.5 || y >= 44 || (y >= 38 && y < 40 && Math.abs(x - F) < 5.5)) && !(Math.abs(x - F) < 5 && y >= 40 && y <= 43)
    }
    if (full) h.fill((x, y) => area(x, y) || (y > 45 && y < 49 && Math.abs(x - CX) < 10.5 - (y - 45) * 2), hair, (x, y) => 0.44 - (x - CX) * 0.013 - (y - 40) * 0.02 + 0.09 * Math.sin(x * 1.7 + y))
    else for (let y = 33; y < CHIN; y++) for (let x = 0; x < SIZE; x++) if (area(x, y)) h.set(x, y, mix(h.get(x, y), hair[1], (x + y) % 2 ? 0.34 : 0.2))
  }

  // hair in front, with its shadow on the skin
  const t = out.top
  for (const shape of FRONT[look.style]) t.fill(blob(shape), hair, hairLight)
  t.edge(mix(hair[0], INK, 0.45), hair[1])
  if (look.style === 'cap') {
    const cap = ramp(look.cap!)
    t.fill(blob([[31, 6], [41, 8], [46, 15], [46, 22], [31, 20], [17, 22], [17, 15], [22, 8]]), cap, (x, y) => 0.72 - (x - 24) * 0.018 - (y - 10) * 0.012 - (Math.abs(x - 40) < 0.7 || Math.abs(x - 21) < 0.7 ? 0.16 : 0))
    t.fill(blob([[33, 18], [46, 19], [54, 23], [52, 25], [40, 23], [28, 23], [19, 23], [18, 20]]), cap, (x, y) => 0.6 - (y - 19) * 0.12 - (x - 30) * 0.006)
    t.edge(mix(cap[0], INK, 0.5), cap[1])
    t.stamp(29, 10, ['bbbbbbbb', 'bwbwbwbb', 'bwbwbwbb', 'bwbwbwbb', 'bbbbbbbb'], { w: 0x5fa8e8, b: 0x274a82 })
  }
  if (look.style === 'helmet') {
    const cap = ramp(look.cap!)
    t.fill(blob([[31, 4], [42, 6], [48, 14], [49, 21], [31, 20], [14, 21], [15, 14], [21, 6]]), cap, (x, y) => 0.76 - (x - 22) * 0.018 - (y - 8) * 0.014 - (Math.abs(x - 27) < 0.7 || Math.abs(x - 36) < 0.7 ? 0.2 : 0) + (x > 27 && x < 36 ? 0.06 : 0))
    t.fill((x, y) => y >= 20 && y <= 22 && Math.abs(x - CX) < 20 - (y - 20), cap, (x, y) => 0.66 - (y - 20) * 0.16 - (x - 30) * 0.008)
    t.edge(mix(cap[0], INK, 0.5), cap[1])
  }
  if (look.style === 'chef') {
    const white = ramp('#f4f0ea')
    t.fill((x, y) => oval(22, 8, 8, 6.5)(x, y) || oval(32, 5.5, 9, 6)(x, y) || oval(42, 8, 8, 6.5)(x, y) || (y > 8 && y < 15 && Math.abs(x - CX) < 13), white, (x, y) => 0.74 - (x - 26) * 0.014 - (y - 4) * 0.02 - (y > 9 && x % 5 === 0 ? 0.18 : 0))
    t.fill((x, y) => y >= 15 && y <= 21 && Math.abs(x - CX) < 14.5, white, (x, y) => 0.7 - (x - 26) * 0.014 - (y === 15 ? 0.25 : 0))
    t.edge(mix(white[0], INK, 0.4), white[2])
  }
  if (look.style === 'bun') t.stamp(25, 9, ['ppppppppppppp', '.qqqqqqqqqqq.'], { p: 0xe2683c, q: 0xa8402c })
  if (look.style === 'tail') t.stamp(45, 14, ['pp', 'pq', 'qq', '.q'], { p: 0x4fb0a8, q: 0x2b6a78 })
  for (let x = 0; x < SIZE; x++)
    for (let y = 14; y < 40; y++) if (t.get(x, y) >= 0 && t.get(x, y + 1) < 0 && t.get(x, y + 2) < 0 && h.get(x, y + 1) >= 0 && y < 28) {
      h.set(x, y + 1, mix(h.get(x, y + 1), skin[1], 0.7))
      if (h.get(x, y + 2) >= 0) h.set(x, y + 2, mix(h.get(x, y + 2), skin[1], 0.3))
    }
  if (look.earring) for (const x of [Math.round(CX - look.wide - 1), Math.round(CX + look.wide + 1)]) t.stamp(x, 36, ['a', 'b', 'b'], { a: 0xfff3c0, b: hex(look.earring) })
  if (look.pencil) t.stamp(41, 25, ['....ry', '...yyy', '..yyo.', '.yyo..', 'wyo...', 'kw....'], { r: 0xe07a8a, y: 0xffd04a, o: 0xc98a22, w: 0xf6dcb0, k: INK })
  if (look.headset) {
    const [d, m, l] = [0x232842, 0x4a5280, 0x8b95c4]
    for (let a = -Math.PI; a <= 0; a += 0.02) for (const [r, c] of [[0, d], [1, m]] as const) t.set(Math.round(CX + Math.cos(a) * (14.6 - r)), Math.round(27 + Math.sin(a) * (18 - r)), a < -1.9 && a > -2.5 && r ? l : c)
    t.stamp(14, 27, ['.ddd.', 'dmmmd', 'dlmmd', 'dlmmd', 'dlmmd', 'dmmmd', '.ddd.'], { d, m, l })
    t.stamp(45, 27, ['.dd', 'dmd', 'dmd', 'dmd', 'dmd', 'dmd', '.dd'], { d, m, l })
    for (const [x, y] of [[16, 34], [17, 35], [17, 36], [18, 37], [19, 38], [20, 39], [21, 40], [22, 40], [23, 41]]) t.set(x, y, d)
    t.stamp(23, 40, ['.dd', 'dmd', '.d.'], { d, m })
  }
  cache.set(who, out)
  return out
}

/** Eyes, eyebrows, mouth and glasses, which change all the time. */
function face(who: Person, pose: Pose): Layer {
  const look: Look = PEOPLE[who]
  const f = new Layer(), skin = ramp(look.skin), hair = ramp(look.hair), iris = ramp(look.eyes)
  const F = Math.round(CX + TURN), y = 29, lash = mix(hair[0], INK, 0.6)
  const white = 0xfaf3e6, angry = pose.mood === 'upset', worried = pose.mood === 'bad' || angry, glad = pose.mood === 'good' || pose.mood === 'joy'

  for (const side of [-1, 1]) {
    const wide = side < 0 ? 6 : 5, left = side < 0 ? F - 9 : F + 3
    if (pose.lids === 2) {
      for (let k = 0; k < wide; k++) f.set(left + k, y + (glad ? (k === 0 || k === wide - 1 ? 2 : 1) : 2), lash)
      for (let k = 1; k < wide - 1; k++) f.set(left + k, y - 1, skin[2])
    } else {
      const from = pose.lids === 1 ? 1 : 0
      for (let j = from; j < 4; j++) for (let k = 0; k < wide; k++) if (!(j === 3 && (k === 0 || k === wide - 1))) f.set(left + k, y + j, j === from ? 0xcfc4d8 : white)
      const i = left + (side < 0 ? 2 : 1) + pose.gaze
      for (let j = from; j < 4; j++) for (let k = 0; k < 3; k++) f.set(i + k, y + j, j === 0 ? iris[1] : j === 3 ? iris[4] : iris[k === 2 ? 2 : 3])
      f.set(i + 1, y + 1, INK); f.set(i + 1, y + 2, INK)
      if (!from) f.set(i, y, 0xffffff)
      f.set(i, y + 1, 0xffffff)
      for (let k = 0; k < wide; k++) f.set(left + k, y - 1 + from, lash)
      if (look.lashes) { const out = side < 0 ? left - 1 : left + wide; f.set(out, y - 1 + from, lash); f.set(out, y - 2 + from, lash) }
      f.set(side < 0 ? left - 1 : left + wide, y + from, skin[1])
      for (let k = 1; k < wide - 1; k++) f.set(left + k, y + 4, skin[2])
    }
    if (look.tired || look.old) for (let k = 1; k < wide; k++) f.set(left + k, y + 5, mix(skin[2], 0x7a4a8c, 0.25))
    // eyebrows: the inner end goes up when worried
    const brow = look.old ? hair[2] : hair[1]
    for (let k = 0; k <= wide; k++) {
      const inner = side < 0 ? k / wide : 1 - k / wide
      const up = angry ? 1 - Math.round(inner * 3) : worried ? Math.round(inner * 2.4) - 1 : (glad ? 1 : 0) + (inner > 0.2 && inner < 0.8 ? 1 : 0)
      const x = left + k - (side < 0 ? 1 : 0)
      f.set(x, y - 4 - up, brow)
      if (!look.lashes || inner > 0.55) f.set(x, y - 3 - up, look.lashes ? brow : hair[0])
    }
  }

  // mouth
  const m = 41, lip = look.lips ? ramp(look.lips) : [skin[0], skin[0], skin[1], skin[2], skin[2], skin[3]]
  const dark = 0x4a1428
  const put = (rows: string[], at = m) => f.stamp(F - 4, at, rows, { l: lip[1], m: lip[3], h: lip[5], k: dark, w: 0xfaf3e6, r: 0xc4505a, s: skin[2] })
  if (pose.mouth === 2) put(worried ? ['..lllll..', '.lkkkkkl.', '.lkkkkkl.', '.lkrrrkl.', '..mmmmm..'] : ['.lllllll.', '.lwwwwwl.', '.lkkkkkl.', '..lrrrl..', '...mmm...'])
  else if (pose.mouth === 1) put(worried ? ['..lllll..', '.lkkkkkl.', '..mmmmm..', '...sss...'] : ['l.......l', '.lllllll.', '..kwwwk..', '...mmm...'], worried ? m : m - 1)
  else if (glad) put(['l.......l', 'lllllllll', '.lwwwwwl.', '..mmmmm..', '...sss...'], m - 1)
  else if (angry) put(['..lllll..', '.lwkwkwl.', 'l.......l', '...mmm...'])
  else if (worried) put(['..lllll..', '.l.....l.', '...mmm...', '...sss...'])
  else put(['........l', 'l......l.', '.llllll..', '...mmm...', '...sss...'], m - 1)
  if (look.beard === 'moustache') f.stamp(F - 7, 37, ['....aab.baa....', '..aaaabbbaaab..', '.aaabbbbbbbabb.', 'aabbb.....bbbbc', '.bb.........bc.'], { a: hair[5], b: hair[3], c: hair[1] })

  if (look.glasses) {
    const g = ramp(look.glasses), rim = look.glasses === '#2a2745' ? hex(look.glasses) : g[2]
    for (const [x0, x1] of [[F - 11, F - 2], [F + 1, F + 9]]) {
      for (let y1 = 26; y1 <= 35; y1++)
        for (let x = x0; x <= x1; x++) {
          const corner = (x === x0 || x === x1) && (y1 === 26 || y1 === 35), near = look.round && ((x <= x0 + 1 || x >= x1 - 1) && (y1 <= 26 || y1 >= 35) || (x === x0 || x === x1) && (y1 <= 27 || y1 >= 34))
          if (corner || near) continue
          const border = x === x0 || x === x1 || y1 === 26 || y1 === 35 || (look.round && (x === x0 + 1 || x === x1 - 1) && (y1 === 27 || y1 === 34))
          if (border) f.set(x, y1, y1 === 26 && x < x0 + 5 ? g[4] : rim)
          else if (look.tinted) f.set(x, y1, f.get(x, y1) >= 0 ? mix(f.get(x, y1), 0x6a3aa0, 0.38) : mix(skin[3], 0x6a3aa0, 0.38))
        }
      // reflection
      for (const [k, j] of [[2, 7], [3, 6], [4, 5]]) { const c = f.get(x1 - k, 26 + j); f.set(x1 - k, 26 + j, mix(c < 0 ? skin[3] : c, 0xffffff, 0.45)) }
    }
    f.set(F - 1, 29, rim); f.set(F, 29, rim)
    for (let x = Math.round(CX - look.wide); x < F - 11; x++) f.set(x, 29, rim)
    for (let x = F + 10; x < CX + look.wide; x++) f.set(x, 29, rim)
  }
  return f
}

/** The moving paint behind the person. */
function paint(x: number, y: number, t: number) {
  let u = (x - 32) / 21, v = (y - 30) / 21
  const r = Math.hypot(u, v), a = Math.atan2(v, u) + 1.9 * Math.exp(-r * 0.5) + t * 0.12
  u = r * Math.cos(a); v = r * Math.sin(a)
  for (let i = 1; i < 4; i++) {
    const p = u + (0.75 / i) * Math.sin(i * 1.7 * v + t * 0.55 + i), q = v + (0.75 / i) * Math.cos(i * 1.4 * u - t * 0.4)
    u = p; v = q
  }
  return Math.sin(u * 1.6 + v * 1.1)
}

const dither = (x: number, y: number) => (((x * 5 + y * 3) % 8) + 0.5) / 8
const SPARK = ['..a..', '..a..', 'aabaa', '..a..', '..a..'], DROP = ['.a.', '.a.', 'aba', 'aaa', '.a.']

/** What goes behind and in front of the face, already with the outline. There are 4 of each person: breathing in and out. */
const flat = new Map<string, { under: Int32Array; over: Int32Array }>()
function flatten(who: Person, body: number, head: number, turn: number, red: boolean) {
  const id = `${who} ${body} ${head} ${turn} ${red}`, ready = flat.get(id)
  if (ready) return ready
  const l = layers(who), under = new Layer(), over = new Layer()
  const put = (to: Layer, layer: Layer, down: number, side = turn) => layer.px.forEach((c, i) => {
    if (c < 0) return
    const y = Math.floor(i / SIZE)
    // the anger goes up the face
    to.set((i % SIZE) + side, y + down, red && layer === l.head ? mix(c, 0xe0281c, Math.min(0.42, Math.max(0.1, (48 - y) / 60))) : c)
  })
  for (const [layer, down, side] of [[l.back, head, turn], [l.body, body, 0], [l.head, head, turn], [l.top, head, turn]] as const)
    for (let y = 0; y < SIZE; y++)
      for (let x = 0; x < SIZE; x++) if (layer.get(x, y) < 0 && (layer.get(x - 1, y) >= 0 || layer.get(x + 1, y) >= 0 || layer.get(x, y - 1) >= 0 || layer.get(x, y + 1) >= 0)) under.set(x + side, y + down, INK)
  put(under, l.back, head); put(under, l.body, body, 0); put(under, l.head, head); put(over, l.top, head)
  if (PEOPLE[who].style === 'cap') for (let x = 24; x < 45; x++) if (l.head.get(x, 25) >= 0) over.set(x + turn, 25 + head, ramp(PEOPLE[who].skin)[1])
  const out = { under: under.px, over: over.px }
  flat.set(id, out)
  return out
}

/** One picture, as RGBA bytes. */
export function draw(who: Person, pose: Pose): Uint8ClampedArray<ArrayBuffer> {
  const turn = pose.turn ?? 0, joy = pose.mood === 'joy', upset = pose.mood === 'upset'
  const { under, over } = flatten(who, pose.body, pose.head, turn, upset), f = face(who, pose)
  const tones = PEOPLE[who].back.map((c) => (upset ? mix(hex(c), 0xa01424, 0.55) : joy ? mix(hex(c), 0xffe08a, 0.16) : hex(c))), low = tones.map((c) => mix(c, tones[0], 0.35))
  const out = new Uint8ClampedArray(SIZE * SIZE * 4)
  const put = (x: number, y: number, c: number) => {
    if (x < 0 || y < 0 || x >= SIZE || y >= SIZE) return
    const i = (y * SIZE + x) * 4
    out[i] = c >> 16; out[i + 1] = (c >> 8) & 255; out[i + 2] = c & 255; out[i + 3] = 255
  }
  for (let y = 0; y < SIZE; y++)
    for (let x = 0; x < SIZE; x++) {
      const i = y * SIZE + x, front = over[i] >= 0 ? over[i] : f.get(x - turn, y - pose.head)
      if (front >= 0) put(x, y, front)
      else if (under[i] >= 0) put(x, y, under[i])
      else {
        const v = paint(x, y, pose.time * (upset || joy ? 2.4 : 1))
        put(x, y, (y > 44 ? low : tones)[v < -0.35 ? 0 : v < 0.5 ? 1 : 2])
      }
    }

  const stamp = (x: number, y: number, rows: string[], a: number, b: number) => rows.forEach((row, j) => [...row].forEach((c, i) => c !== '.' && put(x + i, y + j, c === 'a' ? a : b)))
  if (pose.mood === 'good')
    for (const [x, y, at] of [[4, 8, 0], [54, 14, 0.9], [51, 40, 1.7]]) {
      const phase = (pose.time + at) % 2.6
      if (phase < 0.25 || (phase > 0.5 && phase < 0.75)) put(x + 2, y + 2, 0xfff3c0)
      else if (phase < 0.5) stamp(x, y, SPARK, 0xffd76b, 0xffffff)
    }
  if (joy) {
    // hearts and sparks that go up
    for (const [x, at, heart] of [[4, 0, true], [54, 1.1, true], [10, 1.9, false], [49, 2.6, false], [57, 0.5, false]] as const) {
      const rise = (pose.time + at) % 3, y = Math.round(44 - rise * 17), sway = Math.round(Math.sin(pose.time * 3 + at * 4))
      if (heart) stamp(x + sway, y, ['.a.a.', 'abaaa', 'aaaaa', '.aaa.', '..a..'], 0xff5a7c, 0xffd0dc)
      else stamp(x + sway, y, SPARK, 0xffd76b, 0xffffff)
    }
  }
  if (upset) {
    // steam out of the ears, and the mark of the anger
    for (const side of [-1, 1]) for (const at of [0, 0.45]) {
      const go = (pose.time * 1.3 + at + (side > 0 ? 0.2 : 0)) % 0.9, size = 1.2 + go * 3.4
      const cx = 31.5 + turn + side * (16 + go * 13), cy = 27 - go * 12
      for (let y = Math.floor(cy - size); y <= cy + size; y++) for (let x = Math.floor(cx - size); x <= cx + size; x++)
        if (Math.hypot(x - cx, y - cy) <= size && (go < 0.55 || dither(x, y) > (go - 0.55) * 2.6)) put(x, y, y < cy - size * 0.2 ? 0xffffff : 0xd8ccdc)
    }
    const beat = Math.sin(pose.time * 8) > 0 ? 1 : 0
    stamp(46 + turn, 5 - beat, ['..a..a..', '..a..a..', 'aa....aa', '........', '........', 'aa....aa', '..a..a..', '..a..a..'], 0xffe8d0, 0xffffff)
  }
  if (pose.mood === 'bad') {
    const fall = Math.floor((pose.time * 5) % 14)
    if (fall < 9) stamp(47, 20 + fall, DROP, 0x7fd0ff, 0xffffff)
  }
  return out
}
