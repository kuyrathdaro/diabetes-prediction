<script setup lang="ts">
useHead({ title: 'Terms' })
</script>

<template>
  <div class="mx-auto max-w-3xl">
    <h1 class="mb-6 text-3xl font-semibold tracking-tight text-highlighted">Terms and Conditions</h1>

    <p class="mb-4 text-default">
      By using this application, you agree to the following terms and conditions. If you do not agree, please do not use the service.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">1. Purpose</h2>
    <p class="mb-4 text-default">
      This application provides a simple tool for estimating the risk of diabetes using health metrics entered by the user. It is intended for educational and informational purposes only. It isn't an approved medical device, and professionals shouldn't use it to decide on care.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">2. No Medical Advice</h2>
    <p class="mb-4 text-default">
      This tool is not a substitute for professional medical advice, diagnosis, or treatment. Always consult a qualified healthcare provider for medical guidance.
      Don't delay a visit or a test, and don't start, stop or change a medicine, because of an estimate.
      <ULink to="/doctor" class="text-highlighted underline">When to see a doctor</ULink>
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">3. Data Handling</h2>
    <p class="mb-4 text-default">
      The server uses your values to make the estimate and doesn't save them. The test for the next 10 years runs in your browser only. Your history is saved only in your browser, and you can delete it at any time.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">4. Limitation of Liability</h2>
    <p class="mb-4 text-default">
      We are not responsible for any decisions you make based on the predictions provided by this tool. Use it at your own discretion.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">5. Modifications</h2>
    <p class="mb-4 text-default">
      We may update or modify these terms at any time. Continued use of the application means you accept the changes.
    </p>
  </div>
</template>
