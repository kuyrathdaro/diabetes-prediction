<script setup lang="ts">
import { describeError, predictDiabetes } from '~/services/diabetes'
import type { HealthValues, PredictionResult } from '~/types/diabetes'

const props = defineProps<{ model: PredictionModel, result: PredictionResult, values: HealthValues }>()

const sliders = computed(() => fieldsOf(props.model).flatMap((field) => {
  const own = props.values[field.name]
  if (field.type !== 'number' || !field.whatIf || typeof own !== 'number') return []
  // The person's own value always fits on the slider.
  return [{ field, own, min: Math.min(field.whatIf.min, own), max: Math.max(field.whatIf.max, own), step: field.whatIf.step }]
}))

const tried = ref<Record<string, number>>({})
const probability = ref<number | null>(null)
const error = ref<string | null>(null)
const changed = computed(() => sliders.value.some(({ field, own }) => tried.value[field.name] !== own))

let timer: ReturnType<typeof setTimeout> | undefined
let latest = 0

function reset() {
  tried.value = Object.fromEntries(sliders.value.map(({ field, own }) => [field.name, own]))
}

// A new estimate starts from the person's own values again.
watch(() => props.result, reset, { immediate: true })

watch(tried, () => {
  clearTimeout(timer)
  const request = ++latest
  error.value = null
  if (!changed.value) {
    probability.value = null
    return
  }
  // Waits until the slider rests, and ignores answers that a later move has overtaken.
  timer = setTimeout(async () => {
    if (!props.model.endpoint) return
    try {
      const result = await predictDiabetes(props.model.endpoint, { ...props.values, ...tried.value }, { whatIf: true })
      if (request === latest) probability.value = result.probability
    }
    catch (cause) {
      if (request !== latest) return
      probability.value = null
      error.value = describeError(cause)
      console.error('Trying other values failed:', cause)
    }
  }, 200)
}, { deep: true })

onBeforeUnmount(() => {
  clearTimeout(timer)
  latest++
})

/** Compares the percentages as shown, so the numbers add up. */
const difference = computed(() => {
  if (probability.value === null) return ''
  const points = Math.round(probability.value * 100) - Math.round(props.result.probability * 100)
  if (!points) return 'about the same as yours'
  return `${Math.abs(points)} ${Math.abs(points) === 1 ? 'point' : 'points'} ${points > 0 ? 'higher' : 'lower'} than yours`
})
</script>

<template>
  <UCard v-if="sliders.length" as="section" aria-labelledby="what-if-title">
    <h3 id="what-if-title" class="font-medium text-highlighted">
      What if this were different?
    </h3>
    <p class="mt-1 text-sm text-muted">
      Move a slider to see how the estimate reacts.
    </p>

    <div class="mt-5 space-y-5">
      <div v-for="{ field, min, max, step } in sliders" :key="field.name">
        <div class="mb-3 flex justify-between gap-2 text-sm">
          <span class="text-default">{{ field.label }}</span>
          <span class="text-highlighted tabular-nums">{{ formatValue(field, tried[field.name]) }}</span>
        </div>
        <USlider
          v-model="tried[field.name]"
          :min="min"
          :max="max"
          :step="step"
          :aria-label="field.label"
          :aria-valuetext="formatValue(field, tried[field.name])"
        />
      </div>
    </div>

    <div class="mt-5 flex min-h-8 items-center justify-between gap-3">
      <p role="status" :class="['text-sm', error ? 'text-error' : 'text-default']">
        <template v-if="error">
          {{ error }}
        </template>
        <template v-else-if="probability !== null">
          <strong data-testid="what-if-percent" class="text-2xl font-semibold text-highlighted">{{ formatPercent(probability) }}</strong>
          {{ difference }}
        </template>
      </p>
      <UButton v-if="changed" size="sm" color="neutral" variant="soft" class="shrink-0" @click="reset">
        Back to mine
      </UButton>
    </div>

    <p class="mt-4 text-sm text-muted">
      This shows a pattern in the study data, not what would happen to you. Ask a doctor before you change your diet, exercise or medicine.
    </p>
  </UCard>
</template>
