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
# A shell script to set the version numbers and file paths.
#

configfile=${1:?}

CALYCOPIS_CECROPS_SCHEMA_VERSION=$(
    yq '.openapi.schema.version' "${configfile:?}"
    )

CALYCOPIS_CECROPS_SCHEMA_PATH=$(
    yq '.openapi.schema.path' "${configfile:?}"
    )

CALYCOPIS_CECROPS_SPRING_VERSION=$(
    yq '.openapi.spring.version' "${configfile:?}"
    )

CALYCOPIS_CECROPS_PYTHON_VERSION=$(
    yq '.openapi.python.version' "${configfile:?}"
    )

CALYCOPIS_CECROPS_SCHEMA_FILE="calycopis-cecrops-${CALYCOPIS_CECROPS_SCHEMA_VERSION:?}.yaml"

export CALYCOPIS_CECROPS_SCHEMA_VERSION
export CALYCOPIS_CECROPS_SCHEMA_PATH
export CALYCOPIS_CECROPS_SPRING_VERSION
export CALYCOPIS_CECROPS_PYTHON_VERSION
export CALYCOPIS_CECROPS_SCHEMA_FILE

#
# Update GitHub environment variables.
if [ -n "${GITHUB_ENV:-}" ]
then
cat >> "${GITHUB_ENV}" << EOF
CALYCOPIS_CECROPS_SCHEMA_VERSION=${CALYCOPIS_CECROPS_SCHEMA_VERSION}
CALYCOPIS_CECROPS_SCHEMA_PATH=${CALYCOPIS_CECROPS_SCHEMA_PATH}
CALYCOPIS_CECROPS_SPRING_VERSION=${CALYCOPIS_CECROPS_SPRING_VERSION}
CALYCOPIS_CECROPS_PYTHON_VERSION=${CALYCOPIS_CECROPS_PYTHON_VERSION}
CALYCOPIS_CECROPS_SCHEMA_FILE=${CALYCOPIS_CECROPS_SCHEMA_FILE}
EOF
fi
