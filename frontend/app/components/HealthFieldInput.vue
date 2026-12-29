<script setup lang="ts">
defineProps<{ field: HealthField }>()

const value = defineModel<any>()
</script>

<template>
  <!-- Long lists and labels open in a menu; short ones stay visible. -->
  <USelect
    v-if="field.type === 'choice' && (field.menu || field.options.length > 3)"
    v-model="value"
    :items="field.options"
    placeholder="Choose"
    size="lg"
    class="w-full"
  />
  <URadioGroup
    v-else-if="field.type === 'choice'"
    v-model="value"
    :items="field.options"
    :aria-label="field.label"
    orientation="horizontal"
    variant="table"
    indicator="hidden"
    :ui="{ fieldset: 'w-full', item: 'flex-1 justify-center py-2', label: 'text-center' }"
  />
  <UInput
    v-else
    v-model.number="value"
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
</template>
