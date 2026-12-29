<script setup lang="ts">
import type { AdminModel, ModelVersion, TrainingJob } from '~/types/admin'

const props = defineProps<{ model: AdminModel, job: TrainingJob | null }>()

const admin = useAdminStore()

const algorithm = ref(props.model.algorithms[0]!)
const algorithmItems = computed(() => props.model.algorithms.map(value => ({ value, label: algorithms[value] })))

const live = computed(() => props.model.versions.find(version => version.version === props.model.live))
const job = computed(() => (props.job?.model === props.model.name ? props.job : null))

// The version waiting for confirmation.
const chosen = ref<ModelVersion | null>(null)
const sameData = computed(() => chosen.value?.dataset_sha256 === live.value?.dataset_sha256)
const confirming = computed({
  get: () => chosen.value !== null,
  set: (open) => { if (!open) chosen.value = null },
})

async function confirm() {
  if (chosen.value) await admin.makeLive(props.model.name, chosen.value.version)
  chosen.value = null
}
</script>

<template>
  <section :aria-labelledby="`model-${model.name}`">
    <div class="flex flex-wrap items-start justify-between gap-3">
      <div>
        <h2 :id="`model-${model.name}`" class="text-xl font-semibold text-highlighted">
          {{ models[model.name].name }}
        </h2>
        <p class="mt-1 text-sm text-muted">
          {{ model.dataset_ready ? `Dataset: ${model.dataset}` : `${model.dataset} is missing in the server's data folder. The README says how to get it.` }}
        </p>
      </div>
      <USwitch
        :model-value="model.visible"
        label="Shown to visitors"
        :disabled="admin.busy"
        @update:model-value="admin.setVisible(model.name, $event)"
      />
    </div>

    <div class="mt-4 flex flex-wrap items-end gap-3">
      <UFormField label="Algorithm" :name="`algorithm-${model.name}`">
        <USelect v-model="algorithm" :items="algorithmItems" class="w-52" />
      </UFormField>
      <UButton
        icon="i-lucide-play"
        :loading="job?.status === 'running'"
        :disabled="!model.dataset_ready || admin.training || admin.busy"
        @click="admin.train(model.name, algorithm)"
      >
        {{ job?.status === 'running' ? 'Training…' : 'Train new version' }}
      </UButton>
    </div>

    <div aria-live="polite">
      <UAlert
        v-if="job?.status === 'done'"
        class="mt-4"
        color="primary"
        variant="soft"
        icon="i-lucide-circle-check"
        title="Training finished"
        :description="job.version === model.live ? 'The new version is live.' : 'The new version is saved. Compare it below, then make it live if it is better.'"
      />
      <UAlert
        v-else-if="job?.status === 'failed'"
        class="mt-4"
        color="error"
        variant="soft"
        icon="i-lucide-circle-x"
        title="Training failed"
        description="The live version hasn't changed. The server log has the details."
      />
    </div>

    <EstimateChart :days="model.daily_estimates" class="mt-6" />

    <ul v-if="model.versions.length" class="mt-6 space-y-3">
      <AdminVersion
        v-for="version in model.versions"
        :key="version.version"
        :version="version"
        :live="live"
        :estimates="model.estimates_by_version[version.version] ?? 0"
        :disabled="admin.busy"
        @make-live="chosen = version"
      />
    </ul>
    <p v-else class="mt-4 rounded-lg border border-default p-6 text-center text-muted">
      Not trained yet. The first version goes live by itself.
    </p>

    <UModal
      v-model:open="confirming"
      title="Make this version live?"
      description="Visitors get predictions from it right away. You can switch back at any time."
      :ui="{ footer: 'justify-end' }"
    >
      <template v-if="chosen" #body>
        <p class="mb-4 text-sm text-default">
          {{ algorithms[chosen.algorithm] }}
        </p>
        <MetricList :metrics="chosen.metrics" :compare-with="sameData ? live?.metrics : undefined" />
        <p v-if="live && !sameData" class="mt-4 text-sm text-default">
          It learned from another dataset than the live version, so don't compare the two scores directly. The form can change too.
        </p>
      </template>
      <template #footer>
        <UButton color="neutral" variant="ghost" @click="confirming = false">
          Cancel
        </UButton>
        <UButton :loading="admin.busy" @click="confirm">
          Make live
        </UButton>
      </template>
    </UModal>
  </section>
</template>
