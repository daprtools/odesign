#!/usr/bin/env python3
"""Parse a .daprdesigner EMF/XMI model file into a resolved JSON summary for code generation."""

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

XSI_NS = "{http://www.w3.org/2001/XMLSchema-instance}type"


def local_tag(tag: str) -> str:
    return tag.split("}", 1)[1] if "}" in tag else tag


def index_xmi_paths(root: ET.Element):
    """Build a map from EMF XMI fragment paths (e.g. //@buildingblocks.0/@nodes.1) to elements."""
    path_map = {"/": root}

    def walk(elem: ET.Element, prefix: str):
        counts = {}
        for child in elem:
            tag = local_tag(child.tag)
            idx = counts.get(tag, 0)
            counts[tag] = idx + 1
            child_path = f"{prefix}/@{tag}.{idx}"
            path_map[child_path] = child
            walk(child, child_path)

    walk(root, "/")
    return path_map


def resolve_refs(ref_str: str | None, path_map: dict[str, ET.Element]) -> list[str]:
    if not ref_str:
        return []
    names = []
    for ref in ref_str.split():
        target = path_map.get(ref)
        if target is not None:
            names.append(target.attrib.get("appId") or target.attrib.get("name") or ref)
        else:
            names.append(ref)
    return names


def parse_model(file_path: Path) -> dict:
    tree = ET.parse(file_path)
    root = tree.getroot()
    path_map = index_xmi_paths(root)

    workloads = []
    components = []
    subscriptions = []
    http_endpoints = []
    resiliency = []
    environments = []

    workload_types = {"App", "Actor", "Jobs", "Workflow"}
    component_types = {
        "PubSub", "Bindings", "SecretStore", "StateStore",
        "ConfigurationStore", "Locks", "Cryptography", "Middleware",
        "Nameresolution", "Conversation",
    }

    for elem in root.iter():
        tag = local_tag(elem.tag)
        xsi_type = elem.attrib.get(XSI_NS, "")
        kind = xsi_type.split(":", 1)[1] if ":" in xsi_type else tag

        if tag == "buildingblocks" and elem.attrib.get("blockType") == "ENVIRONMENT":
            environments.append({
                "name": elem.attrib.get("name", ""),
                "description": elem.attrib.get("description", ""),
                "notes": elem.attrib.get("notes", ""),
            })
        elif kind in workload_types:
            commands = [c.text for c in elem.findall("command") if c.text]
            workloads.append({
                "kind": kind,
                "name": elem.attrib.get("name", ""),
                "appId": elem.attrib.get("appId", elem.attrib.get("name", "")),
                "appDirPath": elem.attrib.get("appDirPath", f"./{elem.attrib.get('appId', elem.attrib.get('name', 'app'))}"),
                "sdkLanguage": elem.attrib.get("sdkLanguage", ""),
                "command": commands,
                "appHealthCheckPath": elem.attrib.get("appHealthCheckPath", "/healthz"),
                "containerImage": elem.attrib.get("containerImage", ""),
                "repository": elem.attrib.get("repository", ""),
                "swaggerLink": elem.attrib.get("swaggerLink", ""),
                "namespace": resolve_refs(elem.attrib.get("namespace"), path_map),
                "trustDomain": resolve_refs(elem.attrib.get("trustDomain"), path_map),
                "configurations": resolve_refs(elem.attrib.get("configurations"), path_map),
                "description": elem.attrib.get("description", ""),
                "notes": elem.attrib.get("notes", ""),
            })
        elif kind in component_types:
            components.append({
                "kind": kind,
                "name": elem.attrib.get("name", ""),
                "providerName": elem.attrib.get("providerName", ""),
                "providerVersion": elem.attrib.get("providerVersion", ""),
                "scopes": resolve_refs(elem.attrib.get("scopes"), path_map),
                "specMetadata": resolve_refs(elem.attrib.get("specMetadata"), path_map),
                "description": elem.attrib.get("description", ""),
                "notes": elem.attrib.get("notes", ""),
            })
        elif kind == "SubscriptionConfiguration":
            subscriptions.append({
                "name": elem.attrib.get("name", ""),
                "topicName": elem.attrib.get("topicName", ""),
                "pubsubComponent": resolve_refs(elem.attrib.get("pubsubComponent"), path_map),
                "deadLetterTopic": elem.attrib.get("deadLetterTopic", ""),
                "bulkSubscribe": elem.attrib.get("bulkSubscribe_enabled", "false") == "true",
                "scopes": resolve_refs(elem.attrib.get("scopes"), path_map),
                "description": elem.attrib.get("description", ""),
                "notes": elem.attrib.get("notes", ""),
            })
        elif kind == "HTTPEndPoint":
            http_endpoints.append({
                "name": elem.attrib.get("name", ""),
                "baseUrl": elem.attrib.get("baseUrl", ""),
                "scopes": resolve_refs(elem.attrib.get("scopes"), path_map),
                "description": elem.attrib.get("description", ""),
                "notes": elem.attrib.get("notes", ""),
            })
        elif kind == "ResiliencyConfiguration":
            resiliency.append({
                "name": elem.attrib.get("name", ""),
                "scopes": resolve_refs(elem.attrib.get("scopes"), path_map),
                "description": elem.attrib.get("description", ""),
                "notes": elem.attrib.get("notes", ""),
            })

    return {
        "modelFile": str(file_path),
        "environments": environments,
        "workloads": workloads,
        "components": components,
        "subscriptions": subscriptions,
        "httpEndpoints": http_endpoints,
        "resiliency": resiliency,
    }


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: parse_daprdesigner.py <path-to-model.daprdesigner>", file=sys.stderr)
        sys.exit(1)
    result = parse_model(Path(sys.argv[1]))
    print(json.dumps(result, indent=2))
