#!/usr/bin/env python
# -*- coding: utf-8 -*-

from typing import dict, list

class GenerationStrategyLookup:
    """
    Substitutes the monolithic conditional tree of the original script with linear,
    encapsulated dispatches (Strategies), isolating translation rules for complex Godot types.
    """

    def __init__(self):
        self.strategies = {
            "header": self._parse_header,
            "built_in_class_sizes": self._parse_class_sizes,
            "built_in_class_member_offsets": self._parse_member_offsets,
            "native_structures": self._parse_native_structures,
            "classes": self._parse_classes_api
        }

    def _parse_header(self, data: dict) -> str:
        """Extracts engine version data and generates global compiler directives."""
        return (
            f"#define GODOT_VERSION_MAJOR {data.get('version_major', 4)}\n"
            f"#define GODOT_VERSION_MINOR {data.get('version_minor', 0)}\n"
            f"#define GODOT_VERSION_PATCH {data.get('version_patch', 0)}\n"
            f"#define GODOT_VERSION_STATUS \"{data.get('version_status', 'dev')}\"\n"
        )

    def _parse_class_sizes(self, data: list) -> str:
        """Translates the complex class sizes matrix per build/architecture configuration."""
        lines = []
        for entry in data:
            if not isinstance(entry, dict) or "name" not in entry:
                continue
            name = entry["name"]
            # Iterates through specific precision configurations (e.g., float_32, float_64, double_64)
            for size_cfg in entry.get("sizes", []):
                arch = size_cfg.get("build_configuration", "float_64")
                size_val = size_cfg.get("size", 0)
                lines.append(f"#define GDEXTENSION_SIZE_{name.upper()}_{arch.upper()} {size_val}")
        return "\n".join(lines)

    def _parse_member_offsets(self, data: list) -> str:
        """Generates memory displacement mappings (offsets) for internal structure members."""
        lines = []
        for entry in data:
            if not isinstance(entry, dict) or "name" not in entry:
                continue
            class_name = entry["name"]
            for member in entry.get("members", []):
                m_name = member.get("name", "")
                for cfg in member.get("offsets", []):
                    arch = cfg.get("build_configuration", "float_64")
                    offset_val = cfg.get("offset", 0)
                    lines.append(
                        f"#define GDEXTENSION_OFFSET_{class_name.upper()}_{m_name.upper()}_{arch.upper()} {offset_val}")
        return "\n".join(lines)

    def _parse_native_structures(self, data: list) -> str:
        """Maps complex native engine structures into equivalent pure C definition blocks."""
        lines = []
        for struct in data:
            if not isinstance(struct, dict) or "name" not in struct:
                continue
            struct_name = struct["name"]
            lines.append(f"typedef struct {struct_name} {{")

            # Splits the internal format string (e.g., "Vector3 p_pos; float p_scale") into valid C fields
            format_str = struct.get("format", "")
            if format_str and format_str != "opaque":
                fields = format_str.split(";")
                for field in fields:
                    if field.strip():
                        lines.append(f"\t{field.strip()};")
            else:
                lines.append("\tuint8_t opaque_internal_data[64];")

            lines.append(f"}} {struct_name};\n")
        return "\n".join(lines)

    def _parse_classes_api(self, data: list) -> str:
        """Maps the core class ecosystem and generates binding anchor pointers."""
        lines = []
        for class_data in data:
            if not isinstance(class_data, dict) or "name" not in class_data:
                continue
            name = class_data["name"]
            lines.append(f"/* Class Bindings for: {name} */")
            lines.append(f"typedef void *GDExtension{name}MethodBind;")

            # Extracts exposed enums inside the class block
            for enum_data in class_data.get("enums", []):
                enum_name = enum_data.get("name")
                lines.append(f"typedef enum {name}_{enum_name} {{")
                for val in enum_data.get("values", []):
                    lines.append(f"\t{name.upper()}_{enum_name.upper()}_{val['name'].upper()} = {val['value']},")
                lines.append(f"}} {name}_{enum_name};")
            lines.append("")
        return "\n".join(lines)

    def execute_mapping(self, full_api_json: dict) -> dict:
        """
        Interconnects the JSON structural keys to the dynamic dictionary hash table,
        generating isolated pure partitions seamlessly.
        """
        processed_sections = {}
        for key, value in full_api_json.items():
            strategy = self.strategies.get(key)
            if strategy:
                processed_sections[key] = strategy(value)
        return processed_sections
