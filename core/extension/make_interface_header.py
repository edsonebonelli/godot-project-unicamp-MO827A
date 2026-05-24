"""
Refactoring the First Function (run)

The scientific goal here was to break down the monolithic main function run(), which suffered from high
cognitive complexity, transforming it into a Declarative Orchestrator using the Strategy design pattern.

Before: The Original Monolith
The old function concentrated all I/O logic (reading files), JSON schema validation, C++ macro text generation,
and final writing into a single giant block of nested loops (for and if).

Next: The Clean and Expert Structure
The main file make_interface_header.py was emptied to serve only as the brain that dictates the order of actions.
"""

# core/extension/make_interface_header.py
import json
from utils.boilerplate_writer import write_headers, write_macro_definitions
from utils.validators import validate_json_schema
from utils.type_processor import GenerationStrategyLookup


def run(generation_config_path: str, output_header_path: str):
    # 1. Load Isolation and Infrastructure Validation
    with open(generation_config_path, "r", encoding="utf-8") as file:
        raw_data = json.load(file)

    # Validation delegated to the expert module.
    validate_json_schema(raw_data)

    # 2. Type Processing via Strategy Pattern Lookup
    # Replaces a 200-line 'if/else' tree with a linear dictionary search.
    processor = GenerationStrategyLookup()
    processed_types = processor.execute_mapping(raw_data["types"])

    # 3. Isolated C++ Code Writing (Boilerplate)
    with open(output_header_path, "w", encoding="utf-8") as output_file:
        write_headers(output_file)
        write_macro_definitions(output_file, processed_types)
