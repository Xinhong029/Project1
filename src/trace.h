#ifndef CACHETRACE_TRACE_H
#define CACHETRACE_TRACE_H

#include "cache.h"

#include <stddef.h>
#include <stdint.h>

typedef struct {
    access_type_t type;
    uint64_t address;
    size_t size;
} trace_event_t;

typedef enum {
    TRACE_OK = 0,
    TRACE_SKIP = 1,
    TRACE_ERROR = 2
} trace_status_t;

trace_status_t trace_parse_line(const char *line, trace_event_t *event);

#endif
