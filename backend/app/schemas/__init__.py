"""Pydantic v2 schemas for request / response validation."""

from .alert import AlertListResponse, AlertMarkReadRequest, AlertResponse
from .analysis import AnalysisListResponse, AnalysisResponse
from .auth import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse
from .common import (
    APIResponse,
    IDResponse,
    MessageResponse,
    PaginatedResponse,
    PaginationParams,
    SortParams,
)
from .content import (
    ContentGenerateRequest,
    ContentListResponse,
    ContentOutputResponse,
    ContentOutputUpdate,
)
from .ingest import FileUploadResponse, IngestJobResponse, URLSubmitRequest
from .intelligence import (
    IntelligenceFilterParams,
    IntelligenceItemResponse,
    IntelligenceListResponse,
)
from .source import SourceCreate, SourceListResponse, SourceResponse, SourceUpdate
from .tenant import TenantCreate, TenantResponse, TenantUpdate
from .user import UserCreate, UserListResponse, UserResponse, UserUpdate
from .video import VideoPackageResponse, VideoRenderRequest
from .watchlist import WatchlistCreate, WatchlistResponse, WatchlistUpdate

__all__ = [
    # common
    "APIResponse",
    "IDResponse",
    "MessageResponse",
    "PaginatedResponse",
    "PaginationParams",
    "SortParams",
    # auth
    "LoginRequest",
    "RefreshRequest",
    "RegisterRequest",
    "TokenResponse",
    # user
    "UserCreate",
    "UserListResponse",
    "UserResponse",
    "UserUpdate",
    # tenant
    "TenantCreate",
    "TenantResponse",
    "TenantUpdate",
    # source
    "SourceCreate",
    "SourceListResponse",
    "SourceResponse",
    "SourceUpdate",
    # watchlist
    "WatchlistCreate",
    "WatchlistResponse",
    "WatchlistUpdate",
    # intelligence
    "IntelligenceFilterParams",
    "IntelligenceItemResponse",
    "IntelligenceListResponse",
    # analysis
    "AnalysisListResponse",
    "AnalysisResponse",
    # content
    "ContentGenerateRequest",
    "ContentListResponse",
    "ContentOutputResponse",
    "ContentOutputUpdate",
    # video
    "VideoPackageResponse",
    "VideoRenderRequest",
    # ingest
    "FileUploadResponse",
    "IngestJobResponse",
    "URLSubmitRequest",
    # alert
    "AlertListResponse",
    "AlertMarkReadRequest",
    "AlertResponse",
]
