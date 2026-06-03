from math import ceil
from typing import Union
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field

from webapp.services.token_service import TokenService

router = APIRouter()
TOTAL_ITEMS = 100


class Body(BaseModel):
    length: Union[int, None] = 20


class PaginationQuery(BaseModel):
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=100)


class PaginationMetadata(BaseModel):
    total: int
    page: int
    page_size: int
    total_pages: int


class PaginatedResponse(BaseModel):
    items: list[str]
    metadata: PaginationMetadata


def get_token_service() -> TokenService:
    return TokenService()


def get_pagination_query(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
) -> PaginationQuery:
    return PaginationQuery(page=page, page_size=page_size)


@router.get('/ping')
def ping():
    return {'status': 'ok'}


@router.post('/generate', response_model=PaginatedResponse)
def generate(
    body: Body,
    pagination: PaginationQuery = Depends(get_pagination_query),
    service: TokenService = Depends(get_token_service),
):
    """
    Generate a pseudo-random token ID of twenty characters by default. Example POST request body:

    {
        "length": 20
    }
    """
    total_pages = ceil(TOTAL_ITEMS / pagination.page_size)
    if pagination.page > total_pages:
        raise HTTPException(
            status_code=422,
            detail=f'page must be less than or equal to {total_pages}',
        )

    start_index = (pagination.page - 1) * pagination.page_size
    end_index = min(start_index + pagination.page_size, TOTAL_ITEMS)
    item_count = end_index - start_index

    items = [service.generate(body.length) for _ in range(item_count)]

    return PaginatedResponse(
        items=items,
        metadata=PaginationMetadata(
            total=TOTAL_ITEMS,
            page=pagination.page,
            page_size=pagination.page_size,
            total_pages=total_pages,
        ),
    )
