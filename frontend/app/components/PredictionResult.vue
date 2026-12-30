<script setup lang="ts">
import type { HealthValues, PredictionResult } from '~/types/diabetes'

const props = defineProps<{ model: PredictionModel, result: PredictionResult, values: HealthValues }>()

const higher = computed(() => props.result.prediction === 1)
const percent = computed(() => formatPercent(props.result.probability))
const cutoff = computed(() => `${props.result.cutoff * 100}%`)
const advice = computed(() => {
  if (props.result.high_for_age) return 'This is not a diagnosis. Your risk is below the survey average, but well above most people your age. Ask a doctor whether you should have a blood test.'
  if (higher.value) return 'This is not a diagnosis. Only a blood test can show whether you have diabetes, so ask a doctor for one.'
  return 'This is not a diagnosis, and a low estimate can miss diabetes. Only a blood test can tell. See a doctor if you have symptoms or concerns.'
})
const skipped = computed(() => fieldsOf(props.model).filter(field => field.optional && props.values[field.name] === undefined))
</script>

<template>
  <div class="space-y-6">
    <div>
      <p class="flex items-center gap-2 font-medium text-highlighted">
        <UIcon
          :name="higher ? 'i-lucide-triangle-alert' : 'i-lucide-circle-check'"
          :class="['size-5', higher ? 'text-warning' : 'text-success']"
        />
        {{ riskLabel(model, higher, result.high_for_age) }}
      </p>
      <p data-testid="percent" class="mt-2 text-6xl font-semibold tracking-tight text-highlighted">
        {{ percent }}
      </p>
      <p class="mt-2 text-sm text-muted">
        {{ result.demo ? 'Demo only: this comes from made-up data and says nothing about you.' : model.meaning(percent) }}
        <template v-if="result.age_average">
          {{ compareWithAge(result.probability, result.age_average) }}
        </template>
      </p>
    </div>

    <div aria-hidden="true">
      <div :class="['relative h-2 rounded-full', higher ? 'bg-warning/20' : 'bg-success/20']">
        <div
          :class="['h-full rounded-full transition-[width] duration-500 motion-reduce:transition-none', higher ? 'bg-warning' : 'bg-success']"
          :style="{ width: `${result.probability * 100}%` }"
        />
        <div class="absolute inset-y-[-4px] w-0.5 bg-inverted" :style="{ left: cutoff }" />
      </div>
      <div class="relative mt-2 flex justify-between text-xs text-muted">
        <span>0%</span>
        <!-- Near the left edge the label starts at the mark, so it can't cover "0%". -->
        <span :class="['absolute', result.cutoff >= 0.3 && '-translate-x-1/2']" :style="{ left: cutoff }">
          {{ model.cutoffLabel(formatPercent(result.cutoff)) }}
        </span>
        <span>100%</span>
      </div>
    </div>

    <DoctorAdvice :advice="advice" />

    <FactorChart :model="model" :factors="result.factors" :values="values" />

    <p v-if="skipped.length" class="text-sm text-muted">
      Estimated without {{ skipped.map(field => field.label.toLowerCase()).join(' and ') }}.
    </p>
  </div>
</template>
