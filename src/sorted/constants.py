APP_NAME = "Sorted"
APP_VERSION = "1.1.0"  # keep in sync with the `version` field in pyproject.toml

DEFAULT_FALLBACK_FOLDER = "other"
DEFAULT_SUBDIRECTORY_FOLDER = "folders"
DEFAULT_PROFILE_FILENAME = "default_profile.json"
RECENTS_FILENAME = "recent_profiles.json"

DEFAULT_RULES: list[tuple[str, str]] = [
    ("ppt", "presentations"),
    ("pptx", "presentations"),
    ("pdf", "pdfs"),
    ("png", "images"),
    ("jpg", "images"),
    ("jpeg", "images"),
    ("bmp", "images"),
    ("doc", "text"),
    ("docx", "text"),
    ("odt", "text"),
    ("txt", "text"),
    ("xls", "spreadsheets"),
    ("xlsx", "spreadsheets"),
    ("mp3", "sounds"),
    ("wav", "sounds"),
    ("flac", "sounds"),
    ("avi", "videos"),
    ("wmv", "videos"),
    ("mp4", "videos"),
    ("exe", "setups"),
    ("apk", "setups"),
    ("msi", "setups"),
    ("deb", "setups"),
    ("rar", "archives"),
    ("7z", "archives"),
    ("zip", "archives"),
    ("tar", "archives"),
    ("iso", "disk_images"),
    ("mdf", "disk_images"),
    ("torrent", "torrents"),
]
