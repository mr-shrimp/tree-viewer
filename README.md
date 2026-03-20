# 🌳 Tree Viewer

A modern, Git-aware desktop application for visualizing project folder structures — cleanly, interactively, and without clutter.

Built with a sleek dark UI, **Tree Viewer** respects `.gitignore`, supports custom ignore rules, and provides an intuitive expandable tree similar to modern code editors.

---

## ✨ Features

* 📁 **Interactive Tree View**

  * Expand/collapse folders like a file explorer
  * Clean, structured visualization

* 🧠 **Gitignore Awareness**

  * Automatically respects `.gitignore` rules
  * Uses `gitwildmatch` semantics via `pathspec`

* ⚙️ **Custom Ignore Rules**

  * Add your own patterns:

    * `*.log`
    * `temp/`
    * `file.txt`
  * Combine with `.gitignore` seamlessly

* 🎛️ **Toggle Filters**

  * Ignore `.git` directory
  * Ignore common cache folders:

    * `__pycache__/`
    * `.ruff_cache/`
    * `.mypy_cache/`
    * `.pytest_cache/`

* 📋 **Export Options**

  * Copy tree to clipboard
  * Save as `.txt`

* 🎨 **Modern UI**

  * Dark theme
  * Custom styled tree + scrollbar
  * Smooth layout and spacing

* ⚡ **Responsive**

  * Background threading prevents UI freezing

---

## 📦 Installation

### 🖥️ Option 1 — Use the Installer (Recommended)

Navigate to:

```plaintext
output/TreeViewer_Setup.exe
```

Double-click and follow the setup wizard.

---

### 🧪 Option 2 — Run from Source

#### 1. Install dependencies:

```bash
pip install -r requirements.txt
```

#### 2. Run the app:

```bash
python main.py
```

---

## 🏗️ Project Structure

```plaintext
tree/
├── output/
│   └── TreeViewer_Setup.exe   # Installer
├── icon.ico                   # App icon
├── main.py                    # Main application
├── main.spec                  # PyInstaller config
├── requirements.txt           # Dependencies
└── README.md
```

---

## 🧠 How It Works

### 1. Ignore System

Tree Viewer combines:

```plaintext
1. .gitignore rules
2. Default ignores (optional)
3. Custom user-defined patterns
```

### 2. Pattern Matching

Powered by:

* `pathspec` (`gitwildmatch` syntax)

Supports patterns like:

```plaintext
*.log
build/
node_modules/
.env
```

---

## ✍️ Custom Ignore Usage

Enter multiple patterns in the input field:

```plaintext
*.log, temp/, node_modules/, file.txt
```

> Patterns are comma-separated and automatically trimmed.

---

## 🖥️ UI Overview

* **Header** → App title + description
* **Controls** → Select folder, generate, copy, save
* **Filters** → Toggles + custom ignore input
* **Tree View** → Interactive project explorer
* **Status Bar** → Feedback messages

---

## 🛠️ Build (Executable)

To rebuild the executable:

```bash
pyinstaller --onefile --windowed --icon=icon.ico main.py
```

Output:

```plaintext
dist/
└── main.exe
```

---

## 📦 Create Installer

Use **Inno Setup** to package the `.exe`:

```ini
[Files]
Source: "dist\main.exe"; DestDir: "{app}"
```

Output:

```plaintext
output/
└── TreeViewer_Setup.exe
```

---

## ⚠️ Limitations

* Only reads `.gitignore` from the root directory
* Does not yet support:

  * Nested `.gitignore`
  * Global Git ignore configs

---

## 🚀 Future Improvements

* 🔍 Search & filter within tree
* 📄 File preview panel
* 🧠 Project type detection
* 🌐 Web-based UI (Atlas integration)
* 🏷️ Tag-based ignore system

---

## 👤 Author

Built as part of a growing toolkit for developer productivity and system introspection.

---

## 💡 Tip

For best results, select the **root of your project** so `.gitignore` rules apply correctly.

---

## 🧾 License

MIT License
