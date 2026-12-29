# Design: FR-009
listTasks sorts through `sorters` in src/sorters.js (the slot), chosen by the SORTER environment variable, for the length of the trial. Without the slot, listTasks sorts by id in src/store.js.
