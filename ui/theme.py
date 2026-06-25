THEMES = {
    "light": {
        "primary": "#1a3a6b",
        "primary_light": "#2d5a9e",
        "secondary": "#4a90d9",
        "accent": "#00b4d8",
        "success": "#10b981",
        "warning": "#f59e0b",
        "danger": "#ef4444",
        "bg": "#e8f4fc",
        "bg_gradient": "linear-gradient(135deg, #e8f4fc 0%, #d4e9f7 50%, #c5dff0 100%)",
        "card_bg": "rgba(255, 255, 255, 0.72)",
        "card_border": "rgba(26, 58, 107, 0.12)",
        "text": "#1e293b",
        "text_muted": "#64748b",
        "sidebar_bg": "rgba(255, 255, 255, 0.85)",
        "shadow": "0 8px 32px rgba(26, 58, 107, 0.12)",
    },
    "dark": {
        "primary": "#4a90d9",
        "primary_light": "#6ba3e0",
        "secondary": "#00b4d8",
        "accent": "#48cae4",
        "success": "#34d399",
        "warning": "#fbbf24",
        "danger": "#f87171",
        "bg": "#0f172a",
        "bg_gradient": "linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%)",
        "card_bg": "rgba(30, 41, 59, 0.75)",
        "card_border": "rgba(74, 144, 217, 0.2)",
        "text": "#f1f5f9",
        "text_muted": "#94a3b8",
        "sidebar_bg": "rgba(15, 23, 42, 0.92)",
        "shadow": "0 8px 32px rgba(0, 0, 0, 0.4)",
    },
}


def get_theme(name: str = "light") -> dict:
    return THEMES.get(name, THEMES["light"])
