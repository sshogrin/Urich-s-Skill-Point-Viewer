import os
import re
import sys
import json
import string
import winreg
import tkinter as tk
from tkinter import ttk, filedialog

# =====================================================================
# 1. USPF CODE DEFINITIONS (Full Names & Maximum Skill Points)
# =====================================================================

ZONE_INFO = {
    "NW": ("The Nowhere Vault", 0, 6),
    "WP": ("The Wailing Prison", 0, 1),
    "AD0": ("Khenarthi's Roost", 0, 6),
    "AD1": ("Auridon", 3, 16),
    "AD2": ("Grahtwood", 3, 16),
    "AD3": ("Greenshade", 3, 16),
    "AD4": ("Malabal Tor", 3, 16),
    "AD5": ("Reaper's March", 3, 16),

    "DC0a": ("Stros M'Kai", 0, 3),
    "DC0b": ("Betnikh", 0, 3),
    "DC1": ("Glenumbra", 4, 16),
    "DC2": ("Stormhaven", 3, 16),
    "DC3": ("Rivenspire", 3, 16),
    "DC4": ("Alik'r Desert", 3, 16),
    "DC5": ("Bangkorai", 3, 16),

    "EP0a": ("Bleakrock Isle", 0, 3),
    "EP0b": ("Bal Foyen", 0, 3),
    "EP1": ("Stonefalls", 3, 16),
    "EP2": ("Deshaan", 3, 16),
    "EP3": ("Shadowfen", 3, 16),
    "EP4": ("Eastmarch", 3, 16),
    "EP5": ("The Rift", 3, 16),

    "CH": ("Coldharbour", 3, 16),
    "CY": ("Cyrodiil", 0, 46),
    "CL": ("Craglorn", 0, 18),
    "IC": ("Imperial City", 1, 13),
    "WR": ("Wrothgar", 3, 17),
    "HB": ("Thieves Guild (Hew's Bane)", 6, 6),
    "GC": ("Dark Brotherhood (Gold Coast)", 8, 6),
    "VV": ("Vvardenfell", 3, 18),
    "CC": ("Clockwork City", 8, 6),
    "SU": ("Summerset", 3, 18),
    "MM": ("Murkmire", 7, 6),
    "NE": ("Northern Elsweyr", 3, 18),
    "SE": ("Southern Elsweyr", 9, 6),
    "WS": ("Western Skyrim", 3, 18),
    "TR": ("The Reach", 9, 6),
    "BW": ("Blackwood", 3, 18),
    "FD": ("The Deadlands", 9, 6),
    "TD": ("The Deadlands", 9, 6),
    "HI": ("High Isle", 5, 18),
    "GY": ("Galen", 9, 6),
    "AP": ("Telvanni Peninsula & Apocrypha", 9, 18),
    "WW": ("West Weald", 9, 18),
    "SO": ("Solstice", 9, 18),
}

DUNGEON_NAMES = {
    "FG1": "Fungal Grotto I", "FG2": "Fungal Grotto II",
    "SC1": "Spindleclutch I", "SC2": "Spindleclutch II",
    "BC1": "Banished Cells I", "BC2": "Banished Cells II",
    "DC1": "Darkshade Caverns I", "DC2": "Darkshade Caverns II",
    "EH1": "Elden Hollow I", "EH2": "Elden Hollow II",
    "WS1": "Wayrest Sewers I", "WS2": "Wayrest Sewers II",
    "AC": "Arx Corinium", "CH1": "Crypt of Hearts I", "CH2": "Crypt of Hearts II",
    "CA1": "City of Ash I", "CA2": "City of Ash II",
    "DK": "Direfrost Keep", "TI": "Tempest Island", "VF": "Volenfell",
    "SW": "Selene's Web", "BH": "Blackheart Haven", "BC": "Blessed Crucible",
    "VM": "Vaults of Madness", "ICP": "Imperial City Prison", "WGT": "White-Gold Tower",
    "RM": "Ruins of Mazzatun", "CS": "Cradle of Shadows",
    "BF": "Bloodroot Forge", "FH": "Falkreath Hold",
    "FL": "Fang Lair", "SP": "Scalecaller Peak",
    "MHK": "Moon Hunter Keep", "MOS": "March of Sacrifices",
    "FV": "Frostvault", "DoM": "Depths of Malatar",
    "LM": "Lair of Maarselok", "MF": "Moongrave Fane",
    "IR": "Icereach", "UG": "Unhallowed Grave",
    "SG": "Stone Garden", "CT": "Castle Thorn",
    "BDV": "Black Drake Villa", "TC": "The Cauldron",
    "RPB": "Red Petal Bastion", "TDC": "The Dread Cellar",
    "CA": "Coral Aerie", "SR": "Shipwright's Regret",
    "ERE": "Earthen Root Enclave", "GD": "Graven Deep",
    "BS": "Bal Sunnar", "SH": "Scrivener's Hall",
    "OP": "Oathsworn Pit", "BV": "Bedlam Veil",
    "ER": "Exiled Redoubt", "LS": "Lep Seclusa",
    "BGF": "Black Gem Foundry", "NC": "Naj-Caldeesh",
}

DUNGEON_MAX_POINTS = {
    "MHK": 2,  # Moon Hunter Keep (Group + Solo instance)
    "MOS": 2,  # March of Sacrifices (Group + Solo instance)
}

PUBLIC_DUNGEON_NAMES = {
    "AD1": "Toothmaul Gully (Auridon)",
    "AD2": "Root Sunder Ruins (Grahtwood)",
    "AD3": "Rulanyil's Fall (Greenshade)",
    "AD4": "Crimson Cove (Malabal Tor)",
    "AD5": "The Vile Manse (Reaper's March)",
    "DC1": "Bad Man's Hallows (Glenumbra)",
    "DC2": "Bonesnap Ruins (Stormhaven)",
    "DC3": "Obsidian Scar (Rivenspire)",
    "DC4": "Lost City of the Na-Totambu (Alik'r)",
    "DC5": "Razak's Wheel (Bangkorai)",
    "EP1": "Crow's Wood (Stonefalls)",
    "EP2": "Forgotten Crypts (Deshaan)",
    "EP3": "Sanguine's Demesne (Shadowfen)",
    "EP4": "Hall of the Dead (Eastmarch)",
    "EP5": "The Lion's Den (The Rift)",
    "CH": "Village of the Lost (Coldharbour)",
    "WRK": "Rkindaleft (Wrothgar)",
    "WRO": "Old Orsinium (Wrothgar)",
    "VV1": "Forgotten Wastes (Vvardenfell)",
    "VV2": "Nchuleftingth (Vvardenfell)",
    "SU1": "Karnwasten (Summerset)",
    "SU2": "Sunhold (Summerset)",
    "NE1": "Orcrest (Northern Elsweyr)",
    "NE2": "Rimmen Necropolis (Northern Elsweyr)",
    "OC": "Orcrest (Northern Elsweyr)",
    "WS1": "Labyrinthian (Western Skyrim)",
    "WS2": "Nchuthnkarst (Blackreach: Greymoor)",
    "BW1": "Silent Halls (Blackwood)",
    "BW2": "Zenithar's Abbey (Blackwood)",
    "ZA": "Zenithar's Abbey (Blackwood)",
    "HI1": "Spire of the Crimson Coin (High Isle)",
    "HI2": "Ghost Haven Bay (High Isle)",
    "AP1": "Gorne (Telvanni Peninsula)",
    "GO": "Gorne (Telvanni Peninsula)",
    "AP2": "The Underweave (Apocrypha)",
    "WW1": "Silorn (West Weald)",
    "WW2": "Leftwheal Trading Post (West Weald)",
    "LW": "Leftwheal Trading Post (West Weald)",
    "WOO": "Old Orsinium (Wrothgar)",
    "VFW": "Forgotten Wastes (Vvardenfell)",
    "VNC": "Nchuleftingth (Vvardenfell)",
    "SKW": "Karnwasten (Summerset)",
    "SH": "Sunhold (Summerset)",
    "RN": "Rimmen Necropolis (Northern Elsweyr)",
    "LT": "Labyrinthian (Western Skyrim)",
    "NK": "Nchuthnkarst (Blackreach: Greymoor)",
    "SSH": "The Silent Halls (Blackwood)",
    "SCC": "Spire of the Crimson Coin (High Isle)",
    "GHB": "Ghost Haven Bay (High Isle)",
    "TU": "The Underweave (Apocrypha)",
    "SI": "Silorn (West Weald)",
    "DG": "Deetra Grotto (Western Solstice)",
    "CG": "Calindvale Gardens (Eastern Solstice)",
}

GENERAL_ITEMS = [
    # Key in char_data, Display Label, Max Points
    ("Level", "Character Level", 64),
    ("MainQ", "Main Quest", 11),
    ("FolDis", "Folium Discognitum", 2),
    ("Tut", "Tutorial", 1),
    ("PvPRank", "Alliance War Rank", 50),
    ("MaelAr", "Maelstrom Arena", 1),
    ("EndlArch", "Infinite Archive", 1),
]

# =====================================================================
# 2. CONFIG PERSISTENCE, SAVEDVARIABLES DISCOVERY & LUA PARSER
# =====================================================================

def get_app_dir():
    """Return directory containing the .exe (when frozen) or .py script."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def resource_path(relative_path):
    """Resolve bundled asset paths for both normal Python execution and PyInstaller --onefile."""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

def get_app_version(default="Dev"):
    """Read embedded Windows FileVersion from the compiled .exe, otherwise return 'Dev'."""
    if not getattr(sys, "frozen", False):
        return default

    try:
        import ctypes
        exe_path = sys.executable
        size = ctypes.windll.version.GetFileVersionInfoSizeW(exe_path, None)
        if size:
            res = ctypes.create_string_buffer(size)
            ctypes.windll.version.GetFileVersionInfoW(exe_path, 0, size, res)
            r = ctypes.c_void_p()
            l = ctypes.c_uint()
            # Query root VS_FIXEDFILEINFO block
            if ctypes.windll.version.VerQueryValueW(res, "\\", ctypes.byref(r), ctypes.byref(l)):
                class VS_FIXEDFILEINFO(ctypes.Structure):
                    _fields_ = [
                        ("dwSignature", ctypes.c_uint32),
                        ("dwStrucVersion", ctypes.c_uint32),
                        ("dwFileVersionMS", ctypes.c_uint32),
                        ("dwFileVersionLS", ctypes.c_uint32),
                    ]
                info = ctypes.cast(r, ctypes.POINTER(VS_FIXEDFILEINFO)).contents
                major = info.dwFileVersionMS >> 16
                minor = info.dwFileVersionMS & 0xFFFF
                patch = info.dwFileVersionLS >> 16
                build = info.dwFileVersionLS & 0xFFFF
                return f"{major}.{minor}.{patch}" if build == 0 else f"{major}.{minor}.{patch}.{build}"
    except Exception:
        pass
    return default

def get_config_path():
    """Save config JSON inside ESO's SavedVariables folder (falling back to app dir if none found)."""
    # 1. Prefer the SavedVariables folder of any discovered USPF.lua
    uspf_files = find_saved_var_files("USPF.lua")
    for branch in ("live", "liveeu", "pts"):
        if branch in uspf_files:
            return os.path.join(os.path.dirname(uspf_files[branch]), "uspf_viewer_config.json")

    # 2. Check existing ESO root SavedVariables folders even if USPF.lua isn't created yet
    for eso_root in get_candidate_eso_roots():
        for branch in ("live", "liveeu"):
            sv_dir = os.path.join(eso_root, branch, "SavedVariables")
            if os.path.isdir(sv_dir):
                return os.path.join(sv_dir, "uspf_viewer_config.json")

    # 3. Fallback to the application directory
    return os.path.join(get_app_dir(), "uspf_viewer_config.json")

def load_app_config():
    path = get_config_path()
    if os.path.isfile(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
    return {}


def save_app_config(cfg):
    path = get_config_path()
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2)
    except Exception:
        pass


def get_candidate_eso_roots():
    """Collect all plausible 'Elder Scrolls Online' folder paths on Windows."""
    candidates = list()

    try:
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders"
        )
        for val_name in ("Personal", "{F42EE2D3-909F-4907-8871-4C22FC0BF756}"):
            try:
                val, _ = winreg.QueryValueEx(key, val_name)
                expanded = os.path.expandvars(val)
                candidates.append(os.path.join(expanded, "Elder Scrolls Online"))
            except OSError:
                pass
    except OSError:
        pass

    user_home = os.path.expanduser("~")
    candidates.append(os.path.join(user_home, "Documents", "Elder Scrolls Online"))
    for env_var in ("OneDrive", "OneDriveConsumer", "OneDriveCommercial"):
        od = os.environ.get(env_var)
        if od:
            candidates.append(os.path.join(od, "Documents", "Elder Scrolls Online"))

    if os.path.isdir(user_home):
        for entry in os.listdir(user_home):
            if entry.lower().startswith("onedrive"):
                candidates.append(os.path.join(user_home, entry, "Documents", "Elder Scrolls Online"))

    for letter in string.ascii_uppercase:
        drive_docs = f"{letter}:\\Documents\\Elder Scrolls Online"
        if os.path.isdir(drive_docs):
            candidates.append(drive_docs)

    seen = set()
    unique = list()
    for path in candidates:
        norm = os.path.normcase(os.path.abspath(path))
        if norm not in seen and os.path.isdir(path):
            seen.add(norm)
            unique.append(path)
    return unique


def find_saved_var_files(filename):
    """Auto-discover all copies of a SavedVariables file across live, liveeu, and pts."""
    found = {}
    for eso_root in get_candidate_eso_roots():
        for branch in ("live", "liveeu", "pts"):
            sv_path = os.path.join(eso_root, branch, "SavedVariables", filename)
            if os.path.isfile(sv_path) and branch not in found:
                found[branch] = sv_path
    return found


class LuaParser:
    def __init__(self, text):
        self.tokens = re.findall(
            r'\[(?:"(?:\\.|[^"\\])*"|-?\d+)\]|"(?:\\.|[^"\\])*"|[{}(),=]|-?\d+(?:\.\d+)?|true|false|nil|[A-Za-z_]\w*',
            text
        )
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def consume(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse_value(self):
        tok = self.peek()
        if tok == "{":
            return self.parse_table()
        elif tok == "true":
            self.consume()
            return True
        elif tok == "false":
            self.consume()
            return False
        elif tok == "nil":
            self.consume()
            return None
        elif tok and tok.startswith('"'):
            self.consume()
            return bytes(tok[1:-1], "utf-8").decode("unicode_escape")
        elif tok and re.match(r"^-?\d+(\.\d+)?$", tok):
            self.consume()
            return float(tok) if "." in tok else int(tok)
        else:
            self.consume()
            return tok

    def parse_table(self):
        self.consume()  # '{'
        result = {}
        array_idx = 1
        while self.peek() and self.peek() != "}":
            tok = self.peek()
            if tok == ",":
                self.consume()
                continue
            if tok.startswith("[") and tok.endswith("]"):
                raw_key = self.consume()[1:-1]
                key = raw_key[1:-1] if raw_key.startswith('"') else int(raw_key)
                if self.peek() == "=":
                    self.consume()
                result[key] = self.parse_value()
            elif self.pos + 1 < len(self.tokens) and self.tokens[self.pos + 1] == "=":
                key = self.consume()
                self.consume()  # '='
                result[key] = self.parse_value()
            else:
                result[array_idx] = self.parse_value()
                array_idx += 1
        if self.peek() == "}":
            self.consume()
        return result


def parse_lua_file(filepath):
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
    content = re.sub(r"--.*", "", content)
    if "=" not in content:
        return {}
    _, table_body = content.split("=", 1)
    return LuaParser(table_body).parse_value()


# =====================================================================
# 3. IN-GAME STYLE HOVER TOOLTIP
# =====================================================================

class SkillPointTooltip:
    def __init__(self, widget):
        self.widget = widget
        self.tw = None

    def show(self, x_root, y_root, title, sub_label, needing_list, total_chars):
        self.hide()
        self.tw = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x_root + 16}+{y_root + 14}")
        tw.configure(bg="#c5a059", padx=1, pady=1)

        box = tk.Frame(tw, bg="#14110e", padx=10, pady=8)
        box.pack()

        tk.Label(
            box, text=title, fg="#e6c47a", bg="#14110e",
            font=("Segoe UI", 10, "bold"), anchor="w"
        ).pack(fill="x")

        if sub_label:
            tk.Label(
                box, text=sub_label, fg="#a89f91", bg="#14110e",
                font=("Segoe UI", 8, "italic"), anchor="w"
            ).pack(fill="x", pady=(0, 4))

        if needing_list:
            tk.Label(
                box,
                text=f"Characters Needing ({len(needing_list)} / {total_chars}):",
                fg="#ff5555", bg="#14110e", font=("Segoe UI", 9, "bold"), anchor="w"
            ).pack(fill="x")
            for line in needing_list:
                tk.Label(
                    box, text=f"  • {line}", fg="#f0eae0", bg="#14110e",
                    font=("Segoe UI", 9), anchor="w"
                ).pack(fill="x")
        else:
            tk.Label(
                box,
                text=f"All {total_chars} characters on this account have completed this!",
                fg="#66bb6a", bg="#14110e", font=("Segoe UI", 9, "bold"), anchor="w"
            ).pack(fill="x")

    def hide(self):
        if self.tw:
            self.tw.destroy()
            self.tw = None


# =====================================================================
# 4. MAIN STANDALONE APPLICATION
# =====================================================================

class USPFViewerApp:
    POLL_INTERVAL_MS = 2500

    def __init__(self, root):
        self.root = root
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("sshogrin.UrichsSkillPointViewer.1.0")
        except Exception:
            pass

        icon_file = resource_path("app_icon.ico")
        if os.path.isfile(icon_file):
            try:
                self.root.iconbitmap(default=icon_file)
            except Exception:
                pass
        version = get_app_version()
        ver_label = f"({version})" if version == "Dev" else f"v{version}"
        self.root.title(f"Urich's Skill Point Viewer {ver_label}")


        self.config = load_app_config()
        self.last_account_by_server = dict(self.config.get("last_account_by_server", {}))
        self.last_char_by_server_account = dict(self.config.get("last_char_by_server_account", {}))

        saved_geom = self.config.get("geometry", "1240x790")
        try:
            self.root.geometry(saved_geom)
        except Exception:
            self.root.geometry("1240x790")
        self.root.minsize(1020, 620)
        self.root.configure(bg="#0f0d0a")

        self.servers = {}
        self.watched_files = {}
        self.global_id_to_name = {}

        self._setup_styles()
        self._updating_dropdowns = False
        self._build_ui()

        # Restore saved checkbox state
        self.only_needed_var.set(bool(self.config.get("only_needed", False)))

        # Initial load using saved server/account/character preferences
        self.reload_all(
            preserve_selection=True,
            initial_srv=self.config.get("server"),
            initial_acc=self.config.get("account"),
            initial_char=self.config.get("character"),
        )

        # Save window size, position, and selections on close
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self._schedule_file_watcher()

    def on_close(self):
        try:
            srv = self.server_var.get()
            acc = self.account_var.get()
            cname = self.char_var.get()
            if srv and acc:
                self.last_account_by_server[srv] = acc
                if cname:
                    self.last_char_by_server_account[f"{srv}|{acc}"] = cname

            self.config["geometry"] = self.root.geometry()
            self.config["server"] = srv
            self.config["account"] = acc
            self.config["character"] = cname
            self.config["only_needed"] = bool(self.only_needed_var.get())
            self.config["last_account_by_server"] = self.last_account_by_server
            self.config["last_char_by_server_account"] = self.last_char_by_server_account
            save_app_config(self.config)
        finally:
            self.root.destroy()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "ESO.TCombobox",
            fieldbackground="#1d1914",
            background="#2c241b",
            foreground="#efe9de",
            arrowcolor="#d4af6a",
            bordercolor="#6e5832",
            lightcolor="#6e5832",
            darkcolor="#14110d"
        )
        style.map(
            "ESO.TCombobox",
            fieldbackground=[("readonly", "#1d1914")],
            foreground=[("readonly", "#efe9de")],
            selectbackground=[("readonly", "#362c1e")],
            selectforeground=[("readonly", "#ffffff")]
        )

        style.configure(
            "USPF.Treeview",
            background="#16130f",
            foreground="#efe9de",
            fieldbackground="#16130f",
            rowheight=23,
            font=("Segoe UI", 9),
            borderwidth=0
        )
        style.configure(
            "USPF.Treeview.Heading",
            background="#251f17",
            foreground="#d4af6a",
            font=("Segoe UI", 9, "bold"),
            relief="flat",
            borderwidth=1
        )
        style.map("USPF.Treeview", background=[("selected", "#352b1d")])

    def _build_ui(self):
        top_bar = tk.Frame(
            self.root, bg="#191510",
            highlightbackground="#7a6136", highlightthickness=1,
            padx=14, pady=10
        )
        top_bar.pack(fill="x", padx=12, pady=(12, 6))

        title_box = tk.Frame(top_bar, bg="#191510")
        title_box.pack(side="left")

        tk.Label(
            title_box, text="URICH'S SKILL POINT FINDER",
            fg="#e6c47a", bg="#191510", font=("Georgia", 13, "bold")
        ).pack(anchor="w")

        self.status_lbl = tk.Label(
            title_box, text="Auto-watching ESO SavedVariables...",
            fg="#9c9283", bg="#191510", font=("Segoe UI", 8)
        )
        self.status_lbl.pack(anchor="w")

        controls = tk.Frame(top_bar, bg="#191510")
        controls.pack(side="right")

        self.server_var = tk.StringVar()
        self.account_var = tk.StringVar()
        self.char_var = tk.StringVar()
        self.only_needed_var = tk.BooleanVar(value=False)

        for lbl, var, w, attr in [
            ("Server:", self.server_var, 20, "server_cb"),
            ("Account:", self.account_var, 18, "account_cb"),
            ("Character:", self.char_var, 24, "char_cb"),
        ]:
            tk.Label(controls, text=lbl, fg="#bfb5a4", bg="#191510", font=("Segoe UI", 9)).pack(side="left", padx=(10, 4))
            cb = ttk.Combobox(controls, textvariable=var, state="readonly", width=w, style="ESO.TCombobox")
            cb.pack(side="left")
            setattr(self, attr, cb)

        self.server_var.trace_add("write", lambda *_: self._handle_server_var_write())
        self.account_var.trace_add("write", lambda *_: self._handle_account_var_write())
        self.char_var.trace_add("write", lambda *_: self._handle_char_var_write())

        chk = tk.Checkbutton(
            controls, text="Only Needed", variable=self.only_needed_var,
            command=self.render_all_panels,
            bg="#191510", fg="#e6c47a", selectcolor="#251f17",
            activebackground="#191510", activeforeground="#ffffff",
            font=("Segoe UI", 9)
        )
        chk.pack(side="left", padx=(12, 6))

        btn_reload = tk.Button(
            controls, text="Reload", command=lambda: self.reload_all(preserve_selection=True),
            bg="#2b2319", fg="#e6c47a", activebackground="#3d3223", activeforeground="#ffffff",
            relief="flat", padx=10, pady=3, font=("Segoe UI", 9, "bold"), cursor="hand2"
        )
        btn_reload.pack(side="left", padx=(4, 0))

        # --- Character Summary Strip ---
        summary_bar = tk.Frame(
            self.root, bg="#14110d",
            highlightbackground="#4a3b22", highlightthickness=1,
            padx=12, pady=6
        )
        summary_bar.pack(fill="x", padx=12, pady=(0, 8))

        self.char_summary_lbl = tk.Label(
            summary_bar, text="", fg="#efe9de", bg="#14110d",
            font=("Segoe UI", 10, "bold"), anchor="w"
        )
        self.char_summary_lbl.pack(side="left")

        legend_box = tk.Frame(summary_bar, bg="#14110d")
        legend_box.pack(side="right")

        tk.Label(
            legend_box, text="Legend:   ",
            fg="#a89f91", bg="#14110d", font=("Segoe UI", 8)
        ).pack(side="left")

        for swatch_color, desc in [
            ("#ff4d4d", "Needed (0)     "),
            ("#ff9e2c", "In Progress     "),
            ("#f2ede4", "Completed"),
        ]:
            tk.Label(
                legend_box, text="■ ",
                fg=swatch_color, bg="#14110d", font=("Segoe UI", 9, "bold")
            ).pack(side="left")
            tk.Label(
                legend_box, text=desc,
                fg="#a89f91", bg="#14110d", font=("Segoe UI", 8)
            ).pack(side="left")

        # --- Main In-Game Multi-Panel Grid ---
        grid = tk.Frame(self.root, bg="#0f0d0a")
        grid.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        grid.columnconfigure(0, weight=9)   # Column 1: General Skill Points + Public Dungeons
        grid.columnconfigure(1, weight=11)  # Column 2: Zone Story Quests & Skyshards
        grid.columnconfigure(2, weight=9)   # Column 3: Group Dungeons
        grid.rowconfigure(0, weight=1)

        # COLUMN 1 (Left): General Skill Points (top) + Public Dungeon Group Events (bottom)
        left_col = tk.Frame(grid, bg="#0f0d0a")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        left_col.rowconfigure(0, weight=0)
        left_col.rowconfigure(1, weight=1)
        left_col.columnconfigure(0, weight=1)

        self.gsp_tree = self._create_panel(
            left_col, row=0, col=0, pady=(0, 6),
            title="GENERAL SKILL POINTS",
            columns=[("source", "Source", 210, "w"), ("pts", "Earned / Max", 90, "center")],
            height=7
        )
        self.pd_tree = self._create_panel(
            left_col, row=1, col=0, pady=(0, 0),
            title="PUBLIC DUNGEON GROUP EVENTS",
            columns=[("pd", "Public Dungeon", 225, "w"), ("pts", "Earned", 70, "center")]
        )

        # COLUMN 2 (Middle): Zone Story Quests & Skyshards
        self.sqs_tree = self._create_panel(
            grid, row=0, col=1, padx=(0, 6),
            title="ZONE STORY QUESTS & SKYSHARDS",
            columns=[
                ("zone", "Zone", 215, "w"),
                ("zq", "Zone Quests", 85, "center"),
                ("ss", "Skyshards", 85, "center"),
            ]
        )

        # COLUMN 3 (Right): Group Dungeon Quests
        self.gd_tree = self._create_panel(
            grid, row=0, col=2, padx=(0, 0),
            title="GROUP DUNGEON QUESTS",
            columns=[("dungeon", "Group Dungeon", 225, "w"), ("pts", "Earned", 70, "center")]
        )

        for tree, panel_type in [
            (self.gsp_tree, "GSP"),
            (self.sqs_tree, "SQS"),
            (self.gd_tree, "GD"),
            (self.pd_tree, "PD"),
        ]:
            self._configure_tree_tags(tree)
            tip = SkillPointTooltip(tree)
            tree.bind("<Motion>", lambda e, t=tree, p=panel_type, tp=tip: self.on_panel_hover(e, t, p, tp))
            tree.bind("<Leave>", lambda e, tp=tip: tp.hide())

    def _create_panel(self, parent, row, col, title, columns, padx=(0, 0), pady=(0, 0), height=None):
        outer = tk.Frame(parent, bg="#6e5832", padx=1, pady=1)
        outer.grid(row=row, column=col, sticky="nsew", padx=padx, pady=pady)

        header = tk.Frame(outer, bg="#241e16", padx=8, pady=5)
        header.pack(fill="x")

        tk.Label(
            header, text=title, fg="#e6c47a", bg="#241e16",
            font=("Segoe UI", 9, "bold"), anchor="w"
        ).pack(side="left")

        count_lbl = tk.Label(
            header, text="0 / 0", fg="#bfb5a4", bg="#241e16",
            font=("Segoe UI", 9, "bold"), anchor="e"
        )
        count_lbl.pack(side="right")

        body = tk.Frame(outer, bg="#16130f")
        body.pack(fill="both", expand=True)

        col_ids = [c[0] for c in columns]
        tree_kwargs = {"columns": col_ids, "show": "headings", "style": "USPF.Treeview"}
        if height:
            tree_kwargs["height"] = height

        tree = ttk.Treeview(body, **tree_kwargs)
        tree.panel_count_lbl = count_lbl

        for cid, heading, width, anchor in columns:
            tree.heading(cid, text=heading, anchor=anchor)
            tree.column(cid, width=width, anchor=anchor, stretch=(cid == col_ids[0]))

        sb = ttk.Scrollbar(body, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=sb.set)

        tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return tree

    def _configure_tree_tags(self, tree):
        tree.tag_configure("need", foreground="#ff4d4d")
        tree.tag_configure("prog", foreground="#ff9e2c")
        tree.tag_configure("done", foreground="#f2ede4")

    # =================================================================
    # AUTO-DISCOVERY, FILE WATCHER & DATA INGESTION
    # =================================================================

    def _schedule_file_watcher(self):
        self.root.after(self.POLL_INTERVAL_MS, self._check_for_file_updates)

    def _get_active_uspf_files(self):
        files = find_saved_var_files("USPF.lua")
        custom_path = self.config.get("custom_lua_path")
        if not files and custom_path and os.path.isfile(custom_path):
            files["custom"] = custom_path
        return files

    def _check_for_file_updates(self):
        try:
            current_files = find_saved_var_files("USPF.lua")
            changed = set(current_files.values()) != set(self.watched_files.keys())
            if not changed:
                for path in current_files.values():
                    if os.path.getmtime(path) != self.watched_files.get(path):
                        changed = True
                        break
            if changed:
                self.reload_all(preserve_selection=True)
        except OSError:
            pass
        finally:
            self._schedule_file_watcher()

    def _extract_char_info_recursive(self, node, id_to_name, ordered_ids):
        """Recursively find all 'charInfo' tables anywhere in the SavedVariables tree."""
        if not isinstance(node, dict):
            return
        if "charInfo" in node and isinstance(node["charInfo"], dict):
            ci = node["charInfo"]
            for idx in sorted(ci.keys(), key=lambda x: int(x) if str(x).isdigit() else 0):
                entry = ci[idx]
                if isinstance(entry, dict) and "charId" in entry:
                    cid = str(entry["charId"])
                    cname = str(entry.get("charName", "")).strip()
                    if cname:
                        id_to_name[cid] = cname
                        if cid not in ordered_ids:
                            ordered_ids.append(cid)
        for v in node.values():
            if isinstance(v, dict):
                self._extract_char_info_recursive(v, id_to_name, ordered_ids)

    def _extract_altholic_names_fallback(self, id_to_name):
        """Pull charId -> charName from LeoAltholic.lua if any EU/NA character is missing in USPF."""
        altholic_files = find_saved_var_files("LeoAltholic.lua")
        for path in altholic_files.values():
            try:
                raw = parse_lua_file(path)
                self._scan_altholic_tree(raw, id_to_name)
            except Exception:
                continue

    def _scan_altholic_tree(self, node, id_to_name):
        if not isinstance(node, dict):
            return
        if "bio" in node and isinstance(node["bio"], dict):
            bio = node["bio"]
            cid = str(bio.get("id", "")).strip()
            cname = str(bio.get("name", "")).strip()
            if cid and cname and cid not in id_to_name:
                id_to_name[cid] = cname
        for k, v in node.items():
            if isinstance(v, dict):
                if str(k).isdigit() and len(str(k)) >= 8 and "name" in v:
                    cid = str(k)
                    cname = str(v.get("name", "")).strip()
                    if cname and cid not in id_to_name:
                        id_to_name[cid] = cname
                self._scan_altholic_tree(v, id_to_name)

    def _is_char_data_map(self, tbl):
        """Return True if a dict maps numeric charIds to skill-point character records."""
        if not isinstance(tbl, dict) or not tbl:
            return False
        matched = 0
        for k, v in tbl.items():
            if str(k).isdigit() and len(str(k)) >= 8 and isinstance(v, dict):
                if any(field in v for field in ("ZQ", "SS", "GD", "PD", "Tot", "Level")):
                    matched += 1
        return matched > 0

    def reload_all(self, preserve_selection=True, initial_srv=None, initial_acc=None, initial_char=None):
        prev_srv = initial_srv or self.server_var.get()
        prev_acc = initial_acc or self.account_var.get()
        prev_char = initial_char or self.char_var.get()

        self.servers.clear()
        self.watched_files.clear()
        self.global_id_to_name.clear()

        files = self._get_active_uspf_files()
        if not files:
            self.status_lbl.config(text="USPF.lua not auto-detected — please select USPF.lua...")
            picked = filedialog.askopenfilename(
                parent=self.root,
                title="Locate USPF.lua (Elder Scrolls Online SavedVariables)",
                filetypes=[("USPF SavedVariables", "USPF.lua"), ("Lua Files", "*.lua"), ("All Files", "*.*")]
            )
            if picked and os.path.isfile(picked):
                self.config["custom_lua_path"] = picked
                save_app_config(self.config)
                files["custom"] = picked
            else:
                self.char_summary_lbl.config(
                    text="Could not auto-locate USPF.lua. Click 'Reload' to browse for USPF.lua."
                )
                return

        parsed_files = {}
        ordered_ids = list()
        for branch, path in files.items():
            try:
                self.watched_files[path] = os.path.getmtime(path)
                raw = parse_lua_file(path)
                parsed_files[branch] = raw
                self._extract_char_info_recursive(raw, self.global_id_to_name, ordered_ids)
            except Exception:
                continue

        self._extract_altholic_names_fallback(self.global_id_to_name)

        for branch, raw in parsed_files.items():
            self._ingest_parsed_tree(branch, raw, ordered_ids)

        branch_summary = ", ".join(f"{b}: {os.path.basename(p)}" for b, p in files.items())
        self.status_lbl.config(text=f"Auto-loaded ({branch_summary})  •  Auto-refresh active")

        self._refresh_server_dropdown(
            target_srv=prev_srv if preserve_selection else None,
            target_acc=prev_acc if preserve_selection else None,
            target_char=prev_char if preserve_selection else None,
        )

    def _ingest_parsed_tree(self, branch, raw, ordered_ids):
        if branch == "pts":
            return

        default_root = raw.get("Default", {})
        if not isinstance(default_root, dict):
            return

        for account_name, account_tbl in default_root.items():
            if not isinstance(account_tbl, dict):
                continue
            acc_wide = account_tbl.get("$AccountWide", account_tbl)
            if not isinstance(acc_wide, dict):
                continue

            id_to_name = dict(self.global_id_to_name)
            local_order = list(ordered_ids)
            self._extract_char_info_recursive(acc_wide, id_to_name, local_order)

            # 1. NA Megaserver: character IDs sit directly inside $AccountWide
            na_direct = {
                k: v for k, v in acc_wide.items()
                if str(k).isdigit() and len(str(k)) >= 8 and isinstance(v, dict)
            }
            if self._is_char_data_map(na_direct):
                target_na = "EU Megaserver" if branch == "liveeu" else "NA Megaserver"
                self._store_char_map(target_na, account_name, na_direct, id_to_name, local_order)

            # 2. Sub-tables inside $AccountWide (such as ["EU Megaserver"]["ptsData"] or ["ptsData"])
            for raw_key, server_tbl in acc_wide.items():
                if raw_key in ("settings", "version", "charInfo") or str(raw_key).isdigit():
                    continue
                if not isinstance(server_tbl, dict):
                    continue

                k_lower = str(raw_key).lower()
                if k_lower == "pts":
                    continue

                if "eu" in k_lower or branch == "liveeu":
                    megaserver = "EU Megaserver"
                else:
                    megaserver = "NA Megaserver"

                if self._is_char_data_map(server_tbl):
                    self._store_char_map(megaserver, account_name, server_tbl, id_to_name, local_order)
                else:
                    for sub_key, sub_tbl in server_tbl.items():
                        if str(sub_key).lower() == "pts":
                            continue
                        if self._is_char_data_map(sub_tbl):
                            self._store_char_map(megaserver, account_name, sub_tbl, id_to_name, local_order)

    def _store_char_map(self, server_label, account_name, char_map, id_to_name, ordered_ids):
        self.servers.setdefault(server_label, {})
        self.servers[server_label].setdefault(account_name, {"char_order": list(), "chars": {}})
        target = self.servers[server_label][account_name]

        all_cids = [c for c in ordered_ids if c in char_map] + [
            str(c) for c in char_map.keys() if str(c) not in ordered_ids
        ]
        for cid in all_cids:
            cname = id_to_name.get(str(cid), f"Character ({cid})")
            if cname not in target["chars"]:
                target["char_order"].append(cname)
            target["chars"][cname] = char_map[cid]

    # =================================================================
    # CASCADING DROPDOWNS & RENDERING
    # =================================================================

    def _handle_server_var_write(self):
        if self._updating_dropdowns:
            return
        self.on_server_changed()

    def _handle_account_var_write(self):
        if self._updating_dropdowns:
            return
        self.on_account_changed()

    def _handle_char_var_write(self):
        if self._updating_dropdowns:
            return
        self.on_character_changed()

    def _refresh_server_dropdown(self, target_srv=None, target_acc=None, target_char=None):
        preferred = ["NA Megaserver", "EU Megaserver"]
        srv_list = [s for s in preferred if s in self.servers] + [
            s for s in self.servers.keys() if s not in preferred
        ]
        self._updating_dropdowns = True
        try:
            self.server_cb["values"] = srv_list
            if not srv_list:
                return
            chosen_srv = target_srv if target_srv in srv_list else next(iter(srv_list))
            self.server_var.set(chosen_srv)
        finally:
            self._updating_dropdowns = False

        self.on_server_changed(target_acc=target_acc, target_char=target_char)

    def on_server_changed(self, target_acc=None, target_char=None):
        srv = self.server_var.get()
        # Only list accounts on this server that actually have at least 1 character
        accs = [
            acc_name for acc_name, acc_obj in self.servers.get(srv, {}).items()
            if acc_obj.get("char_order")
        ]

        self._updating_dropdowns = True
        try:
            self.account_cb["values"] = accs
            if not accs:
                self.account_var.set("")
                self.char_cb["values"] = list()
                self.char_var.set("")
                return

            saved_srv_acc = self.last_account_by_server.get(srv)
            current_acc = self.account_var.get()

            if target_acc in accs:
                chosen_acc = target_acc
            elif saved_srv_acc in accs:
                chosen_acc = saved_srv_acc
            elif current_acc in accs:
                chosen_acc = current_acc
            else:
                chosen_acc = next(iter(accs))

            self.account_var.set(chosen_acc)
            self.last_account_by_server[srv] = chosen_acc
        finally:
            self._updating_dropdowns = False

        self.on_account_changed(target_char=target_char)

    def on_account_changed(self, target_char=None):
        srv = self.server_var.get()
        acc = self.account_var.get()
        if srv and acc:
            self.last_account_by_server[srv] = acc

        char_order = list(self.servers.get(srv, {}).get(acc, {}).get("char_order", list()))

        self._updating_dropdowns = True
        try:
            self.char_cb["values"] = char_order
            if not char_order:
                self.char_var.set("")
                return

            pair_key = f"{srv}|{acc}"
            saved_char = self.last_char_by_server_account.get(pair_key)

            if target_char in char_order:
                chosen_char = target_char
            elif saved_char in char_order:
                chosen_char = saved_char
            else:
                chosen_char = next(iter(char_order))

            self.char_var.set(chosen_char)
            self.last_char_by_server_account[pair_key] = chosen_char
        finally:
            self._updating_dropdowns = False

        self.render_all_panels()

    def on_character_changed(self):
        srv = self.server_var.get()
        acc = self.account_var.get()
        cname = self.char_var.get()
        if srv and acc and cname:
            self.last_account_by_server[srv] = acc
            self.last_char_by_server_account[f"{srv}|{acc}"] = cname
        self.render_all_panels()


    def _get_active_char_data(self):
        srv = self.server_var.get()
        acc = self.account_var.get()
        cname = self.char_var.get()
        return self.servers.get(srv, {}).get(acc, {}).get("chars", {}).get(cname, {})

    def _status_tag(self, earned, maximum):
        if maximum <= 0 or earned >= maximum:
            return "done"
        if earned == 0:
            return "need"
        return "prog"

    def render_all_panels(self):
        cdata = self._get_active_char_data()
        if not cdata:
            return

        only_needed = self.only_needed_var.get()
        cname = self.char_var.get()
        acc = self.account_var.get()
        srv = self.server_var.get()

        tot = cdata.get("Tot", 0)
        unassigned = cdata.get("Unassigned", 0)

        # 1. GENERAL SKILL POINTS (GSP)
        self.gsp_tree.delete(*self.gsp_tree.get_children())
        known_sum = sum(
            int(cdata.get(k, 0) or 0)
            for k in ("Level", "MainQ", "FolDis", "PvPRank", "MaelAr", "EndlArch")
        )
        gen_tot_actual = int(cdata.get("GenTot", known_sum) or 0)

        # Read Tutorial directly if stored ("Tut" or "TUT"), otherwise derive from remaining GenTot
        if "Tut" in cdata:
            tut_val = int(cdata["Tut"] or 0)
        elif "TUT" in cdata:
            tut_val = int(cdata["TUT"] or 0)
        else:
            tut_val = 1 if (gen_tot_actual - known_sum) >= 1 else 0

        resolved_gsp = {
            "Level": int(cdata.get("Level", 0) or 0),
            "MainQ": int(cdata.get("MainQ", 0) or 0),
            "FolDis": int(cdata.get("FolDis", 0) or 0),
            "Tut": tut_val,
            "PvPRank": int(cdata.get("PvPRank", 0) or 0),
            "MaelAr": int(cdata.get("MaelAr", 0) or 0),
            "EndlArch": int(cdata.get("EndlArch", 0) or 0),
        }

        gsp_earned_sum = 0
        gsp_max_sum = 0
        for key, label, max_pts in GENERAL_ITEMS:
            val = resolved_gsp.get(key, 0)
            gsp_earned_sum += min(val, max_pts)
            gsp_max_sum += max_pts
            if only_needed and val >= max_pts:
                continue
            self.gsp_tree.insert(
                "", "end", iid=f"GSP:{key}",
                values=(label, f"{val} / {max_pts}"),
                tags=(self._status_tag(val, max_pts),)
            )

        gsp_total_max = gsp_max_sum
        self.gsp_tree.panel_count_lbl.config(text=f"{gen_tot_actual} / {gsp_total_max}")


        # 2. ZONE QUESTS & SKYSHARDS (SQS)
        self.sqs_tree.delete(*self.sqs_tree.get_children())
        zq_dict = cdata.get("ZQ", {}) or {}
        ss_dict = cdata.get("SS", {}) or {}
        all_zone_codes = list(dict.fromkeys(list(ZONE_INFO.keys()) + list(zq_dict.keys()) + list(ss_dict.keys())))

        zq_sum, zq_max_sum = 0, 0
        ss_sum, ss_max_sum = 0, 0

        for code in all_zone_codes:
            if code not in zq_dict and code not in ss_dict:
                continue
            z_name, max_zq, max_ss = ZONE_INFO.get(code, (code, 3, 16))
            got_zq = int(zq_dict.get(code, 0) or 0)
            got_ss = int(ss_dict.get(code, 0) or 0)

            zq_sum += got_zq
            zq_max_sum += max_zq
            ss_sum += got_ss
            ss_max_sum += max_ss

            zq_done = (max_zq == 0 or got_zq >= max_zq)
            ss_done = (max_ss == 0 or got_ss >= max_ss)
            if only_needed and zq_done and ss_done:
                continue

            zq_str = "—" if max_zq == 0 else f"{got_zq} / {max_zq}"
            ss_str = "—" if max_ss == 0 else f"{got_ss} / {max_ss}"

            if zq_done and ss_done:
                tag = "done"
            elif (max_zq > 0 and got_zq == 0) or (max_ss > 0 and got_ss == 0):
                tag = "need"
            else:
                tag = "prog"

            self.sqs_tree.insert(
                "", "end", iid=f"SQS:{code}",
                values=(z_name, zq_str, ss_str),
                tags=(tag,)
            )
        ss_skill_pts_max = ss_max_sum // 3
        self.sqs_tree.panel_count_lbl.config(
            text=f"ZQ: {cdata.get('ZQTot', zq_sum)}/{zq_max_sum}  |  SS: {cdata.get('SSTot', ss_sum // 3)}/{ss_skill_pts_max}"
        )

        # 3. GROUP DUNGEONS (GD)
        self.gd_tree.delete(*self.gd_tree.get_children())
        gd_dict = cdata.get("GD", {}) or {}
        gd_codes = list(dict.fromkeys([c for c in DUNGEON_NAMES if c in gd_dict] + list(gd_dict.keys())))
        gd_earned = 0
        gd_max_total = 0
        for code in gd_codes:
            val = int(gd_dict.get(code, 0) or 0)
            max_pts = DUNGEON_MAX_POINTS.get(code, 1)
            gd_earned += val
            gd_max_total += max_pts
            if only_needed and val >= max_pts:
                continue
            dname = DUNGEON_NAMES.get(code, code)
            self.gd_tree.insert(
                "", "end", iid=f"GD:{code}",
                values=(dname, f"{val} / {max_pts}"),
                tags=(self._status_tag(val, max_pts),)
            )
        self.gd_tree.panel_count_lbl.config(text=f"{cdata.get('GDTot', gd_earned)} / {gd_max_total}")

        # 4. PUBLIC DUNGEONS (PD)
        self.pd_tree.delete(*self.pd_tree.get_children())
        pd_dict = cdata.get("PD", {}) or {}
        pd_codes = list(dict.fromkeys([c for c in PUBLIC_DUNGEON_NAMES if c in pd_dict] + list(pd_dict.keys())))
        pd_earned = 0
        for code in pd_codes:
            val = int(pd_dict.get(code, 0) or 0)
            pd_earned += val
            if only_needed and val >= 1:
                continue
            pname = PUBLIC_DUNGEON_NAMES.get(code, code)
            self.pd_tree.insert(
                "", "end", iid=f"PD:{code}",
                values=(pname, f"{val} / 1"),
                tags=(self._status_tag(val, 1),)
            )
        self.pd_tree.panel_count_lbl.config(text=f"{cdata.get('PDTot', pd_earned)} / {len(pd_codes)}")

        # 5. SUMMARY BAR (3 Skyshards = 1 Skill Point)
        grand_max_pts = gsp_total_max + zq_max_sum + ss_skill_pts_max + gd_max_total + len(pd_codes)
        needed_total = max(0, grand_max_pts - int(tot or 0))

        self.char_summary_lbl.config(
            text=(
                f"{cname}   |   {acc} • {srv}   |   "
                f"Total Skill Points: {tot} / {grand_max_pts}  (Needed: {needed_total})   |   "
                f"Unassigned: {unassigned}"
            )
        )

    # =================================================================
    # CROSS-CHARACTER MOUSEOVER TOOLTIP
    # =================================================================

    def on_panel_hover(self, event, tree, panel_type, tooltip):
        row_id = tree.identify_row(event.y)
        if not row_id or ":" not in row_id:
            tooltip.hide()
            return

        col_id = tree.identify_column(event.x)
        _, code = row_id.split(":", 1)

        srv = self.server_var.get()
        acc = self.account_var.get()
        acc_data = self.servers.get(srv, {}).get(acc, {})
        char_order = acc_data.get("char_order", list())
        chars_map = acc_data.get("chars", {})
        if not char_order:
            tooltip.hide()
            return

        needing = list()
        title = ""
        sub_label = ""

        if panel_type == "GSP":
            meta = next((item for item in GENERAL_ITEMS if item == code), (code, code, 1))
            _, title, max_pts = meta
            sub_label = "General Skill Point Source"
            for cname in char_order:
                c_rec = chars_map[cname]
                if code == "Tut":
                    if "Tut" in c_rec:
                        val = int(c_rec["Tut"] or 0)
                    elif "TUT" in c_rec:
                        val = int(c_rec["TUT"] or 0)
                    else:
                        k_sum = sum(int(c_rec.get(k, 0) or 0) for k in ("Level", "MainQ", "FolDis", "PvPRank", "MaelAr", "EndlArch"))
                        val = 1 if (int(c_rec.get("GenTot", k_sum) or 0) - k_sum) >= 1 else 0
                else:
                    val = int(c_rec.get(code, 0) or 0)
                if val < max_pts:
                    needing.append(f"{cname}  ({val}/{max_pts} — needs {max_pts - val})")

        elif panel_type == "SQS":
            z_name, max_zq, max_ss = ZONE_INFO.get(code, (code, 3, 16))
            title = z_name
            if col_id == "#2" and max_zq > 0:
                sub_label = f"Zone Story Quests (Max {max_zq})"
                for cname in char_order:
                    got = int((chars_map[cname].get("ZQ", {}) or {}).get(code, 0) or 0)
                    if got < max_zq:
                        needing.append(f"{cname}  ({got}/{max_zq} — needs {max_zq - got})")
            elif col_id == "#3" and max_ss > 0:
                sub_label = f"Skyshards (Max {max_ss})"
                for cname in char_order:
                    got = int((chars_map[cname].get("SS", {}) or {}).get(code, 0) or 0)
                    if got < max_ss:
                        needing.append(f"{cname}  ({got}/{max_ss} — needs {max_ss - got})")
            else:
                sub_label = "Zone Story Quests & Skyshards"
                for cname in char_order:
                    got_zq = int((chars_map[cname].get("ZQ", {}) or {}).get(code, 0) or 0)
                    got_ss = int((chars_map[cname].get("SS", {}) or {}).get(code, 0) or 0)
                    parts = list()
                    if max_zq > 0 and got_zq < max_zq:
                        parts.append(f"ZQ: {got_zq}/{max_zq}")
                    if max_ss > 0 and got_ss < max_ss:
                        parts.append(f"SS: {got_ss}/{max_ss}")
                    if parts:
                        needing.append(f"{cname}  ({', '.join(parts)})")

        elif panel_type == "GD":
            title = DUNGEON_NAMES.get(code, code)
            max_pts = DUNGEON_MAX_POINTS.get(code, 1)
            sub_label = f"Group Dungeon ({max_pts} Skill Points — Group + Solo)" if max_pts > 1 else "Group Dungeon Quest (1 Skill Point)"
            for cname in char_order:
                got = int((chars_map[cname].get("GD", {}) or {}).get(code, 0) or 0)
                if got < max_pts:
                    if max_pts > 1:
                        needing.append(f"{cname}  ({got}/{max_pts} — needs {max_pts - got})")
                    else:
                        needing.append(cname)

        elif panel_type == "PD":
            title = PUBLIC_DUNGEON_NAMES.get(code, code)
            sub_label = "Public Dungeon Group Event (1 Skill Point)"
            for cname in char_order:
                got = int((chars_map[cname].get("PD", {}) or {}).get(code, 0) or 0)
                if got < 1:
                    needing.append(cname)

        tooltip.show(event.x_root, event.y_root, title, sub_label, needing, len(char_order))


if __name__ == "__main__":
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("sshogrin.UrichsSkillPointViewer.1.0")
    except Exception:
        pass

    root = tk.Tk()
    app = USPFViewerApp(root)
    root.mainloop()

