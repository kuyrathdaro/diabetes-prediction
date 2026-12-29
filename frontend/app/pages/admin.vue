<script setup lang="ts">
useHead({ title: 'Admin', meta: [{ name: 'robots', content: 'noindex' }] })

const admin = useAdminStore()

onMounted(() => {
  if (admin.token) admin.load()
})
onBeforeUnmount(admin.stopPolling)
</script>

<template>
  <AdminLogin v-if="!admin.token" />
  <div v-else class="mx-auto max-w-4xl">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="text-3xl font-semibold tracking-tight text-highlighted">
          Models
        </h1>
        <p class="mt-2 text-muted">
          Train new versions, compare them, and choose what visitors use.
        </p>
      </div>
      <UButton color="neutral" variant="ghost" icon="i-lucide-log-out" @click="admin.logout()">
        Sign out
      </UButton>
    </div>

    <UAlert v-if="admin.error" class="mt-6" color="error" variant="soft" icon="i-lucide-circle-x" :title="admin.error">
      <template #actions>
        <UButton color="neutral" variant="outline" size="sm" @click="admin.load()">
          Try again
        </UButton>
      </template>
    </UAlert>

    <DemoNotice v-if="admin.state?.demo" class="mt-6" />

    <div v-if="admin.state" class="mt-10 space-y-12">
      <AdminModel v-for="model in admin.state.models" :key="model.name" :model="model" :job="admin.state.job" />
      <AdminActivity :entries="admin.state.activity" />
    </div>
    <p v-else-if="!admin.error" class="mt-8 text-muted">
      Loading…
    </p>
  </div>
</template>
