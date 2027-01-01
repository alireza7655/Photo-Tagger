# Photo date data format

The editable `.phototagger.json` project contains the description and photo date independently of the image's scan time, file timestamps and camera EXIF dates.

```json
{
  "description": "Family wedding",
  "photo_date": {
    "calendar": "solar_hijri",
    "year": 1342,
    "month": 5,
    "precision": "month",
    "gregorian_start": "1963-07-23",
    "gregorian_end": "1963-08-22"
  }
}
```

`calendar` is `gregorian`, `solar_hijri`, or null. `year` is an integer from 1 to 2999 or null. `month` is an integer from 1 to 12 or null, numbered in the selected calendar. Missing fields are never inferred from the photo's file creation time.

`precision` is `month` for a known year and month, `year` for a known year, `month_only` when the year is unknown, or `unknown`. The Gregorian range is inclusive and derived from the entered calendar. Both range fields are null when no year is known. A known Shamsi month often crosses two Gregorian months. Do not treat its start as an exact capture day.

Selecting None for the calendar clears the structured photo date. A calendar can be chosen with neither year nor month known. Changing calendars keeps the year and month numbers and reinterprets them in the selected calendar, rather than converting a date with unknown day precision.

## Entering a date

In **Details → Photo Date**, choose a calendar and enter a year, then select the month directly. The month picker accepts the first selection after entering the year as of version 3.2.4.

## Visible dates in version 3.2

Tagged raster exports show the entered date at the right of the description footer. Interactive HTML and SVG show it beside the description in the bottom ribbon. Calendar names and partial precision are retained. A completely unknown date adds no visible date label. Export a fresh copy to apply this presentation to previously generated files.

## Storage locations

| Output | Description and date |
| --- | --- |
| Project and recovery JSON | Top-level `description` and `photo_date` |
| Optional embedded photo metadata | XMP `dc:description` and structured `pt:PhotoDate` |
| Exported JPEG, PNG and WebP | XMP `dc:description` and `pt:PhotoDate` |
| Interactive HTML | JSON in `script#phototagger-catalog`, type `application/json` |
| Interactive SVG | JSON in `metadata#phototagger-catalog` |

The `pt` XML namespace URI is `https://github.com/alireza7655/Photo-Tagger/ns/1.0/`. The PhotoDate resource contains `calendar`, `year`, `month`, `precision`, `gregorian_start` and `gregorian_end` children. Unknown values are omitted in XML. XMP clients must match the namespace URI and field names, rather than relying on the namespace prefix. The interactive JSON record also has `schema_version: 1`.

Photo Tagger keeps its partial date in its own namespace so it can retain Shamsi values and uncertainty without overwriting existing exact camera or scan timestamps. Generic gallery applications may not display this custom date. Scripts and AI workflows can use the project JSON directly.

## Simple sorting example

This Python example reads project files without requiring Photo Tagger or a calendar library. Unknown-year photos are sorted last. Photos whose date ranges overlap may not have a definite chronological order.

```python
import json
from pathlib import Path

records = []
for path in Path("photos").glob("*.phototagger.json"):
    project = json.loads(path.read_text(encoding="utf-8"))
    date = project.get("photo_date") or {}
    records.append({
        "project_file": str(path),
        "description": project.get("description", ""),
        "photo_date": date,
    })

records.sort(key=lambda record: (
    record["photo_date"].get("gregorian_start") or "9999-12-31",
    record["project_file"],
))
```
