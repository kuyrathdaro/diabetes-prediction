<script setup lang="ts">
const links = [
  { label: 'Predict', to: '/', icon: 'i-lucide-activity' },
  { label: 'History', to: '/history', icon: 'i-lucide-history' },
]
</script>

<template>
  <header class="sticky top-0 z-10 border-b border-default bg-default/90 backdrop-blur">
    <UContainer class="flex h-14 items-center gap-2">
      <NuxtLink to="/" class="mr-auto flex items-center gap-2 font-semibold text-highlighted">
        <UIcon name="i-lucide-droplet" class="size-5 text-primary" />
        <span>Diabetes<span class="hidden sm:inline"> Prediction</span></span>
      </NuxtLink>
      <nav aria-label="Main" class="flex gap-1">
        <UButton
          v-for="link in links"
          :key="link.to"
          :to="link.to"
          :icon="link.icon"
          color="neutral"
          variant="ghost"
          active-color="primary"
          active-variant="soft"
        >
          {{ link.label }}
        </UButton>
      </nav>
      <UColorModeButton />
    </UContainer>
  </header>
</template>
