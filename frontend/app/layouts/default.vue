<template>
  <div class="min-h-screen flex flex-col">
    <AppHeader />
    <main class="flex-1">
      <UContainer class="py-8 lg:py-12">
        <slot />
      </UContainer>
    </main>
    <AppFooter />
  </div>
</template>
