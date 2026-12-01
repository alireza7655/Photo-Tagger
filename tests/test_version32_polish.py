import tkinter as tk
import customtkinter as ctk
from PIL import Image
from PT import ScrollableYearComboBox

def test_year_wheel_stays_in_popup():
    app=ctk.CTk()
    try:
        panel=ctk.CTkScrollableFrame(app,width=350,height=200)
        panel.pack()
        field=ScrollableYearComboBox(panel,values=[str(y) for y in range(2036,1199,-1)])
        field.pack()
        for i in range(30):
            ctk.CTkLabel(panel,text='Panel row '+str(i)).pack()
        field.set('1963')
        app.update()
        field._open_dropdown_menu()
        app.update()
        popup=next(w for w in field.winfo_children() if isinstance(w,tk.Toplevel))
        frame=popup.winfo_children()[0]
        choices=next(w for w in frame.winfo_children() if isinstance(w,tk.Listbox))
        scrollbar=next(w for w in frame.winfo_children() if isinstance(w,tk.Scrollbar))
        global_events=[]
        app.bind_all('<MouseWheel>',lambda event:global_events.append(event),add='+')
        background=panel._parent_canvas.yview()
        for target in [choices,scrollbar,frame,popup]:
            before=choices.yview()
            target.event_generate('<MouseWheel>',delta=-120)
            app.update()
            assert choices.yview()[0]>before[0]
            assert panel._parent_canvas.yview()==background
        assert not global_events
        choices.selection_clear(0,'end')
        choices.selection_set(100)
        choices.focus_force()
        app.update()
        choices.event_generate('<Return>')
        app.update()
        assert field.get()=='1936'
        assert app.grab_current() is None
    finally:
        app.destroy()


def test_icon_has_native_windows_scale_sizes():
    icon=Image.open('app_icon.ico')
    assert {(n,n) for n in [16,20,24,32,40,48,64,96,128,192,256]} <= icon.ico.sizes()
