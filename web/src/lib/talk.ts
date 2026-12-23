/** How long it takes to say a text, in seconds. Long ones are said faster, so nobody waits. */
export const talkTime = (chars: number) => Math.min(2.8, chars / 55)

export const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches
