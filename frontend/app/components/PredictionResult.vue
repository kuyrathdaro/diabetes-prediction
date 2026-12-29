<script setup lang="ts">
import type { HealthValues, PredictionResult } from '~/types/diabetes'

const props = defineProps<{ result: PredictionResult, values: HealthValues }>()

const higher = computed(() => props.result.prediction === 1)
const percent = computed(() => formatPercent(props.result.probability))
const skipped = computed(() => healthFields.filter(field => field.optional && props.values[field.name] === undefined))
</script>

<template>
  <div class="space-y-6">
    <div>
      <p class="flex items-center gap-2 font-medium text-highlighted">
        <UIcon
          :name="higher ? 'i-lucide-triangle-alert' : 'i-lucide-circle-check'"
          :class="['size-5', higher ? 'text-warning' : 'text-success']"
        />
        {{ higher ? 'Higher estimated risk' : 'Lower estimated risk' }}
      </p>
      <p class="mt-2 text-6xl font-semibold tracking-tight text-highlighted">
        {{ percent }}
      </p>
      <p class="mt-2 text-sm text-muted">
        In the study data, about {{ percent }} of people with a score like this had diabetes.
      </p>
    </div>

    <div aria-hidden="true">
      <div :class="['relative h-2 rounded-full', higher ? 'bg-warning/20' : 'bg-success/20']">
        <div
          :class="['h-full rounded-full transition-[width] duration-500 motion-reduce:transition-none', higher ? 'bg-warning' : 'bg-success']"
          :style="{ width: `${result.probability * 100}%` }"
        />
        <div class="absolute inset-y-[-4px] left-1/2 w-0.5 bg-inverted" />
      </div>
      <div class="mt-2 grid grid-cols-3 text-xs text-muted">
        <span>0%</span>
        <span class="text-center">50% cut-off</span>
        <span class="text-right">100%</span>
      </div>
    </div>

    <FactorChart :factors="result.factors" :values="values" />

    <p v-if="skipped.length" class="text-sm text-muted">
      Estimated without {{ skipped.map(field => field.label.toLowerCase()).join(' and ') }}.
    </p>
    <p class="text-sm text-default">
      {{ higher
        ? 'This is not a diagnosis. Consider asking a doctor about a diabetes test.'
        : 'This is not a diagnosis, and a low estimate can miss diabetes. See a doctor if you have symptoms or concerns.' }}
    </p>
  </div>
</template>
