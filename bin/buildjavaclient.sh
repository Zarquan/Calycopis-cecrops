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

# A shell script to build the Java client package from the schema.
#

basepath=$(
    dirname $(
        realpath $(
            dirname "$0"
            )
        )
    )

source "${basepath}/bin/versions.sh" "${basepath}/config.yaml"
source "${basepath}/bin/maven-home.sh"

#
# Build the Java client Maven project.
pushd "${basepath:?}/codegen/java/client/"
    ./mvnw \
        -Drevision=${CALYCOPIS_CECROPS_SPRING_VERSION:?} \
        -Dcalycopis.schema.file=/tmp/${CALYCOPIS_CECROPS_SCHEMA_FILE:?} \
        clean install
popd
