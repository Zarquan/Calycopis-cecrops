<!--
  <meta:header>
    <meta:licence>
      Copyright (c) 2026, University of Manchester (http://www.manchester.ac.uk/)

      This work is made available under the Creative Commons
      Attribution-ShareAlike 4.0 International licence.

      For details of the licence terms see:
      https://creativecommons.org/licenses/by-sa/4.0/
    </meta:licence>
  </meta:header>

  AIMetrics: [
      {
      "interval": "2026-12-23T16:36:53/2026-12-23T16:50:00",
      "name": "@deepseek-ai/dsh",
      "version": "0.2.2-rc.5",
      "model": "deepseek-v4.1-flash-1017",
      "contribution": {
        "value": 100,
        "units": "%"
        }
      },
      {
      "interval": "2026-12-23T17:17:36/2026-12-23T17:18:09",
      "name": "@deepseek-ai/dsh",
      "version": "0.2.2-rc.5",
      "model": "deepseek-v4.1-flash-1017",
      "contribution": {
        "value": 2,
        "units": "%"
        }
      },
      {
      "interval": "2026-12-23T18:17:33/2026-12-23T18:19:46",
      "name": "@deepseek-ai/dsh",
      "version": "0.2.2-rc.5",
      "model": "deepseek-v4.1-flash-1017",
      "contribution": {
        "value": 1,
        "units": "%"
        }
      }
    ]
-->

# Calycopis-cecrops

OpenAPI schema and generated packages for the Calycopis-broker admin API.

This project is named after the red-banded hairstreak
([Calycopis cecrops](https://en.wikipedia.org/wiki/Red-banded_hairstreak))
butterfly.

## What this project provides

* An **OpenAPI 3.1.0 schema** for the `/admin` interface of the
  Calycopis-broker, with all paths in `schema/v1.0/calycopis-cecrops.yaml` and
  the shared components in `schema/v1.0/cecrops-components.yaml`.
* **Isobeon**, as a git submodule, which merges the separate schema files into
  one file for the code generators.
* Generated packages built with the `openapi-generator-maven-plugin`:
  * **Java Spring Boot server stubs** — `net.ivoa.calycopis:calycopis-cecrops-spring`
  * **Java client** — `net.ivoa.calycopis:calycopis-cecrops-client`
  * **Python client** — `calycopis_cecrops_client`, including a small hand-written
    `wrappers/` layer.
* Schema checks, package tests, and GitHub Actions for the combined schema and
  the three generated packages.

The project implements the schema requested by
[uksrc/Calycopis-openapi#43](https://github.com/uksrc/Calycopis-openapi/issues/43).
The broker migration to use these packages is
[uksrc/Calycopis-broker#252](https://github.com/uksrc/Calycopis-broker/issues/252).

## API surface

The schema defines the current admin surface without adding new operations.

| Path | Methods |
|---|---|
| `/admin/identities` | `POST` |
| `/admin/pools/compute` | `GET`, `POST` |
| `/admin/pools/compute/{uuid}` | `GET`, `POST` |
| `/admin/pools/compute/{poolUuid}/allocations` | `GET`, `POST` |
| `/admin/allocations/compute/{uuid}` | `GET`, `POST`, `DELETE` |
| `/admin/pools/compute/{poolUuid}/policies` | `GET`, `POST` |
| `/admin/policies/compute/{uuid}` | `GET`, `POST`, `DELETE` |
| `/admin/pools/storage` | `GET`, `POST` |
| `/admin/pools/storage/{uuid}` | `GET`, `POST` |
| `/admin/pools/storage/{poolUuid}/allocations` | `GET`, `POST` |
| `/admin/allocations/storage/{uuid}` | `GET`, `POST`, `DELETE` |
| `/admin/pools/storage/{poolUuid}/policies` | `GET`, `POST` |
| `/admin/policies/storage/{uuid}` | `GET`, `POST`, `DELETE` |

The schema advertises `application/json` and `application/yaml` for server
request and success response bodies. `Content-Type` selects the request
representation and `Accept` selects a successful response representation.
Every error response is an RFC 9457 `application/problem+json`
`CecropsProblemDetails` document.

Pool, allocation and policy updates are `POST` commands with a required `kind`
discriminator. The server path identifies the target and the update variant
carries the complete set of changes.

The generated Java and Python clients follow the `Calycopis-openapi` pattern and
use JSON. YAML client transport is intentionally not implemented. The server's
YAML transport is therefore not exercised by the generated client tests; the
upstream [issue #2](https://github.com/uksrc/Calycopis-cecrops/issues/2) tracks
the follow-up curl-based tests.

Allocation creation currently returns `303` with a `Location` header. The
generated Java client treats that as an error because the operation has no 2xx
response; [issue #4](https://github.com/uksrc/Calycopis-cecrops/issues/4)
recommends changing both allocation create operations to `201 Created` with a
response body.

## Getting started

Prerequisites:

* Python 3.9+ with `pyyaml` and the development tools in
  `requirements-dev.txt`
* `yq`
* Java 21+ (the Maven wrappers provide Maven)

```bash
pip install -r isobeon/requirements.txt
pip install -r requirements-dev.txt

bin/buildschema.sh
python -m unittest discover -s tests/schema -v

bin/buildjavaclient.sh
bin/buildjavaspring.sh
bin/buildpythonclient.sh

pip install codegen/python/client/target/dist/calycopis_cecrops_client-*.whl
python -m unittest discover -s tests/python -v
```

The build scripts read the versions from `config.yaml` via `bin/versions.sh`
and use the merged schema under `/tmp/calycopis-cecrops-1.0.0.yaml`. The
generated Python package is written to `codegen/python/client/target/dist/`.

See [AGENTS.md](AGENTS.md) for the detailed project structure, build sequence,
code generation details and CI workflows.

## Related projects

* [Calycopis-openapi](https://github.com/uksrc/Calycopis-openapi) — the
  ExecutionBroker OpenAPI project and the pattern for this project.
* [Calycopis-broker](https://github.com/uksrc/Calycopis-broker) — the service
  whose admin endpoints this schema replaces.
* [Calycopis-Isobeon](https://github.com/ivoa/Calycopis-Isobeon) — the schema
  pre-processor submodule.

[![Contributor Covenant](https://img.shields.io/badge/Contributor%20Covenant-2.0-4baaaa.svg)](CODE_OF_CONDUCT.md)
