# addresses-api-test-task

The boilterplate project setup: https://github.com/benavlabs/FastAPI-boilerplate

Run with docker compose:
```
docker compose up
```

## Test task notes
### Setup
* Added spaCy setup to both the application startup flow and the Dockerfile
* Added migrations and a run_migrations service to the Docker Compose configuration
* Added 2 mock address files (small and large, with ~6k and 270k+ records), along with a seed_database service and script

### Addresses
Implemented the address recognition flow based on: https://shipengine.github.io/shipengine-openapi/#tag/addresses
And CRUD endpoints, following the boilerplate setup examples.

Personal data (phone number, name, email) in the address entity is generated using Faker, but you can test the recognition with:
```
{
  "text": "141 9 W 73RD ST in NEW YORK."
}
```

or

```
{
  "text": "868 ISABELLA ST # 0 in HOUSTON."
}
```