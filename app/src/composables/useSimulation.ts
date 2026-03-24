import { ref } from 'vue'

export function useSimulation<T>(
  initialState: T,
  stepFn: (state: T, dt: number) => T,
) {
  const state = ref<T>(structuredClone(initialState)) as any
  const step = ref(0)

  function advance(dt = 0.01) {
    state.value = stepFn(state.value, dt)
    step.value++
  }

  function reset() {
    state.value = structuredClone(initialState)
    step.value = 0
  }

  return { state, step, advance, reset }
}
