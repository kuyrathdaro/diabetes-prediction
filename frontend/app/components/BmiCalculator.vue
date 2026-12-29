<script setup lang="ts">
const props = defineProps<{ field: NumberField }>()
const emit = defineEmits<{ use: [bmi: number] }>()
const open = defineModel<boolean>('open', { required: true })

const systems = Object.entries(unitSystems).map(([value, { label }]) => ({ value, label }))
const system = ref<UnitSystem>('metric')
// Each unit system keeps its own numbers. They never leave this page.
const drafts = reactive<Record<UnitSystem, Record<string, number | undefined>>>({ metric: {}, us: {} })

const fields = computed(() => unitSystems[system.value].fields)
const schema = computed(() => schemaOfFields(fields.value))
const bmi = computed(() => {
  const { success, data } = schema.value.safeParse(drafts[system.value])
  return success ? unitSystems[system.value].bmi(data as Record<string, number>) : null
})
const accepted = computed(() => bmi.value === null || (bmi.value >= props.field.min && bmi.value <= props.field.max))

function use() {
  if (bmi.value === null || !accepted.value) return
  emit('use', bmi.value)
  open.value = false
}
</script>

<template>
  <UModal v-model:open="open" title="Calculate your BMI" description="Your height and weight stay in this browser.">
    <template #body>
      <UForm :key="system" :schema="schema" :state="drafts[system]" novalidate class="space-y-5" @submit="use">
        <URadioGroup
          v-model="system"
          :items="systems"
          aria-label="Units"
          orientation="horizontal"
          variant="table"
          indicator="hidden"
          :ui="{ fieldset: 'w-full', item: 'flex-1 justify-center py-2', label: 'text-center' }"
        />
        <div class="grid grid-cols-2 gap-x-4 gap-y-5">
          <UFormField
            v-for="item in fields"
            :key="item.name"
            :name="item.name"
            :label="item.label"
          >
            <HealthFieldInput v-model="drafts[system][item.name]" :field="item" />
          </UFormField>
        </div>
        <div class="flex min-h-10 flex-wrap items-center justify-between gap-3">
          <p role="status" :class="accepted ? 'text-highlighted' : 'text-error'">
            <template v-if="bmi !== null && accepted">
              Your BMI is <strong class="font-semibold">{{ bmi }}</strong>
            </template>
            <template v-else-if="bmi !== null">
              That gives a BMI of {{ bmi }}. Check your height and weight.
            </template>
          </p>
          <UButton type="submit" size="lg">
            Use this BMI
          </UButton>
        </div>
      </UForm>
    </template>
  </UModal>
</template>
