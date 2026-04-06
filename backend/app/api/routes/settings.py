"""Settings routes — brand profiles, user preferences."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db, get_tenant_id

router = APIRouter(prefix="/settings", tags=["Settings"])


# ---------------------------------------------------------------------------
# Brand Profiles
# ---------------------------------------------------------------------------

@router.get("/brand-profiles", summary="List brand profiles")
async def list_brand_profiles(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> list[dict]:
    """Return all brand-voice profiles for the current tenant."""
    # TODO: Replace with real BrandProfile model
    # from app.models.brand_profile import BrandProfile
    # result = await db.execute(
    #     select(BrandProfile).where(BrandProfile.tenant_id == tenant_id)
    # )
    # profiles = result.scalars().all()
    # return [BrandProfileResponse.model_validate(p) for p in profiles]

    return []


@router.put("/brand-profiles", summary="Create or update a brand profile")
async def upsert_brand_profile(
    body: dict,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
    tenant_id: uuid.UUID = Depends(get_tenant_id),
) -> dict:
    """Create or update a brand-voice profile.

    Brand profiles define tone, vocabulary, and formatting rules
    used during content generation.
    """
    # TODO: Implement with real BrandProfile model
    # from app.models.brand_profile import BrandProfile
    # profile_id = body.get("id")
    # if profile_id:
    #     result = await db.execute(
    #         select(BrandProfile).where(
    #             BrandProfile.id == profile_id,
    #             BrandProfile.tenant_id == tenant_id,
    #         )
    #     )
    #     profile = result.scalar_one_or_none()
    #     if profile is None:
    #         raise HTTPException(status_code=404, detail="Brand profile not found")
    #     for k, v in body.items():
    #         if k != "id":
    #             setattr(profile, k, v)
    # else:
    #     profile = BrandProfile(tenant_id=tenant_id, **body)
    #     db.add(profile)
    # await db.flush()
    # return BrandProfileResponse.model_validate(profile)

    return {"message": "Brand profile saved", "data": body}


# ---------------------------------------------------------------------------
# User Preferences
# ---------------------------------------------------------------------------

@router.get("/preferences", summary="Get user preferences")
async def get_preferences(
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    """Return the current user's preference settings."""
    # TODO: Replace with real UserPreferences model
    # from app.models.user_preferences import UserPreferences
    # result = await db.execute(
    #     select(UserPreferences).where(UserPreferences.user_id == current_user.id)
    # )
    # prefs = result.scalar_one_or_none()
    # if prefs is None:
    #     return UserPreferencesResponse(user_id=current_user.id)
    # return UserPreferencesResponse.model_validate(prefs)

    return {
        "user_id": str(current_user.id),
        "theme": "system",
        "email_notifications": True,
        "alert_frequency": "realtime",
        "default_content_tone": "professional",
        "language": "en",
    }


@router.put("/preferences", summary="Update user preferences")
async def update_preferences(
    body: dict,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
) -> dict:
    """Update the current user's preference settings."""
    # TODO: Implement with real UserPreferences model
    # from app.models.user_preferences import UserPreferences
    # result = await db.execute(
    #     select(UserPreferences).where(UserPreferences.user_id == current_user.id)
    # )
    # prefs = result.scalar_one_or_none()
    # if prefs is None:
    #     prefs = UserPreferences(user_id=current_user.id, **body)
    #     db.add(prefs)
    # else:
    #     for k, v in body.items():
    #         setattr(prefs, k, v)
    # await db.flush()
    # return UserPreferencesResponse.model_validate(prefs)

    return {"message": "Preferences updated", "data": body}
