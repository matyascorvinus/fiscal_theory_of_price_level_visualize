export function useSeededRNG(seed = 42) {
  let s = seed

  function next(): number {
    s = (s * 1103515245 + 12345) & 0x7fffffff
    return s / 0x7fffffff
  }

  function normal(mean = 0, std = 1): number {
    const u1 = next()
    const u2 = next()
    return mean + std * Math.sqrt(-2 * Math.log(u1 || 1e-10)) * Math.cos(2 * Math.PI * u2)
  }

  function reset(newSeed?: number) {
    s = newSeed ?? seed
  }

  return { next, normal, reset }
}
