import tkinter as tk
from tkinter import simpledialog, filedialog
from calculator import Calculator


class CalculatorGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Scientific Calculator')
        self.geometry('420x520')
        self.calc = Calculator()

        self.display_var = tk.StringVar()
        self.display = tk.Entry(self, textvariable=self.display_var, font=('Segoe UI', 18), justify='right')
        self.display.pack(fill='x', padx=8, pady=8)

        self.result_var = tk.StringVar()
        self.result_label = tk.Label(self, textvariable=self.result_var, anchor='e', font=('Segoe UI', 14))
        self.result_label.pack(fill='x', padx=8)

        buttons = [
            ['7', '8', '9', '/', 'sin'],
            ['4', '5', '6', '*', 'cos'],
            ['1', '2', '3', '-', 'tan'],
            ['0', '.', '^', '+', 'sqrt'],
            ['(', ')', 'ans', 'perc', 'fact'],
            ['DEG', 'RAD', 'GRAD', 'Mstore', 'Mrecall'],
            ['CLR', 'DEL', 'history', 'eval', 'exit']
        ]

        for r, row in enumerate(buttons):
            frame = tk.Frame(self)
            frame.pack(fill='x', padx=8)
            for c, label in enumerate(row):
                btn = tk.Button(frame, text=label, width=7, height=2, command=lambda l=label: self.on_button(l))
                btn.pack(side='left', padx=4, pady=4)

        self.display.bind('<Return>', lambda e: self.do_eval())

    def on_button(self, label):
        if label == 'CLR':
            self.display_var.set('')
            self.result_var.set('')
            return
        if label == 'DEL':
            s = self.display_var.get()
            self.display_var.set(s[:-1])
            return
        if label == 'eval':
            self.do_eval()
            return
        if label == 'exit':
            self.destroy()
            return
        if label in ('DEG', 'RAD', 'GRAD'):
            try:
                self.calc.set_mode(label)
                self.result_var.set('Mode: ' + self.calc.mode)
            except Exception as e:
                self.result_var.set('Error: ' + str(e))
            return
        if label == 'Mstore':
            key = 'M'
            try:
                val = self.calc.last
                self.calc.store_memory(key, val)
                self.result_var.set(f'stored {val} in {key}')
            except Exception as e:
                self.result_var.set('Error: ' + str(e))
            return
        if label == 'Mrecall':
            val = self.calc.recall_memory('M')
            self.display_var.set(self.display_var.get() + str(val))
            return
        if label == 'history':
            txt = '\n'.join(f"{e} => {v}" for e, v in self.calc.history[-10:])
            self.result_var.set(txt)
            return
        if label == 'Quad':
            a = simpledialog.askfloat('Quadratic', 'a:')
            b = simpledialog.askfloat('Quadratic', 'b:')
            c = simpledialog.askfloat('Quadratic', 'c:')
            if a is None or b is None or c is None:
                return
            try:
                roots = self.calc.quad(a, b, c)
                self.result_var.set(str(roots))
            except Exception as e:
                self.result_var.set('Error: ' + str(e))
            return
        if label == 'Save':
            path = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('JSON','*.json')])
            if path:
                try:
                    self.calc.save_state(path)
                    self.result_var.set('Saved to ' + path)
                except Exception as e:
                    self.result_var.set('Error: ' + str(e))
            return
        if label == 'Load':
            path = filedialog.askopenfilename(filetypes=[('JSON','*.json')])
            if path:
                try:
                    self.calc.load_state(path)
                    self.result_var.set('Loaded from ' + path)
                except Exception as e:
                    self.result_var.set('Error: ' + str(e))
            return
        if label == 'perc':
            self.display_var.set(self.display_var.get() + '%')
            return
        # default: append label
        if label == 'ans':
            self.display_var.set(self.display_var.get() + 'ans')
        else:
            self.display_var.set(self.display_var.get() + label)

    def do_eval(self):
        expr = self.display_var.get().strip()
        if not expr:
            return
        try:
            res = self.calc.evaluate(expr)
            self.result_var.set(str(res))
        except Exception as e:
            self.result_var.set('Error: ' + str(e))


if __name__ == '__main__':
    app = CalculatorGUI()
    app.mainloop()
