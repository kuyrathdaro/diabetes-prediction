<script setup lang="ts">
const store = useDiabetesStore()
const panel = useTemplateRef<HTMLElement>('panel')
const columns = useTemplateRef<HTMLElement>('columns')

onMounted(store.loadModels)

// On phones the result sits below the form. Beside it, a low window can hide the top of the result.
async function showResult() {
  await nextTick()
  const beside = window.matchMedia('(min-width: 1024px)').matches
  const headerHeight = 56
  if (beside && panel.value && panel.value.getBoundingClientRect().top >= headerHeight) return
  const calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  const target = beside ? columns.value : panel.value
  target?.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' })
}
</script>

<template>
  <div>
    <h1 class="text-3xl font-semibold tracking-tight text-highlighted">
      Estimate your diabetes risk
    </h1>
    <p class="mt-2 max-w-2xl text-muted">
      Enter your health values to see an estimate and what drives it.
      This is a learning project, not a medical diagnosis, so don't base decisions about your health on it.
    </p>

    <DemoNotice v-if="store.demo" class="mt-6" />

    <ModelPicker v-if="store.visible.length > 1" v-model="store.modelId" :visible="store.visible" :datasets="store.datasets" class="mt-8" />

    <ModelGuide :model="store.model" class="mt-3" />

    <div ref="columns" class="mt-6 grid scroll-mt-20 items-start gap-6 lg:grid-cols-[minmax(0,3fr)_minmax(0,2fr)]">
      <UCard>
        <PredictionForm :key="store.modelId" :model="store.model" @predicted="showResult" />
      </UCard>

      <div ref="panel" class="scroll-mt-20 space-y-6 lg:sticky lg:top-20">
        <UCard aria-live="polite">
          <h2 class="sr-only">
            Result
          </h2>
          <UAlert v-if="store.session.error" color="error" variant="soft" icon="i-lucide-circle-x" title="No estimate" :description="store.session.error" />
          <template v-else-if="store.session.result && store.session.values">
            <FindriscResult v-if="store.model.id === 'future'" :model="store.model" :values="store.session.values" />
            <PredictionResult v-else :model="store.model" :result="store.session.result" :values="store.session.values" />
            <p v-if="store.historyError" class="mt-4 text-sm text-error">
              {{ store.historyError }}
            </p>
          </template>
          <div v-else class="flex flex-col items-center gap-2 py-10 text-center lg:py-24">
            <UIcon name="i-lucide-activity" class="size-8 text-dimmed" />
            <p class="font-medium text-highlighted">
              Your estimate appears here
            </p>
            <p class="max-w-xs text-sm text-muted">
              Fill in the form, or try the example to see how it works.
            </p>
          </div>
        </UCard>
        <WhatIf v-if="store.consent && store.session.result && store.session.values" :key="store.modelId" :model="store.model" :result="store.session.result" :values="store.session.values" />
      </div>
    </div>
  </div>
</template>
