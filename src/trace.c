#include "trace.h"

#include <ctype.h>
#include <errno.h>
#include <stdlib.h>

trace_status_t trace_parse_line(const char *line, trace_event_t *event) {
    if (line == NULL || event == NULL) {
        return TRACE_ERROR;
    }

    while (isspace((unsigned char)*line)) {
        line++;
    }

    if (*line == '\0' || *line == '#') {
        return TRACE_SKIP;
    }

    char op = *line++;
    if (op == 'R' || op == 'r') {
        event->type = ACCESS_READ;
    } else if (op == 'W' || op == 'w') {
        event->type = ACCESS_WRITE;
    } else {
        return TRACE_ERROR;
    }

    errno = 0;
    char *endptr = NULL;
    uint64_t address = strtoull(line, &endptr, 0);
    if (errno != 0 || endptr == line) {
        return TRACE_ERROR;
    }

    errno = 0;
    unsigned long access_size = strtoul(endptr, &endptr, 0);
    if (errno != 0 || access_size == 0) {
        return TRACE_ERROR;
    }

    while (isspace((unsigned char)*endptr)) {
        endptr++;
    }
    if (*endptr != '\0' && *endptr != '#') {
        return TRACE_ERROR;
    }

    event->address = address;
    event->size = (size_t)access_size;
    return TRACE_OK;
}
