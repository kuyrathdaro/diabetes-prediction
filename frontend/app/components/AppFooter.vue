<template>
  <footer class="border-t border-default">
    <UContainer class="flex flex-col gap-4 py-6 text-sm text-muted sm:flex-row sm:items-start sm:justify-between">
      <p class="max-w-2xl">
        <strong class="font-medium text-default">Not a medical diagnosis.</strong>
        The estimates come from a US study of 768 women of Pima heritage aged 21 and over, a US survey of adults, and a Finnish study.
        They may not fit you.
        Talk to a doctor about your health.
      </p>
      <nav aria-label="Legal" class="flex shrink-0 gap-4">
        <ULink to="/privacy">Privacy</ULink>
        <ULink to="/terms">Terms</ULink>
      </nav>
    </UContainer>
  </footer>
</template>
