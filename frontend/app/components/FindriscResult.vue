<script setup lang="ts">
import type { HealthValues } from '~/types/diabetes'

const props = defineProps<{ model: PredictionModel, values: HealthValues }>()

const score = computed(() => findrisc(props.values))
const rows = computed(() => fieldsOf(props.model)
  .filter(field => field.name in score.value.points)
  .map(field => ({ field, points: score.value.points[field.name]! }))
  .sort((a, b) => b.points - a.points))

const advice = computed(() => score.value.raised
  ? 'This is not a diagnosis. Ask a doctor for a blood test, because you could already have diabetes, and how to lower your risk.'
  : 'This is not a diagnosis, and people with a low score can get diabetes too. See a doctor if you have symptoms or concerns, whatever it says.')
</script>

<template>
  <div class="space-y-6">
    <div>
      <p class="flex items-center gap-2 font-medium text-highlighted">
        <UIcon
          :name="score.raised ? 'i-lucide-triangle-alert' : 'i-lucide-circle-check'"
          :class="['size-5', score.raised ? 'text-warning' : 'text-success']"
        />
        {{ score.level.label }} in the next 10 years
      </p>
      <p data-testid="percent" class="mt-2 text-6xl font-semibold tracking-tight text-highlighted">
        {{ formatPercent(score.level.risk) }}
      </p>
      <p class="mt-2 text-sm text-muted">
        About {{ score.level.people }} people with a score like yours get type 2 diabetes within 10 years.
      </p>
    </div>

    <div>
      <p class="mb-2 text-sm text-default">
        <strong data-testid="points" class="font-semibold text-highlighted">{{ score.total }}</strong> of {{ FINDRISC_MAX }} points
      </p>
      <div aria-hidden="true" :class="['h-2 rounded-full', score.raised ? 'bg-warning/20' : 'bg-success/20']">
        <div
          :class="['h-full rounded-full transition-[width] duration-500 motion-reduce:transition-none', score.raised ? 'bg-warning' : 'bg-success']"
          :style="{ width: `${score.total / FINDRISC_MAX * 100}%` }"
        />
      </div>
    </div>

    <DoctorAdvice :advice="advice" />

    <section aria-labelledby="points-title">
      <h3 id="points-title" class="font-medium text-highlighted">
        Where your points come from
      </h3>
      <ul class="mt-3 divide-y divide-default text-sm">
        <li v-for="{ field, points } in rows" :key="field.name" class="flex items-baseline justify-between gap-3 py-2">
          <span>
            <span class="text-default">{{ field.label }}</span>
            <span class="block text-muted">{{ formatValue(field, values[field.name]) }}</span>
          </span>
          <span :class="['shrink-0 tabular-nums', points ? 'font-medium text-highlighted' : 'text-muted']">
            {{ points }} {{ points === 1 ? 'point' : 'points' }}
          </span>
        </li>
      </ul>
    </section>

    <p class="text-sm text-muted">
      This is FINDRISC, a test by Finnish researchers who followed people aged 35 to 64 for 10 years. It may fit other people less well, and it isn't for people who already have diabetes.
    </p>
  </div>
</template>
