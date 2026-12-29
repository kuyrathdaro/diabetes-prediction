<script setup lang="ts">
import type { DailyCount } from '~/types/admin'

const props = defineProps<{ days: DailyCount[] }>()

const largest = computed(() => Math.max(...props.days.map(day => day.count)))
const total = computed(() => props.days.reduce((sum, day) => sum + day.count, 0))

// The server counts by UTC day, so the date is shown as it is, not in local time.
const label = (day: string) => new Date(day).toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' })
const count = (value: number) => `${value.toLocaleString('en-US')} ${value === 1 ? 'estimate' : 'estimates'}`
</script>

<template>
  <figure>
    <figcaption class="flex flex-wrap items-baseline justify-between gap-2 text-sm">
      <span class="font-medium text-highlighted">Estimates in the last 30 days</span>
      <span class="text-muted tabular-nums">{{ total ? `${total.toLocaleString('en-US')} in total, busiest day ${largest.toLocaleString('en-US')}` : 'None yet' }}</span>
    </figcaption>
    <div class="mt-3 flex h-16 items-stretch border-b border-accented" aria-hidden="true">
      <!-- The whole column reacts to the pointer, not only the bar. -->
      <UTooltip v-for="day in days" :key="day.day" :text="`${label(day.day)}: ${count(day.count)}`" :delay-duration="0">
        <div class="flex flex-1 items-end justify-center px-px hover:bg-elevated">
          <div
            v-if="day.count"
            class="min-h-0.5 w-full max-w-4 rounded-t bg-primary"
            :style="{ height: `${(day.count / largest) * 100}%` }"
          />
        </div>
      </UTooltip>
    </div>
    <div class="mt-1 flex justify-between text-xs text-muted" aria-hidden="true">
      <span>{{ label(days[0]!.day) }}</span>
      <span>{{ label(days.at(-1)!.day) }}</span>
    </div>
    <table class="sr-only">
      <caption>Estimates per day, days without any left out</caption>
      <thead><tr><th>Day</th><th>Estimates</th></tr></thead>
      <tbody>
        <tr v-for="day in days.filter(day => day.count)" :key="day.day">
          <td>{{ label(day.day) }}</td><td>{{ day.count }}</td>
        </tr>
      </tbody>
    </table>
  </figure>
</template>
