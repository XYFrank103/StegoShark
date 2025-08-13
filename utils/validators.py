def all_fields_filled(*fields: str) -> bool:
    return all(field.strip() != '' for field in fields)

def passwords_match(pwd1: str, pwd2: str) -> bool:
    return pwd1 == pwd2
