# Dapr Designer — Sirius Workbench, Acceleo Generators & Update Site (`odesign`)

This repository contains the **Eclipse Sirius** graphical modeling viewpoint, **Eclipse Acceleo** YAML code generators, Eclipse UI actions, Feature definition, and packaged p2 Update Site for **Dapr Designer**.

- **Website & Documentation:** https://daprtools.github.io/
- **EMF Metamodel:** https://github.com/daprtools/daprdesigner
- **Downloadable Eclipse Plugin:** [`DaprDesignerUpdateSite.zip`](https://github.com/daprtools/odesign/raw/development/DaprDesignerUpdateSite.zip)

---

## Repository Structure

| Project / File | Description |
| --- | --- |
| `io.dapr.daprdesigner.design/` | Sirius viewpoint (`description/daprdesigner.odesign`) defining `ArchitectureViewpoint` for `.daprdesigner` models, ELK layout configurations, and 49 SVG/PNG icons (`icons/`). |
| `io.daprtools.generate/` | Acceleo model-to-text templates (`src/io/daprtools/generate/*.mtl`) and sample generated YAML manifests (`output/`). |
| `io.daprtools.generate.ui/` | Eclipse UI popup menu integration to trigger YAML generation from a modeled architecture. |
| `io.github.daprtools.daprdesigner.feature/` | Eclipse Feature (`feature.xml`) bundling the metamodel, Sirius designer, and Acceleo generator plugins. |
| `io.github.daprdesigner.update/` | Built Eclipse p2 update site (`site.xml`, `content.jar`, `artifacts.jar`, `features/`, `plugins/`). |
| `DaprDesignerUpdateSite.zip` | Ready-to-install archived p2 update site for Obeo Designer / Eclipse. |
| `dapre/` & `daprdesigner_test/` | Sample `.daprdesigner` modeling projects for testing and demonstration. |

---

## Sirius Diagrams (`ArchitectureViewpoint`)

`daprdesigner.odesign` defines **20 diagram representations** for drilling down from high-level environments to detailed Dapr configurations:

- **Top-Level Views**: `Architecture`, `Environment`, `AppsAndComponents`, `Apps`
- **Specialized NodeBlock Views**: `AppNodeBlocks`, `ActorNodeBlocks`, `JobNodeBlocks`, `WorkflowNodeBlocks`, `PubSubNodeBlocks`, `BindingsNodeBlocks`, `SecretStoreNodeBlocks`, `StateStoreNodeBlocks`, `LocksNodeBlocks`, `CryptographyNodeBlocks`, `MiddlewareNodeBlocks`, `ConversationNodeBlocks`, `ConfigurationNodeBlocks`, `SubscriptionNodeBlocks`, `ResiliencyNodeBlocks`, `HttpEndpointNodeBlocks`

Diagrams use **ELK (Eclipse Layout Kernel)** (`org.eclipse.elk.rectpacking` and `org.eclipse.elk.box`) for automated container and node layout.

---

## Acceleo YAML Generators

| Template (`io.daprtools.generate`) | Source Model Element | Generated Output |
| --- | --- | --- |
| `generateMainAppLocal.mtl` | `Block` (`ENVIRONMENT`) | `dapr-<env>.yaml` |
| `generateApp.mtl` | `App` + `AppConfiguration` | `./app/<app>.yaml` |
| `generateComponent.mtl` | `Component` | `./component/<name>.yaml` |
| `generateResiliency.mtl` | `ResiliencyConfiguration` | `./configuration/<name>.yaml` |
| `generateSubscription.mtl` | `SubscriptionConfiguration` | `./configuration/<name>.yaml` |
| `generateHttpEndpoint.mtl` | `HTTPEndPoint` | `./configuration/<name>.yaml` |

---

## Installing the Plugin (End Users)

1. Install **Java 21**.
2. Download and install [**Obeo Designer**](https://www.obeosoft.com/en/products/obeo-designer/).
3. Open **Help → Install New Software...** and install these two prerequisites **first**:
   - **Sirius ELK (Experimental):** `https://download.eclipse.org/sirius/updates/releases/7.5.1/2025-09/`
   - **Acceleo:** `https://download.eclipse.org/acceleo/updates/releases/`
4. Restart Obeo Designer.
5. Download [`DaprDesignerUpdateSite.zip`](https://github.com/daprtools/odesign/raw/development/DaprDesignerUpdateSite.zip) and install it via **Help → Install New Software... → Add... → Archive...**, then restart Obeo Designer.

---

## License & Credits

- Licensed under the **Apache License, Version 2.0**.
- Created by [RKVS Raman](https://github.com/rkvsraman).
- Diagram icons sourced from [Flaticon](https://www.flaticon.com) (free for personal use).
