<script setup lang="ts">
import type { ModelVersion } from '~/types/admin'

const props = defineProps<{ version: ModelVersion, live?: ModelVersion, estimates: number, disabled: boolean }>()
defineEmits<{ makeLive: [] }>()

const isLive = computed(() => props.version.version === props.live?.version)
const date = computed(() => new Date(props.version.trained_at).toLocaleString('en-US', { dateStyle: 'medium', timeStyle: 'medium' }))
const sameData = computed(() => props.version.dataset_sha256 === props.live?.dataset_sha256)
</script>

<template>
  <li :class="['rounded-lg border p-4 sm:p-5', isLive ? 'border-primary bg-primary/5' : 'border-default']">
    <div class="flex items-start justify-between gap-3">
      <div>
        <p class="flex flex-wrap items-center gap-2 font-medium text-highlighted">
          {{ date }}
          <UBadge v-if="isLive" variant="subtle" icon="i-lucide-radio">
            Live
          </UBadge>
        </p>
        <p class="mt-1 text-sm text-muted">
          {{ algorithms[version.algorithm] }}, trained on {{ version.rows.toLocaleString('en-US') }} people<template v-if="live && !isLive">, {{ sameData ? 'same dataset as live' : 'different dataset from live' }}</template>
        </p>
        <p class="text-sm text-muted">
          {{ estimates.toLocaleString('en-US') }} {{ estimates === 1 ? 'estimate' : 'estimates' }} made, counts as higher risk from {{ formatPercent(version.cutoff) }}<template v-if="version.age_factor">, or {{ version.age_factor }} times the average for the age</template>
        </p>
      </div>
      <UButton v-if="!isLive" color="neutral" variant="outline" class="shrink-0" :disabled="disabled" @click="$emit('makeLive')">
        Make live
      </UButton>
    </div>
    <MetricList class="mt-4" :metrics="version.metrics" :compare-with="isLive || !sameData ? undefined : live?.metrics" />
    <p v-if="live && !isLive && !sameData" class="mt-3 text-sm text-muted">
      Measured on other people than the live version, so don't compare the two scores directly.
    </p>
    <GroupAccuracy :groups="version.groups" />
  </li>
</template>
