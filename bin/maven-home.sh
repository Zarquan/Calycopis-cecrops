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
# Make Maven usable when the current HOME is not writable.
#

write_test="${HOME:-}/.calycopis-cecrops-write-test"
if [ -z "${HOME:-}" ] || ! touch "${write_test}" 2>/dev/null
then
    export HOME="${TMPDIR:-/tmp}/calycopis-cecrops-maven-home"
    mkdir -p "${HOME}"
    export MAVEN_USER_HOME="${HOME}/.m2"
    export MAVEN_OPTS="${MAVEN_OPTS:-} -Duser.home=${HOME} -Dmaven.repo.local=${MAVEN_USER_HOME}/repository"
else
    rm -f "${write_test}"
fi
