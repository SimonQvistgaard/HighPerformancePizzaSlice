#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>
#include <stdint.h>
#include <errno.h>
#include <assert.h>

#include "record.h"
#include "coord_query.h"

struct naive_data {
  const struct record *rs;
  int n;
};

struct naive_data* mk_naive(const struct record* rs, int n) {
  struct naive_data *data = malloc(sizeof *data);
  if (data == NULL) {
    return NULL;
  }
  // Gem kun en pegepind til records. De ejes af coord_query_loop.
  data->rs = rs;
  data->n = n;
  return data;
}

void free_naive(struct naive_data* data) {
  // Frigiv kun indekset. Records frigives af coord_query_loop.
  free(data);
}

const struct record* lookup_naive(struct naive_data *data, double lon, double lat) {
  const struct record *best = NULL;
  double best_dist = 0;
  for (int i = 0; i < data->n; i++) {
    double dx = data->rs[i].lon - lon;
    double dy = data->rs[i].lat - lat;
    // Kvadreret afstand: samme rækkefølge som euklidisk afstand, uden sqrt.
    double dist = dx*dx + dy*dy;
    if (best == NULL || dist < best_dist) {
      best = &data->rs[i];
      best_dist = dist;
    }
  }
  return best;
}

int main(int argc, char** argv) {
  return coord_query_loop(argc, argv,
                          (mk_index_fn)mk_naive,
                          (free_index_fn)free_naive,
                          (lookup_fn)lookup_naive);
}
