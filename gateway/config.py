MIN_PASSWORD = 10
MAX_PASSWORD = 256
USERNAME_PATTERN = r"[A-Za-z0-9_]{3,20}"
RESERVED_NAMES = {"admin", "administrator", "root", "moderator", "mod", "support", "system", "staff", "arcade", "null", "undefined"}
BLOCKED_NAME_PARTS = {"fuck", "shit", "bitch", "nazi", "cunt"}
COMMON_PASSWORDS = {
    "password123", "password1234", "1234567890", "12345678910", "qwertyuiop", "qwerty12345",
    "iloveyou123", "letmein12345", "football123", "baseball123", "welcome123", "princess123",
    "abc1234567", "monkey12345", "dragon12345", "sunshine123", "master12345", "passw0rd123",
    "1q2w3e4r5t", "asdfghjkl1", "zaq12wsxcde", "trustno1234",
}
RESET_MINUTES = 30
SITE_URL = "http://localhost:3100"

ACCESS_MINUTES = 15
REFRESH_DAYS = 7
JWT_ALGORITHM = "HS256"
ACCESS_COOKIE = "arcade_access"
REFRESH_COOKIE = "arcade_refresh"

LIMITS = {
    "login": (5, 900),
    "register": (10, 3600),
    "forgot": (3, 3600),
    "reset": (10, 3600),
    "sensitive": (10, 900),
    "action": (30, 60),
    "poll": (120, 60),
    "new_game": (10, 3600),
    "leaderboard": (60, 60),
}
DAILY_MODEL_ACTIONS = 300
MAX_BODY_BYTES = 10_000
