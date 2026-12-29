<script setup lang="ts">
const admin = useAdminStore()
const password = ref('')

async function submit() {
  await admin.login(password.value)
  password.value = ''
}
</script>

<template>
  <UCard class="mx-auto max-w-sm">
    <h1 class="text-xl font-semibold text-highlighted">
      Admin sign-in
    </h1>
    <form class="mt-6 space-y-4" @submit.prevent="submit">
      <UFormField label="Password" name="password">
        <UInput v-model="password" type="password" autocomplete="current-password" required size="lg" class="w-full" />
      </UFormField>
      <UAlert v-if="admin.error" color="error" variant="soft" icon="i-lucide-circle-x" :title="admin.error" />
      <UButton type="submit" size="lg" block :loading="admin.busy">
        Sign in
      </UButton>
    </form>
  </UCard>
</template>
