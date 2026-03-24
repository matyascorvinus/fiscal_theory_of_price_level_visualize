import { ref, onUnmounted } from 'vue'

export function useAnimation(callback: (dt: number) => void) {
  const playing = ref(false)
  let lastTime = 0
  let rafId = 0

  function loop(time: number) {
    if (!playing.value) return
    const dt = lastTime ? (time - lastTime) / 1000 : 0
    lastTime = time
    callback(Math.min(dt, 0.1)) // cap at 100ms
    rafId = requestAnimationFrame(loop)
  }

  function play() {
    if (playing.value) return
    playing.value = true
    lastTime = 0
    rafId = requestAnimationFrame(loop)
  }

  function pause() {
    playing.value = false
    cancelAnimationFrame(rafId)
  }

  function toggle() {
    playing.value ? pause() : play()
  }

  onUnmounted(pause)

  return { playing, play, pause, toggle }
}
