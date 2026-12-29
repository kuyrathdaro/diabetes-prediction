<script setup lang="ts">
const props = defineProps<{ model: PredictionModel }>()

const parts = computed(() => [
  { title: 'What it tells you', icon: 'i-lucide-info', color: 'text-primary', text: props.model.guide.tells },
  { title: 'Suits', icon: 'i-lucide-circle-check', color: 'text-success', text: props.model.guide.suits },
  { title: 'Suits less', icon: 'i-lucide-circle-minus', color: 'text-warning', text: props.model.guide.suitsLess },
])
</script>

<template>
  <section aria-labelledby="guide-title" class="rounded-lg bg-elevated/50 p-4 sm:p-5">
    <h2 id="guide-title" class="sr-only">
      Who “{{ model.name }}” is for
    </h2>
    <dl class="grid gap-4 text-sm md:grid-cols-3">
      <div v-for="part in parts" :key="part.title">
        <dt class="flex items-center gap-2 font-medium text-highlighted">
          <UIcon :name="part.icon" :class="['size-4', part.color]" />
          {{ part.title }}
        </dt>
        <dd class="mt-1 text-default">
          {{ part.text }}
        </dd>
      </div>
    </dl>
    <p class="mt-4 border-t border-default pt-3 text-sm text-muted">
      None of the options is meant for children, during pregnancy, or for people who already know they have diabetes. If you have symptoms, see a doctor instead.
      <ULink to="/doctor" class="underline">When to see a doctor</ULink>
    </p>
  </section>
</template>
