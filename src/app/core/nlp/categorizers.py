from ...schemas.address import AddressCategorized


def categorize_address(doc) -> AddressCategorized:
    address = AddressCategorized(address_residential_indicator="unknown")

    people = []
    orgs = []
    cities = []
    numbers = []
    places = []
    two_letter = []

    zip5 = None
    plus4 = None

    for ent in doc.ents:
        label = ent.label_
        text = ent.text.strip()
        upper = text.upper()

        if label == "PERSON":
            people.append(text)
        elif label == "ORG" and not (len(text) == 2 and text.isalpha()):
            orgs.append(text)
        elif label == "GPE":
            cities.append(text)
        elif label == "CARDINAL":
            numbers.append(text)
        elif label in {"LOC", "FAC"}:
            places.append(text)

        if len(text) == 2 and text.isalpha():
            two_letter.append(upper)

    for tok in doc:
        t = tok.text.strip()
        if not t:
            continue

        if "-" in t and zip5 is None:
            left, right = t.split("-", 1)
            if len(left) == 5 and len(right) == 4:
                zip5, plus4 = left, right

        if address.phone is None and t.startswith("+") and t[1:].isdigit():
            address.phone = t

        if address.email is None and "@" in t:
            address.email = t.strip(".,;:")

        if len(t) == 2 and t.isalpha():
            two_letter.append(t.upper())

    if people:
        address.name = people[0]

    if orgs:
        address.company_name = orgs[0]

    if cities:
        address.city_locality = cities[0]

    if numbers and places:
        address.address_line1 = f"{numbers[0]} {places[0]}"
    elif places:
        address.address_line1 = places[0]

    if two_letter:
        if "US" in two_letter:
            address.country_code = "US"
            for code in two_letter:
                if code != "US":
                    address.state_province = code
                    break
        else:
            address.state_province = two_letter[0]
            if len(two_letter) > 1:
                address.country_code = two_letter[1]

    if zip5 and plus4:
        address.postal_code = f"{zip5}-{plus4}"

    return address
