"""
Base Repository and Tenant Context.
Enforces double-layer tenant isolation:
1. Application layer: Automatically filters and scopes by company_id.
2. Database layer: Sets PostgreSQL session variables (app.current_company_id, app.current_user_id) for RLS.
"""

import uuid
from dataclasses import dataclass
from typing import Any, Generic, Optional, Sequence, Type, TypeVar

from sqlalchemy import delete, select, text, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.base import Base

ModelT = TypeVar("ModelT", bound=Base)


@dataclass(frozen=True)
class TenantContext:
    """Carries active tenant and authenticated actor context."""

    company_id: uuid.UUID
    user_id: Optional[uuid.UUID] = None
    role: Optional[str] = None


class BaseRepository(Generic[ModelT]):
    """Tenant-scoped repository enforcing strict company_id scoping and RLS configuration."""

    def __init__(
        self, model: Type[ModelT], session: AsyncSession, tenant_ctx: TenantContext
    ) -> None:
        self.model = model
        self.session = session
        self.tenant_ctx = tenant_ctx

    async def apply_rls_context(self) -> None:
        """Sets PostgreSQL session variables for Row Level Security policies."""
        await self.session.execute(
            text("SELECT set_config('app.current_company_id', :cid, true)"),
            {"cid": str(self.tenant_ctx.company_id)},
        )
        if self.tenant_ctx.user_id is not None:
            await self.session.execute(
                text("SELECT set_config('app.current_user_id', :uid, true)"),
                {"uid": str(self.tenant_ctx.user_id)},
            )

    async def get_by_id(self, entity_id: uuid.UUID) -> Optional[ModelT]:
        await self.apply_rls_context()
        stmt = select(self.model).where(
            self.model.id == entity_id,  # type: ignore[attr-defined]
            self.model.company_id == self.tenant_ctx.company_id,  # type: ignore[attr-defined]
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def list_all(self, limit: int = 100, offset: int = 0) -> Sequence[ModelT]:
        await self.apply_rls_context()
        stmt = (
            select(self.model)
            .where(self.model.company_id == self.tenant_ctx.company_id)  # type: ignore[attr-defined]
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def create(self, **kwargs: Any) -> ModelT:
        await self.apply_rls_context()
        # Force company_id to tenant_ctx
        kwargs["company_id"] = self.tenant_ctx.company_id
        instance = self.model(**kwargs)
        self.session.add(instance)
        await self.session.flush()
        return instance

    async def update_by_id(self, entity_id: uuid.UUID, **kwargs: Any) -> Optional[ModelT]:
        await self.apply_rls_context()
        # Do not allow modifying company_id
        kwargs.pop("company_id", None)
        stmt = (
            update(self.model)
            .where(
                self.model.id == entity_id,  # type: ignore[attr-defined]
                self.model.company_id == self.tenant_ctx.company_id,  # type: ignore[attr-defined]
            )
            .values(**kwargs)
            .returning(self.model)
        )
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def delete_by_id(self, entity_id: uuid.UUID) -> bool:
        await self.apply_rls_context()
        stmt = delete(self.model).where(
            self.model.id == entity_id,  # type: ignore[attr-defined]
            self.model.company_id == self.tenant_ctx.company_id,  # type: ignore[attr-defined]
        )
        result = await self.session.execute(stmt)
        rowcount = getattr(result, "rowcount", None)
        return bool(rowcount and rowcount > 0)
