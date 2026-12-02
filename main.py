from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput

Window.clearcolor = (0.04, 0.04, 0.09, 1)

NEON = (0.0, 0.9, 1.0, 1)
PANEL = (0.10, 0.11, 0.18, 1)
RED = (1.0, 0.35, 0.4, 1)

SCALES = ["Celsius", "Fahrenheit", "Kelvin", "Reaumur", "Rankine"]
SYMBOLS = {"Celsius": "°C", "Fahrenheit": "°F", "Kelvin": "K",
           "Reaumur": "°Re", "Rankine": "°R"}

# C/5 = Re/4 = (F-32)/9 = (K-273.15)/5 = (R-491.67)/9
TO_C = {
    "Celsius": lambda v: v,
    "Fahrenheit": lambda v: (v - 32) * 5 / 9,
    "Kelvin": lambda v: v - 273.15,
    "Reaumur": lambda v: v * 5 / 4,
    "Rankine": lambda v: (v - 491.67) * 5 / 9,
}
FROM_C = {
    "Celsius": lambda c: c,
    "Fahrenheit": lambda c: c * 9 / 5 + 32,
    "Kelvin": lambda c: c + 273.15,
    "Reaumur": lambda c: c * 4 / 5,
    "Rankine": lambda c: c * 9 / 5 + 491.67,
}


def fmt(x):
    s = f"{x:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class NumInput(TextInput):
    """Allows only digits, one minus sign and a dot."""

    def insert_text(self, substring, from_undo=False):
        s = "".join(ch for ch in substring if ch in "0123456789.-")
        return super().insert_text(s, from_undo=from_undo)


class Converter(BoxLayout):
    def __init__(self, **kw):
        super().__init__(orientation="vertical", padding=dp(18),
                         spacing=dp(12), **kw)

        self.add_widget(Label(text="Universal Temperature Converter",
                              font_size="22sp", bold=True, color=NEON,
                              size_hint_y=None, height=dp(44)))
        self.add_widget(Label(text="Creator: Hiran Das", font_size="17sp",
                              color=(0.6, 0.65, 0.75, 1),
                              size_hint_y=None, height=dp(20)))

        # From and To side by side, with a gap between them
        cap_row = BoxLayout(size_hint_y=None, height=dp(18), spacing=dp(12))
        cap_row.add_widget(self._caption("From"))
        cap_row.add_widget(self._caption("To"))
        self.add_widget(cap_row)

        sp_row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(12))
        self.from_sp = self._spinner("Celsius")
        self.to_sp = self._spinner("Kelvin")
        sp_row.add_widget(self.from_sp)
        sp_row.add_widget(self.to_sp)
        self.add_widget(sp_row)

        swap = Button(text="⇅  Swap", size_hint_y=None, height=dp(40),
                      background_normal="", background_color=PANEL,
                      color=NEON)
        swap.bind(on_release=self.swap)
        self.add_widget(swap)

        self.add_widget(self._caption("Value"))
        # input_type="number" -> number pad opens on phones
        self.inp = NumInput(multiline=False, input_type="number",
                            hint_text="Enter a number",
                            font_size="20sp", size_hint_y=None,
                            height=dp(52), padding=[dp(12), dp(14)],
                            background_color=PANEL,
                            foreground_color=(1, 1, 1, 1),
                            hint_text_color=(0.5, 0.5, 0.6, 1),
                            cursor_color=NEON)
        self.inp.bind(text=lambda *_: self.convert())
        self.inp.bind(on_text_validate=lambda *_: self.convert())

        row = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(8))
        row.add_widget(self.inp)
        sign = Button(text="±", font_size="20sp", size_hint_x=None,
                      width=dp(52), background_normal="",
                      background_color=PANEL, color=NEON)
        sign.bind(on_release=self.toggle_sign)
        row.add_widget(sign)
        self.add_widget(row)

        btn = Button(text="CONVERT", bold=True, size_hint_y=None,
                     height=dp(52), background_normal="",
                     background_color=NEON, color=(0, 0, 0, 1))
        btn.bind(on_release=lambda *_: self.convert())
        self.add_widget(btn)

        self.result = Label(text="", font_size="22sp", bold=True,
                            color=NEON, halign="center", valign="middle")
        self.result.bind(size=lambda w, s: setattr(w, "text_size", s))
        self.add_widget(self.result)

    def _caption(self, text):
        lbl = Label(text=text, font_size="13sp", halign="left",
                    color=(0.6, 0.65, 0.75, 1),
                    size_hint_y=None, height=dp(18))
        lbl.bind(size=lambda w, sz: setattr(w, "text_size", (sz[0], None)))
        return lbl

    def _spinner(self, default):
        sp = Spinner(text=default, values=SCALES, font_size="18sp",
                     background_normal="", background_color=PANEL,
                     color=(1, 1, 1, 1))
        sp.bind(text=lambda *_: self.convert())
        return sp

    def swap(self, *_):
        a, b = self.from_sp.text, self.to_sp.text
        self.from_sp.text, self.to_sp.text = b, a

    def toggle_sign(self, *_):
        t = self.inp.text
        self.inp.text = t[1:] if t.startswith("-") else "-" + t

    def convert(self, *_):
        text = self.inp.text.strip()
        if text in ("", "-", ".", "-."):
            self.result.text = ""
            return
        try:
            value = float(text)
        except ValueError:
            self._show("Please enter a valid number!", RED)
            return

        src, dst = self.from_sp.text, self.to_sp.text
        c = TO_C[src](value)
        if c < -273.15 - 1e-9:
            self._show("Below absolute zero is not possible!", RED)
            return

        result = FROM_C[dst](c)
        self._show(f"{fmt(value)} {SYMBOLS[src]}\n=\n"
                   f"{fmt(result)} {SYMBOLS[dst]}", NEON)

    def _show(self, text, color):
        self.result.text = text
        self.result.color = color


class TempApp(App):
    title = "Temperature Converter"

    def build(self):
        return Converter()


if __name__ == "__main__":
    TempApp().run()
