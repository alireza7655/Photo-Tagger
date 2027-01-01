import tkinter as tk
from unittest.mock import patch

import customtkinter as ctk
from PIL import Image

from name_bank import NameBank
from PT import PhotoTaggerApp


def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)


def test_description_menu_and_cross_photo_name_bank(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    first, second = (tmp_path / name for name in ("family.png", "group.png"))
    for photo in (first, second):
        Image.new("RGB", (800, 600), "gray").save(photo)

    app = PhotoTaggerApp()
    try:
        app.geometry("950x690")
        app.update()
        assert app.load_image(str(first))
        app.on_inspector_tab_changed("Details")
        app.update()
        text = app.desc_textbox._textbox

        app.clipboard_clear()
        app.clipboard_append("Family portrait — عکس خانوادگی")
        with patch.object(tk.Menu, "tk_popup") as display_menu:
            text.event_generate("<Button-3>", x=8, y=8)
            display_menu.assert_called_once()
        menu = app._description_menu
        assert menu.entrycget("Copy", "state") == "disabled"
        menu.invoke("Paste")
        assert app.description == "Family portrait — عکس خانوادگی"

        menu.invoke("Select All")
        with patch.object(tk.Menu, "tk_popup"):
            text.event_generate("<Button-3>", x=8, y=8)
        menu.invoke("Copy")
        assert app.clipboard_get() == "Family portrait — عکس خانوادگی"
        assert text.get("1.0", "end-1c") == app.description
        menu.invoke("Cut")
        assert app.description == ""
        assert app.clipboard_get() == "Family portrait — عکس خانوادگی"
        menu.invoke("Paste")

        app.faces = [dict(name=name, x=.3 + i * .2, y=.5, w=.16, h=.2)
                     for i, name in enumerate(("Marym", "Maryam", "علی رضایی"))]
        app.rebuild_sidebar()
        assert app.on_save_project()
        assert NameBank(app.name_bank.path).suggest("mary") == ["Maryam", "Marym"]
        assert app.name_bank.suggest("علی") == ["علی رضایی"]

        assert app.load_image(str(second))
        app.faces = [dict(name="", x=.5, y=.5, w=.16, h=.2)]
        app.rebuild_sidebar()
        app.on_inspector_tab_changed("People")
        app.update()
        entry = app.face_entries[0]._entry
        entry.focus_force()
        entry.insert(0, "Mar")
        entry.event_generate("<KeyRelease>", keysym="r")
        app.update()
        suggestions = next(widget for widget in descendants(app.faces_scroll)
                           if isinstance(widget, tk.Listbox))
        assert suggestions.winfo_ismapped()
        assert suggestions.get(0, "end") == ("Maryam", "Marym")
        entry.event_generate("<Down>")
        entry.event_generate("<Return>")
        assert app.faces[0]["name"] == "Marym"

        app.geometry("680x360")
        app.update()
        bank_button = app.btn_name_bank
        hit = app.winfo_containing(bank_button.winfo_rootx() + bank_button.winfo_width() // 2,
                                   bank_button.winfo_rooty() + bank_button.winfo_height() // 2)
        assert hit == bank_button or hit in descendants(bank_button)
        app.btn_name_bank.invoke()
        app.update()
        controls = list(descendants(app._name_bank_window))
        bank_list = next(widget for widget in controls if isinstance(widget, tk.Listbox))
        bank_entry = next(widget for widget in controls if isinstance(widget, ctk.CTkEntry))
        buttons = {widget.cget("text"): widget for widget in controls if isinstance(widget, ctk.CTkButton)}
        bank_list.selection_set(1)
        bank_list.event_generate("<<ListboxSelect>>")
        app.update()
        assert bank_entry.get() == "Marym"
        bank_entry.delete(0, "end")
        bank_entry.insert(0, "Maryam")
        buttons["Save name"].invoke()
        assert app.name_bank.suggest("Mar") == ["Maryam"]
        buttons["Remove"].invoke()
        assert app.name_bank.suggest("Mar") == []
        buttons["New"].invoke()
        bank_entry.insert(0, "Maria")
        buttons["Save name"].invoke()
        assert app.name_bank.suggest("Mar") == ["Maria"]
        app._name_bank_window.destroy()

        # Saving older spelling again must not undo the bank edits.
        assert app.save_project_only()
        assert NameBank(app.name_bank.path).suggest("Mar") == ["Maria"]
    finally:
        app.destroy()
