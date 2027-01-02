---
name: dapr-designer-codegen
description: >-
  Generate first-version deployable microservice code for Dapr Apps, Actors,
  Jobs, and Workflows directly from a .daprdesigner model file and its exported
  Dapr YAML configurations. Use when the user asks to scaffold or generate
  service code from a Dapr Designer model, implement nodes described in
  description/notes/swaggerLink attributes, or build services matching exported
  Dapr YAML manifests.
---

# Dapr Designer Code Generator

Use this skill to turn a `.daprdesigner` visual architecture model (and any Dapr YAML files exported by Dapr Designer) into runnable, first-version service code for every modeled `App`, `Actor`, `Jobs`, and `Workflow` node.

## Workflow

### 1. Parse the `.daprdesigner` Model

Locate the `.daprdesigner` file in the workspace and extract all nodes, scopes, `description`, `notes`, `swaggerLink`, `sdkLanguage`, `appDirPath`, `command`, and `appHealthCheckPath` using the helper script:

```bash
python3 .agents/skills/dapr-designer-codegen/scripts/parse_daprdesigner.py <path/to/model.daprdesigner>
```

Also inspect any Dapr YAML files already exported by Dapr Designer (`dapr-*.yaml`, `./app/*.yaml`, `./component/*.yaml`, `./configuration/*.yaml`) so generated code matches exact component names, topic names, subscription routes, and app IDs.

### 2. Gather Behavioral Context for Each Workload

For each workload (`App`, `Actor`, `Jobs`, `Workflow`), synthesize its behavior from:

1. **`description` and `notes` attributes**: Treat these as the architect's functional specification (endpoints, event payloads, state keys, actor methods, job schedules, workflow steps, error-handling expectations).
2. **`swaggerLink` attribute**: If present and non-empty, fetch or read the OpenAPI/Swagger specification to extract exact HTTP paths, verbs, request/response schemas, and status codes.
3. **Scoped Components & Subscriptions**:
   - **PubSub**: Identify every `SubscriptionConfiguration` and `PubSub` scoped to this `appId`. Generate subscriber route handlers matching the subscription's `topicName` and `routeRules`, plus publisher calls where `description`/`notes` indicate event emission.
   - **StateStore / SecretStore / Bindings / Locks / Cryptography / ConfigurationStore / Conversation**: Wire Dapr SDK client calls using the exact component `name` from the model.
   - **HTTPEndPoint**: Use `baseUrl` / endpoint `name` for external HTTP invocations via Dapr service invocation.

### 3. Generate Service Code in `appDirPath`

Generate the first-version service inside each workload's `appDirPath` (default `./<appId>`) using its `sdkLanguage` (`PYTHON`, `NODE`, `JAVA`, `CSHARP`, `RUST`). If `sdkLanguage` is unset, infer from `command` (e.g., `python app.py` → Python) or ask the user.

Ensure every generated service includes:

1. **Dependency manifest** (`requirements.txt`/`pyproject.toml`, `package.json`, `pom.xml`, `.csproj`, or `Cargo.toml`) with the official Dapr SDK for that language.
2. **Entrypoint matching `command`**: Ensure the file and startup command match `command` in the `.daprdesigner` model and `dapr-<env>.yaml` (e.g., `app.py` for `["python", "app.py"]`).
3. **Health check endpoint**: Expose `GET <appHealthCheckPath>` (default `/healthz`) returning HTTP `200 OK`.
4. **Workload-specific Dapr patterns**:
   - **`App`**: HTTP/gRPC service endpoints from `swaggerLink` + `description`/`notes`, Pub/Sub subscription endpoints (`/dapr/subscribe` or SDK decorators), and Dapr client calls for state, secrets, bindings, or service invocation.
   - **`Actor`**: Dapr Actor interface + concrete implementation class, actor registration, timer/reminder handlers if mentioned in `notes`, and state persistence via `StateManager`.
   - **`Jobs`**: Dapr Jobs API registration/scheduling calls and job trigger callback handler (`/job/<name>`).
   - **`Workflow`**: Dapr Workflow definition (`WorkflowRuntime`), workflow orchestrator function, and individual activity functions derived from `description`/`notes`.
5. **Dockerfile** (optional/recommended when `containerImage` is set) matching `sdkLanguage` and `command`.

### 4. Verify Alignment with Dapr Designer Output

Before finishing, verify:
1. Every `appDirPath`, `command`, and `appHealthCheckPath` in the generated code matches `dapr-<env>.yaml`.
2. Component names, topic names, and route paths in code match `./component/*.yaml` and `./configuration/*.yaml`.
3. Run a syntax/import check for each generated service (e.g., `python3 -m py_compile`, `node --check`, `mvn compile`, `dotnet build`, or `cargo check`).
4. If the Dapr CLI is available, validate the multi-app run configuration:
   ```bash
   dapr run -f dapr-development.yaml --dry-run
   ```
