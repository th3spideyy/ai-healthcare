from typing import Optional, Dict, Any, List
from sqlalchemy import select, or_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from backend.db.models.user import User, UserProfile, DoctorProfile
from backend.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Repository managing User accounts, clinical UserProfiles, and DoctorProfiles."""

    def __init__(self):
        super().__init__(User)

    async def get_by_email(self, session: AsyncSession, email: str) -> Optional[User]:
        result = await session.execute(
            select(User)
            .options(selectinload(User.profile), selectinload(User.doctor_profile))
            .where(User.email == email)
        )
        return result.scalars().first()

    async def get_by_email_or_username(self, session: AsyncSession, identifier: str) -> Optional[User]:
        clean = identifier.strip()
        result = await session.execute(
            select(User)
            .options(selectinload(User.profile), selectinload(User.doctor_profile))
            .where(or_(User.email == clean, User.username == clean))
        )
        return result.scalars().first()

    async def get_with_profile(self, session: AsyncSession, user_id: int) -> Optional[User]:
        result = await session.execute(
            select(User)
            .options(selectinload(User.profile), selectinload(User.doctor_profile))
            .where(User.id == user_id)
        )
        return result.scalars().first()

    async def list_doctors(
        self,
        session: AsyncSession,
        specialization: Optional[str] = None,
        search: Optional[str] = None
    ) -> List[DoctorProfile]:
        query = (
            select(DoctorProfile)
            .options(selectinload(DoctorProfile.user))
            .order_by(DoctorProfile.full_name.asc())
        )
        if specialization and specialization != "All":
            query = query.where(DoctorProfile.specialization.ilike(f"%{specialization}%"))
        if search and search.strip():
            term = f"%{search.strip()}%"
            query = query.where(
                or_(
                    DoctorProfile.full_name.ilike(term),
                    DoctorProfile.specialization.ilike(term),
                    DoctorProfile.clinic_name.ilike(term),
                    DoctorProfile.city.ilike(term),
                )
            )
        result = await session.execute(query)
        return list(result.scalars().all())

    async def get_doctor_by_user_id(self, session: AsyncSession, user_id: int) -> Optional[DoctorProfile]:
        result = await session.execute(
            select(DoctorProfile).where(DoctorProfile.user_id == user_id)
        )
        return result.scalars().first()

    async def create_user_with_profile(
        self,
        session: AsyncSession,
        email: str,
        password_hash: str,
        full_name: str,
        role: str = "ROLE_USER",
        **profile_kwargs: Any
    ) -> User:
        user = User(
            email=email,
            password_hash=password_hash,
            role=role,
            is_active=True,
        )
        profile = UserProfile(
            full_name=full_name,
            **profile_kwargs
        )
        user.profile = profile
        session.add(user)
        await session.flush()
        return user

    async def get_profile(self, session: AsyncSession, user_id: int) -> Optional[UserProfile]:
        result = await session.execute(
            select(UserProfile).where(UserProfile.user_id == user_id)
        )
        return result.scalars().first()

    async def update_profile(
        self, session: AsyncSession, user_id: int, **update_fields: Any
    ) -> Optional[UserProfile]:
        profile = await self.get_profile(session, user_id)
        if not profile:
            return None
        for field, value in update_fields.items():
            if hasattr(profile, field) and value is not None:
                setattr(profile, field, value)
        session.add(profile)
        await session.flush()
        await session.refresh(profile)
        return profile

    async def delete_user_and_all_data(self, session: AsyncSession, user_id: int) -> bool:
        """Enforces DPDP Act 2023 permanent right to erasure."""
        user = await self.get(session, user_id)
        if not user:
            return False
        # Cascading deletes will remove profile, reports, messages, meds, appts
        await session.delete(user)
        await session.flush()
        return True


user_repo = UserRepository()
