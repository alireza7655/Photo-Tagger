# Changelog

## 3.3 — 2026-12-31

- Add Cut, Copy, Paste, and Select All to the description context menu.
- Suggest previously saved names while typing in People.
- Add Name Bank controls for adding, correcting, and removing future suggestions.

## 3.2.4 — 2026-12-31

- Keep the month menu open and selectable when leaving the year field.

## 3.2.3 — 2026-12-31

- Match tag badge and numeral font sizing 1:1 between Layout, Preview, and exported images using shared pixel-based numeral metrics.
- Remove the artificial minimum badge size floor in Layout so scaling from 0.50x to 2.00x reflects Preview and Export accurately while keeping generous drag hit areas.
- Scale badge radii linearly across all photo resolutions and refresh the Appearance badge preview when switching presets.
- Update Appearance tooltips, Help guide, and documentation.

## 3.2.2 — 2026-12-07

- Open People and scroll the matching name field into view when selecting or drawing a tag on the photo.
- Keep newly drawn tags selected after sorting so the name goes to the correct person.

## 3.2.1 — 2026-12-07

- Restore keyboard focus to the person’s name field when switching from Details to People.
- Keep date and description edits and close the year picker when leaving Details.

## 3.2 — 2026-11-30

- Display selected Gregorian or Shamsi photo dates beside descriptions in interactive HTML and SVG ribbons.
- Display the photo date on the right of the tagged raster export footer. Unknown dates remain omitted.
- Add a scrollable year list while preserving custom typed years and None selections. Keep wheel events inside the list so the settings panel stays still.
- Load the original taskbar icon at the current monitor scale, with dedicated sizes for common Windows display settings.
- Use x.y version numbers by default, with x.y.z available when needed.
- Update Help and installation documentation.

## 3.1.0

- Added optional Gregorian (Miladi) and Solar Hijri (Shamsi) photo dates, with year and month precision.
- Stored structured dates and inclusive Gregorian sorting ranges in projects, recovery drafts, optional embedded XMP, and exports.
- Kept unknown dates unknown and preserved camera/scanning timestamps.
- Read Unicode descriptions from XMP before the legacy EXIF ASCII field.


## 3.0.1

- Kept Preview and raster exports from mutating saved badge positions.

- Preserved selected accent, scale and geometry when switching presets.
- Differentiated preset outline weight and numeral treatment.

- Added a numeric badge scale field synchronized with the slider.
- Cleared the canvas when closing the last filmstrip photo.

- Unified Save with an optional, remembered photo metadata setting.
- Kept interactive HTML names within the photo at all four edges, with wrapping and responsive placement.
- Constrained OpenCV to version 4 for the required face-detection API.
- Documented the Python source installation for personal use.


## 3.0.0

- Added the charcoal Tagging, Layout, and Preview workspace, with a unified inspector and bilingual Help credits.
- Added editable project sidecars, draft recovery, and saved badge positions.
- Added Persian labels, six badge presets, color and geometry controls, and a tag font picker.
- Added photo rotation, filmstrip add and replace choices, individual photo close controls, and improved zoom controls.
- Kept project saving separate from embedded photo metadata and export.
