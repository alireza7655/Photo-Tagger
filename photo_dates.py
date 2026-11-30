"""Partial photo dates, retaining the user's calendar and actual precision."""
import calendar
import datetime
import json
import xml.etree.ElementTree as ET

import jdatetime

DATE_NAMESPACE = "https://github.com/alireza7655/Photo-Tagger/ns/1.0/"
ET.register_namespace("pt", DATE_NAMESPACE)
GREGORIAN_MONTHS = tuple(calendar.month_name[1:])
SHAMSI_MONTHS = (
    "Farvardin", "Ordibehesht", "Khordad", "Tir", "Mordad", "Shahrivar",
    "Mehr", "Aban", "Azar", "Dey", "Bahman", "Esfand",
)


def normalize_photo_date(value=None):
    """Validate entered fields and derive an inclusive Gregorian sorting range."""
    if value is None:
        value = {}
    if not isinstance(value, dict):
        raise ValueError("Photo date must be an object")
    system = value.get("calendar")
    year, month = value.get("year"), value.get("month")
    if system not in (None, "gregorian", "solar_hijri"):
        raise ValueError("Unknown photo date calendar")
    if year is not None and (type(year) is not int or not 1 <= year <= 2999):
        raise ValueError("Photo year must be between 1 and 2999")
    if month is not None and (type(month) is not int or not 1 <= month <= 12):
        raise ValueError("Photo month must be between 1 and 12")
    if system is None and (year is not None or month is not None):
        raise ValueError("Choose a calendar before entering a year or month")

    precision = "unknown"
    start = end = None
    if year is not None:
        precision = "month" if month is not None else "year"
        first_month = month or 1
        next_month = first_month + 1 if month is not None else 13
        next_year = year
        if next_month == 13:
            next_year, next_month = year + 1, 1
        if system == "solar_hijri":
            start = jdatetime.date(year, first_month, 1).togregorian()
            following = jdatetime.date(next_year, next_month, 1).togregorian()
        else:
            start = datetime.date(year, first_month, 1)
            following = datetime.date(next_year, next_month, 1)
        end = following - datetime.timedelta(days=1)
    elif month is not None:
        precision = "month_only"
    return {
        "calendar": system, "year": year, "month": month, "precision": precision,
        "gregorian_start": start.isoformat() if start else None,
        "gregorian_end": end.isoformat() if end else None,
    }


def photo_date_label(value):
    date = normalize_photo_date(value)
    if not date["calendar"]:
        return "No photo date"
    names = SHAMSI_MONTHS if date["calendar"] == "solar_hijri" else GREGORIAN_MONTHS
    parts = []
    if date["month"]:
        parts.append(names[date["month"] - 1])
    if date["year"]:
        parts.append(str(date["year"]))
    if not parts:
        return "Year and month not specified"
    title = "Shamsi" if date["calendar"] == "solar_hijri" else "Gregorian"
    return " ".join(parts) + " (" + title + ")"


def append_photo_date_xmp(description_element, value):
    """Replace only Photo Tagger's date. Leave camera and scan timestamps intact."""
    for child in list(description_element):
        if child.tag == f"{{{DATE_NAMESPACE}}}PhotoDate":
            description_element.remove(child)
    date = normalize_photo_date(value)
    if date["calendar"] is None:
        return
    resource = ET.SubElement(description_element, f"{{{DATE_NAMESPACE}}}PhotoDate", {
        "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}parseType": "Resource",
    })
    for key, item in date.items():
        if item is not None:
            ET.SubElement(resource, f"{{{DATE_NAMESPACE}}}{key}").text = str(item)


def read_photo_date_xmp(root):
    resource = root.find(f".//{{{DATE_NAMESPACE}}}PhotoDate")
    if resource is None:
        return normalize_photo_date()
    value = {}
    for key in ("calendar", "year", "month"):
        field = resource.find(f"{{{DATE_NAMESPACE}}}{key}")
        if field is not None and field.text:
            value[key] = int(field.text) if key in ("year", "month") else field.text
    return normalize_photo_date(value)


def export_catalog_record(description, photo_date):
    return {"schema_version": 1, "description": description or "",
            "photo_date": normalize_photo_date(photo_date)}


def catalog_json(description, photo_date):
    return json.dumps(export_catalog_record(description, photo_date), ensure_ascii=False)


def catalog_xmp(description, photo_date):
    root = ET.Element("{adobe:ns:meta/}xmpmeta")
    rdf = ET.SubElement(root, "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}RDF")
    desc = ET.SubElement(rdf, "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}Description")
    if description:
        field = ET.SubElement(desc, "{http://purl.org/dc/elements/1.1/}description")
        alt = ET.SubElement(field, "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}Alt")
        ET.SubElement(alt, "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}li", {
            "{http://www.w3.org/XML/1998/namespace}lang": "x-default",
        }).text = description
    append_photo_date_xmp(desc, photo_date)
    return ET.tostring(root, encoding="utf-8")
