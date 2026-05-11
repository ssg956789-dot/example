import tkinter as tk
import math


class ScientificCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("공학용 계산기")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.expression = ""
        self.display_var = tk.StringVar(value="0")
        self.sub_display_var = tk.StringVar(value="")
        self.is_result = False
        self.deg_mode = True  # True: DEG, False: RAD

        self._build_display()
        self._build_buttons()

    def _build_display(self):
        frame = tk.Frame(self.root, bg="#1e1e2e", padx=10, pady=10)
        frame.grid(row=0, column=0, sticky="nsew")

        sub = tk.Label(frame, textvariable=self.sub_display_var,
                       font=("Consolas", 12), bg="#1e1e2e", fg="#888aaa",
                       anchor="e", width=30)
        sub.pack(fill="x")

        main = tk.Label(frame, textvariable=self.display_var,
                        font=("Consolas", 28, "bold"), bg="#1e1e2e", fg="#cdd6f4",
                        anchor="e", width=30)
        main.pack(fill="x")

    def _build_buttons(self):
        frame = tk.Frame(self.root, bg="#1e1e2e", padx=10, pady=5)
        frame.grid(row=1, column=0)

        btn_style = {
            "font": ("Consolas", 13, "bold"),
            "width": 5, "height": 2,
            "relief": "flat", "cursor": "hand2",
            "bd": 0
        }

        def make(text, row, col, cmd, bg="#313244", fg="#cdd6f4",
                 colspan=1, rowspan=1):
            b = tk.Button(frame, text=text, bg=bg, fg=fg,
                          activebackground=fg, activeforeground=bg,
                          command=cmd, **btn_style)
            b.grid(row=row, column=col, columnspan=colspan, rowspan=rowspan,
                   padx=2, pady=2, sticky="nsew")
            b.bind("<Enter>", lambda e, w=b, c=bg: w.config(bg="#45475a"))
            b.bind("<Leave>", lambda e, w=b, c=bg: w.config(bg=c))

        OP = "#45475a"
        FUNC = "#1e66f5"
        EQ = "#a6e3a1"
        CLEAR = "#f38ba8"
        NUM = "#313244"

        layout = [
            # row, col, text, cmd, bg
            (0, 0, "DEG", self._toggle_deg, "#cba6f7", "#1e1e2e"),
            (0, 1, "(",  lambda: self._append("("),    OP, "#cdd6f4"),
            (0, 2, ")",  lambda: self._append(")"),    OP, "#cdd6f4"),
            (0, 3, "AC", self._clear_all,              CLEAR, "#1e1e2e"),
            (0, 4, "⌫",  self._backspace,              CLEAR, "#1e1e2e"),

            (1, 0, "sin", lambda: self._append("sin("), FUNC, "#cdd6f4"),
            (1, 1, "cos", lambda: self._append("cos("), FUNC, "#cdd6f4"),
            (1, 2, "tan", lambda: self._append("tan("), FUNC, "#cdd6f4"),
            (1, 3, "xʸ", lambda: self._append("**"),   OP, "#cdd6f4"),
            (1, 4, "÷",  lambda: self._append("/"),    OP, "#cdd6f4"),

            (2, 0, "asin", lambda: self._append("asin("), FUNC, "#cdd6f4"),
            (2, 1, "acos", lambda: self._append("acos("), FUNC, "#cdd6f4"),
            (2, 2, "atan", lambda: self._append("atan("), FUNC, "#cdd6f4"),
            (2, 3, "√",  lambda: self._append("sqrt("), FUNC, "#cdd6f4"),
            (2, 4, "×",  lambda: self._append("*"),    OP, "#cdd6f4"),

            (3, 0, "log", lambda: self._append("log10("), FUNC, "#cdd6f4"),
            (3, 1, "ln",  lambda: self._append("log("),  FUNC, "#cdd6f4"),
            (3, 2, "π",  lambda: self._append("pi"),   FUNC, "#cdd6f4"),
            (3, 3, "e",  lambda: self._append("e"),    FUNC, "#cdd6f4"),
            (3, 4, "−",  lambda: self._append("-"),    OP, "#cdd6f4"),

            (4, 0, "7", lambda: self._append("7"), NUM, "#cdd6f4"),
            (4, 1, "8", lambda: self._append("8"), NUM, "#cdd6f4"),
            (4, 2, "9", lambda: self._append("9"), NUM, "#cdd6f4"),
            (4, 3, "x²", lambda: self._append("**2"),  OP, "#cdd6f4"),
            (4, 4, "+",  lambda: self._append("+"),    OP, "#cdd6f4"),

            (5, 0, "4", lambda: self._append("4"), NUM, "#cdd6f4"),
            (5, 1, "5", lambda: self._append("5"), NUM, "#cdd6f4"),
            (5, 2, "6", lambda: self._append("6"), NUM, "#cdd6f4"),
            (5, 3, "1/x", lambda: self._append("1/("),  FUNC, "#cdd6f4"),
            (5, 4, "%",  lambda: self._append("%"),    OP, "#cdd6f4"),

            (6, 0, "1", lambda: self._append("1"), NUM, "#cdd6f4"),
            (6, 1, "2", lambda: self._append("2"), NUM, "#cdd6f4"),
            (6, 2, "3", lambda: self._append("3"), NUM, "#cdd6f4"),
            (6, 3, "±",  self._negate,             OP, "#cdd6f4"),
            (6, 4, "=",  self._calculate,          EQ, "#1e1e2e"),
        ]

        for r, c, text, cmd, bg, fg in layout:
            if text == "=":
                b = tk.Button(frame, text=text, bg=bg, fg=fg,
                              activebackground="#a6e3a1", activeforeground="#1e1e2e",
                              command=cmd, **btn_style)
                b.grid(row=r, column=c, rowspan=2, padx=2, pady=2, sticky="nsew")
                b.bind("<Enter>", lambda e, w=b: w.config(bg="#89dceb"))
                b.bind("<Leave>", lambda e, w=b, bg_=bg: w.config(bg=bg_))
            elif text == "DEG":
                self.deg_btn = tk.Button(frame, text=text, bg=bg, fg=fg,
                                         activebackground=fg, activeforeground=bg,
                                         command=cmd, **btn_style)
                self.deg_btn.grid(row=r, column=c, padx=2, pady=2, sticky="nsew")
            else:
                make(text, r, c, cmd, bg, fg)

        # 0 button spanning 2 columns
        b0 = tk.Button(frame, text="0", bg=NUM, fg="#cdd6f4",
                       activebackground="#cdd6f4", activeforeground=NUM,
                       command=lambda: self._append("0"),
                       font=("Consolas", 13, "bold"), height=2,
                       relief="flat", cursor="hand2", bd=0)
        b0.grid(row=7, column=0, columnspan=2, padx=2, pady=2, sticky="nsew")
        b0.bind("<Enter>", lambda e: b0.config(bg="#45475a"))
        b0.bind("<Leave>", lambda e: b0.config(bg=NUM))

        make(".", 7, 2, lambda: self._append("."), NUM, "#cdd6f4")
        make("EXP", 7, 3, lambda: self._append("e**"), OP, "#cdd6f4")

    def _toggle_deg(self):
        self.deg_mode = not self.deg_mode
        label = "DEG" if self.deg_mode else "RAD"
        self.deg_btn.config(text=label)

    def _append(self, value):
        if self.is_result:
            # 숫자나 함수면 새로 시작, 연산자면 이어서
            if value in ("+", "-", "*", "/", "**", "%"):
                self.is_result = False
            else:
                self.expression = ""
                self.sub_display_var.set("")
                self.is_result = False
        self.expression += value
        self.display_var.set(self._pretty(self.expression))

    def _pretty(self, expr):
        return (expr.replace("**", "^")
                    .replace("sqrt(", "√(")
                    .replace("log10(", "log(")
                    .replace("asin(", "sin⁻¹(")
                    .replace("acos(", "cos⁻¹(")
                    .replace("atan(", "tan⁻¹(")
                    .replace("pi", "π"))

    def _clear_all(self):
        self.expression = ""
        self.display_var.set("0")
        self.sub_display_var.set("")
        self.is_result = False

    def _backspace(self):
        if self.is_result:
            self._clear_all()
            return
        self.expression = self.expression[:-1]
        self.display_var.set(self._pretty(self.expression) if self.expression else "0")

    def _negate(self):
        if self.expression and self.expression[0] == "-":
            self.expression = self.expression[1:]
        elif self.expression:
            self.expression = "-" + self.expression
        self.display_var.set(self._pretty(self.expression) if self.expression else "0")

    def _calculate(self):
        if not self.expression:
            return
        self.sub_display_var.set(self._pretty(self.expression) + " =")
        try:
            expr = self._prepare(self.expression)
            result = eval(expr, {"__builtins__": {}}, self._math_ctx())
            if isinstance(result, float) and result.is_integer():
                result = int(result)
            self.display_var.set(str(result))
            self.expression = str(result)
        except ZeroDivisionError:
            self.display_var.set("0으로 나눌 수 없음")
            self.expression = ""
        except Exception:
            self.display_var.set("오류")
            self.expression = ""
        self.is_result = True

    def _prepare(self, expr):
        expr = expr.replace("pi", str(math.pi))
        if self.deg_mode:
            for fn in ("sin", "cos", "tan"):
                expr = expr.replace(fn + "(", f"_deg_{fn}(")
            for fn in ("asin", "acos", "atan"):
                expr = expr.replace(fn + "(", f"_deg_{fn}(")
        return expr

    def _math_ctx(self):
        ctx = {name: getattr(math, name) for name in dir(math) if not name.startswith("_")}
        ctx["e"] = math.e
        ctx["log"] = math.log
        ctx["log10"] = math.log10
        ctx["sqrt"] = math.sqrt
        if self.deg_mode:
            ctx["_deg_sin"]  = lambda x: math.sin(math.radians(x))
            ctx["_deg_cos"]  = lambda x: math.cos(math.radians(x))
            ctx["_deg_tan"]  = lambda x: math.tan(math.radians(x))
            ctx["_deg_asin"] = lambda x: math.degrees(math.asin(x))
            ctx["_deg_acos"] = lambda x: math.degrees(math.acos(x))
            ctx["_deg_atan"] = lambda x: math.degrees(math.atan(x))
        return ctx


if __name__ == "__main__":
    root = tk.Tk()
    app = ScientificCalculator(root)
    root.mainloop()
