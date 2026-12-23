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

# A shell script to build the Python client package from the schema.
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
# Generate the Python client code.
pushd "${basepath:?}/codegen/python/client/"
    ./mvnw \
        -Drevision=${CALYCOPIS_CECROPS_PYTHON_VERSION:?} \
        -Dcalycopis.schema.file=/tmp/${CALYCOPIS_CECROPS_SCHEMA_FILE:?} \
        clean generate-sources
popd

#
# Add our Python wrapper classes.
pushd "${basepath:?}/codegen/python/client/"
    cp -r \
        wrappers \
        target/calycopis_cecrops_client/wrappers
popd

#
# Fix the project license.
pushd "${basepath:?}/codegen/python/client/"
    sed -i '
        s/^\([[:space:]]*license[[:space:]]*=[[:space:]]*\).*$/\1"GPL-3.0-or-later"/
        ' target/pyproject.toml

    sed -i '
        /^[[:space:]]*license[[:space:]]*=.*/d
        ' target/setup.py
popd

#
# Build the Python module.
pushd "${basepath:?}/codegen/python/client/"
    python \
        -m build \
            target
popd
