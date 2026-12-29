<script setup lang="ts">
import type { NuxtError } from '#app'

const props = defineProps<{ error: NuxtError }>()

const notFound = computed(() => props.error.status === 404)
</script>

<template>
  <UApp>
    <main class="min-h-screen flex flex-col items-center justify-center gap-4 px-4 text-center">
      <p class="text-sm font-medium text-muted">
        Error {{ error.status }}
      </p>
      <h1 class="text-3xl font-semibold text-highlighted">
        {{ notFound ? 'Page not found' : 'Something went wrong' }}
      </h1>
      <p class="text-muted max-w-md">
        {{ notFound ? 'This page doesn\'t exist or has moved.' : 'The page could not be shown. Please try again.' }}
      </p>
      <UButton size="lg" @click="clearError({ redirect: '/' })">
        Back to the form
      </UButton>
    </main>
  </UApp>
</template>
