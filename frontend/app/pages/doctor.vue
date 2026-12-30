<script setup lang="ts">
useHead({ title: 'When to see a doctor' })

// From the CDC, see the links at the end of the page.
const symptoms = [
  'Urinating often',
  'More thirst or hunger than usual',
  'Losing weight without trying',
  'Tiredness',
  'Blurry vision',
  'Wounds that heal very slowly',
  'Numb or tingling hands or feet',
  'Frequent urinary or yeast infections',
]
</script>

<template>
  <div class="mx-auto max-w-3xl">
    <h1 class="text-3xl font-semibold tracking-tight text-highlighted">
      When to see a doctor
    </h1>
    <p class="mt-2 text-muted">
      This app compares you with people in old studies. It can't examine you, and it is often wrong. A professional can test you.
    </p>

    <UAlert
      class="mt-6"
      color="error"
      variant="subtle"
      icon="i-lucide-siren"
      title="Get emergency help right away"
      description="Call your local emergency number if you have trouble breathing, keep vomiting, or your breath smells fruity. Very high blood sugar can be life-threatening, also in people who don't know they have diabetes."
      :ui="{ title: 'text-highlighted', description: 'text-default' }"
    />

    <h2 class="mt-8 text-xl font-semibold text-highlighted">
      See a doctor soon if you notice
    </h2>
    <ul class="mt-3 grid list-disc gap-x-6 gap-y-1 pl-5 text-default sm:grid-cols-2">
      <li v-for="symptom in symptoms" :key="symptom">
        {{ symptom }}
      </li>
    </ul>
    <p class="mt-3 text-default">
      Go whatever this app says. Many people with type 2 diabetes notice nothing at all, so feeling well doesn't rule it out either.
    </p>

    <h2 class="mt-8 text-xl font-semibold text-highlighted">
      Ask for a blood test
    </h2>
    <p class="mt-3 text-default">
      Only a blood sugar test can show whether you have diabetes. It is quick, and there are a few kinds, such as HbA1c and fasting blood sugar. A doctor chooses the right one and explains the result.
    </p>
    <p class="mt-3 text-default">
      Ask about it if an estimate here is high, or if diabetes runs in your family, you are overweight, or you once had diabetes during pregnancy.
    </p>

    <h2 class="mt-8 text-xl font-semibold text-highlighted">
      Please don't use this app to
    </h2>
    <ul class="mt-3 list-disc space-y-1 pl-5 text-default">
      <li>decide that you do or don't have diabetes</li>
      <li>skip or delay a test or a visit</li>
      <li>start, stop or change a medicine</li>
      <li>manage diabetes you already have</li>
    </ul>

    <p class="mt-8 text-sm text-muted">
      Source: US Centers for Disease Control and Prevention, pages on
      <ULink to="https://www.cdc.gov/diabetes/signs-symptoms/index.html" target="_blank" class="underline">symptoms</ULink>,
      <ULink to="https://www.cdc.gov/diabetes/risk-factors/index.html" target="_blank" class="underline">risk factors</ULink>,
      <ULink to="https://www.cdc.gov/diabetes/diabetes-testing/index.html" target="_blank" class="underline">testing</ULink> and
      <ULink to="https://www.cdc.gov/diabetes/about/diabetic-ketoacidosis.html" target="_blank" class="underline">diabetic ketoacidosis</ULink>.
      The CDC's pages are free to read, and say more than this one. We put them in our own words.
      Neither the CDC nor the US government endorses this app or has any part in it.
    </p>
  </div>
</template>
