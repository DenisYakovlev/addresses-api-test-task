from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr

AddressResidentialIndicator = Literal["unknown", "yes", "no"]


class AddressBase(BaseModel):
    name: str
    phone: str
    email: Optional[EmailStr] = None
    company_name: Optional[str] = None

    address_line1: str
    address_line2: Optional[str] = None
    address_line3: Optional[str] = None
    city_locality: str
    state_province: str
    postal_code: str
    country_code: str

    address_residential_indicator: AddressResidentialIndicator = "unknown"


class AddressRead(AddressBase):
    created_at: datetime


class AddressCreate(AddressBase):
    model_config = ConfigDict(extra="forbid")


class AddressCreateInternal(AddressCreate):
    pass


class AddressUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    company_name: Optional[str] = None

    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    address_line3: Optional[str] = None
    city_locality: Optional[str] = None
    state_province: Optional[str] = None
    postal_code: Optional[str] = None
    country_code: Optional[str] = None

    address_residential_indicator: Optional[AddressResidentialIndicator] = None


class AddressUpdateInternal(AddressUpdate):
    pass


class AddressDelete(BaseModel):
    model_config = ConfigDict(extra="forbid")


class AddressCategorized(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = None
    phone: str | None = None
    email: str | None = None
    company_name: str | None = None

    address_line1: str | None = None
    address_line2: str | None = None
    address_line3: str | None = None

    city_locality: str | None = None
    state_province: str | None = None
    postal_code: str | None = None
    country_code: str | None = None

    address_residential_indicator: AddressResidentialIndicator = "unknown"


class AddressRecognizeBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    text: str
    address: AddressCategorized | None = None


class AddressRecognizeEntitySchema(BaseModel):
    text: str
    label: str
    start_index: int
    end_index: int

class AddressRecognizeResponse(BaseModel):
    address: AddressRead
    entities: list[AddressRecognizeEntitySchema]
