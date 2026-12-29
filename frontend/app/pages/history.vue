<script setup lang="ts">
useHead({ title: 'History' })

const store = useDiabetesStore()
const loading = ref(true)
const confirming = ref(false)

onMounted(async () => {
  await store.loadHistory()
  loading.value = false
})

async function clearAll() {
  await store.removeAll()
  confirming.value = false
}
</script>

<template>
  <div class="mx-auto max-w-3xl">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <h1 class="text-3xl font-semibold tracking-tight text-highlighted">
          History
        </h1>
        <p class="mt-2 text-muted">
          Saved only in this browser. These are estimates, not test results, so don't use them to follow your health.
        </p>
      </div>
      <UModal
        v-if="store.history.length"
        v-model:open="confirming"
        title="Clear all history?"
        description="This deletes every saved estimate from this browser. It can't be undone."
        :ui="{ footer: 'justify-end' }"
      >
        <UButton color="neutral" variant="outline" icon="i-lucide-trash-2">
          Clear all
        </UButton>
        <template #footer>
          <UButton color="neutral" variant="ghost" @click="confirming = false">
            Cancel
          </UButton>
          <UButton color="error" @click="clearAll">
            Clear all
          </UButton>
        </template>
      </UModal>
    </div>

    <UAlert v-if="store.historyError" class="mt-6" color="error" variant="soft" icon="i-lucide-circle-x" :title="store.historyError" />

    <p v-if="loading" class="mt-8 text-muted">
      Loading…
    </p>
    <ul v-else-if="store.history.length" class="mt-8 space-y-4">
      <HistoryEntryCard v-for="entry in store.history" :key="entry.id" :entry="entry" @remove="store.removeEntry(entry.id)" />
    </ul>
    <div v-else-if="!store.historyError" class="mt-8 flex flex-col items-center gap-4 rounded-lg border border-default py-16 text-center">
      <p class="text-muted">
        No estimates yet.
      </p>
      <UButton to="/">
        Make an estimate
      </UButton>
    </div>
  </div>
</template>
