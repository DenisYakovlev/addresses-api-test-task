import asyncio
import csv
import logging
import sys

from faker import Faker
from sqlalchemy import delete

from ..app.core.config import settings
from ..app.core.db.database import local_session
from ..app.core.exceptions.mocks_exceptions import MissingMocksFileException
from ..app.crud.crud_address import crud_address
from ..app.models.address import Address
from ..app.schemas.address import AddressCreateInternal

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

faker = Faker("en_US")


def row_to_schema(row: list) -> AddressCreateInternal:
    zipcode, number, street, street2, city, state, plus4, country = row

    address = AddressCreateInternal(
        name=faker.name(),
        phone=faker.numerify("+1##########"),
        email=faker.email(),
        company_name=faker.company(),
        address_line1=f"{number} {street}",
        address_line2=street2,
        address_line3=None,
        city_locality=city,
        state_province=state,
        postal_code=f"{zipcode}-{plus4}",
        country_code=country,
        address_residential_indicator="unknown",
    )

    return address


async def main():
    if not settings.DATABASE_LOAD_MOCKS:
        logger.info("Skipping mocks load")
        sys.exit(0)

    if not settings.DATABASE_MOCKS_CSV_FILE:
        logger.error("Missing DATABASE_MOCKS_CSV_FILE")
        raise MissingMocksFileException()

    async with local_session() as session:
        if not settings.DATABASE_MOCKS_FORCE_LOAD:
            count = await crud_address.count(session)

            if count != 0:
                sys.exit(0)

        async with session.begin():
            if settings.DATABASE_MOCKS_FORCE_LOAD:
                logger.info("Deleting all rows from addresses table")
                await session.execute(delete(Address))

            logger.info("Loading addresses")
            with open(settings.DATABASE_MOCKS_CSV_FILE, newline="") as f:
                rows = csv.reader(f)
                next(rows, None)  # skip header

                raw_addresses = [row_to_schema(row) for row in rows]
                addresses = [Address(**a.model_dump()) for a in raw_addresses]

                session.add_all(addresses)

        logger.info("Finished loading mocks")


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
