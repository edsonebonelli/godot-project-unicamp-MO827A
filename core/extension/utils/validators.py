#!/usr/bin/env python
# -*- coding: utf-8 -*-

from typing import dict, list, Any

def validate_json_schema(raw_data: Any) -> None:
    """
    Performs strict validation of the Godot extension_api.json data contract.
    Ensures that vital infrastructure and type nodes are structurally sound.
    """
    if not isinstance(raw_data, dict):
        raise TypeError("Invalid Contract: The API configuration file must be a structured JSON dictionary.")

    # Infrastructure nodes critical for stable C header generation
    critical_nodes = ["header", "built_in_class_sizes", "built_in_class_member_offsets", "classes"]

    missing_nodes = [node for node in critical_nodes if node not in raw_data]
    if missing_nodes:
        raise ValueError(f"Schema Validation Failure: Vital Godot nodes missing from JSON: {missing_nodes}")

    # Header version metadata validation
    header = raw_data["header"]
    if not all(k in header for k in ["version_major", "version_minor", "version_patch", "version_status"]):
        raise ValueError("Schema Validation Failure: 'header' version metadata is incomplete.")


def validate_type_fields(type_entry: dict, required_fields: list) -> None:
    """Ensures a specific type registry contains all required fields needed for translation."""
    for field in required_fields:
        if field not in type_entry:
            name = type_entry.get("name", "Unknown")
            raise KeyError(f"Type Integrity Error: Field '{field}' missing in type definition for '{name}'.")
