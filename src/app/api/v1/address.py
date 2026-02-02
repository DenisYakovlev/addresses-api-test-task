from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request, status
from fastcrud import PaginatedListResponse, compute_offset, paginated_response
from spacy import Language
from sqlalchemy import exists, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.db.database import async_get_db
from ...core.exceptions.http_exceptions import NotFoundException
from ...core.nlp import get_nlp
from ...core.nlp.categorizers import categorize_address
from ...crud.crud_address import crud_address
from ...models.address import Address
from ...schemas.address import (
    AddressCategorized,
    AddressCreate,
    AddressCreateInternal,
    AddressRead,
    AddressRecognizeBody,
    AddressRecognizeResponse,
    AddressUpdate,
)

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


@router.put("/addresses/recognize", response_model=AddressRecognizeResponse)
async def recongnize_addresses(
    values: AddressRecognizeBody,
    db: Annotated[AsyncSession, Depends(async_get_db)],
    nlp_model: Annotated[Language, Depends(get_nlp)],
):
    """
    Recognize adress by text & known address fields.
    Check: https://shipengine.github.io/shipengine-openapi/#tag/addresses
    """

    # get the categorized entities from text
    doc = nlp_model(values.text)
    categorized: AddressCategorized = categorize_address(doc)

    # check already know fields and add them to a values object from the nlp model
    if values.address:
        for field, value in values.address.model_dump(exclude_none=True).items():
            setattr(categorized, field, value)

    address_candidates: list[str] = []
    for chunk in doc.noun_chunks:
        t = chunk.text.strip().strip(".,")
        if len(t.split()) >= 2:
            address_candidates.append(t)

    # strong identifiers (phone/email/etc) -> AND filters (validated with EXISTS)
    exact_filters: list[tuple[str, Any]] = []

    # weak fields (name/company/address/city) -> OR filters
    soft_filters: list[Any] = []

    # strong filters
    if categorized.phone:
        exact_filters.append(("phone", Address.phone == categorized.phone))

    if categorized.email:
        exact_filters.append(("email", Address.email == categorized.email))

    if categorized.country_code:
        exact_filters.append(("country_code", Address.country_code == categorized.country_code))

    if categorized.state_province and len(categorized.state_province) == 2:
        exact_filters.append(("state_province", Address.state_province == categorized.state_province))

    if categorized.postal_code and "-" in categorized.postal_code:
        exact_filters.append(("postal_code", Address.postal_code == categorized.postal_code))

    # check if exact filters exist in db
    valid_exact: list[Any] = []
    if exact_filters:
        exists_cols = [exists(select(1).select_from(Address).where(cond)).label(name) for name, cond in exact_filters]
        exist_stmt = select(*exists_cols)
        result = await db.execute(exist_stmt)

        row = result.one()
        for (_, cond), ok in zip(exact_filters, row):
            if ok:
                valid_exact.append(cond)

    # weak filters
    if categorized.name:
        soft_filters.append(Address.name.ilike(f"%{categorized.name}%"))

    if categorized.company_name:
        soft_filters.append(Address.company_name.ilike(f"%{categorized.company_name}%"))

    if categorized.city_locality:
        soft_filters.append(Address.city_locality.ilike(f"%{categorized.city_locality}%"))

    if categorized.address_line1:
        soft_filters.append(Address.address_line1.ilike(f"%{categorized.address_line1}%"))
    else:
        for cand in address_candidates:
            soft_filters.append(Address.address_line1.ilike(f"%{cand}%"))

    stmt = select(Address).where(*valid_exact)

    if soft_filters:
        stmt = stmt.where(or_(*soft_filters))

    result = await db.execute(stmt.limit(1))
    address = result.scalars().first()

    entities = [
        {
            "text": ent.text,
            "label": ent.label_,
            "start_index": ent.start_char,
            "end_index": ent.end_char,
        }
        for ent in doc.ents
    ]

    return {"address": address, "entities": entities}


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
