
from src.code_mode.registry import OPERATIONS


class ValidationError(Exception):
    """Raised when operation arguments are invalid."""


def validate_operation(
    operation_name: str,
    arguments: dict,
) -> dict:
    """Validate an operation name and its arguments."""

    if operation_name not in OPERATIONS:
        raise ValidationError(
            f"Unknown operation: {operation_name}"
        )

    if not isinstance(arguments, dict):
        raise ValidationError("Arguments must be a dictionary.")

    operation = OPERATIONS[operation_name]
    parameters = operation["parameters"]

    # Reject unexpected arguments.
    unexpected = set(arguments) - set(parameters)

    if unexpected:
        raise ValidationError(
            f"Unexpected arguments: {sorted(unexpected)}"
        )

    validated = {}

    for name, schema in parameters.items():
        if name not in arguments:
            if schema["required"]:
                raise ValidationError(
                    f"Missing required argument: {name}"
                )

            if "default" in schema:
                validated[name] = schema["default"]

            continue

        value = arguments[name]
        expected_type = schema["type"]

        # bool is a subclass of int in Python, so reject it for integers.
        if expected_type == "integer":
            valid_type = type(value) is int
        elif expected_type == "string":
            valid_type = isinstance(value, str)
        else:
            valid_type = False

        if not valid_type:
            raise ValidationError(
                f"Argument '{name}' must be {expected_type}."
            )

        if expected_type == "string" and not value.strip():
            raise ValidationError(
                f"Argument '{name}' cannot be empty."
            )

        if "minimum" in schema and value < schema["minimum"]:
            raise ValidationError(
                f"Argument '{name}' is below minimum."
            )

        if "maximum" in schema and value > schema["maximum"]:
            raise ValidationError(
                f"Argument '{name}' exceeds maximum."
            )

        if "enum" in schema and value not in schema["enum"]:
            raise ValidationError(
                f"Invalid value for '{name}'. "
                f"Allowed: {schema['enum']}"
            )

        validated[name] = value

    return validated
