from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column

from identity.core.db import Base

class Role(StrEnum):
    USER='user'
    ADMIN='admin'
    SUPER_ADMIN='super admin'

class User(Base):
    __tablename__='users'

    id:Mapped[UUID]=mapped_column(primary_key=True, default=uuid4)
    email:Mapped[str]=mapped_column(String(254), unique=True)
    hashed_password:Mapped[str]=mapped_column(String(255))
    # stored as text ('user', not 'USER'), so adding a role needs no database change
    role:Mapped[Role]=mapped_column(
        Enum(Role, native_enum=False, length=20, values_callable=lambda roles:[role.value for role in roles]),
        server_default=Role.USER.value
    )
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at:Mapped[datetime]=mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    deleted_at:Mapped[datetime|None]=mapped_column(DateTime(timezone=True)) # NULL: active account
