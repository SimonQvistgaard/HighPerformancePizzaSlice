#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>

#include "record.h"
#include "id_query.h"

struct index_record {
  int64_t osm_id;
  const struct record *record;
};

struct binsort_data {
  struct index_record *irs;
  int n;
};

static int cmp_index_record(const void *a, const void *b) {
  const struct index_record *x = a;
  const struct index_record *y = b;
  if (x->osm_id != y->osm_id) {
    return (x->osm_id > y->osm_id) - (x->osm_id < y->osm_id);
  }
  // Samme osm_id (datasættet har dubletter): sorter efter placering i
  // records-arrayet, så vi returnerer den første, ligesom naive.
  return (x->record > y->record) - (x->record < y->record);
}

struct binsort_data* mk_binsort(const struct record* rs, int n) {
  struct binsort_data *data = malloc(sizeof *data);
  if (data == NULL) {
    return NULL;
  }

  data->irs = malloc(n * sizeof *data->irs);
  if (data->irs == NULL) {
    free(data);
    return NULL;
  }
  data->n = n;

  for (int i = 0; i < n; i++) {
    data->irs[i].osm_id = rs[i].osm_id;
    data->irs[i].record = &rs[i];
  }

  // Sorter indekset efter osm_id, så vi kan binærsøge.
  qsort(data->irs, n, sizeof *data->irs, cmp_index_record);

  return data;
}

void free_binsort(struct binsort_data* data) {
  // Frigiv kun indekset. Records frigives af id_query_loop.
  free(data->irs);
  free(data);
}

const struct record* lookup_binsort(struct binsort_data *data, int64_t needle) {
  // Find det første indeks med osm_id >= needle (lower bound).
  int lo = 0;
  int hi = data->n;
  while (lo < hi) {
    int mid = lo + (hi - lo) / 2;
    if (data->irs[mid].osm_id < needle) {
      lo = mid + 1;
    } else {
      hi = mid;
    }
  }
  if (lo < data->n && data->irs[lo].osm_id == needle) {
    return data->irs[lo].record;
  }
  return NULL;
}

int main(int argc, char** argv) {
  return id_query_loop(argc, argv,
                    (mk_index_fn)mk_binsort,
                    (free_index_fn)free_binsort,
                    (lookup_fn)lookup_binsort);
}
