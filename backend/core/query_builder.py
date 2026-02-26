from sqlalchemy.orm import Query
from sqlalchemy import or_


def apply_search(
    query: Query,
    keyword: str | None,
    fields: list,
):
    if not keyword:
        return query

    conditions = [
        field.ilike(f"%{keyword}%")
        for field in fields
    ]
    return query.filter(or_(*conditions))


def apply_sort(
    query: Query,
    model,
    sort_by: str | None,
    sort_order: str,
):
    if not sort_by:
        return query

    column = getattr(model, sort_by, None)
    if not column:
        return query

    if sort_order == "asc":
        return query.order_by(column.asc())
    return query.order_by(column.desc())


def apply_pagination(
    query: Query,
    page: int,
    page_size: int,
):
    offset = (page - 1) * page_size
    return query.offset(offset).limit(page_size)

def apply_equals(query, model, field_name: str, value):
    if value is None:
        return query

    column = getattr(model, field_name, None)
    if not column:
        return query

    return query.filter(column == value)