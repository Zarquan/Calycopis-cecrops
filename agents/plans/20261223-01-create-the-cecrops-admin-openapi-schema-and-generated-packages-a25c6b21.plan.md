<!-- a25c6b21-4fc1-4c47-9286-5ae32e2b2471 -->
---
todos:
  - id: "bootstrap"
    content: "Confirm the clone and remotes, create the feature branch and bootstrap the project layout"
    status: pending
  - id: "isobeon"
    content: "Add Isobeon as a submodule and add the schema and version build scripts"
    status: pending
  - id: "schema"
    content: "Define the admin paths, content negotiation and RFC 9457 responses"
    status: pending
  - id: "updates"
    content: "Model the POST update commands with a kind discriminator"
    status: pending
  - id: "codegen"
    content: "Create the OpenAPI, Python and Java codegen projects and build scripts"
    status: pending
  - id: "negotiation"
    content: "Declare server-side JSON/YAML content negotiation and keep the generated clients on the JSON-only openapi pattern"
    status: pending
  - id: "tests"
    content: "Add schema, code generation and generated-package tests"
    status: pending
  - id: "yaml-tests"
    content: "Create the upstream uksrc issue for curl-based YAML transport tests"
    status: pending
  - id: "ci-docs"
    content: "Add the CI workflows, packaging and project documentation"
    status: pending
  - id: "deliver"
    content: "Build everything from a clean checkout and open the pull request"
    status: pending
isProject: false
---
# Plan: Create the Cecrops admin OpenAPI schema and generated packages

Date: 2026-12-23
Scope: `Calycopis-cecrops` — the admin web-service schema, project scaffolding, code generation, and generated Python/Java/Spring packages. No broker code, database or broker tests.
Issue: [uksrc/Calycopis-openapi#43](https://github.com/uksrc/Calycopis-openapi/issues/43) — create an OpenAPI schema for the admin interface.
Branch: `20261223-zrq-admin-openapi`.
Result: [PR #3](https://github.com/uksrc/Calycopis-cecrops/pull/3) — implementation commits [`66ec4bf`](https://github.com/Zarquan/Calycopis-cecrops/commit/66ec4bfae5d12ef1e74a13422c08174e3be1eb89) and [`d951c15`](https://github.com/Zarquan/Calycopis-cecrops/commit/d951c150bbafa082a70257dd392f8d4805218321).

## Goal

Turn the empty `Calycopis-cecrops` repository into the OpenAPI project for the
Calycopis-broker `/admin` interface.

Success means:

 * every `/admin` HTTP operation currently implemented by the broker is defined
   exactly once in the OpenAPI 3.1.0 schema, with no new admin operations;
 * request bodies can use `application/json` or `application/yaml`, successful
   responses can be requested with `Accept` as `application/json` or
   `application/yaml`, and every error response is an RFC 9457
   `application/problem+json` `CecropsProblemDetails`;
 * every pool, allocation and policy update is a `POST` request whose body
   carries a `kind` discriminator, in the style of the session updates in
   `Calycopis-openapi`;
 * Isobeon is a git submodule and merges the schema files into one file for the
   code generators;
 * the repository builds a Java Spring Boot server-stub jar, a Java client jar
   and a Python client package from that merged schema;
 * the server interface declares both JSON and YAML, while the generated Java
   and Python clients follow the `Calycopis-openapi` pattern and use JSON only;
 * the gap in YAML transport testing is recorded as a follow-up issue in the
   upstream `uksrc` project, requesting curl-based tests;
 * the schema, packages and CI build from a fresh checkout with the submodule
   present.

## Context

 * The clone already exists in this workspace at
   `${CECROPS_CODE:-/Calycopis/Calycopis-cecrops}`. Its `origin` is
   `https://github.com/Zarquan/Calycopis-cecrops`; the upstream project is
   `https://github.com/uksrc/Calycopis-cecrops`. Implementation should verify
   and reuse this clone, not create a second copy, and should add a remote for
   `uksrc` if one is absent.
 * The broker currently implements the admin surface in eleven
   `Admin*Controller` Spring classes. There are thirteen paths and twenty-nine
   operations: identity creation, compute pools/allocations/policies, and
   storage pools/allocations/policies.
 * `Calycopis-openapi` is the pattern to follow: `schema/v1.0` source files, an
   Isobeon submodule, versioned `bin/` scripts, `codegen/openapi`,
   `codegen/python`, `codegen/java`, and GitHub Actions that build the combined
   schema and the three generated packages.
 * The existing broker controllers and their hand-written request/response
   records are the reference for field names, validation, status codes and
   `Location` headers. They are not being changed by this plan; the broker
   migration is [uksrc/Calycopis-broker#252](https://github.com/uksrc/Calycopis-broker/issues/252).

## Contract decisions

### Files and names

 * The project uses the `Cecrops` prefix for schema component and generated
   model names, for example `CecropsComputePool`, `CecropsComputeAllocation`,
   `CecropsComputePolicy` and `CecropsProblemDetails`. This keeps the classes
   distinct from the `Ivoa*` classes that the broker will import from
   `Calycopis-openapi` at the same time.
 * The entry point is `schema/v1.0/calycopis-cecrops.yaml` and the shared
   components are in `schema/v1.0/cecrops-components.yaml`. The issue text
   spells the entry point `calycpois-cecrops.yaml`; use the correctly spelled
   name unless the maintainers confirm that the misspelling is intentional.
 * Maven coordinates remain under `net.ivoa.calycopis`. The artifacts are
   `calycopis-cecrops-spring` and `calycopis-cecrops-client`; the Python
   distribution is `calycopis-cecrops-client` and its import package is
   `calycopis_cecrops_client`.
 * The Java packages are `net.ivoa.calycopis.cecrops.spring.{api,model}` and
   `net.ivoa.calycopis.cecrops.client.{api,model}`. Hand-written adapters, if
   needed, live under corresponding `support` or `wrappers` packages and do not
   edit generated source.

### Endpoint surface

Preserve the existing paths, methods and path parameter names.

| Path | Methods | Existing behaviour to preserve |
|---|---|---|
| `/admin/identities` | `POST` | Create a local identity; `201` with `uuid` and `username`. |
| `/admin/pools/compute` | `GET`, `POST` | List pools; create a pool with a `Location` and the pool body. |
| `/admin/pools/compute/{uuid}` | `GET`, `POST` | Select a pool; update it and return the updated pool. |
| `/admin/pools/compute/{poolUuid}/allocations` | `GET`, `POST` | List a pool's allocations; create one with a `Location`. |
| `/admin/allocations/compute/{uuid}` | `GET`, `POST`, `DELETE` | Select, update and delete one allocation. |
| `/admin/pools/compute/{poolUuid}/policies` | `GET`, `POST` | List a pool's policies; create one with a `Location` and the policy body. |
| `/admin/policies/compute/{uuid}` | `GET`, `POST`, `DELETE` | Select, update and delete one policy. |
| `/admin/pools/storage` | `GET`, `POST` | List storage pools; create a storage pool. |
| `/admin/pools/storage/{uuid}` | `GET`, `POST` | Select and update a storage pool. |
| `/admin/pools/storage/{poolUuid}/allocations` | `GET`, `POST` | List and create storage allocations. |
| `/admin/allocations/storage/{uuid}` | `GET`, `POST`, `DELETE` | Select, update and delete one storage allocation. |
| `/admin/pools/storage/{poolUuid}/policies` | `GET`, `POST` | List and create storage policies. |
| `/admin/policies/storage/{uuid}` | `GET`, `POST`, `DELETE` | Select, update and delete one storage policy. |

Use tags for the seven resource groups (identity, compute pools, compute
allocations, compute policies, storage pools, storage allocations, storage
policies) and stable `operationId` values based on the existing action names,
such as `ComputePoolCreate` and `ComputeAllocationUpdate`. This gives one
generated API class per resource group while keeping operation names stable for
clients and the future delegates.

### HTTP representation

 * Only `application/json` and `application/yaml` are advertised for admin
   request and success response bodies. XML is intentionally not part of this
   interface. The server must handle both JSON and YAML; the generated Java and
   Python clients are not required to implement YAML transport.
 * `Content-Type` selects the request body representation. An unsupported
   request media type is `415` with a problem document.
 * `Accept` selects the successful response representation. An absent `Accept`
   or a wildcard defaults to JSON; an unsupported requested representation is
   `406` with a problem document. If both supported types are acceptable,
   normal HTTP quality/order rules decide, with JSON as the fallback.
 * Error responses always use `application/problem+json`, regardless of the
   successful response type negotiated in `Accept`. The problem schema has
   `type`, `title`, `status`, `detail`, `instance` and the optional `messages`
   extension, and allows additional RFC 9457 members.
 * Keep the current success statuses: `200` for reads and updates, `201` for
   pool, policy and identity creation, `303` plus `Location` for allocation
   creation, and `204` for deletion. Pools and policies return their created
   body as well as `Location`; allocation creation returns no body.
 * Document `400`, `401`, `403`, `404`, `409`, `415`, `406` and a `default`
   problem response where they apply. Reuse the existing
   `urn:ivoa:calycopis:error:*` type values, including the compute and storage
   variants. Cross-field rules that JSON Schema cannot express (for example an
   allocation end must follow its start, and a time window must not cross
   midnight) remain stated in descriptions and enforced by the service.
 * Authentication stays a server concern, following `Calycopis-openapi`: no
   `securityScheme` is added, but descriptions record the `ADMIN` requirement
   and every operation documents `401` and `403`. The broker's configured Basic
   or bearer authentication remains outside this schema.

### Updates

All pool, allocation and policy updates use a single shared update pattern:

 * The update body has a required `kind` member and is a discriminated union of
   concrete `Cecrops*Update` schemas. The discriminator mapping is in
   `cecrops-components.yaml` and uses stable `uri:*` values in the same style as
   the existing `IvoaAbstractUpdate`.
 * Pool updates preserve their partial semantics: at least one of `priority` and
   `enabled` is present, and its absent member is left unchanged. Allocation and
   policy updates are full replacements of their editable values, preserving
   the current broker behaviour, but are still sent as `POST` update commands.
 * Candidate update kinds are `uri:compute-pool-update`,
   `uri:storage-pool-update`, `uri:compute-allocation-update`,
   `uri:storage-allocation-update`, and policy variants such as
   `uri:compute-memory-floor-policy-update`,
   `uri:storage-size-ceiling-policy-update`, `uri:compute-owner-policy-update`
   and `uri:storage-time-window-policy-update`. A policy update can therefore
   replace the whole policy, including choosing a different policy kind.
 * Policy creation keeps the current semantic discriminator values
   (`memory-floor`, `memory-ceiling`, `owner`, `time-window` for compute and
   `size-floor`, `size-ceiling`, `owner`, `time-window` for storage). Its
   request models are kind-specific unions with only the fields valid for that
   kind, matching the broker's rejection of fields from another kind. Successful
   policy responses likewise use the policy kind discriminator so generated
   clients decode concrete policy types.
 * Do not use the generic `path`/`value` update commands from
   `IvoaAbstractUpdate` here. Admin updates are typed, atomic resource updates;
   the resource path identifies the target and the update variant carries the
   complete set of changes to apply in one transaction.

An example pool update body is:

```yaml
kind: uri:compute-pool-update
priority: 7
enabled: true
```

### Schema components

 * Define the create requests, resource responses, and kind-specific policy
   unions from the broker's current request/response fields, including `uuid`,
   timestamp, name, description, storage class, priority, enabled, allocation
   windows/sizes, owner, minimum/maximum limits and time-window hours. Preserve
   null/absent semantics: omitted allocation start means the current time at
   creation, omitted allocation end means open-ended, and absent pool update
   fields mean unchanged.
 * Encode the constraints the broker already enforces: non-blank required
   names, non-negative priority, positive allocation sizes, compute policy
   hours between 0 and 24, and only the fields belonging to the selected policy
   kind. Do not invent stricter constraints beyond the broker's validation.
 * Password is write-only in the identity request and never appears in a
   response. Use `uuid` format for identifiers, `date-time` for timestamps, and
   `password` format for the password.
 * Put representative JSON and YAML examples in the schema, including at least
   one successful JSON response, one successful YAML response and one problem
   response. Reference only schemas in `cecrops-components.yaml`; keep all
   path definitions in the entry-point file.
 * Check the component names and discriminator mappings against the
   openapi-generator 7.23.0 output early, because Spring's `delegatePattern` and
   Python's pydantic models both need to generate and decode the policy and
   update unions correctly.

## Implementation

### 1. Bootstrap the repository

1. Verify the existing clone, its `origin`, the presence of an `uksrc` remote,
   and that the working tree is clean apart from this plan. Add the `uksrc`
   remote if needed. Create the feature branch from the current `main`.
2. Add the directory layout and baseline files from `Calycopis-openapi`,
   adapting project names: `AGENTS.md`, `README.md`, `config.yaml`, `agents/rules/`,
   `.gitmodules`, `bin/`, `codegen/openapi/`, `codegen/python/client/`,
   `codegen/java/client/`, `codegen/java/spring/`, and `.github/workflows/`.
   Keep the repository's existing GPL-3.0 `LICENSE`; apply the openapi project's
   licence-header convention, with CC-BY-SA on schema/root/build material and
   GPL on code.
3. Copy the Maven wrappers, `settings.xml`, per-directory `.gitignore` files and
   generator versions. Do not copy generated `target/` output or the OpenAPI
   execution-broker schema.
4. Set the initial versions in `config.yaml`: schema `1.0.0`, Spring/Java
   `1.0.0-SNAPSHOT`, Python `1.0.0.dev0`, schema path `v1.0`. Add
   `bin/versions.sh` using `CALYCOPIS_CECROPS_*` variables and the merged file
   name `calycopis-cecrops-1.0.0.yaml`.
5. Add `isobeon` as a git submodule at the same project as `Calycopis-openapi`,
   pinned to a reviewed upstream commit, and add `bin/buildschema.sh` so Isobeon
   merges `schema/v1.0/calycopis-cecrops.yaml` into
   `/tmp/calycopis-cecrops-1.0.0.yaml`. Keep the submodule URL usable by CI;
   prefer HTTPS for the public submodule if the runner has no SSH key.

### 2. Write and validate the schema

1. Define the entry-point metadata, localhost server, paths, parameters,
   operation IDs, tags, request bodies, successful responses and problem
   responses for the thirteen paths above.
2. Define all shared request, response, update, policy, identity and problem
   components in `cecrops-components.yaml`, with the `Cecrops` prefix and
   `kind` discriminator mappings. Use local references between components and
   file references from the entry point, then verify Isobeon resolves both.
3. Use the broker controllers and records as the field-level source of truth.
   Capture the current problem type URIs and statuses in a small table in the
   project documentation so the schema and the future broker implementation
   can be checked against the same list.
4. Add schema checks that assert the complete thirteen-path/twenty-nine-operation
   inventory, that success media types are exactly JSON and YAML, that every
   error content block is `application/problem+json`, and that update bodies
   have a required `kind` with a valid discriminator mapping. Validate the
   merged schema with an OpenAPI 3.1 validator before any generator runs.

### 3. Code generation

1. Add the three codegen projects, mirroring the openapi project's current
   `openapi-generator-maven-plugin` and Spring Boot/Java versions. Use
   `delegatePattern` and the same date mappings for Spring. Disable XML
   generation and XML dependencies. Keep generated output out of version
   control.
2. Package the outputs as `calycopis-cecrops-spring` (server interfaces and
   models), `calycopis-cecrops-client` (Java client) and the Python
   `calycopis_cecrops_client` wheel. Add `bin/buildjavaclient.sh`,
   `bin/buildjavaspring.sh` and `bin/buildpythonclient.sh`, all taking the
   merged schema from `/tmp` and the versions from `config.yaml`.
3. In the Python project, add a small wrappers/support layer copied into the
   generated package, following the openapi project's wrapper pattern. The Java
   client and Spring projects need no hand-written YAML transport helpers; use
   the generated defaults. Keep generated source untouched so it can be
   regenerated.
4. Make sure the generated operation names and tag APIs match the schema
   operation IDs. Add a generated-code smoke test that resolves every path and
   method, and that the beans required by the Spring delegates compile.

### 4. Server-side content negotiation

The schema must expose both media types because the server must handle JSON
and YAML. The generated Java and Python clients are not required to do so:
they follow the `Calycopis-openapi` clients and use JSON only. The generated
Spring stubs declare both media types; runtime YAML conversion comes from the
host application's YAML message converter (the broker's existing converter in
issue #252), not from generated code.

1. Keep `application/json` and `application/yaml` on every request body and
   every successful response, and keep `Content-Type`/`Accept` selection and
   the `application/problem+json` error rule in the schema. The schema tests
   assert these declarations.
2. Do not add YAML profiles, serializers, deserializers, content-type switching
   or wrappers to the generated Java or Python clients. Keep them on the same
   JSON transport as `Calycopis-openapi`. Other clients, such as curl, remain
   free to use YAML.
3. Do not add YAML transport tests to this project. The generated client tests
   exercise JSON only, and the server-side YAML path remains untested here; the
   accepted gap is recorded by the issue created in step 5.

### 5. Open the YAML transport test issue

Create a new issue in `uksrc/Calycopis-cecrops` to add curl-based tests for the
admin server's YAML transport. Link it to issue #43 and this plan. The issue
should cover at least:

 * POST create and update requests using `Content-Type: application/yaml`;
 * GET requests using `Accept: application/yaml`;
 * JSON and YAML parity for success bodies and status codes;
 * errors returned as `application/problem+json` regardless of `Accept`;
 * unsupported request and success media types returning `415` and `406`
   problem documents.

The issue is the follow-up for those tests. This plan creates the issue but
does not implement the curl tests.

### 6. Tests and CI

1. Add schema tests for inventory, media-type declarations, problem content,
   update discriminators and Isobeon output. Add generated-package tests for
   JSON round trips, policy/update polymorphic decoding, error decoding, and the
   allocation-create `Location` response. Do not add YAML client tests.
2. Add CI mirroring `Calycopis-openapi`'s build workflow: checkout with
   submodules, build the merged schema, build the Java client and Spring stubs,
   build the Python wheel, and run the project tests. Cache Maven downloads and
   upload the merged schema and packages as artifacts.
3. Publish only on pushes to `main` in the `uksrc/Calycopis-cecrops` repository,
   using new package/artifact names, after the target UKSRC Nexus and Maven
   repositories for the Cecrops artifacts are available. Until then, keep the
   packages as workflow artifacts rather than failing the build on
   missing credentials.
4. Update the README and `AGENTS.md` with the project structure, build
   sequence, content negotiation rules, update mechanism, security boundary,
   the JSON-only generated clients and the link to the YAML transport test
   issue. Add the licence headers and AI-metrics records required by the
   repository rules.

## Verification

The work is complete when:

 * a clean checkout with `git submodule update --init` produces the merged
   schema with Isobeon;
 * the schema validator accepts the schema and the checked inventory reports
   exactly thirteen paths and twenty-nine operations;
 * all generated packages compile, all package build scripts succeed, and the
   Python wheel imports;
 * the generated Java and Python clients use the same JSON transport pattern as
   the `Calycopis-openapi` clients, and the JSON client tests pass;
 * the generated Spring stubs and the schema declare both JSON and YAML, and
   every error response declares `application/problem+json`; YAML transport is
   explicitly left untested here;
 * the upstream `uksrc` issue for curl-based YAML transport tests is open and
   linked from the project documentation;
 * every pool, allocation and policy update body has a `kind` discriminator and
   the generated clients and stubs accept it;
 * CI is green, and the generated artifacts are not committed;
 * the README and `AGENTS.md` describe the interface, the JSON-only generated
   clients, the YAML test gap and the future broker work without claiming that
   the broker already uses it.

## Out of scope

 * Replacing the broker's admin controllers, records, security configuration or
   database entities with the generated stubs — that is issue #252.
 * Updating the broker's Java code or Python integration tests to use these
   libraries.
 * YAML transport support in the generated Java and Python clients.
 * Runtime or end-to-end YAML transport testing in this project. The curl-based
   tests are tracked by the follow-up issue described in step 5.
 * Adding read/update/delete operations for identities or any other admin
   operation not currently implemented.
 * Changing authentication or authorization, adding a security scheme, or
   implementing a new admin credential flow.
 * XML support, general JSON Patch/Session-update semantics, or path/value
   update commands.
 * Changing `Calycopis-openapi`, the broker's execution API, or the Isobeon
   upstream project.
 * Publishing credentials, repository provisioning, or runtime deployment.

## Risks and checks

 * The update envelope is a deliberate wire change for the broker's admin
   interface. Existing hand-written admin clients and tests will not work
   unchanged; the schema and package releases must be coordinated with issue
   #252.
 * The generated Java and Python clients are JSON-only, matching
   `Calycopis-openapi`. They will not exercise the server's YAML transport.
   That gap is accepted, and the new upstream issue covers it with curl-based
   tests. Generated Spring stubs also depend on the host application's YAML
   converter for runtime support; the broker integration is issue #252.
 * Generated Spring `produces` declarations can be broader than the intended
   success representation. The JSON client tests will not detect that problem;
   the follow-up YAML tests and the future broker integration must assert the
   actual response content type.
 * The issue's misspelled entry-point name and the chosen `uri:*` update-kind
   namespace should be confirmed before the first published version; changing
   them after release would be a breaking schema change.

## Status

status: implemented
details: Implemented in commits
  [`66ec4bf`](https://github.com/Zarquan/Calycopis-cecrops/commit/66ec4bfae5d12ef1e74a13422c08174e3be1eb89)
  and [`d951c15`](https://github.com/Zarquan/Calycopis-cecrops/commit/d951c150bbafa082a70257dd392f8d4805218321)
  and opened as [PR #3](https://github.com/uksrc/Calycopis-cecrops/pull/3).
  The schema, Java client, Spring stubs and Python client build, and the schema
  and Python client tests pass locally. The curl-based YAML transport follow-up
  is [issue #2](https://github.com/uksrc/Calycopis-cecrops/issues/2). The
  allocation-create `303` response is the subject of the follow-up
  [issue #4](https://github.com/uksrc/Calycopis-cecrops/issues/4), which
  recommends changing it to `201`. The CI workflow is added; no status checks
  are attached to the PR yet.

## AIMetrics

```text
AIMetrics: [
    {
    "timestamp": "2026-12-23T12:26:21",
    "name": "@deepseek-ai/dsh",
    "version": "0.2.2-rc.5",
    "model": "deepseek-v4.1-flash-1017",
    "contribution": {
      "value": 100,
      "units": "%"
      }
    },
    {
    "interval": "2026-12-23T12:51:45/2026-12-23T12:52:27",
    "name": "@deepseek-ai/dsh",
    "version": "0.2.2-rc.5",
    "model": "deepseek-v4.1-flash-1017",
    "contribution": {
      "value": 15,
      "units": "%"
      }
    },
    {
    "interval": "2026-12-23T16:36:53/2026-12-23T17:06:45",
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
      "value": 5,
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
```
