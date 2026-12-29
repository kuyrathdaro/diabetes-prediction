<script setup lang="ts">
import type { Metrics } from '~/types/admin'

const props = defineProps<{ metrics: Metrics, compareWith?: Metrics }>()

const labels: Record<keyof Metrics, { label: string, help: string }> = {
  recall: { label: 'Recall', help: 'Cases found' },
  precision: { label: 'Precision', help: 'Flagged people who have it' },
  accuracy: { label: 'Accuracy', help: 'All answers that are right' },
  roc_auc: { label: 'ROC AUC', help: '50% is guessing' },
}

const rows = computed(() => (Object.keys(labels) as (keyof Metrics)[]).map((name) => {
  const points = props.compareWith && Math.round((props.metrics[name] - props.compareWith[name]) * 1000) / 10
  return {
    ...labels[name],
    value: `${(props.metrics[name] * 100).toFixed(1)}%`,
    change: points === undefined ? null : points === 0 ? 'Same as live' : `${Math.abs(points).toFixed(1)} points ${points > 0 ? 'higher' : 'lower'}`,
    icon: points ? (points > 0 ? 'i-lucide-arrow-up' : 'i-lucide-arrow-down') : null,
  }
}))
</script>

<template>
  <dl class="grid grid-cols-2 gap-4 sm:grid-cols-4">
    <div v-for="row in rows" :key="row.label">
      <dt class="text-sm text-muted">
        {{ row.label }}
      </dt>
      <dd>
        <span class="text-xl font-semibold text-highlighted tabular-nums">{{ row.value }}</span>
        <span v-if="row.change" class="flex items-center gap-1 text-xs text-default">
          <UIcon v-if="row.icon" :name="row.icon" class="size-3" />{{ row.change }}
        </span>
        <span class="block text-xs text-muted">{{ row.help }}</span>
      </dd>
    </div>
  </dl>
</template>
