#include "cache.h"

#include <stdio.h>
#include <stdlib.h>

#define PAGE_SIZE_BYTES 4096ULL

typedef struct {
    bool valid;
    bool dirty;
    uint64_t tag;
    uint64_t last_used;
} cache_line_t;

struct cache {
    size_t sets;
    size_t ways;
    size_t line_size;
    uint64_t clock;
    cache_line_t *lines;
    cache_stats_t stats;
};

static bool is_power_of_two(size_t value) {
    return value != 0 && (value & (value - 1)) == 0;
}

static cache_line_t *line_at(cache_t *cache, size_t set, size_t way) {
    return &cache->lines[set * cache->ways + way];
}

cache_t *cache_create(size_t sets, size_t ways, size_t line_size) {
    if (!is_power_of_two(sets) || !is_power_of_two(line_size) || ways == 0) {
        return NULL;
    }

    cache_t *cache = calloc(1, sizeof(*cache));
    if (cache == NULL) {
        return NULL;
    }

    cache->sets = sets;
    cache->ways = ways;
    cache->line_size = line_size;
    cache->lines = calloc(sets * ways, sizeof(cache_line_t));
    if (cache->lines == NULL) {
        free(cache);
        return NULL;
    }

    return cache;
}

void cache_destroy(cache_t *cache) {
    if (cache == NULL) {
        return;
    }
    free(cache->lines);
    free(cache);
}

static size_t set_index(const cache_t *cache, uint64_t address) {
    uint64_t line_address = address / cache->line_size;
    return (size_t)(line_address % cache->sets);
}

static uint64_t tag_for(const cache_t *cache, uint64_t address) {
    uint64_t line_address = address / cache->line_size;
    return line_address / cache->sets;
}

static bool access_one_line(cache_t *cache, access_type_t type, uint64_t address) {
    size_t set = set_index(cache, address);
    uint64_t tag = tag_for(cache, address);
    cache_line_t *victim = NULL;

    cache->clock++;

    for (size_t way = 0; way < cache->ways; way++) {
        cache_line_t *line = line_at(cache, set, way);
        if (line->valid && line->tag == tag) {
            line->last_used = cache->clock;
            if (type == ACCESS_WRITE) {
                line->dirty = true;
            }
            cache->stats.hits++;
            return true;
        }
    }

    cache->stats.misses++;

    for (size_t way = 0; way < cache->ways; way++) {
        cache_line_t *line = line_at(cache, set, way);
        if (!line->valid) {
            victim = line;
            break;
        }
        if (victim == NULL || line->last_used < victim->last_used) {
            victim = line;
        }
    }

    if (victim->valid) {
        cache->stats.evictions++;
        if (victim->dirty) {
            cache->stats.writebacks++;
        }
    }

    victim->valid = true;
    victim->dirty = type == ACCESS_WRITE;
    victim->tag = tag;
    victim->last_used = cache->clock;
    return false;
}

bool cache_access(cache_t *cache, access_type_t type, uint64_t address, size_t size) {
    if (cache == NULL || size == 0) {
        return false;
    }

    cache->stats.accesses++;
    if (type == ACCESS_READ) {
        cache->stats.reads++;
    } else {
        cache->stats.writes++;
    }

    if ((address % size) != 0) {
        cache->stats.unaligned_accesses++;
    }

    uint64_t end = address + size - 1;
    if ((address / PAGE_SIZE_BYTES) != (end / PAGE_SIZE_BYTES)) {
        cache->stats.page_crossings++;
    }

    bool first_hit = true;
    uint64_t current = address;
    while (current <= end) {
        uint64_t next_line = ((current / cache->line_size) + 1) * cache->line_size;
        bool hit = access_one_line(cache, type, current);
        first_hit = first_hit && hit;
        if (next_line == 0 || next_line > end) {
            break;
        }
        current = next_line;
    }

    return first_hit;
}

const cache_stats_t *cache_stats(const cache_t *cache) {
    return cache == NULL ? NULL : &cache->stats;
}

size_t cache_capacity_bytes(const cache_t *cache) {
    if (cache == NULL) {
        return 0;
    }
    return cache->sets * cache->ways * cache->line_size;
}
