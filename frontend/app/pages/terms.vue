<script setup lang="ts">
useHead({ title: 'Terms' })
</script>

<template>
  <div class="mx-auto max-w-3xl">
    <h1 class="mb-6 text-3xl font-semibold tracking-tight text-highlighted">Terms and Conditions</h1>

    <p class="mb-4 text-default">
      By using this app, you agree to these terms. If you don't agree, please don't use it.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">1. What This App Is</h2>
    <p class="mb-4 text-default">
      A free learning project that estimates the risk of diabetes from the values you enter. It is for education and information only.
      No health authority has reviewed or approved it as a medical device. Healthcare professionals must not use it to decide on care.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">2. No Medical Advice</h2>
    <p class="mb-4 text-default">
      An estimate is not a diagnosis, and this app is not a substitute for professional medical advice, diagnosis or treatment. Always ask a doctor or another qualified professional.
      Don't delay a visit or a test, and don't start, stop or change a medicine, because of an estimate.
      <ULink to="/doctor" class="text-highlighted underline">When to see a doctor</ULink>
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">3. When Not to Use It</h2>
    <ul class="mb-4 list-disc space-y-1 pl-5 text-default">
      <li>If you are under 18</li>
      <li>During pregnancy</li>
      <li>If you already know you have diabetes</li>
      <li>In an emergency, or if you have symptoms. Get medical help instead.</li>
    </ul>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">4. Estimates Can Be Wrong</h2>
    <p class="mb-4 text-default">
      The estimates come from studies of other people. They miss some people who have diabetes, and flag many who don't. We don't promise that they are correct, complete or right for you, or that the app is always available.
      The app is provided as it is, without any warranty.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">5. Responsibility</h2>
    <p class="mb-4 text-default">
      What you decide about your health is up to you and your healthcare professional.
      As far as the law allows, the people who make and run this app are not liable for any harm, loss or cost that comes from using it, from relying on an estimate, or from not being able to use it.
      This doesn't limit any liability that the law doesn't let us limit, or your rights as a consumer.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">6. Your Data</h2>
    <p class="mb-4 text-default">
      The server uses your values to make the estimate and doesn't save them. The test for the next 10 years runs in your browser only.
      <ULink to="/privacy" class="text-highlighted underline">Privacy Policy</ULink>
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">7. Changes</h2>
    <p class="mb-4 text-default">
      We may update these terms when the app changes. The terms on this page apply when you use it.
      Last updated: December 2026.
    </p>
  </div>
</template>
