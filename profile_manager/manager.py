
from database import db


def add_information(category, field, value, data_type="text",
                    information_type="fact"):

    category = category.strip().lower()
    field = field.strip().lower()
    value = str(value).strip()

    if not category or not field or not value:
        raise ValueError("Category, field and value cannot be empty.")

    if information_type not in ("fact", "preference"):
        raise ValueError("Information type must be fact or preference.")

    db.add_profile_data(
        category,
        field,
        value,
        data_type,
        information_type
    )


def get_information(category, field):
    return db.get_profile_data(category, field)


def update_information(category, field, value):

    if not str(value).strip():
        raise ValueError("Value cannot be empty.")

    return db.update_profile_data(category, field, value)


def delete_information(category, field):
    return db.delete_profile_data(category, field)


def get_complete_profile():
    return db.get_all_profile_data()


def get_profile_category(category):
    return db.get_category_data(category)


def search_profile(keyword):

    keyword = keyword.strip().lower()

    if not keyword:
        return []

    profile = db.get_all_profile_data()

    results = []

    for entry in profile:

        # Database row:
        # id, category, field, value, data_type,
        # information_type, created_at, updated_at

        category = str(entry[1]).lower()
        field = str(entry[2]).lower()
        value = str(entry[3]).lower()

        if (keyword in category or
                keyword in field or
                keyword in value):

            results.append(entry)

    return results
