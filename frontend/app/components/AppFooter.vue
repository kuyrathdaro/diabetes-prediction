<template>
  <footer class="border-t border-default">
    <UContainer class="flex flex-col gap-4 py-6 text-sm text-muted sm:flex-row sm:items-start sm:justify-between">
      <p class="max-w-2xl">
        <strong class="font-medium text-default">Not a medical diagnosis.</strong>
        The estimates come from a US study of 768 women of Pima heritage aged 21 and over, a US survey of adults, and a Finnish study.
        They may not fit you.
        Only a doctor and a blood test can tell whether you have diabetes.
      </p>
      <nav aria-label="More" class="flex shrink-0 flex-wrap gap-x-4 gap-y-2">
        <ULink to="/doctor">When to see a doctor</ULink>
        <ULink to="/privacy">Privacy</ULink>
        <ULink to="/terms">Terms</ULink>
      </nav>
    </UContainer>
  </footer>
</template>
