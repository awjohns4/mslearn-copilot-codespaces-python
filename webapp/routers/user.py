from __future__ import annotations
from uuid import UUID
from typing import List
from fastapi import APIRouter, Depends
from starlette.status import HTTP_204_NO_CONTENT

from webapp.models.user import UserCreate, UserUpdate, UserResponse
from webapp.services.user_service import UserService, get_user_service

router = APIRouter(prefix="/users", tags=["users"])


@router.get('', response_model=List[UserResponse])
def list_users(service: UserService = Depends(get_user_service)):
    return service.list()


@router.post('', response_model=UserResponse, status_code=201)
def create_user(data: UserCreate, service: UserService = Depends(get_user_service)):
    return service.create(data)


@router.get('/{user_id}', response_model=UserResponse)
def get_user(user_id: UUID, service: UserService = Depends(get_user_service)):
    return service.get(user_id)


@router.put('/{user_id}', response_model=UserResponse)
def update_user(user_id: UUID, data: UserUpdate, service: UserService = Depends(get_user_service)):
    return service.update(user_id, data)


@router.delete('/{user_id}', status_code=HTTP_204_NO_CONTENT)
def delete_user(user_id: UUID, service: UserService = Depends(get_user_service)):
    service.delete(user_id)
