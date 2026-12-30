<script setup lang="ts">
useHead({ title: 'Privacy' })

// Set by whoever runs the site, see README.md.
const { contact } = useRuntimeConfig().public
</script>

<template>
  <div class="mx-auto max-w-3xl">
    <h1 class="mb-6 text-3xl font-semibold tracking-tight text-highlighted">Privacy Policy</h1>

    <p class="mb-4 text-default">
      In short: your health values are used only to make an estimate. The server doesn't save them, and your history stays in your browser.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">What Leaves Your Browser</h2>
    <ul class="mb-4 list-disc space-y-1 pl-5 text-default">
      <li><strong>With lab results, and without a blood test:</strong> your answers go to our server, which makes the estimate and then forgets them. The same goes for values you try with the "What if" sliders.</li>
      <li><strong>In the next 10 years:</strong> nothing. Your browser adds up the points.</li>
      <li><strong>BMI calculator:</strong> nothing. Your height and weight stay in your browser.</li>
    </ul>

    <p class="mb-4 text-default">
      Your answers are only sent if you agree, with the box above the "Estimate risk" button. We ask again on every visit. Untick it at any time, and nothing more is sent.
    </p>

    <p class="mb-4 text-default">
      We never ask for your name, email or other contact details. Please don't enter health values of someone else without their consent.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">What the Server Keeps</h2>
    <ul class="mb-4 list-disc space-y-1 pl-5 text-default">
      <li>How many estimates were made each day, for each option and model version. Sliders aren't counted.</li>
      <li>Possibly technical logs of requests, such as IP addresses and times, but not the values you enter.</li>
    </ul>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">What Your Browser Keeps</h2>
    <ul class="mb-4 list-disc space-y-1 pl-5 text-default">
      <li>Your history: each estimate, its date and the values you entered. It has no end date, so it stays until you delete it.</li>
      <li>Your choice of light or dark mode.</li>
    </ul>

    <p class="mb-4 text-default">
      Anyone who can use this browser can see your history. On a shared device, delete it when you are done.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">Cookies, Analytics and Sharing</h2>
    <p class="mb-4 text-default">
      The app sets no cookies, uses no analytics or advertising, and loads nothing from other sites. We don't share or sell your data.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">Security</h2>
    <p class="mb-4 text-default">
      Before you enter real values on a public website, check that its address starts with https://. Otherwise others on the network could read them on the way.
    </p>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">Your Choices</h2>
    <p class="mb-4 text-default">
      You can delete single estimates or your whole history at any time on the History page. The server has nothing about you to show, correct or delete, apart from what may be in technical logs.
    </p>

    <template v-if="contact">
      <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">Contact</h2>
      <p class="mb-4 text-default">
        Questions about your privacy: {{ contact }}.
        Depending on where you live, you can also complain to your data protection authority.
      </p>
    </template>

    <h2 class="mt-6 mb-2 text-xl font-semibold text-highlighted">Changes to This Policy</h2>
    <p class="mb-4 text-default">
      We may update this policy when the app changes. Any changes will be posted on this page.
      Last updated: December 2026.
    </p>
  </div>
</template>
