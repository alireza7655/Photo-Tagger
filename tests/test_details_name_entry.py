import tkinter as tk
from unittest.mock import patch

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
        year_entry = app.combo_date_year._entry
        year_entry.focus_force()
        app.update()
        month = app.combo_date_month
        menu = month._dropdown_menu
        # Simulate the focus loss that Windows delivers as the menu opens.
        with patch.object(menu, 'open', side_effect=lambda *_: year_entry.event_generate('<FocusOut>')) as open_menu:
            with patch.object(menu, 'delete', wraps=menu.delete) as delete_items:
                month._clicked()
                open_menu.assert_called_once()
                delete_items.assert_not_called()
                menu.invoke(1)
        assert app.photo_date['month'] == 1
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
        check_canvas_tag_actions(app, tmp_path)
    finally:
        app.destroy()


def check_canvas_tag_actions(app, tmp_path):
    photo = tmp_path / 'group.png'
    Image.new('RGB', (1000, 700), 'gray').save(photo)
    assert app.load_image(str(photo))
    app.faces = [dict(name=f'Person {i}', x=.15 + .1 * (i % 8),
                      y=.35 + .3 * (i // 8), w=.07, h=.12) for i in range(16)]
    app.rebuild_sidebar()
    app.on_tool_mode_changed('Select')
    app.on_inspector_tab_changed('Details')
    app.update()
    last = app.faces[-1]
    x, y = app.normalized_to_canvas(last['x'], last['y'])
    app.canvas.event_generate('<ButtonPress-1>', x=int(x), y=int(y))
    app.canvas.event_generate('<ButtonRelease-1>', x=int(x), y=int(y))
    app.update()
    assert app.inspector_tab_segmented.get() == 'People'
    assert app.selected_face_idx == 15
    entry = app.face_entries[15]._entry
    assert app.focus_get() == entry
    assert app.winfo_containing(entry.winfo_rootx() + 8, entry.winfo_rooty() + 8) == entry

    app.on_inspector_tab_changed('Details')
    app.on_tool_mode_changed('Add Tag')
    app.update()
    start = tuple(map(int, app.normalized_to_canvas(.1, .07)))
    end = tuple(map(int, app.normalized_to_canvas(.3, .22)))
    app.canvas.event_generate('<ButtonPress-1>', x=start[0], y=start[1])
    app.canvas.event_generate('<B1-Motion>', x=end[0], y=end[1])
    app.canvas.event_generate('<ButtonRelease-1>', x=end[0], y=end[1])
    app.update()
    assert len(app.faces) == 17
    assert app.selected_face_idx == 0
    entry = app.face_entries[0]._entry
    assert app.focus_get() == entry
    assert app.winfo_containing(entry.winfo_rootx() + 8, entry.winfo_rooty() + 8) == entry
    entry.event_generate('<KeyPress>', keysym='m')
    assert app.faces[0]['name'] == 'm'
