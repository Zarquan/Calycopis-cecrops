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

## High-level overview

* The schema defines the current `/admin` HTTP surface of the Calycopis-broker:
  thirteen paths and twenty-nine operations for identities, compute pools and
  allocations, compute policies, storage pools and allocations, and storage
  policies.
* The source schema is split between
  `schema/v1.0/calycopis-cecrops.yaml` for the paths and
  `schema/v1.0/cecrops-components.yaml` for the schemas.
* The Isobeon submodule merges those files into a single schema under `/tmp` for
  the code generators.
* Code is generated for a Java Spring Boot server-stub jar, a Java client jar and
  a Python client package.
* All Java and Python clients use JSON. The server interface also declares YAML.
  YAML transport is left to
  [issue #2](https://github.com/uksrc/Calycopis-cecrops/issues/2) for curl-based
  tests, rather than being exercised by the generated clients.
* Versions are read from `config.yaml` by `bin/versions.sh`.

## Project structure

* `schema/v1.0/calycopis-cecrops.yaml` — the top-level schema, including all
  paths, parameters, media types and responses.
* `schema/v1.0/cecrops-components.yaml` — the shared request, response, update,
  policy, identity, message and problem schemas.
* `isobeon/` — the schema pre-processor (git submodule). It resolves `$ref`
  references and writes the combined schema.
* `bin/` — schema and package build scripts.
  * `versions.sh` — reads `config.yaml` and exports the
    `CALYCOPIS_CECROPS_*` variables.
  * `buildschema.sh` — runs Isobeon and writes
    `/tmp/calycopis-cecrops-1.0.0.yaml`.
  * `buildjavaspring.sh` — builds the Spring server-stub jar.
  * `buildjavaclient.sh` — builds the Java client jar.
  * `buildpythonclient.sh` — builds the Python client wheel and copies in the
    hand-written wrappers.
  * `maven-home.sh` — supplies a writable Maven home when the current `HOME`
    is read-only.
* `codegen/java/spring/` — Maven project for the Spring server stubs.
* `codegen/java/client/` — Maven project for the Java client.
* `codegen/python/client/` — Maven project for the Python generator, with
  `wrappers/` added to the generated package.
* `codegen/openapi/` — the OpenAPI codegen output directory, matching the
  `Calycopis-openapi` layout.
* `tests/schema/` — OpenAPI 3.1 validation and contract checks.
* `config.yaml` — schema, Java and Python versions.
* `agents/rules/` — the coding rules for AI-assisted changes.
* `agents/plans/` — plan documents for implementation work.

## Schema conventions

* The schema is OpenAPI 3.1.0.
* `application/json` and `application/yaml` are the only advertised request and
  success response media types. XML is not part of this project.
* Every error response uses `application/problem+json` and the
  `CecropsProblemDetails` schema. Errors are not negotiated through `Accept`.
* Successful writes use `200`, `201`, `303` with `Location`, or `204` in line
  with the existing broker behaviour. Allocation creation is currently the only
  `303` success; [issue #4](https://github.com/uksrc/Calycopis-cecrops/issues/4)
  recommends changing it to `201` with a response body.
* Every pool, allocation and policy update is a `POST` to the resource URL with
  a `CecropsUpdate` body. The required `kind` member selects the concrete update
  variant. Pool updates are partial; allocation and policy updates replace the
  editable values.
* Compute policies use the kinds `memory-floor`, `memory-ceiling`, `owner` and
  `time-window`. Storage policies use `size-floor`, `size-ceiling`, `owner` and
  `time-window`.
* `ADMIN` authentication is enforced by the service. The schema documents
  `401` and `403` but does not declare a security scheme, following
  `Calycopis-openapi`.
* Schema component and generated model names use the `Cecrops` prefix so they do
  not collide with the `Ivoa` classes the broker imports from
  `Calycopis-openapi`.

## Build process

### Prerequisites

* Python 3.9+ with `pyyaml` and the tools in `requirements-dev.txt`
* `yq`
* Java 21+ (CI uses Java 25)
* Maven through the wrappers in each codegen project

### Versions

`config.yaml` defines the schema, Python and Java package versions. Run

```bash
source bin/versions.sh config.yaml
```

to export them. The build scripts source this file themselves.

### Schema

```bash
bin/buildschema.sh
```

The command writes `/tmp/calycopis-cecrops-1.0.0.yaml`. Validate and check the
inventory with:

```bash
python -m unittest discover -s tests/schema -v
```

### Packages

```bash
bin/buildjavaspring.sh
bin/buildjavaclient.sh
bin/buildpythonclient.sh
```

The Java builds install their jars into the local Maven repository. The Python
build writes the wheel and source distribution under
`codegen/python/client/target/dist/`. The generated package is
`calycopis_cecrops_client`. Install the wheel and run the client tests with:

```bash
pip install codegen/python/client/target/dist/calycopis_cecrops_client-*.whl
python -m unittest discover -s tests/python -v
```

### Full sequence

```bash
pip install -r isobeon/requirements.txt
pip install -r requirements-dev.txt
source bin/versions.sh config.yaml
bin/buildschema.sh
python -m unittest discover -s tests/schema -v
bin/buildjavaspring.sh
bin/buildjavaclient.sh
bin/buildpythonclient.sh
pip install codegen/python/client/target/dist/calycopis_cecrops_client-*.whl
python -m unittest discover -s tests/python -v
```

## Versions

* `openapi.schema.version` — the schema version and combined-schema filename.
* `openapi.schema.path` — the schema directory under `schema/`.
* `openapi.spring.version` — the Java Spring and Java client versions.
* `openapi.python.version` — the Python client version.

The versions are applied to the combined schema filename, the Maven revisions
and the generated Python package metadata.

## Generated packages

* Spring project: `net.ivoa.calycopis:calycopis-cecrops-spring:1.0.0-SNAPSHOT`
* Java client: `net.ivoa.calycopis:calycopis-cecrops-client:1.0.0-SNAPSHOT`
* Python package: `calycopis-cecrops-client`, import package
  `calycopis_cecrops_client`, version `1.0.0.dev0`

Generated output under `*/target/` is not committed. Generated source is not
edited by hand; project-specific behaviour belongs in the wrappers or in the
host application.

The generated Java client does not follow the `303` allocation-create redirect;
[issue #4](https://github.com/uksrc/Calycopis-cecrops/issues/4) tracks changing
those responses to `201`.

## Content negotiation and YAML

The server schema declares both JSON and YAML. The generated Java and Python
clients use JSON only, matching the `Calycopis-openapi` clients. The server's
YAML transport is left to
[issue #2](https://github.com/uksrc/Calycopis-cecrops/issues/2) for curl-based
tests; this project does not include those tests. Do not add YAML client
adapters as part of unrelated work.

## CI/CD

`.github/workflows/build-packages.yml` builds the combined schema, validates it,
runs the schema tests, builds all three packages and uploads them as workflow
artifacts. Publishing to the UKSRC package repositories is limited to pushes to
`main` in `uksrc/Calycopis-cecrops`.

## Coding rules

The rules in `agents/rules/` apply to every file an agent creates or modifies:

* `licence-header.mdc` — GPL for code, CC-BY-SA for schema, build material,
  workflows and repository root files.
* `copyright-year.mdc` — use the current year when modifying an existing
  copyright line.
* `ai-metrics.mdc` — maintain the `AIMetrics` block; AI identity defaults are
  `@deepseek-ai/dsh`, the installed DSH version, and the active profile's model.
* `unexpected-behaviour.mdc` — stop and ask before coding around unexpected
  behaviour from a tool, generated artefact, service or schema.
* `plan-documents.mdc` — plans live in `agents/plans/` with the required name,
  status and metric sections.

## Commit identity and sign-off

Agent commits must use `bin/agent-commit`, which sets the agent as author and
leaves the human committer as the DCO signer. `bin/setup-agent-git` enables the
versioned commit hook for the clone. Do not use plain `git commit` in an agent
session.
