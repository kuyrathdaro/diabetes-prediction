<script setup lang="ts">
import type { Activity } from '~/types/admin'

defineProps<{ entries: Activity[] }>()

const actions: Record<Activity['action'], { text: string, icon: string }> = {
  signed_in: { text: 'Signed in', icon: 'i-lucide-log-in' },
  trained: { text: 'Trained a new version', icon: 'i-lucide-play' },
  training_failed: { text: 'Training failed', icon: 'i-lucide-circle-x' },
  made_live: { text: 'Made a version live', icon: 'i-lucide-radio' },
  shown: { text: 'Turned on for visitors', icon: 'i-lucide-eye' },
  hidden: { text: 'Turned off for visitors', icon: 'i-lucide-eye-off' },
}

const time = (date: string) => new Date(date).toLocaleString('en-US', { dateStyle: 'medium', timeStyle: 'short' })
</script>

<template>
  <section aria-labelledby="activity-title">
    <h2 id="activity-title" class="text-xl font-semibold text-highlighted">
      Recent activity
    </h2>
    <ul class="mt-4 divide-y divide-default rounded-lg border border-default">
      <li v-for="entry in entries" :key="entry.id" class="flex items-start gap-3 px-4 py-3 text-sm">
        <UIcon :name="actions[entry.action].icon" class="mt-0.5 size-4 shrink-0 text-muted" />
        <div class="mr-auto">
          <p class="text-highlighted">
            {{ actions[entry.action].text }}<template v-if="entry.model">: {{ models[entry.model].name }}</template>
          </p>
          <p v-if="entry.source === 'command'" class="text-muted">
            From the command line
          </p>
        </div>
        <time :datetime="entry.at" class="shrink-0 text-muted">{{ time(entry.at) }}</time>
      </li>
    </ul>
  </section>
</template>
