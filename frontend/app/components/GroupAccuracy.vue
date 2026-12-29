<script setup lang="ts">
import type { GroupCounts } from '~/types/admin'

const props = defineProps<{ groups: GroupCounts[] | null }>()

/** With fewer people than this, one or two of them move the percentage a lot. */
const ENOUGH_PEOPLE = 30
/** How many points below the whole dataset counts as clearly worse. */
const CLEARLY_WORSE = 15

const share = (part: number, whole: number) => (whole ? part / whole * 100 : null)

const tables = computed(() => [...new Set(props.groups?.map(group => group.by))].map((by) => {
  const rows = props.groups!.filter(group => group.by === by)
  const total = (count: 'cases' | 'found') => rows.reduce((sum, row) => sum + row[count], 0)
  const average = share(total('found'), total('cases')) ?? 0
  return {
    by,
    rows: rows.map((row) => {
      const found = share(row.found, row.cases)
      const right = share(row.found, row.flagged)
      return {
        group: row.group,
        cases: row.cases.toLocaleString('en-US'),
        found: found === null ? '–' : `${found.toFixed(1)}%`,
        right: right === null ? '–' : `${right.toFixed(1)}%`,
        fewCases: row.cases < ENOUGH_PEOPLE,
        fewFlagged: row.flagged < ENOUGH_PEOPLE,
        worse: found !== null && row.cases >= ENOUGH_PEOPLE && average - found >= CLEARLY_WORSE,
      }
    }),
  }
}))

const uncertain = computed(() => tables.value.some(table => table.rows.some(row => row.fewCases || row.fewFlagged)))
const worse = computed(() => tables.value.some(table => table.rows.some(row => row.worse)))
</script>

<template>
  <UCollapsible class="mt-4 border-t border-default pt-3">
    <UButton color="neutral" variant="link" class="group p-0" trailing-icon="i-lucide-chevron-down" :ui="{ trailingIcon: 'group-data-[state=open]:rotate-180 transition-transform' }">
      Accuracy by group
    </UButton>

    <template #content>
      <p v-if="!tables.length" class="mt-3 text-sm text-muted">
        This version was trained before the app measured groups. Train a new version to see them.
      </p>
      <template v-else>
        <table v-for="table in tables" :key="table.by" class="mt-4 w-full table-fixed text-right text-sm tabular-nums">
          <thead class="text-muted">
            <tr class="align-bottom">
              <th scope="col" class="w-[30%] pb-2 text-left font-medium text-highlighted">
                {{ table.by }}
              </th>
              <th scope="col" class="pb-2 pl-3 font-normal">
                With diabetes
              </th>
              <th scope="col" class="pb-2 pl-3 font-normal">
                Cases found
              </th>
              <th scope="col" class="pb-2 pl-3 font-normal">
                Flagged and right
              </th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in table.rows" :key="row.group" class="border-t border-default text-default">
              <th scope="row" class="py-2 text-left font-normal whitespace-nowrap">
                {{ row.group }}
              </th>
              <td class="py-2 pl-3">
                {{ row.cases }}
              </td>
              <td :class="['py-2 pl-3 whitespace-nowrap', row.fewCases && 'text-muted', row.worse && 'font-semibold text-highlighted']">
                <UIcon v-if="row.worse" name="i-lucide-triangle-alert" class="mr-0.5 size-4 align-text-bottom sm:mr-1 text-warning" />
                <span v-if="row.worse" class="sr-only">Clearly fewer than average: </span>{{ row.found }}<template v-if="row.fewCases">*</template>
              </td>
              <td :class="['py-2 pl-3', row.fewFlagged && 'text-muted']">
                {{ row.right }}<template v-if="row.fewFlagged">*</template>
              </td>
            </tr>
          </tbody>
        </table>
        <p v-if="worse" class="mt-3 flex items-start gap-2 text-sm text-default">
          <UIcon name="i-lucide-triangle-alert" class="mt-0.5 size-4 shrink-0 text-warning" />
          The model finds clearly fewer cases here than in the whole dataset.
        </p>
        <p v-if="uncertain" class="mt-3 text-sm text-muted">
          * Based on fewer than {{ ENOUGH_PEOPLE }} people, so it can be far off.
        </p>
      </template>
    </template>
  </UCollapsible>
</template>
