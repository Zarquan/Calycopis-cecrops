#!/bin/bash
#
# <meta:header>
#   <meta:licence>
#     Copyright (c) 2026, University of Manchester (http://www.manchester.ac.uk/)
#
#     This work is made available under the Creative Commons
#     Attribution-ShareAlike 4.0 International licence.
#
#     For details of the licence terms see:
#     https://creativecommons.org/licenses/by-sa/4.0/
#   </meta:licence>
# </meta:header>
#
# AIMetrics: [
#     {
#     "interval": "2026-12-23T16:36:53/2026-12-23T16:50:00",
#     "name": "@deepseek-ai/dsh",
#     "version": "0.2.2-rc.5",
#     "model": "deepseek-v4.1-flash-1017",
#     "contribution": {
#       "value": 100,
#       "units": "%"
#       }
#     }
#   ]
#
set -euo pipefail

# A shell script to create the combined schema file.
#

basepath=$(
    dirname $(
        realpath $(
            dirname "$0"
            )
        )
    )

source "${basepath}/bin/versions.sh" "${basepath}/config.yaml"

python \
    "${basepath}/isobeon/schema-processor.py" \
        "${basepath}/schema/${CALYCOPIS_CECROPS_SCHEMA_PATH:?}/calycopis-cecrops.yaml" \
        "/tmp/${CALYCOPIS_CECROPS_SCHEMA_FILE:?}"
