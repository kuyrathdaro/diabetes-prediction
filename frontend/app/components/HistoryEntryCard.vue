<script setup lang="ts">
import type { HistoryEntry } from '~/types/diabetes'

const props = defineProps<{ entry: HistoryEntry }>()
defineEmits<{ remove: [] }>()

const model = computed(() => models[props.entry.model ?? 'lab'])
const date = computed(() => new Date(props.entry.date).toLocaleString('en-US', { dateStyle: 'medium', timeStyle: 'short' }))
</script>

<template>
  <li class="rounded-lg border border-default p-4 sm:p-5">
    <div class="flex items-start gap-3">
      <UIcon
        :name="entry.prediction ? 'i-lucide-triangle-alert' : 'i-lucide-circle-check'"
        :class="['mt-0.5 size-5 shrink-0', entry.prediction ? 'text-warning' : 'text-success']"
      />
      <div class="mr-auto">
        <p class="font-medium text-highlighted">
          {{ entry.prediction ? model.higherLabel : model.lowerLabel }}<template v-if="entry.probability !== undefined">: {{ formatPercent(entry.probability) }}</template>
        </p>
        <p class="text-sm text-muted">
          {{ model.name }} · {{ date }}<template v-if="entry.demo"> · Demo, made-up data</template>
        </p>
      </div>
      <UButton
        icon="i-lucide-trash-2"
        color="neutral"
        variant="ghost"
        :aria-label="`Delete the estimate from ${date}`"
        @click="$emit('remove')"
      />
    </div>
    <dl class="mt-4 grid grid-cols-2 gap-x-4 gap-y-3 text-sm sm:grid-cols-4">
      <div v-for="field in fieldsOf(model)" :key="field.name">
        <dt class="text-muted">
          {{ field.label }}
        </dt>
        <dd class="text-default tabular-nums">
          {{ formatValue(field, entry[field.name]) }}
        </dd>
      </div>
    </dl>
  </li>
</template>
