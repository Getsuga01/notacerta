"""NF-e Schema Validator using lxml."""

from dataclasses import dataclass
from pathlib import Path

from lxml import etree


@dataclass(frozen=True)
class SchemaError:
    """Represents a schema validation error."""

    message: str
    line: int | None
    column: int | None
    domain: str | None = None
    level: str = "error"

    def __str__(self) -> str:
        loc = f" (line {self.line}, col {self.column})" if self.line and self.column else ""
        return f"{self.message}{loc}"


@dataclass(frozen=True)
class SchemaValidationResult:
    """Result of schema validation."""

    valid: bool
    errors: list[SchemaError]

    @property
    def error_messages(self) -> list[str]:
        """Get list of error messages as strings."""
        return [str(e) for e in self.errors]


class SchemaValidator:
    """Validates NF-e XML against official XSD schema."""

    def __init__(self, schema_path: str | Path) -> None:
        """Initialize the schema validator.

        Args:
            schema_path: Path to the XSD schema file.
        """
        self.schema_path = Path(schema_path)
        self._schema: etree.XMLSchema | None = None
        self._compile_schema()

    def _compile_schema(self) -> None:
        """Compile the XSD schema once at startup."""
        try:
            schema_doc = etree.parse(str(self.schema_path))
            self._schema = etree.XMLSchema(schema_doc)
        except etree.XMLSchemaParseError as e:
            raise ValueError(f"Failed to compile XSD schema: {e}") from e
        except OSError as e:
            raise ValueError(f"Failed to read schema file: {e}") from e

    def validate_xml(self, xml_bytes: bytes) -> SchemaValidationResult:
        """Validate XML bytes against the compiled schema.

        Args:
            xml_bytes: XML content as bytes.

        Returns:
            SchemaValidationResult with validation status and errors.
        """
        if not xml_bytes:
            return SchemaValidationResult(
                valid=False,
                errors=[SchemaError(message="Empty XML content", line=None, column=None)],
            )

        # Parse XML
        try:
            parser = etree.XMLParser(recover=False)
            xml_doc = etree.fromstring(xml_bytes, parser=parser)
        except etree.XMLSyntaxError as e:
            return SchemaValidationResult(
                valid=False,
                errors=[
                    SchemaError(
                        message=f"XML syntax error: {e.msg}", line=e.lineno, column=e.offset
                    )
                ],
            )

        # Validate against schema
        assert self._schema is not None
        try:
            self._schema.assertValid(xml_doc)
            return SchemaValidationResult(valid=True, errors=[])
        except etree.DocumentInvalid:
            errors = []
            for error in self._schema.error_log:
                errors.append(
                    SchemaError(
                        message=error.message,
                        line=error.line,
                        column=error.column,
                        domain=error.domain_name,
                        level=error.level_name,
                    )
                )
            return SchemaValidationResult(valid=False, errors=errors)

    def validate_element(self, element: etree._Element) -> SchemaValidationResult:
        """Validate an already parsed lxml element against the schema.

        Args:
            element: Parsed lxml element.

        Returns:
            SchemaValidationResult with validation status and errors.
        """
        assert self._schema is not None
        try:
            self._schema.assertValid(element)
            return SchemaValidationResult(valid=True, errors=[])
        except etree.DocumentInvalid:
            errors = []
            for error in self._schema.error_log:
                errors.append(
                    SchemaError(
                        message=error.message,
                        line=error.line,
                        column=error.column,
                        domain=error.domain_name,
                        level=error.level_name,
                    )
                )
            return SchemaValidationResult(valid=False, errors=errors)
