"""API routes for NF-e validation."""

import base64
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse

from notacerta.api.schemas import (
    ValidationRequest,
    ValidationResponse,
    BatchValidationRequest,
    BatchResponse,
    BatchStatusResponse,
    RuleVersionsResponse,
    RuleVersionInfo,
    ErrorResponse,
)
from notacerta.validators.schema_validator import SchemaValidator
from notacerta.rules.engine import RuleEngine
from notacerta.report.generator import ReportGenerator
from notacerta.db.repository import (
    Repository,
    get_repository,
    get_schema_validator,
    get_rule_engine,
    get_report_generator,
)
from notacerta.db.models import ValidationReport, BatchJob


router = APIRouter(prefix="", tags=["validation"])


def _decode_xml(xml: str, is_base64: bool) -> bytes:
    """Decode XML from base64 or return as bytes."""
    if is_base64:
        try:
            return base64.b64decode(xml)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Invalid base64: {e}")
    return xml.encode("utf-8")


@router.post("/validate", response_model=ValidationResponse, summary="Validate single NF-e XML")
async def validate_nfe(
    request: ValidationRequest,
    repository: Repository = Depends(get_repository),
    schema_validator: SchemaValidator = Depends(get_schema_validator),
    rule_engine: RuleEngine = Depends(get_rule_engine),
    report_generator: ReportGenerator = Depends(get_report_generator),
):
    """Validate a single NF-e XML against schema and NT 2025.002 rules.

    Returns a detailed Portuguese report with all findings.
    """
    # Decode XML
    xml_bytes = _decode_xml(request.xml, request.is_base64)

    # Schema validation
    schema_result = schema_validator.validate_xml(xml_bytes)
    if not schema_result.valid:
        return ValidationResponse(
            report_id=str(uuid4()),
            overall_status="invalid",
            summary={
                "total_rules": 0,
                "passed": 0,
                "failed": len(schema_result.errors),
                "errors": len(schema_result.errors),
                "warnings": 0,
            },
            details=[
                {
                    "rule_id": "SCHEMA_001",
                    "passed": False,
                    "message": f"Erro de schema: {e.message}",
                    "severity": "error",
                    "xpath": f"line {e.line}, col {e.column}" if e.line and e.column else "",
                }
                for e in schema_result.errors
            ],
        )

    # Parse XML for rule engine
    from lxml import etree
    parser = etree.XMLParser(recover=False)
    xml_element = etree.fromstring(xml_bytes, parser=parser)

    # Run business rules
    rule_results = rule_engine.run_all(xml_element)

    # Generate report
    report = report_generator.generate_report(rule_results, request.rule_version)

    # Check idempotency - same XML returns same report_id
    xml_hash = Repository.compute_xml_hash(request.xml)
    existing_report = await repository.get_report_by_hash(xml_hash)
    if existing_report:
        # Return existing report with its ID
        return ValidationResponse(
            report_id=existing_report.id,
            overall_status=existing_report.status,
            summary=existing_report.findings_json.get("summary", {}),
            details=existing_report.findings_json.get("details", []),
        )

    # Save new report
    db_report = ValidationReport(
        id=report.report_id,
        xml_hash=xml_hash,
        rule_version=request.rule_version,
        status=report.overall_status,
        findings_json={
            "summary": report.summary.model_dump(),
            "details": [d.model_dump() for d in report.details],
        },
    )
    await repository.save_report(db_report)

    return report


@router.post("/validate/batch", response_model=BatchResponse, summary="Validate multiple NF-e XMLs")
async def validate_batch(
    request: BatchValidationRequest,
    repository: Repository = Depends(get_repository),
):
    """Submit multiple NF-e XMLs for batch validation.

    Returns a batch_id and status URL. Processing happens asynchronously.
    """
    batch_id = str(uuid4())
    batch_job = BatchJob(
        id=batch_id,
        status="pending",
        total_items=len(request.xmls),
        processed_items=0,
        failed_items=0,
        webhook_url=request.webhook_url,
        rule_version=request.rule_version,
    )

    await repository.save_batch_job(batch_job)

    # TODO: Enqueue background job for processing (Task 6)

    return BatchResponse(
        batch_id=batch_id,
        status_url=f"/batch/{batch_id}",
    )


@router.get("/batch/{batch_id}", response_model=BatchStatusResponse, summary="Get batch validation status")
async def get_batch_status(
    batch_id: str,
    repository: Repository = Depends(get_repository),
):
    """Get the status of a batch validation job."""
    batch_job = await repository.get_batch_job(batch_id)
    if not batch_job:
        raise HTTPException(status_code=404, detail="Batch not found")

    return BatchStatusResponse(
        batch_id=batch_job.id,
        status=batch_job.status,
        total_items=batch_job.total_items,
        processed_items=batch_job.processed_items,
        failed_items=batch_job.failed_items,
        webhook_status=batch_job.webhook_status,
        results=batch_job.results_json,
    )


@router.get("/rules/versions", response_model=RuleVersionsResponse, summary="List available rule versions")
async def get_rule_versions(
    repository: Repository = Depends(get_repository),
):
    """Get list of available rule versions."""
    active_version = await repository.get_active_rule_version()

    versions = [
        RuleVersionInfo(
            version="1.60",
            active=active_version is not None and active_version.version == "1.60",
            description="Nota Técnica 2025.002 v1.60 (Dez 2026) - IBS/CBS obrigatórios para regime normal",
            created_at="2026-12-01T00:00:00Z",
        ),
    ]

    return RuleVersionsResponse(versions=versions)


@router.get("/health", summary="Health check")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


@router.get("/ready", summary="Readiness check")
async def readiness_check():
    """Readiness check endpoint."""
    return {"status": "ready"}
