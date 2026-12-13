#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/time.h>
#include <stdint.h>
#include <errno.h>
#include <assert.h>

#include "record.h"
#include "id_query.h"

struct naive_data {
  const struct record *rs;
  int n;
};

struct naive_data* mk_naive(const struct record* rs, int n) {
  struct naive_data *data = malloc(sizeof(*data));
  if (data == NULL) {
    return NULL;
  }
  // Gem kun en pegepind til records. De ejes af id_query_loop.
  data->rs = rs;
  data->n = n;
  return data;
}

void free_naive(struct naive_data* data) {
  // Frigiv kun indekset. Records frigives senere af id_query_loop.
  free(data);
}

const struct record* lookup_naive(struct naive_data *data, int64_t needle) {
  for (int i = 0; i < data->n; i++) {
    if (data->rs[i].osm_id == needle) {
      return &data->rs[i];
    }
  }
  return NULL;
}

int main(int argc, char** argv) {
  return id_query_loop(argc, argv,
                    (mk_index_fn)mk_naive,
                    (free_index_fn)free_naive,
                    (lookup_fn)lookup_naive);
}