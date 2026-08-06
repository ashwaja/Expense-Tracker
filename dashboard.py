"""Main CustomTkinter application and finance workspace."""
import csv
from datetime import date
from pathlib import Path
from tkinter import ttk, messagebox, filedialog

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from config import APP_NAME, PRIMARY_COLOR, EXPENSE_CATEGORIES, PAYMENT_MODES
from services import finance, session
from utils import parse_amount, parse_date, money


class ExpenseTrackerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1240x760")
        self.minsize(1050, 650)
        self.user = None
        self.current_frame = None

    def show_login(self):
        self._clear()
        from ui.login import LoginFrame
        LoginFrame(self, self.start_workspace, self.show_register).pack(fill="both", expand=True)

    def show_register(self):
        self._clear()
        from ui.register import RegisterFrame
        RegisterFrame(self, self.show_login).pack(fill="both", expand=True)

    def start_workspace(self, user):
        self.user = user
        session.start(user)
        self._clear()
        self.sidebar = ctk.CTkFrame(self, width=210, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        ctk.CTkLabel(self.sidebar, text="EXPENSE\nTRACKER", font=ctk.CTkFont(size=21, weight="bold"), justify="left").pack(anchor="w", padx=25, pady=(30, 40))
        self.nav_buttons = {}
        for label, action in [("Overview", self.show_overview), ("Income", self.show_income), ("Expenses", self.show_expenses), ("Budgets", self.show_budgets), ("Reports & Export", self.show_reports)]:
            button = ctk.CTkButton(self.sidebar, text=label, anchor="w", fg_color="transparent", hover_color=("#DCE5FF", "#27385F"), text_color=("#23304D", "#E6EBF8"), height=42, command=action)
            button.pack(fill="x", padx=14, pady=3)
            self.nav_buttons[label] = button
        ctk.CTkLabel(self.sidebar, text=f"Signed in as\n{user['full_name']}", justify="left", text_color="gray").pack(side="bottom", anchor="w", padx=22, pady=(0, 9))
        ctk.CTkButton(self.sidebar, text="Sign out", fg_color="transparent", text_color="#D95763", anchor="w", command=self.logout).pack(side="bottom", fill="x", padx=14, pady=(0, 20))
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(side="left", fill="both", expand=True, padx=24, pady=20)
        self.show_overview()

    def _clear(self):
        for child in self.winfo_children(): child.destroy()

    def logout(self):
        session.clear(); self.user = None; self.show_login()

    def _page(self, title, subtitle, active):
        for button in self.nav_buttons.values(): button.configure(fg_color="transparent")
        self.nav_buttons[active].configure(fg_color=PRIMARY_COLOR, text_color="white")
        for child in self.content.winfo_children(): child.destroy()
        page = ctk.CTkFrame(self.content, fg_color="transparent")
        page.pack(fill="both", expand=True)
        ctk.CTkLabel(page, text=title, font=ctk.CTkFont(size=27, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(page, text=subtitle, text_color="gray").pack(anchor="w", pady=(0, 18))
        return page

    def _cards(self, parent, values):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=(0, 15))
        for label, amount, tone in values:
            card = ctk.CTkFrame(row, corner_radius=13)
            card.pack(side="left", fill="x", expand=True, padx=(0, 12))
            ctk.CTkLabel(card, text=label.upper(), text_color="gray", font=ctk.CTkFont(size=11, weight="bold")).pack(anchor="w", padx=17, pady=(14, 2))
            ctk.CTkLabel(card, text=money(amount), text_color=tone, font=ctk.CTkFont(size=23, weight="bold")).pack(anchor="w", padx=17, pady=(0, 15))

    def show_overview(self):
        page = self._page("Financial overview", "A snapshot of your money, updated from your ledger.", "Overview")
        try: summary = finance.dashboard_summary(self.user["user_id"])
        except Exception as exc: return self._error(page, exc)
        self._cards(page, [("Total income", summary["income"], "#1FAD70"), ("Total expenses", summary["expense"], "#E04F5F"), ("Available balance", summary["balance"], PRIMARY_COLOR), ("This month spent", summary["monthly_expense"], "#D08B18")])
        body = ctk.CTkFrame(page, fg_color="transparent")
        body.pack(fill="both", expand=True)
        chart_card = ctk.CTkFrame(body)
        chart_card.pack(side="left", fill="both", expand=True, padx=(0, 12))
        ctk.CTkLabel(chart_card, text="This month's spending", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=18, pady=15)
        figure = Figure(figsize=(5, 3.4), dpi=100, facecolor="#FFFFFF")
        axis = figure.add_subplot(111)
        rows = summary["categories"]
        if rows:
            axis.pie([float(r["amount"]) for r in rows], labels=[r["category"] for r in rows], autopct="%1.0f%%", textprops={"fontsize": 9}, colors=["#3563E9", "#1FAD70", "#D08B18", "#E04F5F", "#8D69D9", "#35A4A4"])
        else:
            axis.text(.5, .5, "No expenses recorded this month", ha="center", va="center")
            axis.set_axis_off()
        FigureCanvasTkAgg(figure, master=chart_card).get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(0, 12))
        budget_card = ctk.CTkFrame(body, width=285)
        budget_card.pack(side="left", fill="both")
        ctk.CTkLabel(budget_card, text="Budget watch", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=18, pady=15)
        for budget in finance.list_budgets(self.user["user_id"])[:5]:
            spent, limit = float(budget["spent"]), float(budget["monthly_limit"])
            ctk.CTkLabel(budget_card, text=f"{budget['category']}  {money(spent)} / {money(limit)}").pack(anchor="w", padx=18, pady=(7, 2))
            ctk.CTkProgressBar(budget_card, progress_color="#E04F5F" if spent > limit else PRIMARY_COLOR).pack(fill="x", padx=18, pady=(0, 4))
            budget_card.winfo_children()[-1].set(min(spent / limit, 1) if limit else 0)

    def _error(self, parent, exc):
        ctk.CTkLabel(parent, text=f"Could not load data\n{exc}", text_color="#E04F5F", justify="left").pack(anchor="w", pady=25)

    def _tree(self, parent, columns, widths):
        style = ttk.Style(); style.theme_use("clam")
        style.configure("Finance.Treeview", rowheight=30, font=("Segoe UI", 10), background="#FFFFFF", fieldbackground="#FFFFFF")
        tree = ttk.Treeview(parent, columns=columns, show="headings", style="Finance.Treeview")
        for col, width in zip(columns, widths): tree.heading(col, text=col.replace("_", " ").title()); tree.column(col, width=width, anchor="w")
        tree.pack(fill="both", expand=True)
        return tree

    def show_income(self):
        page = self._page("Income", "Track salary, freelance work, investments, and any other earnings.", "Income")
        self._ledger_page(page, "income")

    def show_expenses(self):
        page = self._page("Expenses", "Capture every transaction and keep spending in view.", "Expenses")
        self._ledger_page(page, "expense")

    def _ledger_page(self, page, kind):
        selected = {"id": None}
        form = ctk.CTkFrame(page)
        form.pack(fill="x", pady=(0, 14))
        labels = ["Source" if kind == "income" else "Category", "Amount", "Date (YYYY-MM-DD)"]
        entries = {}
        for index, label in enumerate(labels):
            ctk.CTkLabel(form, text=label).grid(row=0, column=index, sticky="w", padx=12, pady=(11, 3))
            if label == "Category": widget = ctk.CTkOptionMenu(form, values=EXPENSE_CATEGORIES)
            else: widget = ctk.CTkEntry(form, width=150)
            widget.grid(row=1, column=index, padx=12, pady=(0, 12)); entries[label] = widget
        if kind == "expense":
            ctk.CTkLabel(form, text="Payment method").grid(row=0, column=3, sticky="w", padx=12, pady=(11, 3))
            entries["Payment"] = ctk.CTkOptionMenu(form, values=PAYMENT_MODES); entries["Payment"].grid(row=1, column=3, padx=12, pady=(0, 12))
        ctk.CTkLabel(form, text="Description").grid(row=0, column=4, sticky="w", padx=12, pady=(11, 3))
        entries["Description"] = ctk.CTkEntry(form, width=200); entries["Description"].grid(row=1, column=4, padx=12, pady=(0, 12))
        entries["Date (YYYY-MM-DD)"].insert(0, date.today().isoformat())
        table_frame = ctk.CTkFrame(page); table_frame.pack(fill="both", expand=True)
        cols = ["ID", "Source" if kind == "income" else "Category", "Amount"] + (["Payment"] if kind == "expense" else []) + ["Date", "Description"]
        tree = self._tree(table_frame, cols, [55, 150, 110] + ([120] if kind == "expense" else []) + [115, 350])

        def refresh():
            tree.delete(*tree.get_children())
            data = finance.list_income(self.user["user_id"]) if kind == "income" else finance.list_expenses(self.user["user_id"])
            for row in data:
                vals = [row[f"{kind}_id"], row["source"] if kind == "income" else row["category"], money(row["amount"])]
                if kind == "expense": vals.append(row["payment_mode"])
                vals += [row[f"{kind}_date"].isoformat(), row["description"] or ""]
                tree.insert("", "end", values=vals)

        def clear_form():
            selected["id"] = None
            for key, widget in entries.items():
                if isinstance(widget, ctk.CTkEntry): widget.delete(0, "end")
            entries["Date (YYYY-MM-DD)"].insert(0, date.today().isoformat())

        def save():
            try:
                amount, trans_date = parse_amount(entries["Amount"].get()), parse_date(entries["Date (YYYY-MM-DD)"].get())
                if kind == "income":
                    source = entries["Source"].get().strip()
                    if not source: raise ValueError("Source is required.")
                    finance.save_income(self.user["user_id"], source, amount, trans_date, entries["Description"].get().strip(), selected["id"])
                else:
                    finance.save_expense(self.user["user_id"], entries["Category"].get(), amount, entries["Payment"].get(), trans_date, entries["Description"].get().strip(), selected["id"])
                clear_form(); refresh()
            except Exception as exc: messagebox.showerror("Could not save", str(exc))

        def load_selected(_=None):
            item = tree.focus()
            if not item: return
            values = tree.item(item, "values"); selected["id"] = int(values[0])
            index = 1
            target = "Source" if kind == "income" else "Category"
            if isinstance(entries[target], ctk.CTkEntry): entries[target].delete(0, "end"); entries[target].insert(0, values[index])
            else: entries[target].set(values[index])
            entries["Amount"].delete(0, "end"); entries["Amount"].insert(0, values[2].replace("₹", "").replace(",", ""))
            if kind == "expense": entries["Payment"].set(values[3]); index = 3
            entries["Date (YYYY-MM-DD)"].delete(0, "end"); entries["Date (YYYY-MM-DD)"].insert(0, values[index + 1])
            entries["Description"].delete(0, "end"); entries["Description"].insert(0, values[index + 2])

        def remove():
            if not selected["id"]: return messagebox.showwarning("Select a row", "Select a transaction to delete.")
            if messagebox.askyesno("Delete transaction", "Permanently delete this transaction?"):
                (finance.delete_income if kind == "income" else finance.delete_expense)(self.user["user_id"], selected["id"]); clear_form(); refresh()
        actions = ctk.CTkFrame(page, fg_color="transparent"); actions.pack(fill="x", pady=12)
        ctk.CTkButton(actions, text="Save transaction", command=save).pack(side="left", padx=(0, 8))
        ctk.CTkButton(actions, text="Clear", fg_color="#718096", command=clear_form).pack(side="left", padx=8)
        ctk.CTkButton(actions, text="Delete selected", fg_color="#D95763", command=remove).pack(side="left", padx=8)
        tree.bind("<<TreeviewSelect>>", load_selected); refresh()

    def show_budgets(self):
        page = self._page("Budgets", "Set monthly category limits; adding a category again updates its limit.", "Budgets")
        form = ctk.CTkFrame(page); form.pack(fill="x", pady=(0, 14))
        category = ctk.CTkOptionMenu(form, values=EXPENSE_CATEGORIES); category.pack(side="left", padx=12, pady=12)
        limit = ctk.CTkEntry(form, width=160, placeholder_text="Monthly limit"); limit.pack(side="left", padx=6)
        table_frame = ctk.CTkFrame(page); table_frame.pack(fill="both", expand=True)
        tree = self._tree(table_frame, ["ID", "Category", "Monthly Limit", "Spent This Month", "Remaining"], [60, 180, 160, 180, 160])
        selected = {"id": None}
        def refresh():
            tree.delete(*tree.get_children())
            for r in finance.list_budgets(self.user["user_id"]):
                tree.insert("", "end", values=[r["budget_id"], r["category"], money(r["monthly_limit"]), money(r["spent"]), money(float(r["monthly_limit"]) - float(r["spent"]))])
        def save():
            try: finance.save_budget(self.user["user_id"], category.get(), parse_amount(limit.get())); limit.delete(0, "end"); refresh()
            except Exception as exc: messagebox.showerror("Could not save budget", str(exc))
        def select(_=None):
            values = tree.item(tree.focus(), "values")
            if values: selected["id"] = int(values[0]); category.set(values[1]); limit.delete(0, "end"); limit.insert(0, values[2].replace("₹", "").replace(",", ""))
        def remove():
            if selected["id"] and messagebox.askyesno("Delete budget", "Remove this budget limit?"): finance.delete_budget(self.user["user_id"], selected["id"]); refresh()
        ctk.CTkButton(form, text="Save budget", command=save).pack(side="left", padx=12)
        ctk.CTkButton(form, text="Delete selected", fg_color="#D95763", command=remove).pack(side="left")
        tree.bind("<<TreeviewSelect>>", select); refresh()

    def show_reports(self):
        page = self._page("Reports & export", "Filter your ledger and export the results as a CSV file.", "Reports & Export")
        filters = ctk.CTkFrame(page); filters.pack(fill="x", pady=(0, 14))
        ctk.CTkLabel(filters, text="From").pack(side="left", padx=(12, 4)); from_entry = ctk.CTkEntry(filters, width=125, placeholder_text="YYYY-MM-DD"); from_entry.pack(side="left", padx=4, pady=12)
        ctk.CTkLabel(filters, text="To").pack(side="left", padx=(10, 4)); to_entry = ctk.CTkEntry(filters, width=125, placeholder_text="YYYY-MM-DD"); to_entry.pack(side="left", padx=4)
        table_frame = ctk.CTkFrame(page); table_frame.pack(fill="both", expand=True)
        tree = self._tree(table_frame, ["Type", "Category / Source", "Amount", "Date", "Description"], [110, 200, 130, 120, 400])
        rows = []
        def load():
            nonlocal rows
            try:
                start = parse_date(from_entry.get()) if from_entry.get().strip() else None
                end = parse_date(to_entry.get()) if to_entry.get().strip() else None
                rows = finance.report_rows(self.user["user_id"], start, end); tree.delete(*tree.get_children())
                for r in rows: tree.insert("", "end", values=[r["type"], r["category"], money(r["amount"]), r["transaction_date"].isoformat(), r["description"] or ""])
            except Exception as exc: messagebox.showerror("Could not load report", str(exc))
        def export():
            if not rows: return messagebox.showwarning("Nothing to export", "Load at least one report row first.")
            filename = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="expense-tracker-report.csv", filetypes=[("CSV files", "*.csv")])
            if filename:
                with open(filename, "w", newline="", encoding="utf-8-sig") as file:
                    writer = csv.writer(file); writer.writerow(["Type", "Category / Source", "Amount", "Date", "Description"])
                    writer.writerows([[r["type"], r["category"], r["amount"], r["transaction_date"], r["description"] or ""] for r in rows])
                messagebox.showinfo("Export complete", f"Saved {len(rows)} rows to:\n{filename}")
        ctk.CTkButton(filters, text="Apply filters", command=load).pack(side="left", padx=12)
        ctk.CTkButton(filters, text="Export CSV", fg_color="#1FAD70", command=export).pack(side="left")
        load()
