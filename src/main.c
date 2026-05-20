#include "cache.h"
#include "trace.h"

#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    size_t sets;
    size_t ways;
    size_t line_size;
    const char *trace_path;
} config_t;

static void usage(const char *program) {
    fprintf(stderr,
            "Usage: %s --sets N --ways N --line-size N TRACE\n"
            "\n"
            "TRACE lines use: R|W ADDRESS SIZE\n",
            program);
}

static int parse_size(const char *text, size_t *out) {
    errno = 0;
    char *endptr = NULL;
    unsigned long value = strtoul(text, &endptr, 10);
    if (errno != 0 || endptr == text || *endptr != '\0' || value == 0) {
        return -1;
    }
    *out = (size_t)value;
    return 0;
}

static int parse_args(int argc, char **argv, config_t *config) {
    config->sets = 64;
    config->ways = 4;
    config->line_size = 64;
    config->trace_path = NULL;

    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--sets") == 0 && i + 1 < argc) {
            if (parse_size(argv[++i], &config->sets) != 0) {
                return -1;
            }
        } else if (strcmp(argv[i], "--ways") == 0 && i + 1 < argc) {
            if (parse_size(argv[++i], &config->ways) != 0) {
                return -1;
            }
        } else if (strcmp(argv[i], "--line-size") == 0 && i + 1 < argc) {
            if (parse_size(argv[++i], &config->line_size) != 0) {
                return -1;
            }
        } else if (argv[i][0] == '-') {
            return -1;
        } else {
            config->trace_path = argv[i];
        }
    }

    return config->trace_path == NULL ? -1 : 0;
}

static int run_trace(cache_t *cache, const char *trace_path) {
    FILE *file = fopen(trace_path, "r");
    if (file == NULL) {
        perror(trace_path);
        return 1;
    }

    char line[256];
    unsigned long line_no = 0;
    while (fgets(line, sizeof(line), file) != NULL) {
        line_no++;
        trace_event_t event;
        trace_status_t status = trace_parse_line(line, &event);
        if (status == TRACE_SKIP) {
            continue;
        }
        if (status == TRACE_ERROR) {
            fprintf(stderr, "%s:%lu: invalid trace line: %s", trace_path, line_no, line);
            fclose(file);
            return 1;
        }
        cache_access(cache, event.type, event.address, event.size);
    }

    fclose(file);
    return 0;
}

static void print_stats(const config_t *config, const cache_t *cache) {
    const cache_stats_t *stats = cache_stats(cache);
    double hit_rate = stats->accesses == 0
                          ? 0.0
                          : ((double)stats->hits * 100.0) / (double)(stats->hits + stats->misses);

    printf("Trace: %s\n", config->trace_path);
    printf("Cache capacity bytes: %zu\n", cache_capacity_bytes(cache));
    printf("Sets: %zu\n", config->sets);
    printf("Ways: %zu\n", config->ways);
    printf("Line size: %zu\n", config->line_size);
    printf("Accesses: %llu\n", (unsigned long long)stats->accesses);
    printf("Reads: %llu\n", (unsigned long long)stats->reads);
    printf("Writes: %llu\n", (unsigned long long)stats->writes);
    printf("Hits: %llu\n", (unsigned long long)stats->hits);
    printf("Misses: %llu\n", (unsigned long long)stats->misses);
    printf("Hit rate: %.2f%%\n", hit_rate);
    printf("Evictions: %llu\n", (unsigned long long)stats->evictions);
    printf("Writebacks: %llu\n", (unsigned long long)stats->writebacks);
    printf("Unaligned accesses: %llu\n", (unsigned long long)stats->unaligned_accesses);
    printf("Page crossings: %llu\n", (unsigned long long)stats->page_crossings);
}

int main(int argc, char **argv) {
    config_t config;
    if (parse_args(argc, argv, &config) != 0) {
        usage(argv[0]);
        return 2;
    }

    cache_t *cache = cache_create(config.sets, config.ways, config.line_size);
    if (cache == NULL) {
        fprintf(stderr, "invalid cache geometry or allocation failure\n");
        return 2;
    }

    int rc = run_trace(cache, config.trace_path);
    if (rc == 0) {
        print_stats(&config, cache);
    }

    cache_destroy(cache);
    return rc;
}
