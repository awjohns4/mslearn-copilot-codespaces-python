from __future__ import annotations
from uuid import UUID, uuid4
from typing import List
from fastapi import HTTPException

from webapp.models.user import UserCreate, UserUpdate, UserResponse


class UserService:
    def __init__(self):
        self._store: dict[UUID, UserResponse] = {}

    def create(self, data: UserCreate) -> UserResponse:
        user = UserResponse(id=uuid4(), username=data.username, email=data.email)
        self._store[user.id] = user
        return user

    def get(self, user_id: UUID) -> UserResponse:
        user = self._store.get(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user

    def list(self) -> List[UserResponse]:
        return list(self._store.values())

    def update(self, user_id: UUID, data: UserUpdate) -> UserResponse:
        user = self.get(user_id)
        updated = user.model_copy(update=data.model_dump(exclude_none=True))
        self._store[user_id] = updated
        return updated

    def delete(self, user_id: UUID) -> None:
        self.get(user_id)
        del self._store[user_id]


user_service = UserService()


def get_user_service() -> UserService:
    return user_service
