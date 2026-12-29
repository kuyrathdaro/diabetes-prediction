<script setup lang="ts">
import type { ModelId } from '~/types/diabetes'

const selected = defineModel<ModelId>({ required: true })

const props = defineProps<{ visible: ModelId[] }>()

const items = computed(() => modelList.filter(model => props.visible.includes(model.id)).map(model => ({ value: model.id, label: model.name, description: model.summary })))
</script>

<template>
  <URadioGroup
    v-model="selected"
    :items="items"
    variant="card"
    legend="How do you want to estimate it?"
    :ui="{ fieldset: 'grid gap-3 sm:grid-cols-2', legend: 'mb-3 font-medium text-highlighted' }"
  />
</template>
