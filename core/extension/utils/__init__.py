"""
New Modules Created (For Thesis)

To support the first function, we created the folder core/extension/utils/ containing:

1. validators.py: Strictly handles checking if the JSON coming from the GDExtension has the required fields.
2. boilerplate_writer.py: Contains the static C++ strings (the macros and #ifndef directives).
3. type_processor.py: Where the strategy dictionary resides, mapping Godot's data types without needing nested
   conditional structures.

This diagram is what causes the cognitive complexity to plummet in the SonarQube report!
"""
