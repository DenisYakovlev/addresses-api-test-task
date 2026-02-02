from spacy.language import Language

from ..exceptions.nlp_exceptions import NLPModelNotLoadedException

nlp_model: Language | None = None


def get_nlp() -> Language:
    if nlp_model is None:
        raise NLPModelNotLoadedException()

    return nlp_model


class AddressProcessor:
    def __init__(self, entities):
        self.entities = entities

    def categorize(self):
        address = {
            "name": None,
            "phone": None,
            "city_locality": None,
            "state_province": None,
            "postal_code": None,
            "country_code": None,
            "address_line1": None,
            "address_line2": None,
            "address_line3": None,
            "email": None,
            "company_name": None,
        }

        people = []
        orgs = []
        cities = []
        numbers = []
        places = []

        zip5 = None
        plus4 = None
        two_letter = []

        for ent in self.entities:
            label = ent.label_
            text = ent.text.strip()
            upper = text.upper()

            if label == "PERSON":
                people.append(text)
            elif label == "ORG":
                orgs.append(text)
            elif label == "GPE":
                cities.append(text)
            elif label == "CARDINAL":
                numbers.append(text)
            elif label in {"LOC", "FAC"}:
                places.append(text)

            if len(text) == 5 and text.isdigit():
                zip5 = text
            elif len(text) == 4 and text.isdigit():
                plus4 = text
            elif len(text) == 2 and text.isalpha():
                two_letter.append(upper)

        if people:
            address["name"] = people[0]

        if orgs:
            address["company_name"] = orgs[0]

        if cities:
            address["city_locality"] = cities[0]

        if numbers and places:
            address["address_line1"] = f"{numbers[0]} {places[0]}"
        elif places:
            address["address_line1"] = places[0]

        # country/state: both are 2 letters
        if two_letter:
            if "US" in two_letter:
                address["country_code"] = "US"
                for code in two_letter:
                    if code != "US":
                        address["state_province"] = code
                        break
            else:
                address["state_province"] = two_letter[0]
                if len(two_letter) > 1:
                    address["country_code"] = two_letter[1]

        # postal_code is "{zip}-{plus4}"
        if zip5 and plus4:
            address["postal_code"] = f"{zip5}-{plus4}"
        elif zip5:
            address["postal_code"] = zip5

        return address
