<script setup lang="ts">
useHead({
  titleTemplate: title => (title ? `${title} · Diabetes Prediction` : 'Diabetes Prediction'),
  meta: [{ name: 'description', content: 'Estimate diabetes risk with or without a blood test. For education only.' }],
})
</script>

<template>
  <UApp>
    <NuxtLayout>
      <NuxtPage />
    </NuxtLayout>
  </UApp>
</template>
