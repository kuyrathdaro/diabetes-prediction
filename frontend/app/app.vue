<script setup lang="ts">
useHead({
  titleTemplate: title => (title ? `${title} · Diabetes Prediction` : 'Diabetes Prediction'),
  meta: [{ name: 'description', content: 'Estimate diabetes risk from eight health values. For education only.' }],
})
</script>

<template>
  <UApp>
    <NuxtLayout>
      <NuxtPage />
    </NuxtLayout>
  </UApp>
</template>
