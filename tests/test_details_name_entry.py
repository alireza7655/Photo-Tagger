import tkinter as tk

from PIL import Image

from PT import PhotoTaggerApp
from project_io import load_project_document


def test_details_to_people_restores_name_typing_and_saves_details(tmp_path):
    photo = tmp_path / 'family.png'
    Image.new('RGB', (800, 600), 'gray').save(photo)
    app = PhotoTaggerApp()
    try:
        app.update()
        assert app.load_image(str(photo))
        app.faces = [dict(name='', x=.5, y=.5, w=.2, h=.2)]
        app.rebuild_sidebar()
        app.on_inspector_tab_changed('Details')
        app.update()
        app.combo_date_calendar._dropdown_callback('Gregorian (Miladi)')
        app.combo_date_year.set('1963')
        app.combo_date_month._dropdown_callback('January')
        description = app.desc_textbox._textbox
        description.focus_force()
        app.update()
        # Cover an edit made without a key release, such as a mouse paste.
        description.insert('1.0', 'Family portrait')

        app.on_inspector_tab_changed('People')
        app.update()
        entry = app.face_entries[0]._entry
        assert app.focus_get() == entry
        entry.event_generate('<KeyPress>', keysym='a')
        assert app.faces[0]['name'] == 'a'

        app.on_inspector_tab_changed('Details')
        app.update()
        app.combo_date_year._open_dropdown_menu()
        app.update()
        assert isinstance(app.grab_current(), tk.Toplevel)
        app.on_inspector_tab_changed('People')
        app.update()
        assert app.grab_current() is None
        assert app.focus_get() == entry
        entry.event_generate('<KeyPress>', keysym='m')
        assert app.faces[0]['name'] == 'am'
        assert app.description == 'Family portrait'
        assert app.photo_date['year'] == 1963
        assert app.photo_date['month'] == 1
        assert app.save_project_only()
        project = load_project_document(str(photo))
        assert project.description == 'Family portrait'
        assert project.photo_date['year'] == 1963
        assert project.tags[0].name == 'am'
    finally:
        app.destroy()
