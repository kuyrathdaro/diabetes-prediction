<script setup lang="ts">
import type { FormSubmitEvent } from '@nuxt/ui'
import type { HealthValues } from '~/types/diabetes'

const props = defineProps<{ model: PredictionModel }>()
const emit = defineEmits<{ predicted: [] }>()

const store = useDiabetesStore()
const session = computed(() => store.sessions[props.model.id])
const schema = computed(() => schemaOf(props.model))
const form = useTemplateRef('form')

const bmiField = computed(() => fieldsOf(props.model).find((field): field is NumberField => field.name === 'bmi'))
const calculating = ref(false)

/** Only for estimates made on the server. The browser's own test sends nothing. */
const needsConsent = computed(() => props.model.endpoint !== undefined)
const checkConsent = () => needsConsent.value && !store.consent
  ? [{ name: 'consent', message: 'Tick this box to get an estimate' }]
  : []

async function onSubmit(event: FormSubmitEvent<unknown>) {
  await store.predict(props.model.id, event.data as HealthValues)
  emit('predicted')
}

function fill(values: HealthValues) {
  store.fill(props.model.id, values)
  form.value?.clear()
}

function useBmi(bmi: number) {
  session.value.draft.bmi = bmi
  form.value?.clear('bmi')
}
</script>

<template>
  <div>
    <UForm ref="form" :schema="schema" :validate="checkConsent" :state="session.draft" novalidate class="space-y-8" @submit="onSubmit">
      <div role="group" aria-labelledby="samples" class="flex flex-wrap items-center gap-2">
        <p id="samples" class="w-full text-sm text-muted sm:mr-1 sm:w-auto">
          Just testing? Fill in a sample:
        </p>
        <UButton color="neutral" variant="soft" icon="i-lucide-trending-down" @click="fill(model.samples.lower)">
          Lower risk
        </UButton>
        <UButton color="neutral" variant="soft" icon="i-lucide-trending-up" @click="fill(model.samples.higher)">
          Higher risk
        </UButton>
      </div>

      <fieldset v-for="group in model.groups" :key="group.title">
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
            <template v-if="field === bmiField" #hint>
              <UButton size="sm" variant="link" class="p-0" @click="calculating = true">
                Calculate BMI
              </UButton>
            </template>
            <HealthFieldInput v-model="session.draft[field.name]" :field="field" />
          </UFormField>
        </div>
      </fieldset>

      <UFormField v-if="needsConsent" name="consent">
        <UCheckbox
          v-model="store.consent"
          label="I agree that my health answers are sent to the server for this estimate"
          description="They aren't saved there. Untick this at any time to stop sending them."
        />
      </UFormField>

      <div class="flex flex-wrap gap-2">
        <UButton type="submit" size="lg" :loading="session.loading" class="w-full justify-center sm:w-auto">
          Estimate risk
        </UButton>
        <UButton size="lg" color="neutral" variant="ghost" @click="fill({})">
          Reset
        </UButton>
      </div>
      <p class="text-sm text-muted">
        By estimating, you accept the <ULink to="/terms" class="underline">Terms</ULink>: this is not medical advice.
        <template v-if="!needsConsent">
          Your answers stay in this browser.
        </template>
        <ULink to="/privacy" class="underline">Privacy</ULink>
      </p>
    </UForm>

    <BmiCalculator v-if="bmiField" v-model:open="calculating" :field="bmiField" @use="useBmi" />
  </div>
</template>
