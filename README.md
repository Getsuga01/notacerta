# NotaCerta NF-e Validator

FastAPI service to validate NF-e XML against official schemas and Nota Técnica 2025.002 rules for IBS/CBS, producing Portuguese reports.

## Features

- **Schema Validation**: Validates NF-e XML against official NF-e v4.00 XSD schema
- **Business Rules**: Implements Nota Técnica 2025.002 v1.60 rules for IBS/CBS
- **CNPJ Alphanumeric**: Supports new CNPJ format with letters in positions 9-12 (since Jul 2026)
- **Portuguese Reports**: Human-readable validation reports in Portuguese
- **Batch Processing**: Async batch validation with Redis/RQ queue and webhook callbacks
- **Idempotency**: Same XML submitted twice returns same report ID
- **Rule Versioning**: Selectable rule versions via header
- **Observability**: OpenTelemetry traces, Prometheus metrics, Jaeger integration

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Client    │────▶│  FastAPI    │────▶│  PostgreSQL │
└─────────────┘     │   App       │     └─────────────┘
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              ▼            ▼            ▼
         ┌─────────┐ ┌──────────┐ ┌──────────┐
         │  Redis  │ │  MinIO   │ │ Jaeger   │
         │  (RQ)   │ │  (XML)   │ │ (Traces) │
         └─────────┘ └──────────┘ └──────────┘
```

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)

### Using Docker Compose

```bash
# Start all services
docker compose up -d

# Check health
curl http://localhost:8000/health

# View logs
docker compose logs -f app
```

### Local Development

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows

# Install dependencies
pip install -e ".[dev]"

# Start dependencies only
docker compose up -d postgres redis minio

# Run migrations (when implemented)
alembic upgrade head

# Run app
uvicorn notacerta.main:app --reload
```

## API Endpoints

### Single Validation

```bash
POST /validate
Content-Type: application/json

{
  "xml": "<nfe>...</nfe>",
  "rule_version": "1.60"
}
```

Response:
```json
{
  "report_id": "uuid",
  "overall_status": "valid",
  "summary": {
    "total_rules": 15,
    "passed": 15,
    "failed": 0,
    "errors": 0,
    "warnings": 0
  },
  "details": [
    {
      "rule_id": "IBS_001",
      "passed": true,
      "message": "Campo vIBS presente e correto",
      "severity": "info",
      "xpath": "//det/prod/imposto/IBS/vIBS"
    }
  ]
}
```

### Batch Validation

```bash
POST /validate/batch
Content-Type: application/json

{
  "xmls": ["<nfe>...</nfe>", "<nfe>...</nfe>"],
  "rule_version": "1.60",
  "webhook_url": "https://example.com/webhook"
}
```

Response:
```json
{
  "batch_id": "uuid",
  "status_url": "/batch/{batch_id}"
}
```

### Get Batch Status

```bash
GET /batch/{batch_id}
```

### Get Rule Versions

```bash
GET /rules/versions
```

## Rule Versions

| Version | NT Version | Description |
|---------|------------|-------------|
| 1.60    | 2025.002 v1.60 | Current (Dec 2026) - IBS/CBS mandatory for regular regime |

## Key Rules (NT 2025.002 v1.60)

### IBS/CBS Rules
- `IBS_001`: `vIBS` field present
- `IBS_002`: `vIBS = vBC_IBS * pIBS / 100`
- `CBS_001`: `vCBS` field present
- `CBS_002`: `vCBS = vBC_CBS * pCBS / 100`

### Totals Rules
- `TOTAL_001`: `vNF = vProd + vFrete + vSeg + vDesc + vOutro - vDescSubtot`
- `TOTAL_002`: Item `vProd = qCom * vUnCom`

### CNPJ Rules
- `CNPJ_001`: Emit/emit fields accept alphanumeric (letters in pos 9-12)
- `CNPJ_002`: Check digits valid for both formats

## Configuration

Environment variables (see `.env.example`):

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | postgresql+asyncpg://... | PostgreSQL connection string |
| `REDIS_URL` | redis://localhost:6379/0 | Redis connection string |
| `MINIO_ENDPOINT` | localhost:9000 | MinIO endpoint |
| `SCHEMA_PATH` | schemas/nfe_v4.00.xsd | Path to XSD schema |
| `DEFAULT_RULE_VERSION` | 1.60 | Default NT version |

## Testing

```bash
# Run all tests
pytest -v

# Run with coverage
pytest --cov=notacerta --cov-report=html

# Run specific test
pytest tests/test_health.py -v
```

## Observability

- **Metrics**: `GET /metrics` (Prometheus format)
- **Traces**: Jaeger UI at `http://localhost:16686`
- **Dashboards**: Grafana at `http://localhost:3000` (admin/admin)

### Key Metrics

- `validation_total` - Total validations by status
- `validation_duration_seconds` - Validation latency histogram
- `rule_failures_total` - Rule failures by rule_id

## Development

### Code Quality

```bash
# Lint
ruff check .

# Format
ruff format .

# Type check
mypy src/notacerta
```

### Adding New Rules

1. Create rule function in `notacerta/rules/` with `@rule` decorator
2. Add valid/invalid fixtures in `tests/fixtures/`
3. Add parametrized test in `tests/test_rules_engine.py`

## Limitations

- Only synthetic NF-e XML for testing (no real certificates/PII)
- NF-e v4.00 schema only (not v3.10 or earlier)
- NT 2025.002 v1.60 rules only (future versions require updates)
- Simples Nacional IBS/CBS mandatory from Mar 2027 (not yet enforced)

## License

MIT License - see LICENSE file for details.
