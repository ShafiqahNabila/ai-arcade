MIN_PASSWORD = 10
MAX_PASSWORD = 256
USERNAME_PATTERN = r"[A-Za-z0-9_]{3,20}"
RESERVED_NAMES = {"admin", "root", "moderator", "YOUR_RESERVED_NAME"}
COMMON_PASSWORDS = {"password123", "1234567890", "qwertyuiop", "..."}
RESET_MINUTES = 30
SITE_URL = "http://localhost:3100"

ACCESS_MINUTES = 15
REFRESH_DAYS = 7
JWT_ALGORITHM = "HS256"
LIMITS = {
    "login": (5, 900),
    "register": (10, 3600),
    "forgot": (3, 3600),
    "action": (30, 60),
    "new_game": (10, 3600),
    "leaderboard": (60, 60),
}
DAILY_MODEL_ACTIONS = 300
