from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request, status
from fastcrud import PaginatedListResponse, compute_offset, paginated_response
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.db.database import async_get_db
from ...core.exceptions.http_exceptions import NotFoundException
from ...crud.crud_address import crud_address
from ...schemas.address import AddressCreate, AddressCreateInternal, AddressRead, AddressUpdate

router = APIRouter(tags=["addresses"])


@router.post("/address", response_model=AddressRead, status_code=status.HTTP_201_CREATED)
async def write_address(
    request: Request,
    address: AddressCreate,
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> dict[str, Any]:
    address_internal_dict = address.model_dump()

    address_internal = AddressCreateInternal(**address_internal_dict)
    created_address = await crud_address.create(
        db=db,
        object=address_internal,
        schema_to_select=AddressRead,
    )

    if created_address is None:
        raise NotFoundException("Failed to create address")

    return created_address


@router.get("/addresses", response_model=PaginatedListResponse[AddressRead])
async def read_addresses(
    request: Request,
    db: Annotated[AsyncSession, Depends(async_get_db)],
    page: int = 1,
    items_per_page: int = 10,
) -> dict[str, Any]:
    addresses_data = await crud_address.get_multi(
        db=db,
        offset=compute_offset(page, items_per_page),
        limit=items_per_page,
    )

    response: dict[str, Any] = paginated_response(
        crud_data=addresses_data,
        page=page,
        items_per_page=items_per_page,
    )
    return response


@router.get("/address/{address_id}", response_model=AddressRead)
async def read_address(
    address_id: int,
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> dict[str, Any]:
    db_address = await crud_address.get(
        db=db,
        id=address_id,
        schema_to_select=AddressRead,
    )

    if db_address is None:
        raise NotFoundException("Address not found")

    return db_address


@router.patch("/address/{address_id}")
async def patch_address(
    address_id: int,
    values: AddressUpdate,
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> dict[str, str]:
    db_address = await crud_address.get(db=db, id=address_id)
    if db_address is None:
        raise NotFoundException("Address not found")

    await crud_address.update(
        db=db,
        id=address_id,
        object=values.model_dump(exclude_unset=True),
    )

    return {"message": "Address updated"}


@router.delete("/address/{address_id}", status_code=status.HTTP_204_NO_CONTENT)
async def erase_address(
    address_id: int,
    db: Annotated[AsyncSession, Depends(async_get_db)],
) -> None:
    db_address = await crud_address.get(db=db, id=address_id)
    if db_address is None:
        raise NotFoundException("Address not found")

    await crud_address.delete(db=db, id=address_id)
