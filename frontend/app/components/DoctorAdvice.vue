<script setup lang="ts">
defineProps<{ advice: string }>()
</script>

<template>
  <UAlert
    color="info"
    variant="subtle"
    icon="i-lucide-stethoscope"
    title="Don't rely on this estimate"
    :ui="{ title: 'text-highlighted', description: 'text-default' }"
  >
    <template #description>
      {{ advice }}
      <ULink to="/doctor" class="font-medium text-highlighted underline">
        When to see a doctor
      </ULink>
    </template>
  </UAlert>
</template>
