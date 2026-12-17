"""Database repository for validation reports."""

import hashlib
from typing import TYPE_CHECKING

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from notacerta.db.models import BatchJob, RuleVersion, ValidationReport

if TYPE_CHECKING:
    from notacerta.main import AppState


class Repository:
    """Repository for database operations."""

    def __init__(self, session_maker: async_sessionmaker[AsyncSession]) -> None:
        self.session_maker = session_maker

    async def save_report(self, report: ValidationReport) -> ValidationReport:
        """Save a validation report."""
        async with self.session_maker() as session:
            session.add(report)
            await session.commit()
            await session.refresh(report)
            return report

    async def get_report(self, report_id: str) -> ValidationReport | None:
        """Get a validation report by ID."""
        async with self.session_maker() as session:
            result = await session.execute(
                select(ValidationReport).where(ValidationReport.id == report_id)
            )
            return result.scalar_one_or_none()

    async def get_report_by_hash(self, xml_hash: str) -> ValidationReport | None:
        """Get a validation report by XML hash (for idempotency)."""
        async with self.session_maker() as session:
            result = await session.execute(
                select(ValidationReport).where(ValidationReport.xml_hash == xml_hash)
            )
            return result.scalar_one_or_none()

    async def save_rule_version(self, rule_version: RuleVersion) -> RuleVersion:
        """Save a rule version."""
        async with self.session_maker() as session:
            session.add(rule_version)
            await session.commit()
            await session.refresh(rule_version)
            return rule_version

    async def get_rule_version(self, version: str) -> RuleVersion | None:
        """Get a rule version by version string."""
        async with self.session_maker() as session:
            result = await session.execute(
                select(RuleVersion).where(RuleVersion.version == version)
            )
            return result.scalar_one_or_none()

    async def get_active_rule_version(self) -> RuleVersion | None:
        """Get the active rule version."""
        async with self.session_maker() as session:
            result = await session.execute(select(RuleVersion).where(RuleVersion.active.is_(True)))
            return result.scalar_one_or_none()

    async def save_batch_job(self, batch_job: BatchJob) -> BatchJob:
        """Save a batch job."""
        async with self.session_maker() as session:
            session.add(batch_job)
            await session.commit()
            await session.refresh(batch_job)
            return batch_job

    async def get_batch_job(self, batch_id: str) -> BatchJob | None:
        """Get a batch job by ID."""
        async with self.session_maker() as session:
            result = await session.execute(select(BatchJob).where(BatchJob.id == batch_id))
            return result.scalar_one_or_none()

    async def update_batch_job(self, batch_job: BatchJob) -> BatchJob:
        """Update a batch job."""
        async with self.session_maker() as session:
            await session.merge(batch_job)
            await session.commit()
            await session.refresh(batch_job)
            return batch_job

    @staticmethod
    def compute_xml_hash(xml_content: str) -> str:
        """Compute SHA256 hash of XML content."""
        return hashlib.sha256(xml_content.encode("utf-8")).hexdigest()


# Dependency injection function
def get_repository() -> Repository:
    """Dependency to get repository instance."""
    from notacerta.main import app_state

    assert app_state.repository is not None
    return app_state.repository


def get_schema_validator() -> "SchemaValidator":
    """Dependency to get schema validator instance."""
    from notacerta.main import app_state

    # Initialize lazily
    if not hasattr(app_state, "_schema_validator") or app_state._schema_validator is None:
        from notacerta.validators.schema_validator import SchemaValidator
        from notacerta.config import settings

        app_state._schema_validator = SchemaValidator(str(settings.schema_path))
    return app_state._schema_validator


def get_rule_engine() -> "RuleEngine":
    """Dependency to get rule engine instance."""
    from notacerta.main import app_state

    if not hasattr(app_state, "_rule_engine") or app_state._rule_engine is None:
        from notacerta.rules.engine import RuleEngine

        app_state._rule_engine = RuleEngine(rule_version="1.60")
    return app_state._rule_engine


def get_report_generator() -> "ReportGenerator":
    """Dependency to get report generator instance."""
    from notacerta.main import app_state

    if not hasattr(app_state, "_report_generator") or app_state._report_generator is None:
        from notacerta.report.generator import ReportGenerator

        app_state._report_generator = ReportGenerator()
    return app_state._report_generator
