"""FastAPI server exposing the subpopulation scoring pipeline as an HTTP service.

Implements ``POST /score`` per ``docs/subpopulation_api_spec.md``. Loads the
survey records and the household-to-tract shares once at startup and holds
them in process memory. Per-request work is ``service.score_one_subpopulation()``.

Caching:
  - Subpopulation result cache (disk). Key: 12-hex content hash of the subpopulation
    definition. One file per subpopulation (``response_<hash>.json``) holds
    the full response including inline tract_scores. Cache hits read
    this file and return verbatim.

Run with:
    cd data-pipeline
    uvicorn server:app --host 0.0.0.0 --port 8000 --log-level info
"""

from __future__ import annotations

import json
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Any, Dict, List, Optional, Union

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Discriminator,
    Field,
    Tag,
    field_validator,
    model_validator,
)
from pydantic_core import PydanticCustomError

from data_prep import HOUSING_VARS, PERSON_VARS
from paths import SUBPOPULATION_CACHE
from scoring import CODE_GROUPS
from service import (
    ServerState,
    canonical_subpopulation_hash,
    score_one_subpopulation,
)


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

# Known PUMS fields. The set is sourced from data_prep.PERSON_VARS +
# HOUSING_VARS plus derived SAME_SEX. Used for early validation so we
# can return a friendly error before running the pipeline.
KNOWN_FIELDS: set[str] = (
    set(PERSON_VARS) | set(HOUSING_VARS) | {"SAME_SEX"}
)

KNOWN_OPS: set[str] = {
    "eq",
    "in",
    "range",
    "gte",
    "lte",
    *CODE_GROUPS,
}


# ---------------------------------------------------------------------------
# Pydantic models (request/response schemas)
# ---------------------------------------------------------------------------


def _known_field(v: str) -> str:
    # PydanticCustomError sets the error's `type` field to "unknown_field"
    # so the spec error-code mapping in validation_exception_handler can
    # read it directly rather than parsing the message string.
    if v not in KNOWN_FIELDS:
        raise PydanticCustomError(
            "unknown_field",
            "Field '{field}' is not in the known PUMS fields list.",
            {"field": v},
        )
    return v


FieldName = Annotated[str, AfterValidator(_known_field)]


class _Test(BaseModel):
    """What a condition or an answer checks."""

    op: str
    value: Any

    @field_validator("op")
    @classmethod
    def _validate_op(cls, v: str) -> str:
        if v not in KNOWN_OPS:
            raise PydanticCustomError(
                "unknown_op",
                "Op '{op}' is not in the known operators list: {known}",
                {"op": v, "known": sorted(KNOWN_OPS)},
            )
        return v

    @model_validator(mode="after")
    def _validate_code_groups(self) -> _Test:
        groups = CODE_GROUPS.get(self.op)
        if groups is not None and not (
            isinstance(self.value, list) and all(v in list(groups) for v in self.value)
        ):
            raise PydanticCustomError(
                "bad_value_shape",
                "Op '{op}' takes a list drawn from: {known}",
                {"op": self.op, "known": sorted(groups)},
            )
        return self


class Condition(_Test):
    """Something a person must match to be eligible.
    See subpopulation_api_spec.md §2.4."""

    field: FieldName


class AnyOf(BaseModel):
    """Conditions of which a person must match at least one.
    See subpopulation_api_spec.md §2.4."""

    model_config = ConfigDict(extra="forbid")

    any: List[Condition] = Field(..., min_length=1)


def _requirement_kind(entry: Any) -> str:
    has_any = "any" in entry if isinstance(entry, dict) else isinstance(entry, AnyOf)
    return "AnyOf" if has_any else "Condition"


# Choosing by the `any` key, not by trial, gives one clear error for a bad entry.
Requirement = Annotated[
    Union[Annotated[Condition, Tag("Condition")], Annotated[AnyOf, Tag("AnyOf")]],
    Discriminator(_requirement_kind),
]


class Answer(_Test):
    """One answer to an optional trait, and the points it earns."""

    weight: float = Field(gt=0)


class Trait(BaseModel):
    """A question about one field. A person earns their best matching answer."""

    field: FieldName
    answers: List[Answer] = Field(..., min_length=1)


class SubpopulationRequest(BaseModel):
    """POST /score request body. See subpopulation_api_spec.md §2.2."""

    name: str
    vibe: str
    threshold: float = Field(default=0.5, gt=0, le=1)
    required: List[Requirement] = Field(..., min_length=1)
    optional: List[Trait] = []
    proxy_gap: Optional[str] = None

    @field_validator("optional")
    @classmethod
    def _one_trait_per_field(cls, traits: List[Trait]) -> List[Trait]:
        # Listed twice, a field would count points nobody can earn.
        fields = [trait.field for trait in traits]
        for field in fields:
            if fields.count(field) > 1:
                raise PydanticCustomError(
                    "repeated_field",
                    "Field '{field}' is listed more than once; put its answers together.",
                    {"field": field},
                )
        return traits


class SubpopulationStats(BaseModel):
    """Stats payload. See subpopulation_api_spec.md §3.3."""

    weighted_member_count: int
    weighted_gate_pass: int
    weighted_soft_total: int
    mean_fit_per_member: float
    concentration_index: float
    n_pumas_nonzero: int
    n_pumas_total: int


class SubpopulationResponse(BaseModel):
    """POST /score success response. See subpopulation_api_spec.md §3.1.

    ``tract_scores`` is the same nested ``{tract_geoid: {id: score}}``
    shape the batch pipeline writes, so the frontend's multi-subpopulation
    merge logic handles single-subpopulation responses verbatim.
    """

    id: str
    name: str
    tract_scores: Dict[str, Dict[str, float]]
    stats: SubpopulationStats


# ---------------------------------------------------------------------------
# Application lifecycle: load ServerState once at startup
# ---------------------------------------------------------------------------


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and hold the long-lived ServerState across requests.

    About half a minute once the downloads are cached. The first run can take
    several minutes because of them.
    """
    SUBPOPULATION_CACHE.mkdir(parents=True, exist_ok=True)
    print("[server] starting; loading ServerState...")
    app.state.server_state = ServerState.load()
    print("[server] ready")
    yield
    # No teardown needed; process exit releases memory.


app = FastAPI(
    title="Complex People Population Model API",
    description=(
        "Single-subpopulation scoring service. POST a subpopulation definition and "
        "receive tract-level scores plus the raw statistical diagnostics."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

# Permissive CORS for v1. Tighten in production deployment if the public
# frontend domain is fixed.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

SUBPOPULATION_CACHE.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _response_path(subpopulation_hash: str) -> Path:
    """Disk location of the cached response for a given content hash."""
    return SUBPOPULATION_CACHE / f"response_{subpopulation_hash}.json"


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@app.get("/health")
def health() -> dict:
    """Liveness check. Returns 200 once ServerState is loaded."""
    state = getattr(app.state, "server_state", None)
    if state is None:
        raise HTTPException(status_code=503, detail="server state not loaded")
    return {
        "status": "ok",
        "pums_records": len(state.pums_df),
    }


@app.post("/score", response_model=SubpopulationResponse)
def score(req: SubpopulationRequest, request: Request) -> SubpopulationResponse:
    """Score a single subpopulation end-to-end.

    Cache-aware: identical computational inputs (same content hash)
    return the cached response directly from disk. Server-side timing
    is logged for observability but not exposed in the response body.
    """
    t0 = time.time()
    state: ServerState = request.app.state.server_state

    subpopulation_def = req.model_dump()
    subpopulation_hash = canonical_subpopulation_hash(subpopulation_def)
    cache_file = _response_path(subpopulation_hash)

    # Cache hit: response file holds everything (id, name, tract_scores,
    # stats). Return verbatim.
    if cache_file.exists():
        prior = json.loads(cache_file.read_text())
        elapsed_ms = int((time.time() - t0) * 1000)
        print(f"[score] hit  {subpopulation_hash} ({req.name!r}): {elapsed_ms}ms")
        return SubpopulationResponse.model_validate(prior)

    # Cache miss: run the pipeline. The service computes the canonical
    # hash internally too, so the returned id must match the hash we
    # computed above. A mismatch would indicate the two
    # canonical_subpopulation_hash callers diverged, which is a programming bug
    # that should surface as a 500 rather than be silenced by `python -O`.
    print(f"[score] miss {subpopulation_hash} ({req.name!r}): running pipeline...")
    result = score_one_subpopulation(state, subpopulation_def)
    if result["id"] != subpopulation_hash:
        raise HTTPException(
            status_code=500,
            detail=(
                f"hash mismatch: server={subpopulation_hash} "
                f"service={result['id']} — canonical_subpopulation_hash "
                "diverged between server.py and service.py"
            ),
        )

    # Persist the full response to disk so future cache hits are O(1).
    # Shape matches SubpopulationResponse exactly so we can model_validate the
    # file contents on hit without any reshaping. Best-effort: if the
    # cache directory got removed (e.g. user did `rm -rf cache/subpopulations/`
    # to invalidate stale entries), we still serve the response and
    # accept that next request will recompute.
    try:
        cache_file.parent.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(json.dumps(result))
    except OSError as e:
        print(f"[score] warn: cache write failed ({type(e).__name__}: {e}); serving response without persisting")

    elapsed_ms = int((time.time() - t0) * 1000)
    print(
        f"[score] miss {subpopulation_hash} done: "
        f"{result['stats']['weighted_member_count']:,} members, "
        f"{elapsed_ms / 1000:.1f}s"
    )

    return SubpopulationResponse.model_validate(result)


# ---------------------------------------------------------------------------
# Custom validation error response (matches spec §4 body shape)
# ---------------------------------------------------------------------------


# Spec error codes that our custom validators raise via PydanticCustomError.
# These flow through unchanged because Pydantic preserves the `type` field
# we set in the validator. Codes for built-in Pydantic errors (length,
# range, etc.) are mapped in _classify_builtin_error_code below.
_SPEC_CUSTOM_CODES = {"unknown_field", "unknown_op", "bad_value_shape", "repeated_field"}


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Reshape Pydantic's default validation error to the spec body shape:
    {error, code, message, field_path}. Picks the first error if multiple
    fired.

    Custom validators raise PydanticCustomError with the spec error code
    as the error type, so for those we just pass the type through.
    Built-in Pydantic errors (e.g., too_short on a list) get mapped via
    _classify_builtin_error_code based on the field path and Pydantic
    error type.
    """
    errors = exc.errors()
    if not errors:
        return JSONResponse(
            status_code=422,
            content={
                "error": "validation_error",
                "code": "unknown",
                "message": "Validation failed.",
                "field_path": None,
            },
        )

    first = errors[0]
    field_path = _format_loc(first.get("loc", ()))
    err_type = first.get("type", "")
    msg = first.get("msg", "Validation failed.")

    if err_type in _SPEC_CUSTOM_CODES:
        code = err_type
    else:
        code = _classify_builtin_error_code(err_type, field_path)

    return JSONResponse(
        status_code=422,
        content={
            "error": "validation_error",
            "code": code,
            "message": msg,
            "field_path": field_path,
        },
    )


def _format_loc(loc: tuple) -> str | None:
    """Convert a Pydantic location tuple like (body, required, 0, field) into
    the dotted path "required[0].field" used in the spec error response."""
    parts: list[str] = []
    for p in loc:
        # Pydantic adds the kind of requirement, which is not part of the request.
        if p in {"body", "Condition", "AnyOf"}:
            continue
        if isinstance(p, int):
            if parts:
                parts[-1] = f"{parts[-1]}[{p}]"
            else:
                parts.append(f"[{p}]")
        else:
            parts.append(str(p))
    return ".".join(parts) if parts else None


def _classify_builtin_error_code(err_type: str, field_path: str | None) -> str:
    """Map Pydantic's built-in error types to spec error codes
    (subpopulation_api_spec.md §4). Used only when the failure did not come
    from one of our PydanticCustomError validators."""
    # Field-path-specific mappings first.
    if field_path == "threshold":
        return "bad_threshold"
    if field_path == "required" and err_type in {"too_short", "list_type", "missing"}:
        return "no_required_gate"
    # Otherwise fall back to a generic code; the message still tells the
    # caller what went wrong.
    return "validation_error"
