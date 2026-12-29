<script setup lang="ts">
import type { FormSubmitEvent } from '@nuxt/ui'
import type { FieldName, HealthValues } from '~/types/diabetes'

const store = useDiabetesStore()

const emit = defineEmits<{ predicted: [] }>()

// Keeps the last values when returning from another page.
const state = reactive<Partial<Record<FieldName, number>>>({ ...store.values })
const form = useTemplateRef('form')

async function onSubmit(event: FormSubmitEvent<unknown>) {
  await store.predict(event.data as HealthValues)
  emit('predicted')
}

function fill(values: HealthValues) {
  for (const field of healthFields) state[field.name] = values[field.name]
  form.value?.clear()
  store.reset()
}
</script>

<template>
  <UForm ref="form" :schema="healthSchema" :state="state" novalidate class="space-y-8" @submit="onSubmit">
    <fieldset v-for="group in fieldGroups" :key="group.title">
      <legend class="mb-4 flex items-center gap-2 font-medium text-highlighted">
        <UIcon :name="group.icon" class="size-4 text-primary" />
        {{ group.title }}
      </legend>
      <div class="grid gap-x-4 gap-y-5 sm:grid-cols-2">
        <UFormField
          v-for="field in group.fields"
          :key="field.name"
          :name="field.name"
          :label="field.label"
          :hint="field.optional ? 'Optional' : undefined"
          :help="field.hint"
        >
          <UInput
            v-model.number="state[field.name]"
            type="number"
            :inputmode="field.decimals ? 'decimal' : 'numeric'"
            :step="field.decimals ? 'any' : 1"
            :min="field.min"
            :max="field.max"
            size="lg"
            class="w-full"
            :ui="{ base: field.unit ? 'pe-20' : undefined }"
          >
            <template v-if="field.unit" #trailing>
              <span class="text-sm text-muted">{{ field.unit }}</span>
            </template>
          </UInput>
        </UFormField>
      </div>
    </fieldset>

    <div class="flex flex-wrap gap-2">
      <UButton type="submit" size="lg" :loading="store.loading" class="w-full justify-center sm:w-auto">
        Estimate risk
      </UButton>
      <UButton size="lg" color="neutral" variant="soft" icon="i-lucide-wand-sparkles" @click="fill(exampleValues)">
        Try an example
      </UButton>
      <UButton size="lg" color="neutral" variant="ghost" @click="fill({})">
        Reset
      </UButton>
    </div>
  </UForm>
</template>
