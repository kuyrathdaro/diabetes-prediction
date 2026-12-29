<script setup lang="ts">
import type { Factor, HealthValues } from '~/types/diabetes'

const props = defineProps<{ model: PredictionModel, factors: Factor[], values: HealthValues }>()

const rows = computed(() => {
  const largest = Math.max(...props.factors.map(factor => Math.abs(factor.impact)), 0.01)
  const fields = fieldsOf(props.model)
  return props.factors.flatMap(({ feature, impact }) => {
    const field = fields.find(field => field.name === feature)
    return field ? {
      feature,
      label: field.label,
      value: formatValue(field, props.values[feature]),
      raises: impact > 0,
      // Each side of the centre line is half the width.
      width: `${(Math.abs(impact) / largest) * 50}%`,
    } : []
  })
})
</script>

<template>
  <section aria-labelledby="factors-title">
    <h3 id="factors-title" class="font-medium text-highlighted">
      What moved this estimate
    </h3>
    <p class="mt-1 text-sm text-muted">
      Compared with the average person in the data
    </p>
    <div class="mt-3 grid grid-cols-2 text-xs text-muted" aria-hidden="true">
      <span class="flex items-center gap-1.5"><span class="size-2 rounded-full bg-(--factor-lowers)" />Lowers risk</span>
      <span class="flex items-center justify-end gap-1.5">Raises risk<span class="size-2 rounded-full bg-(--factor-raises)" /></span>
    </div>
    <ul class="mt-3 space-y-3">
      <li v-for="row in rows" :key="row.feature">
        <div class="flex justify-between gap-2 text-sm">
          <span class="text-default">{{ row.label }}</span>
          <span class="text-muted tabular-nums">{{ row.value }}</span>
        </div>
        <span class="sr-only">{{ row.raises ? 'Raises risk' : 'Lowers risk' }}</span>
        <div class="relative mt-1 h-2" aria-hidden="true">
          <div class="absolute inset-y-[-2px] left-1/2 w-px bg-accented" />
          <div
            :class="['absolute inset-y-0', row.raises ? 'left-1/2 rounded-r bg-(--factor-raises)' : 'right-1/2 rounded-l bg-(--factor-lowers)']"
            :style="{ width: row.width }"
          />
        </div>
      </li>
    </ul>
  </section>
</template>
