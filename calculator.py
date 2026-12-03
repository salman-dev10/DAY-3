import math
import re
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ModernCalculator(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Modern Scientific Calculator")
        self.geometry("420x620")
        self.minsize(380, 560)

        # State
        self.expression = ""
        self.history = []
        self.scientific_mode = False
        self.history_visible = False
        self.angle_mode = "DEG"  # DEG or RAD

        self._build_ui()
        self._bind_keys()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Top Toolbar ---
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=14, pady=(12, 4))

        self.sci_btn = ctk.CTkButton(
            toolbar, text="Scientific", width=90, height=30,
            fg_color=("gray80", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray35"), command=self.toggle_scientific
        )
        self.sci_btn.pack(side="left", padx=(0, 6))

        self.hist_btn = ctk.CTkButton(
            toolbar, text="History", width=75, height=30,
            fg_color=("gray80", "gray25"), text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray35"), command=self.toggle_history
        )
        self.hist_btn.pack(side="left", padx=(0, 6))

        self.theme_switch = ctk.CTkSwitch(
            toolbar, text="Dark", width=60, command=self.toggle_theme
        )
        self.theme_switch.select()
        self.theme_switch.pack(side="right")

        # --- Display Panel ---
        display_frame = ctk.CTkFrame(self, corner_radius=14, fg_color=("gray90", "#18181b"))
        display_frame.grid(row=1, column=0, sticky="ew", padx=14, pady=(6, 10))
        display_frame.grid_columnconfigure(0, weight=1)

        self.expr_label = ctk.CTkLabel(
            display_frame, text="", anchor="e",
            font=ctk.CTkFont(size=15), text_color=("gray45", "gray60")
        )
        self.expr_label.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 0))

        self.display_var = ctk.StringVar(value="0")
        self.display_label = ctk.CTkLabel(
            display_frame, textvariable=self.display_var, anchor="e",
            font=ctk.CTkFont(size=38, weight="bold")
        )
        self.display_label.grid(row=1, column=0, sticky="ew", padx=16, pady=(2, 14))

        # --- Main Keypad Container ---
        self.keypad_container = ctk.CTkFrame(self, fg_color="transparent")
        self.keypad_container.grid(row=2, column=0, sticky="nsew", padx=14, pady=(0, 14))
        self.keypad_container.grid_rowconfigure(1, weight=1)
        self.keypad_container.grid_columnconfigure(0, weight=1)

        # Scientific Keypad (hidden by default)
        self.sci_frame = ctk.CTkFrame(self.keypad_container, fg_color="transparent")
        self._build_scientific_keys()

        # Standard Keypad
        self.std_frame = ctk.CTkFrame(self.keypad_container, fg_color="transparent")
        self.std_frame.grid(row=1, column=0, sticky="nsew")
        self._build_standard_keys()

        # --- History Side Panel (hidden by default) ---
        self.history_frame = ctk.CTkFrame(self, width=220, corner_radius=14)
        self.history_frame.grid_rowconfigure(1, weight=1)
        self.history_frame.grid_columnconfigure(0, weight=1)

        hist_header = ctk.CTkFrame(self.history_frame, fg_color="transparent")
        hist_header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))
        ctk.CTkLabel(
            hist_header, text="History", font=ctk.CTkFont(size=15, weight="bold")
        ).pack(side="left")
        ctk.CTkButton(
            hist_header, text="Clear", width=50, height=24,
            fg_color="transparent", text_color=("#ef4444", "#f87171"),
            hover_color=("gray85", "gray25"), command=self.clear_history
        ).pack(side="right")

        self.history_scroll = ctk.CTkScrollableFrame(self.history_frame, fg_color="transparent")
        self.history_scroll.grid(row=1, column=0, sticky="nsew", padx=6, pady=(0, 8))

    def _build_scientific_keys(self):
        sci_buttons = [
            ["DEG", "(", ")", "π", "e"],
            ["sin", "cos", "tan", "√", "x²"],
            ["log", "ln", "xʸ", "!", "1/x"],
        ]
        for r, row in enumerate(sci_buttons):
            self.sci_frame.grid_rowconfigure(r, weight=1)
            for c, label in enumerate(row):
                self.sci_frame.grid_columnconfigure(c, weight=1)
                btn = ctk.CTkButton(
                    self.sci_frame, text=label, height=40, corner_radius=10,
                    font=ctk.CTkFont(size=14, weight="bold"),
                    fg_color=("gray82", "#27272a"), text_color=("gray10", "#e4e4e7"),
                    hover_color=("gray72", "#3f3f46"),
                    command=lambda val=label: self.on_button_click(val)
                )
                btn.grid(row=r, column=c, sticky="nsew", padx=3, pady=3)
                if label == "DEG":
                    self.angle_btn = btn

    def _build_standard_keys(self):
        std_buttons = [
            ["C", "⌫", "%", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["±", "0", ".", "="],
        ]
        for r, row in enumerate(std_buttons):
            self.std_frame.grid_rowconfigure(r, weight=1)
            for c, label in enumerate(row):
                self.std_frame.grid_columnconfigure(c, weight=1)

                if label == "=":
                    fg, hover, txt = ("#2563eb", "#3b82f6"), ("#1d4ed8", "#2563eb"), "white"
                elif label in ("÷", "×", "-", "+"):
                    fg, hover, txt = ("#dbeafe", "#1e3a5f"), ("#bfdbfe", "#1e40af"), ("#1d4ed8", "#93c5fd")
                elif label in ("C", "⌫", "%"):
                    fg, hover, txt = ("gray82", "#27272a"), ("gray72", "#3f3f46"), ("#dc2626" if label == "C" else "gray10", "#f87171" if label == "C" else "#e4e4e7")
                else:
                    fg, hover, txt = ("gray95", "#1f1f23"), ("gray85", "#2e2e34"), ("gray10", "white")

                btn = ctk.CTkButton(
                    self.std_frame, text=label, corner_radius=12,
                    font=ctk.CTkFont(size=20, weight="bold"),
                    fg_color=fg, hover_color=hover, text_color=txt,
                    command=lambda val=label: self.on_button_click(val)
                )
                btn.grid(row=r, column=c, sticky="nsew", padx=4, pady=4)

    def _bind_keys(self):
        self.bind("<Return>", lambda e: self.on_button_click("="))
        self.bind("<KP_Enter>", lambda e: self.on_button_click("="))
        self.bind("<BackSpace>", lambda e: self.on_button_click("⌫"))
        self.bind("<Escape>", lambda e: self.on_button_click("C"))
        self.bind("<Key>", self._on_key_press)

    def _on_key_press(self, event):
        char = event.char
        key_map = {"/": "÷", "*": "×", "^": "xʸ"}
        if char in "0123456789.+-()%":
            self.on_button_click(char)
        elif char in key_map:
            self.on_button_click(key_map[char])

    def toggle_theme(self):
        if self.theme_switch.get():
            ctk.set_appearance_mode("dark")
            self.theme_switch.configure(text="Dark")
        else:
            ctk.set_appearance_mode("light")
            self.theme_switch.configure(text="Light")

    def toggle_scientific(self):
        self.scientific_mode = not self.scientific_mode
        if self.scientific_mode:
            self.sci_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
            self.sci_btn.configure(fg_color=("#2563eb", "#3b82f6"), text_color="white")
            self.geometry(f"{640 if self.history_visible else 440}x720")
        else:
            self.sci_frame.grid_forget()
            self.sci_btn.configure(fg_color=("gray80", "gray25"), text_color=("gray10", "gray90"))
            self.geometry(f"{620 if self.history_visible else 420}x620")

    def toggle_history(self):
        self.history_visible = not self.history_visible
        if self.history_visible:
            self.history_frame.grid(row=1, column=1, rowspan=2, sticky="nsew", padx=(0, 14), pady=(6, 14))
            self.hist_btn.configure(fg_color=("#2563eb", "#3b82f6"), text_color="white")
            self.geometry(f"{640 if self.scientific_mode else 620}x{720 if self.scientific_mode else 620}")
        else:
            self.history_frame.grid_forget()
            self.hist_btn.configure(fg_color=("gray80", "gray25"), text_color=("gray10", "gray90"))
            self.geometry(f"{440 if self.scientific_mode else 420}x{720 if self.scientific_mode else 620}")

    def on_button_click(self, val):
        if val == "C":
            self.expression = ""
            self.expr_label.configure(text="")
            self.display_var.set("0")
        elif val == "⌫":
            self.expression = self.expression[:-1]
            self.display_var.set(self.expression or "0")
        elif val == "=":
            self._evaluate()
        elif val == "DEG" or val == "RAD":
            self.angle_mode = "RAD" if self.angle_mode == "DEG" else "DEG"
            self.angle_btn.configure(text=self.angle_mode)
        elif val == "±":
            if self.expression.startswith("-"):
                self.expression = self.expression[1:]
            elif self.expression:
                self.expression = "-" + self.expression
            self.display_var.set(self.expression or "0")
        elif val in ("sin", "cos", "tan", "log", "ln"):
            self.expression += f"{val}("
            self.display_var.set(self.expression)
        elif val == "√":
            self.expression += "sqrt("
            self.display_var.set(self.expression)
        elif val == "x²":
            self.expression += "^2"
            self.display_var.set(self.expression)
        elif val == "xʸ":
            self.expression += "^"
            self.display_var.set(self.expression)
        elif val == "1/x":
            self.expression = f"1/({self.expression})" if self.expression else "1/("
            self.display_var.set(self.expression)
        elif val == "!":
            self.expression += "!"
            self.display_var.set(self.expression)
        else:
            self.expression += val
            self.display_var.set(self.expression)

    def _prepare_expression(self, expr: str) -> str:
        expr = expr.replace("×", "*").replace("÷", "/").replace("^", "**")
        expr = expr.replace("π", "pi")
        # Convert percentage (e.g., 50% -> (50/100))
        expr = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", expr)
        # Convert factorial (e.g., 5! -> factorial(5))
        expr = re.sub(r"(\d+)!", r"factorial(\1)", expr)
        # Implicit multiplication (e.g., 2pi -> 2*pi, 2(3) -> 2*(3))
        expr = re.sub(r"(\d)(pi|e|sin|cos|tan|log|ln|sqrt|\()", r"\1*\2", expr)
        return expr

    def _evaluate(self):
        if not self.expression:
            return
        try:
            prepared = self._prepare_expression(self.expression)
            to_rad = math.radians if self.angle_mode == "DEG" else (lambda x: x)

            safe_env = {
                "sin": lambda x: math.sin(to_rad(x)),
                "cos": lambda x: math.cos(to_rad(x)),
                "tan": lambda x: math.tan(to_rad(x)),
                "log": math.log10,
                "ln": math.log,
                "sqrt": math.sqrt,
                "factorial": math.factorial,
                "pi": math.pi,
                "e": math.e,
                "abs": abs,
            }

            result = eval(prepared, {"__builtins__": None}, safe_env)

            # Format cleanly (remove trailing .0 for whole numbers)
            if isinstance(result, float):
                result_str = f"{result:.10g}"
            else:
                result_str = str(result)

            self.expr_label.configure(text=f"{self.expression} =")
            self._add_to_history(self.expression, result_str)
            self.expression = result_str
            self.display_var.set(result_str)

        except ZeroDivisionError:
            self.display_var.set("Cannot divide by 0")
            self.expression = ""
        except Exception:
            self.display_var.set("Error")
            self.expression = ""

    def _add_to_history(self, expr: str, result: str):
        self.history.insert(0, (expr, result))
        self._render_history()

    def _render_history(self):
        for widget in self.history_scroll.winfo_children():
            widget.destroy()

        for expr, res in self.history:
            item = ctk.CTkButton(
                self.history_scroll,
                text=f"{expr}\n= {res}",
                anchor="e",
                fg_color=("gray88", "#27272a"),
                hover_color=("gray78", "#3f3f46"),
                text_color=("gray10", "gray90"),
                font=ctk.CTkFont(size=13),
                height=48,
                command=lambda r=res: self._load_from_history(r)
            )
            item.pack(fill="x", pady=3)

    def _load_from_history(self, value: str):
        self.expression = value
        self.display_var.set(value)

    def clear_history(self):
        self.history.clear()
        self._render_history()


if __name__ == "__main__":
    app = ModernCalculator()
    app.mainloop()
