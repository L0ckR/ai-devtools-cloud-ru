"""OpenAPI 3.0 importer and normalizer for Evolution Compute."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

import yaml

# Resources we care about when preparing CRUD scenarios.
RESOURCE_KEYWORDS = {
    "vms": {"vm", "virtual machine", "instance"},
    "disks": {"disk", "volume"},
    "flavors": {"flavor"},
}


@dataclass
class ParameterSpec:
    name: str
    location: str
    required: bool
    schema: Dict
    description: str = ""


@dataclass
class OperationSpec:
    path: str
    method: str
    operation_id: Optional[str]
    summary: str
    resource: str
    crud: str
    parameters: List[ParameterSpec] = field(default_factory=list)
    request_body_schema: Optional[Dict] = None
    response_schema: Optional[Dict] = None


@dataclass
class ResourceSummary:
    name: str
    operations: List[OperationSpec] = field(default_factory=list)
    schemas: Dict[str, Dict] = field(default_factory=dict)

    def case_blueprints(self) -> List[Dict]:
        blueprints = []
        for op in self.operations:
            blueprints.append(
                {
                    "resource": self.name,
                    "operation": op.operation_id or f"{op.method}:{op.path}",
                    "crud": op.crud,
                    "summary": op.summary,
                    "request_schema": op.request_body_schema,
                    "response_schema": op.response_schema,
                    "parameters": [param.__dict__ for param in op.parameters],
                }
            )
        return blueprints


@dataclass
class OpenAPINormalized:
    raw: Dict
    schemas: Dict[str, Dict]
    parameters: Dict[str, Dict]
    resources: Dict[str, ResourceSummary]


class OpenAPINormalizer:
    """Parse and normalize OpenAPI specs for test generation."""

    def load(self, path: Path) -> OpenAPINormalized:
        spec = yaml.safe_load(path.read_text())
        components = spec.get("components", {})
        schemas = components.get("schemas", {})
        parameters = components.get("parameters", {})

        resource_map = {name: ResourceSummary(name=name) for name in RESOURCE_KEYWORDS}

        for path_name, path_item in spec.get("paths", {}).items():
            for method, operation in path_item.items():
                if method.lower() not in {"get", "post", "put", "patch", "delete"}:
                    continue
                resource = self._detect_resource(path_name, operation)
                crud = self._detect_crud(method, path_name)
                op_spec = OperationSpec(
                    path=path_name,
                    method=method.lower(),
                    operation_id=operation.get("operationId"),
                    summary=operation.get("summary", ""),
                    resource=resource,
                    crud=crud,
                    parameters=self._collect_parameters(operation),
                    request_body_schema=self._collect_request_body(operation),
                    response_schema=self._collect_response(operation),
                )
                resource_map[resource].operations.append(op_spec)

        for resource in resource_map.values():
            resource.schemas = self._filter_schemas_for_resource(resource.name, schemas)

        return OpenAPINormalized(
            raw=spec,
            schemas=schemas,
            parameters=parameters,
            resources={k: v for k, v in resource_map.items() if v.operations},
        )

    def _detect_resource(self, path_name: str, operation: Dict) -> str:
        tags = [tag.lower() for tag in operation.get("tags", [])]
        for resource, keywords in RESOURCE_KEYWORDS.items():
            if any(tag.startswith(resource[:-1]) or tag in keywords for tag in tags):
                return resource
        lowered_path = path_name.lower()
        for resource, keywords in RESOURCE_KEYWORDS.items():
            if any(keyword in lowered_path for keyword in keywords):
                return resource
        return "vms"

    def _detect_crud(self, method: str, path_name: str) -> str:
        method = method.lower()
        if method == "post":
            return "create"
        if method in {"put", "patch"}:
            return "update"
        if method == "delete":
            return "delete"
        if method == "get" and "{" in path_name:
            return "read"
        if method == "get":
            return "list"
        return method

    def _collect_parameters(self, operation: Dict) -> List[ParameterSpec]:
        params: List[ParameterSpec] = []
        for param in operation.get("parameters", []):
            params.append(
                ParameterSpec(
                    name=param.get("name", ""),
                    location=param.get("in", ""),
                    required=param.get("required", False),
                    schema=param.get("schema", {}),
                    description=param.get("description", ""),
                )
            )
        return params

    def _collect_request_body(self, operation: Dict) -> Optional[Dict]:
        request_body = operation.get("requestBody")
        if not request_body:
            return None
        content = request_body.get("content", {})
        for media_type in ["application/json", "application/x-yaml"]:
            if media_type in content:
                return content[media_type].get("schema")
        if content:
            return next(iter(content.values())).get("schema")
        return None

    def _collect_response(self, operation: Dict) -> Optional[Dict]:
        responses = operation.get("responses", {})
        for status in ["200", "201", "202", "default"]:
            if status in responses:
                content = responses[status].get("content", {})
                if not content:
                    continue
                if "application/json" in content:
                    return content["application/json"].get("schema")
                return next(iter(content.values())).get("schema")
        return None

    def _filter_schemas_for_resource(self, resource: str, schemas: Dict[str, Dict]) -> Dict[str, Dict]:
        filtered: Dict[str, Dict] = {}
        for name, schema in schemas.items():
            key = name.lower()
            if resource[:-1] in key or resource in key:
                filtered[name] = schema
        return filtered
