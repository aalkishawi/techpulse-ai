"""
Database seed script.
Creates a default tenant, admin user, and sample sources for development.
Run: python -m scripts.seed
"""
import asyncio
import uuid

from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import async_session_factory, engine, init_db_extensions
from app.core.security import hash_password
from app.models import *  # noqa - register all models
from app.models.base import Base


async def seed():
    settings = get_settings()

    # Create extensions and tables
    await init_db_extensions()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as db:
        # Check if already seeded
        existing = await db.execute(select(Tenant).where(Tenant.slug == "fortress-netguard"))
        if existing.scalar_one_or_none():
            print("Database already seeded. Skipping.")
            return

        # Create default tenant
        tenant = Tenant(
            id=uuid.uuid4(),
            name="Fortress NetGuard",
            slug="fortress-netguard",
            domain="fortressnetguard.com",
            plan="business",
            is_active=True,
            settings={
                "auto_alert": True,
                "auto_generate": True,
                "auto_publish": False,
                "alert_threshold": 60,
                "default_tone": "professional_corporate",
                "default_outputs": ["blog", "linkedin", "executive_summary"],
            },
        )
        db.add(tenant)

        # Create admin user
        admin = User(
            id=uuid.uuid4(),
            tenant_id=tenant.id,
            email="admin@fortressnetguard.com",
            hashed_password=hash_password("admin123"),
            full_name="Admin User",
            role=UserRole.OWNER,
            is_active=True,
        )
        db.add(admin)

        # Create default brand profile
        brand = BrandProfile(
            id=uuid.uuid4(),
            tenant_id=tenant.id,
            name="Fortress NetGuard Default",
            voice_style="professional_corporate",
            narration_gender=NarrationGender.MALE,
            is_default=True,
            colors={"primary": "#0A1628", "accent": "#3B82F6"},
            tone_presets={
                "blog": "professional_corporate",
                "linkedin": "linkedin_professional",
                "video": "youtube_engaging",
                "executive": "consultant_briefing",
            },
            custom_instructions="Represent Fortress NetGuard as a trusted technology advisory firm. Be authoritative but accessible.",
        )
        db.add(brand)

        # Create sample sources
        sample_sources = [
            Source(tenant_id=tenant.id, name="ArXiv AI", source_type=SourceType.RSS,
                   url="https://rss.arxiv.org/rss/cs.AI", is_active=True, fetch_interval_minutes=60),
            Source(tenant_id=tenant.id, name="Hacker News Best", source_type=SourceType.RSS,
                   url="https://hnrss.org/best", is_active=True, fetch_interval_minutes=30),
            Source(tenant_id=tenant.id, name="TechCrunch", source_type=SourceType.RSS,
                   url="https://techcrunch.com/feed/", is_active=True, fetch_interval_minutes=30),
            Source(tenant_id=tenant.id, name="The Hacker News Security", source_type=SourceType.RSS,
                   url="https://feeds.feedburner.com/TheHackersNews", is_active=True, fetch_interval_minutes=60),
            Source(tenant_id=tenant.id, name="MIT Tech Review", source_type=SourceType.RSS,
                   url="https://www.technologyreview.com/feed/", is_active=True, fetch_interval_minutes=60),
        ]
        for s in sample_sources:
            db.add(s)

        # Create sample watchlists
        watchlists = [
            Watchlist(tenant_id=tenant.id, name="AI & Machine Learning",
                      topics=["artificial intelligence", "machine learning", "deep learning", "LLM", "neural network"],
                      keywords=["GPT", "Claude", "transformer", "diffusion", "AGI", "foundation model"],
                      priority=WatchlistPriority.HIGH, is_active=True),
            Watchlist(tenant_id=tenant.id, name="Cybersecurity",
                      topics=["cybersecurity", "information security", "network security"],
                      keywords=["zero-day", "vulnerability", "ransomware", "threat", "breach", "CVE"],
                      priority=WatchlistPriority.HIGH, is_active=True),
            Watchlist(tenant_id=tenant.id, name="Robotics & Drones",
                      topics=["robotics", "drones", "humanoid", "autonomous"],
                      keywords=["Boston Dynamics", "Figure", "Tesla Bot", "UAV", "autonomous vehicle"],
                      priority=WatchlistPriority.MEDIUM, is_active=True),
            Watchlist(tenant_id=tenant.id, name="Quantum Computing",
                      topics=["quantum computing", "quantum mechanics"],
                      keywords=["qubit", "quantum supremacy", "quantum advantage", "error correction"],
                      priority=WatchlistPriority.MEDIUM, is_active=True),
        ]
        for w in watchlists:
            db.add(w)

        await db.commit()
        print(f"Seeded successfully!")
        print(f"  Tenant: {tenant.name} ({tenant.slug})")
        print(f"  Admin:  {admin.email} / admin123")
        print(f"  Sources: {len(sample_sources)}")
        print(f"  Watchlists: {len(watchlists)}")
        print(f"  Brand Profile: {brand.name}")


if __name__ == "__main__":
    asyncio.run(seed())
