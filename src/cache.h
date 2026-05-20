#ifndef CACHETRACE_CACHE_H
#define CACHETRACE_CACHE_H

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef enum {
    ACCESS_READ = 0,
    ACCESS_WRITE = 1
} access_type_t;

typedef struct {
    uint64_t accesses;
    uint64_t reads;
    uint64_t writes;
    uint64_t hits;
    uint64_t misses;
    uint64_t evictions;
    uint64_t writebacks;
    uint64_t unaligned_accesses;
    uint64_t page_crossings;
} cache_stats_t;

typedef struct cache cache_t;

cache_t *cache_create(size_t sets, size_t ways, size_t line_size);
void cache_destroy(cache_t *cache);
bool cache_access(cache_t *cache, access_type_t type, uint64_t address, size_t size);
const cache_stats_t *cache_stats(const cache_t *cache);
size_t cache_capacity_bytes(const cache_t *cache);

#endif
