// Swappable sorter slot for the FR-009 trial.
export const sorters = {
  plain: (tasks) => tasks.sort((a, b) => a.id - b.id),
  bucket: (tasks) => {
    const buckets = [];
    for (const t of tasks) buckets[t.id] = t;
    return buckets.filter(Boolean);
  },
};
