const whole = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 })
const cents = new Intl.NumberFormat('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']

export const int = (x: number) => whole.format(x)
export const lc = (x: number) => `${whole.format(x)} LC`
export const usd = (x: number) => `USD ${whole.format(x)}`
/** Cents only matter in small prices. */
export const money = (x: number) => (Math.abs(x) < 100 ? cents : whole).format(x)
export const rate = (x: number) => cents.format(x)
export const pct = (x: number) => `${Math.round(x * 100)}%`
export const signed = (x: number) => `${x > 0 ? '+' : ''}${Math.round(x * 100)}%`
export const weeks = (n: number) => `${n} week${n === 1 ? '' : 's'}`
export const monthName = (n: number) => MONTHS[n - 1]
/** Weeks go from 1 to 52 every year. The year is only said when it isn't the one of now. */
export const when = (week: number, now: number) => `week ${(week % 52) + 1}${Math.floor(week / 52) === Math.floor(now / 52) ? '' : ` of year ${Math.floor(week / 52) + 1}`}`
export const yearOf = (week: number) => Math.floor(week / 52) + 1
export const weekOf = (week: number) => (week % 52) + 1
export const date = (week: number) => `Year ${yearOf(week)}, week ${weekOf(week)}`
export const monthOf = (week: number) => MONTHS[Math.floor(((week % 52) * 12) / 52)]
