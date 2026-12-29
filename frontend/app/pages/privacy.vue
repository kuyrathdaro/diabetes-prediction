<script setup lang="ts">
useHead({ title: 'Privacy' })
</script>

<template>
  <div class="mx-auto max-w-3xl">
    <h1 class="mb-6 text-3xl font-semibold tracking-tight text-highlighted">Privacy Policy</h1>

    <p class="mb-4 text-default">
      This application is committed to protecting your privacy. Your health values are used only to make an estimate, and your history stays in your browser.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">What Information We Collect</h2>
    <p class="mb-4 text-default">
      The health values you enter, such as age, BMI and glucose. We don't ask for your name or email.
      The server may log technical details of requests, such as IP addresses, but not the values you enter.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">How We Use Your Data</h2>
    <p class="mb-4 text-default">
      Your values are sent to our server to make the estimate. The server doesn't save them.
      It only counts how many estimates are made each day.
      The test for the next 10 years is different: your browser adds up the points, and your answers are never sent.
      Values you try with the "What if" sliders are also sent, but not counted or saved anywhere.
      The height and weight you enter in the BMI calculator never leave your browser.
      Each estimate and the values in the form are also saved in your own browser, so you can see them on the History page.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">Third-Party Services</h2>
    <p class="mb-4 text-default">
      We do not share your data with any third parties or use external analytics tools that collect user data.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">Data Security</h2>
    <p class="mb-4 text-default">
      Anyone who can use this browser can see your saved history. Clear it if you share the device.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">Your Rights</h2>
    <p class="mb-4 text-default">
      You can delete single estimates or your whole history at any time on the History page.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">Changes to This Policy</h2>
    <p class="mb-4 text-default">
      We may update this policy to reflect changes to our practices. Any changes will be posted on this page.
    </p>
  </div>
</template>
