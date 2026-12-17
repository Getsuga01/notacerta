"""API request/response schemas."""

from typing import Any
from pydantic import BaseModel, Field, field_validator


class ValidationRequest(BaseModel):
    """Single XML validation request."""

    xml: str = Field(..., description="NF-e XML content (raw or base64)")
    rule_version: str = Field(default="1.60", description="Rule version to apply")
    is_base64: bool = Field(default=False, description="Whether XML is base64 encoded")

    @field_validator("xml")
    @classmethod
    def xml_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("XML content cannot be empty")
        return v


class BatchValidationRequest(BaseModel):
    """Batch XML validation request."""

    xmls: list[str] = Field(..., min_length=1, max_length=100, description="List of NF-e XML contents")
    rule_version: str = Field(default="1.60", description="Rule version to apply")
    webhook_url: str | None = Field(default=None, description="Webhook URL for completion callback")
    is_base64: bool = Field(default=False, description="Whether XMLs are base64 encoded")

    @field_validator("xmls")
    @classmethod
    def xmls_not_empty(cls, v: list[str]) -> list[str]:
        if not v:
            raise ValueError("At least one XML must be provided")
        for i, xml in enumerate(v):
            if not xml or not xml.strip():
                raise ValueError(f"XML at index {i} cannot be empty")
        return v


class Finding(BaseModel):
    """Single validation finding."""

    rule_id: str = Field(..., description="Rule identifier")
    passed: bool = Field(..., description="Whether the rule passed")
    message: str = Field(..., description="Human-readable message in Portuguese")
    severity: str = Field(..., description="Severity: info, warning, error")
    xpath: str = Field(..., description="XPath to the relevant element")
    expected: str | None = Field(default=None, description="Expected value")
    found: str | None = Field(default=None, description="Found value")


class ValidationSummary(BaseModel):
    """Validation summary."""

    total_rules: int = Field(..., description="Total rules checked")
    passed: int = Field(..., description="Rules passed")
    failed: int = Field(..., description="Rules failed")
    errors: int = Field(..., description="Error severity failures")
    warnings: int = Field(..., description="Warning severity failures")


class ValidationResponse(BaseModel):
    """Single validation response."""

    report_id: str = Field(..., description="Unique report identifier")
    overall_status: str = Field(..., description="Overall status: valid, invalid, warning")
    summary: ValidationSummary = Field(..., description="Validation summary")
    details: list[Finding] = Field(..., description="Detailed findings")


class BatchResponse(BaseModel):
    """Batch validation response."""

    batch_id: str = Field(..., description="Unique batch identifier")
    status_url: str = Field(..., description="URL to check batch status")


class BatchStatusResponse(BaseModel):
    """Batch status response."""

    batch_id: str = Field(..., description="Batch identifier")
    status: str = Field(..., description="Status: pending, processing, completed, failed")
    total_items: int = Field(..., description="Total XMLs in batch")
    processed_items: int = Field(..., description="XMLs processed so far")
    failed_items: int = Field(..., description="XMLs that failed validation")
    webhook_status: str | None = Field(default=None, description="Webhook delivery status")
    results: list[dict[str, Any]] | None = Field(default=None, description="Results when completed")


class RuleVersionInfo(BaseModel):
    """Rule version information."""

    version: str = Field(..., description="Version string")
    active: bool = Field(..., description="Whether this is the active version")
    description: str | None = Field(default=None, description="Version description")
    created_at: str = Field(..., description="Creation timestamp")


class RuleVersionsResponse(BaseModel):
    """Available rule versions response."""

    versions: list[RuleVersionInfo] = Field(..., description="Available rule versions")


class ErrorResponse(BaseModel):
    """Error response."""

    error: str = Field(..., description="Error message")
    detail: str | None = Field(default=None, description="Additional details")
