from pathlib import Path
from typing import Optional, List
import threading

import customtkinter as ctk
from tkinter import filedialog, ttk
import pathspec


# -----------------------------
# THEME
# -----------------------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


# -----------------------------
# STYLES (TREE + SCROLLBAR)
# -----------------------------
def setup_styles():
    style = ttk.Style()
    style.theme_use("default")

    # Tree
    style.configure(
        "Treeview",
        background="#020617",
        foreground="#e5e7eb",
        fieldbackground="#020617",
        borderwidth=0,
        rowheight=26,
    )

    style.map(
        "Treeview",
        background=[("selected", "#7c3aed")],
        foreground=[("selected", "#ffffff")],
    )

    style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])

    # Scrollbar
    style.configure(
        "Vertical.TScrollbar",
        background="#111827",
        troughcolor="#020617",
        bordercolor="#020617",
        arrowcolor="#CD65F0",
        width=10,
    )


# -----------------------------
# CORE LOGIC
# -----------------------------
def load_gitignore(root: Path) -> Optional[pathspec.PathSpec]:
    gitignore = root / ".gitignore"
    if not gitignore.exists():
        return None

    with gitignore.open("r", encoding="utf-8") as f:
        return pathspec.PathSpec.from_lines("gitwildmatch", f.read().splitlines())


def build_ignore_spec(ignore_git, ignore_cache, custom_patterns):
    patterns = []

    if ignore_git:
        patterns.append(".git/")

    if ignore_cache:
        patterns.extend(
            [
                ".ruff_cache/",
                "__pycache__/",
                ".mypy_cache/",
                ".pytest_cache/",
            ]
        )

    patterns.extend(custom_patterns)

    return pathspec.PathSpec.from_lines("gitwildmatch", patterns)


def is_ignored(path: Path, root: Path, gitignore_spec, default_spec):
    rel = path.relative_to(root).as_posix()
    if path.is_dir():
        rel += "/"

    if default_spec and default_spec.match_file(rel):
        return True

    if gitignore_spec and gitignore_spec.match_file(rel):
        return True

    return False


# -----------------------------
# GUI
# -----------------------------
class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Tree Viewer")
        self.geometry("1100x750")

        setup_styles()

        self.selected_path: Optional[Path] = None

        self.bg = "#020617"
        self.card = "#0f172a"
        self.accent = "#CD65F0"
        self.muted = "#94a3b8"

        self.configure(fg_color=self.bg)

        self.build_ui()

    def build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)

        # HEADER
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=30, pady=(20, 10), sticky="ew")

        ctk.CTkLabel(
            header,
            text="📁 Gitignore Tree Viewer",
            font=ctk.CTkFont(size=28, weight="bold"),
        ).pack(anchor="w")

        ctk.CTkLabel(
            header, text="Clean project structure visualisation", text_color=self.muted
        ).pack(anchor="w")

        # PATH
        self.path_label = ctk.CTkLabel(
            self, text="No folder selected", text_color=self.muted
        )
        self.path_label.grid(row=1, column=0, padx=30, sticky="w")

        # CONTROLS
        controls = ctk.CTkFrame(self, fg_color=self.card, corner_radius=16)
        controls.grid(row=2, column=0, padx=30, pady=10, sticky="ew")

        controls.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkButton(
            controls,
            text="📂 Select Folder",
            fg_color=self.accent,
            command=self.select_folder,
        ).grid(row=0, column=0, padx=10, pady=10, sticky="ew")

        ctk.CTkButton(controls, text="⚡ Generate", command=self.generate_tree).grid(
            row=0, column=1, padx=10, pady=10, sticky="ew"
        )

        ctk.CTkButton(controls, text="💾 Save", command=self.save_output).grid(
            row=0, column=2, padx=10, pady=10, sticky="ew"
        )

        ctk.CTkButton(controls, text="📋 Copy", command=self.copy_output).grid(
            row=0, column=3, padx=10, pady=10, sticky="ew"
        )

        # -----------------------------
        # FILTER SECTION (FIXED LAYOUT)
        # -----------------------------
        filter_card = ctk.CTkFrame(self, fg_color=self.card, corner_radius=16)
        filter_card.grid(row=3, column=0, padx=30, pady=10, sticky="ew")

        # Toggles row
        toggle_row = ctk.CTkFrame(filter_card, fg_color="transparent")
        toggle_row.pack(anchor="w", padx=15, pady=(10, 5))

        self.ignore_git = ctk.BooleanVar(value=True)
        self.ignore_cache = ctk.BooleanVar(value=True)

        ctk.CTkSwitch(toggle_row, text="Ignore .git", variable=self.ignore_git).pack(
            side="left", padx=10
        )
        ctk.CTkSwitch(
            toggle_row, text="Ignore cache folders", variable=self.ignore_cache
        ).pack(side="left", padx=10)

        # Custom ignore input
        self.custom_ignore = ctk.CTkEntry(
            filter_card, placeholder_text="Custom ignores (e.g. *.log, temp/, file.txt)"
        )
        self.custom_ignore.pack(fill="x", padx=15, pady=(5, 15))

        # OUTPUT
        output_card = ctk.CTkFrame(self, fg_color=self.card, corner_radius=16)
        output_card.grid(row=4, column=0, padx=30, pady=10, sticky="nsew")

        output_card.grid_rowconfigure(0, weight=1)
        output_card.grid_columnconfigure(0, weight=1)

        tree_container = ctk.CTkFrame(output_card, fg_color="#010409", corner_radius=12)
        tree_container.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        tree_container.grid_rowconfigure(0, weight=1)
        tree_container.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(tree_container, show="tree")
        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(
            tree_container, style="Vertical.TScrollbar", command=self.tree.yview
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # STATUS
        self.status = ctk.CTkLabel(self, text="Ready", text_color=self.muted)
        self.status.grid(row=5, column=0, padx=30, pady=(0, 10), sticky="w")

    # -----------------------------
    # ACTIONS
    # -----------------------------
    def select_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.selected_path = Path(path)
            self.path_label.configure(text=str(self.selected_path))
            self.status.configure(text="Folder selected")

    def generate_tree(self):
        if not self.selected_path:
            self.status.configure(text="❌ Select folder first")
            return

        self.status.configure(text="⏳ Generating...")
        threading.Thread(target=self._worker).start()

    def _worker(self):
        gitignore = load_gitignore(self.selected_path)

        custom_patterns = [
            p.strip() for p in self.custom_ignore.get().split(",") if p.strip()
        ]

        default = build_ignore_spec(
            self.ignore_git.get(), self.ignore_cache.get(), custom_patterns
        )

        self.after(0, self.populate_tree, gitignore, default)

    def populate_tree(self, gitignore, default):
        self.tree.delete(*self.tree.get_children())

        def insert(parent, path: Path):
            icon = "📁" if path.is_dir() else "📄"
            node = self.tree.insert(parent, "end", text=f"{icon} {path.name}")

            if path.is_dir():
                try:
                    for child in sorted(
                        path.iterdir(), key=lambda p: (p.is_file(), p.name.lower())
                    ):
                        if not is_ignored(
                            child, self.selected_path, gitignore, default
                        ):
                            insert(node, child)
                except PermissionError:
                    pass

        root = self.tree.insert(
            "", "end", text=f"📁 {self.selected_path.name}", open=True
        )

        for entry in sorted(
            self.selected_path.iterdir(), key=lambda p: (p.is_file(), p.name.lower())
        ):
            if not is_ignored(entry, self.selected_path, gitignore, default):
                insert(root, entry)

        self.status.configure(text="✅ Done")

    def save_output(self):
        file = filedialog.asksaveasfilename(defaultextension=".txt")
        if not file:
            return

        lines = []
        self._collect_tree("", "", lines)
        Path(file).write_text("\n".join(lines), encoding="utf-8")

        self.status.configure(text="Saved")

    def copy_output(self):
        lines = []
        self._collect_tree("", "", lines)

        self.clipboard_clear()
        self.clipboard_append("\n".join(lines))
        self.status.configure(text="Copied")

    def _collect_tree(self, parent, prefix, output):
        children = self.tree.get_children(parent)
        for i, child in enumerate(children):
            is_last = i == len(children) - 1
            connector = "└── " if is_last else "├── "

            text = self.tree.item(child, "text").replace("📁 ", "").replace("📄 ", "")
            output.append(prefix + connector + text)

            extension = "    " if is_last else "│   "
            self._collect_tree(child, prefix + extension, output)


# -----------------------------
# RUN
# -----------------------------
if __name__ == "__main__":
    app = App()
    app.mainloop()
