# Photo Tagger 3.3

Photo Tagger is a Windows desktop app for tagging people in photos, refining badge positions, and sharing annotated copies. It supports English and Persian labels and opens JPEG, PNG, and WebP files.

**Created by Alireza Mostaghasi**  
**Release date: 2026**

## Install on Windows

Download and extract `PhotoTagger_v3.3_source.zip` from the [v3.3 release](https://github.com/alireza7655/Photo-Tagger/releases/tag/v3.3), then follow **Run from source** below with Python 3.12. The source package supports personal use with Python. Windows Smart App Control may block unsigned standalone builds.

## Tag and export a photo

1. **Open Photo** or **Open Folder**. If another photo is open, choose whether to add the new photo to the filmstrip or open it by itself. Use the × on a thumbnail to close it.
2. In **Tagging**, detect faces or add a tag manually, then enter names.
3. In **Layout**, drag badges into position. In **Appearance**, choose a preset, accent color, badge geometry, scale, and font. The six presets include Single Outline and Borderless.
4. Click **Save** to save an editable `.phototagger.json` sidecar next to the photo. Keep that file with the photo to restore names, badge positions, and appearance settings later.
5. In **Preview**, check the result and click **Export Files**. Choose Original, JPEG, PNG, or WebP where available. The app creates numbered and tagged raster copies, plus standalone interactive HTML and SVG.

Use the arrow beside **Save** to enable **Also write tags into the photo**. It is off by default and the app remembers your choice. Save always writes the editable project first. When enabled, it also embeds tags in the original photo, independently of the export format. If that second step fails, the app reports the failure and preserves the saved project.

The charcoal workspace includes a scrollable inspector, zoom and fit controls, and photo rotation. Keyboard shortcuts include **Ctrl+O** to open, **Ctrl+S** to save the project, **Ctrl+E** to export, **Ctrl+0** to fit, and **F1** for Help.

## Descriptions and name suggestions

Right-click the photo description in **Details** to cut, copy, paste, or select all.

**Save** remembers the names in the project for future photos. Type the first few letters in a person’s name field, then click a suggestion or use the arrow keys and **Enter**. Press **Esc** to dismiss suggestions and keep typing your own name.

Open **People → Name Bank** to add, correct, or remove suggestions. Choose **New** to add a name. To correct an existing one, select it, edit the text, and click **Save name**. These edits affect future suggestions. The local bank is stored in `%LOCALAPPDATA%\Photo Tagger\name_bank.sqlite3`.

## Photo dates and future cataloguing

In **Details → Photo Date**, select **Gregorian (Miladi)** or **Solar Hijri (Shamsi)**, then choose a year and month. Each field includes **- (None)**. The year list supports mouse-wheel scrolling. You can type a year from 1 to 2999 if it is outside the suggested list. A missing year is retained as unknown. Changing the calendar reinterprets the entered year and month numbers in that calendar.

Save stores the description and structured date in the photo's project file. The optional **Also write tags into the photo** setting additionally embeds the date in Photo Tagger's XMP namespace. JPEG, PNG and WebP exports carry the description and date in XMP. Interactive HTML and SVG contain an explicit JSON catalog record.

For scripts, use the project's top-level `description` and `photo_date` fields. The date includes `calendar`, `year`, `month`, `precision`, `gregorian_start` and `gregorian_end`. The Gregorian boundaries are an inclusive range for sorting across calendars. They are not an exact capture date. For example, Mordad 1342 spans 1963-07-23 through 1963-08-22. Year-only dates span that calendar year. Month-only dates have no sorting range until a year is supplied.

Existing projects open with no selected photo date. Camera and scanning timestamps are left as recorded. See [the date data format](PHOTO_DATE_FORMAT.md) for examples and export locations.

## Run from source

From a Windows terminal with Python 3.12 installed:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe PT.py
# After setup, double-click Launch_Photo_Tagger.bat to open the app.
```

To build the standalone executable, install PyInstaller into the same environment and run `.\.venv\Scripts\python.exe -m PyInstaller --noconfirm PT.spec`. The executable is written to `dist`.

### Version 3.3

Added a right-click clipboard menu for photo descriptions and an editable Name Bank that suggests names across saved projects.

### Version 3.2.4

The month picker accepts your first selection after you move from the year field.

### Version 3.2.3

Tag badges and numeral font sizes now match consistently between **Layout**, **Preview**, and exported images across all badge scales (`0.50x`–`2.00x`), fonts, presets, and Windows display scaling settings.

### Version 3.2.2

Clicking an existing tag or drawing a new one on the photo opens **People** and brings the matching name field into view, ready for typing.

### Version 3.2.1

After editing the photo date or description, switching to **People** puts the cursor in the selected person’s name field. You can continue tagging the same photo immediately.

### Version 3.2

Photo dates now appear beside the description in interactive HTML/SVG ribbons and on the right of the tagged image footer. Unknown dates are omitted. The year list supports mouse-wheel scrolling and keyboard selection. Windows uses the original Photo Tagger taskbar icon.

Version numbers normally use **x.y**. A third component (**x.y.z**) can be used when needed. Version 3.2 also isolates year-list wheel events from the settings panel and loads the original taskbar icon at the current monitor scale, with dedicated icon sizes for common Windows display settings. Restart Photo Tagger after updating.
