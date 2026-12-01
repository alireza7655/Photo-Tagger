import copy
import json
import re
import xml.etree.ElementTree as ET

import pytest
from PIL import Image

from metadata import (draw_annotations_on_image, read_photo_metadata,
                      write_interactive_html, write_interactive_svg, write_photo_metadata)
from models import ProjectDocument
from photo_dates import normalize_photo_date
from project_io import import_from_image_metadata, load_project_document, save_project_document


@pytest.mark.parametrize("value,precision,start,end", [
    ({}, "unknown", None, None),
    ({"calendar": "gregorian"}, "unknown", None, None),
    ({"calendar": "gregorian", "year": 1963}, "year", "1963-01-01", "1963-12-31"),
    ({"calendar": "gregorian", "year": 2024, "month": 2}, "month", "2024-02-01", "2024-02-29"),
    ({"calendar": "solar_hijri", "year": 1403}, "year", "2024-03-20", "2025-03-20"),
    ({"calendar": "solar_hijri", "year": 1403, "month": 12}, "month", "2025-02-19", "2025-03-20"),
    ({"calendar": "solar_hijri", "year": 1342, "month": 5}, "month", "1963-07-23", "1963-08-22"),
    ({"calendar": "solar_hijri", "month": 5}, "month_only", None, None),
])
def test_partial_date_precision(value, precision, start, end):
    result = normalize_photo_date(value)
    assert (result["precision"], result["gregorian_start"], result["gregorian_end"]) == (precision, start, end)
    assert result["year"] == value.get("year")
    assert result["month"] == value.get("month")


@pytest.mark.parametrize("value", [
    {"year": 2024}, {"calendar": "gregorian", "year": True},
    {"calendar": "gregorian", "year": 0}, {"calendar": "gregorian", "year": 3000},
    {"calendar": "gregorian", "month": 13}, {"calendar": "lunar"}, [],
])
def test_invalid_dates_rejected(value):
    with pytest.raises(ValueError):
        normalize_photo_date(value)


def test_project_date_and_legacy_compatibility(tmp_path):
    photo = tmp_path / "photo.jpg"
    Image.new("RGB", (400, 300), "gray").save(photo)
    date = {"calendar": "solar_hijri", "year": 1342, "month": 5}
    doc = ProjectDocument(str(photo), 400, 300, description="Wedding عروسی", photo_date=date)
    assert save_project_document(doc)
    loaded = load_project_document(str(photo))
    assert loaded.photo_date == normalize_photo_date(date)
    legacy = doc.to_dict()
    legacy.pop("photo_date")
    assert ProjectDocument.from_dict(legacy, str(photo)).photo_date == normalize_photo_date()


@pytest.mark.parametrize("extension", ["jpg", "png", "webp"])
def test_embedded_date_roundtrip_and_clear(tmp_path, extension):
    photo = tmp_path / ("photo." + extension)
    Image.new("RGB", (400, 300), "gray").save(photo)
    date = {"calendar": "solar_hijri", "year": 1342, "month": 5}
    tags = [{"name": "Maryam مریم", "x": .5, "y": .5, "w": .2, "h": .2}]
    assert write_photo_metadata(str(photo), tags, "Wedding عروسی", photo_date=date)
    data = read_photo_metadata(str(photo))
    assert data["photo_date"] == normalize_photo_date(date)
    assert data["description"] == "Wedding عروسی"
    assert data["tags"][0]["name"] == tags[0]["name"]
    with Image.open(photo) as image:
        doc = import_from_image_metadata(str(photo), *image.size, actual_pil_img=image)
    assert doc.photo_date == normalize_photo_date(date)
    # Old callers without a date argument preserve the existing embedded value.
    assert write_photo_metadata(str(photo), tags, "New description")
    assert read_photo_metadata(str(photo))["photo_date"] == normalize_photo_date(date)
    assert write_photo_metadata(str(photo), tags, "New description", photo_date={})
    assert read_photo_metadata(str(photo))["photo_date"] == normalize_photo_date()


@pytest.mark.parametrize("extension", ["jpg", "png", "webp"])
def test_raster_export_catalog(tmp_path, extension):
    photo = tmp_path / "photo.jpg"
    output = tmp_path / ("tagged." + extension)
    Image.new("RGB", (400, 300), "gray").save(photo)
    date = {"calendar": "gregorian", "year": 1963}
    tags = [{"name": "Maryam", "x": .5, "y": .5, "w": .2, "h": .2, "bx": .6, "by": .3}]
    before = copy.deepcopy(tags)
    assert draw_annotations_on_image(str(photo), tags, str(output), draw_names=True,
                                     description="Wedding", photo_date=date)
    assert tags == before
    data = read_photo_metadata(str(output))
    assert data["photo_date"] == normalize_photo_date(date)
    assert data["description"] == "Wedding"


def test_interactive_catalog_is_parseable_and_escaped(tmp_path):
    photo = tmp_path / "photo.jpg"
    Image.new("RGB", (400, 300), "gray").save(photo)
    description = 'Wedding عروسی </script><script>alert(1)</script> & "family"'
    date = {"calendar": "solar_hijri", "year": 1342}
    assert write_interactive_html(str(photo), [], description, photo_date=date)
    content = photo.with_name("photo_interactive.html").read_text(encoding="utf-8")
    record = re.search(r'id="phototagger-catalog">(.*?)</script>', content, re.S).group(1)
    assert json.loads(record) == {"schema_version": 1, "description": description,
                                "photo_date": normalize_photo_date(date)}
    assert write_interactive_svg(str(photo), [], description, photo_date=date)
    svg = ET.parse(photo.with_name("photo_interactive.svg"))
    record = svg.find('.//{http://www.w3.org/2000/svg}metadata')
    assert json.loads(record.text)["description"] == description
    assert json.loads(record.text)["photo_date"] == normalize_photo_date(date)


def test_photo_date_does_not_replace_existing_timestamps(tmp_path):
    photo = tmp_path / "scanned.jpg"
    exif = Image.Exif()
    exif[306] = "2026:11:29 10:00:00"
    packet = b'''<x:xmpmeta xmlns:x="adobe:ns:meta/"
      xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
      xmlns:xmp="http://ns.adobe.com/xap/1.0/">
      <rdf:RDF><rdf:Description><xmp:CreateDate>2026-11-29T10:00:00</xmp:CreateDate>
      </rdf:Description></rdf:RDF></x:xmpmeta>'''
    Image.new("RGB", (400, 300), "gray").save(photo, exif=exif, xmp=packet)
    assert write_photo_metadata(str(photo), [], "Wedding", photo_date={
        "calendar": "solar_hijri", "year": 1342, "month": 5,
    })
    with Image.open(photo) as image:
        assert image.getexif()[306] == "2026:11:29 10:00:00"
        root = ET.fromstring(re.search(b"(<x:xmpmeta.*?</x:xmpmeta>)", image.info["xmp"], re.S).group(1))
        assert root.find(".//{http://ns.adobe.com/xap/1.0/}CreateDate").text == "2026-11-29T10:00:00"


@pytest.mark.parametrize("date", [
    {"calendar": "gregorian", "year": 1963, "month": 8},
    {"calendar": "solar_hijri", "year": 1342, "month": 5},
    {"calendar": "gregorian", "year": 1963},
    {"calendar": "solar_hijri", "month": 5},
])
@pytest.mark.parametrize("description", ["Wedding & family", ""])
def test_visible_date_in_all_exports(tmp_path, monkeypatch, date, description):
    from PIL import ImageDraw
    from photo_dates import photo_date_label
    photo = tmp_path / "visible.jpg"
    Image.new("RGB", (1000, 700), "gray").save(photo)
    label = photo_date_label(date)
    assert write_interactive_html(str(photo), [], description, photo_date=date)
    content = photo.with_name("visible_interactive.html").read_text(encoding="utf-8")
    assert 'class="photo-date">Photo date: ' + label in content
    assert write_interactive_svg(str(photo), [], description, photo_date=date)
    root = ET.parse(photo.with_name("visible_interactive.svg"))
    texts = ''.join(root.getroot().itertext())
    assert 'Photo date: ' + label in texts
    calls = []
    original = ImageDraw.ImageDraw.text
    def record(self, xy, text, *args, **kwargs):
        calls.append((xy, text))
        return original(self, xy, text, *args, **kwargs)
    monkeypatch.setattr(ImageDraw.ImageDraw, "text", record)
    rendered = draw_annotations_on_image(str(photo), [], draw_names=True,
                                         description=description, photo_date=date)
    assert rendered.height > 700
    assert any(text == "PHOTO DATE" and xy[0] > 500 for xy, text in calls)
    assert any(text == label and xy[0] > 500 for xy, text in calls)


def test_unknown_date_does_not_add_visible_ribbon(tmp_path):
    photo = tmp_path / "unknown.jpg"
    Image.new("RGB", (500, 400), "gray").save(photo)
    assert write_interactive_html(str(photo), [], "", photo_date={})
    content = photo.with_name("unknown_interactive.html").read_text(encoding="utf-8")
    assert '<div class="description-banner">' not in content
    assert write_interactive_svg(str(photo), [], "", photo_date={})
    root = ET.parse(photo.with_name("unknown_interactive.svg"))
    assert root.find('.//{http://www.w3.org/2000/svg}g[@class="desc-banner"]') is None
