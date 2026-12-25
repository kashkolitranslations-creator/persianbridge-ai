"""Offline bilingual desktop interface. Requires Python with Tk support."""

import tkinter as tk
from tkinter import ttk

from persianbridge import check_translation, normalize


def main():
    root = tk.Tk()
    root.title("PersianBridge AI | پل فارسی")
    root.geometry("800x600")
    root.columnconfigure(0, weight=1)
    root.rowconfigure(1, weight=1)
    root.rowconfigure(3, weight=1)
    ttk.Label(root, text="Source text | متن مبدأ").grid(row=0, column=0, sticky="w")
    source = tk.Text(root, wrap="word", undo=True)
    source.grid(row=1, column=0, sticky="nsew")
    ttk.Label(root, text="Target text | متن مقصد").grid(row=2, column=0, sticky="w")
    target = tk.Text(root, wrap="word", undo=True)
    target.grid(row=3, column=0, sticky="nsew")
    result = tk.StringVar(value="Ready | آماده")

    def check():
        warnings = check_translation(
            source.get("1.0", "end-1c"), target.get("1.0", "end-1c")
        )
        labels = {
            "empty_source": "Missing source | متن مبدأ خالی است",
            "currency_mismatch": "Currency | اختلاف ارز",
            "date_mismatch": "Date | اختلاف تاریخ",
            "percent_mismatch": "Percentage sign | اختلاف نشانه درصد",
            "empty_target": "Missing target | متن مقصد خالی است",
            "number_mismatch": "Number mismatch | اختلاف اعداد",
        }
        result.set(
            "\n".join(labels.get(w, w) for w in warnings)
            or "No heuristic warnings | هشدار مقدماتی یافت نشد"
        )

    def clean():
        value = normalize(target.get("1.0", "end-1c"))
        target.delete("1.0", "end")
        target.insert("1.0", value)

    controls = ttk.Frame(root)
    controls.grid(row=4, column=0, sticky="ew")
    ttk.Button(controls, text="Check | بررسی", command=check).pack(side="left")
    ttk.Button(controls, text="Normalize target | یکسان‌سازی", command=clean).pack(
        side="left"
    )
    ttk.Label(root, textvariable=result, wraplength=740).grid(
        row=5, column=0, sticky="w"
    )
    ttk.Label(
        root, text="Heuristic checks only; not a translation accuracy verdict."
    ).grid(row=6, column=0, sticky="w")
    root.mainloop()


if __name__ == "__main__":
    main()
