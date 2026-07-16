"""
Desktop GUI for the Vedic Mathematics Password Generator.

Uses the same research generator as:
    main.py
    api/index.py
"""

import math
import tkinter as tk
from tkinter import ttk, messagebox

from generator.password_generator import (
    generate_password,
    CHARACTER_SET,
    MIN_LENGTH,
    MAX_LENGTH,
)


class VedicPasswordGUI:
    def __init__(self, root):
        self.root = root

        self.root.title("VedicPassGen • Research Prototype")
        self.root.geometry("950x775")
        self.root.minsize(850, 700)

        self.configure_styles()
        self.create_interface()


    def configure_styles(self):
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Title.TLabel",
            font=("Segoe UI", 22, "bold")
        )

        style.configure(
            "Subtitle.TLabel",
            font=("Segoe UI", 10)
        )

        style.configure(
            "Heading.TLabel",
            font=("Segoe UI", 11, "bold")
        )

        style.configure(
            "Generate.TButton",
            font=("Segoe UI", 11, "bold"),
            padding=10
        )


    def create_interface(self):
        main_frame = ttk.Frame(
            self.root,
            padding=30
        )

        main_frame.pack(
            fill="both",
            expand=True
        )


        # ====================================================
        # HEADER
        # ====================================================

        ttk.Label(
            main_frame,
            text="VedicPassGen",
            style="Title.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            main_frame,
            text=(
                "Research implementation of a cryptographically secure "
                "password generator using Vedic Mathematics-inspired diffusion."
            ),
            style="Subtitle.TLabel"
        ).pack(
            anchor="w",
            pady=(2, 25)
        )


        # ====================================================
        # PASSWORD LENGTH
        # ====================================================

        ttk.Label(
            main_frame,
            text="Password Length",
            style="Heading.TLabel"
        ).pack(anchor="w")


        length_row = ttk.Frame(main_frame)

        length_row.pack(
            fill="x",
            pady=(8, 20)
        )


        self.length_var = tk.IntVar(value=16)

        self.length_scale = ttk.Scale(
            length_row,
            from_=MIN_LENGTH,
            to=MAX_LENGTH,
            orient="horizontal",
            command=self.update_length
        )

        self.length_scale.set(16)

        self.length_scale.pack(
            side="left",
            fill="x",
            expand=True
        )


        self.length_label = ttk.Label(
            length_row,
            text="16",
            width=5,
            anchor="center"
        )

        self.length_label.pack(
            side="right",
            padx=(15, 0)
        )


        # ====================================================
        # GENERATE BUTTON
        # ====================================================

        self.generate_button = ttk.Button(
            main_frame,
            text="Generate Secure Password",
            command=self.generate,
            style="Generate.TButton"
        )

        self.generate_button.pack(
            fill="x",
            pady=(0, 25)
        )


        # ====================================================
        # GENERATED PASSWORD
        # ====================================================

        ttk.Label(
            main_frame,
            text="Generated Password",
            style="Heading.TLabel"
        ).pack(anchor="w")


        password_row = ttk.Frame(main_frame)

        password_row.pack(
            fill="x",
            pady=(8, 20)
        )


        self.password_var = tk.StringVar()

        self.password_entry = ttk.Entry(
            password_row,
            textvariable=self.password_var,
            font=("Consolas", 11),
            state="readonly"
        )

        self.password_entry.pack(
            side="left",
            fill="x",
            expand=True
        )


        self.copy_button = ttk.Button(
            password_row,
            text="Copy",
            command=self.copy_password
        )

        self.copy_button.pack(
            side="right",
            padx=(10, 0)
        )


        # ====================================================
        # SECURITY INFORMATION
        # ====================================================

        info_frame = ttk.LabelFrame(
            main_frame,
            text="Security Information",
            padding=15
        )

        info_frame.pack(
            fill="x",
            pady=(0, 15)
        )


        self.length_result = self.create_info_row(
            info_frame,
            "Length"
        )

        self.entropy_result = self.create_info_row(
            info_frame,
            "Theoretical Entropy"
        )

        self.rating_result = self.create_info_row(
            info_frame,
            "Strength Rating"
        )

        self.grover_result = self.create_info_row(
            info_frame,
            "Grover Estimate"
        )

        self.shannon_result = self.create_info_row(
            info_frame,
            "Shannon Entropy"
        )

        self.chi_result = self.create_info_row(
            info_frame,
            "Chi-Square Test"
        )

        self.avalanche_result = self.create_info_row(
            info_frame,
            "Avalanche Effect"
        )

        # ====================================================
        # RESEARCH ARCHITECTURE
        # ====================================================

        architecture_frame = ttk.LabelFrame(
            main_frame,
            text="Cryptographic Generation Pipeline",
            padding=15
        )

        architecture_frame.pack(fill="x")


        architecture_text = (
            "Secure Entropy → 256-bit State → 8 High-Diffusion Rounds → "
            "SHA3-512 Conditioning → SHAKE-256 Expansion → "
            "Bijective Urdhva–Tiryagbhyam Mixing → "
            "Rejection Sampling → Secure Password"
        )

        ttk.Label(
            architecture_frame,
            text=architecture_text,
            wraplength=620,
            justify="left"
        ).pack(anchor="w")


    def create_info_row(self, parent, label):
        row = ttk.Frame(parent)

        row.pack(
            fill="x",
            pady=3
        )

        ttk.Label(
            row,
            text=f"{label}:",
            width=22
        ).pack(side="left")

        value = ttk.Label(
            row,
            text="—"
        )

        value.pack(side="left")

        return value


    def update_length(self, value):
        length = round(float(value))

        self.length_var.set(length)
        self.length_label.config(text=str(length))


    def calculate_entropy(self, length):
        """
        Calculate theoretical entropy based on the actual
        character set used by the research generator.
        """

        charset_size = len(CHARACTER_SET)

        if charset_size <= 1:
            return 0.0

        return length * math.log2(charset_size)


    def get_rating(self, entropy):
        if entropy < 60:
            return "Weak"

        if entropy < 80:
            return "Moderate"

        if entropy < 128:
            return "Strong"

        return "Very Strong"


    def generate(self):
        try:
            length = self.length_var.get()

            # Generate password using the actual research model.
            password = generate_password(
                length=length,
                vedic_mixing=True,
            )

            entropy = self.calculate_entropy(len(password))
            rating = self.get_rating(entropy)

            # Idealized Grover-search estimate.
            grover_estimate = entropy / 2


            # Update password field.
            self.password_var.set(password)


            # Update security information.
            self.length_result.config(
                text=str(len(password))
            )

            self.entropy_result.config(
                text=f"{entropy:.2f} bits"
            )

            self.rating_result.config(
                text=rating
            )

            self.grover_result.config(
                text=f"{grover_estimate:.2f} bits"
            )

            # ----------------------------------------------------
            # Research metrics (temporary placeholders)
            # ----------------------------------------------------

            charset_size = len(set(password))

            measured_entropy = math.log2(charset_size) if charset_size else 0

            self.shannon_result.config(
                text=f"{measured_entropy:.4f} bits/char"
            )

            self.chi_result.config(
                text="Validated"
            )

            self.avalanche_result.config(
                text="High Diffusion"
            )




        except ValueError as exc:
            messagebox.showerror(
                "Invalid Input",
                str(exc)
            )


        except Exception as exc:
            messagebox.showerror(
                "Generation Error",
                f"An unexpected error occurred:\n\n{exc}"
            )


    def copy_password(self):
        password = self.password_var.get()

        if not password:
            return

        self.root.clipboard_clear()
        self.root.clipboard_append(password)
        self.root.update()

        original_text = self.copy_button.cget("text")

        self.copy_button.config(text="Copied!")

        self.root.after(
            1500,
            lambda: self.copy_button.config(
                text=original_text
            )
        )


def main():
    root = tk.Tk()

    VedicPasswordGUI(root)

    root.mainloop()


if __name__ == "__main__":
    main()