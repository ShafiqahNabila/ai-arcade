import pytest

from accounts import AccountError, check_password, check_username


@pytest.mark.parametrize("name", ["ali", "Player_01", "a" * 20])
def test_good_usernames(name):
    check_username(name)


@pytest.mark.parametrize("name", ["ab", "a" * 21, "bad name", "bad-name", "héllo", "", "Admin", "ADMIN", "xXnaziXx"])
def test_bad_usernames(name):
    with pytest.raises(AccountError):
        check_username(name)


def test_good_password():
    check_password("long-enough-pass-42", "ali@example.com", "ali_player_1")


@pytest.mark.parametrize("password", [
    "short", "x" * 257, "password123", "PASSWORD123", "ali@example.com", "ALI@EXAMPLE.COM", "ali_player_1",
])
def test_bad_passwords(password):
    with pytest.raises(AccountError):
        check_password(password, "ali@example.com", "ali_player_1")
