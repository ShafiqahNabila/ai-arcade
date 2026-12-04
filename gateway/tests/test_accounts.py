import pytest

TODO = pytest.mark.skip(reason="write this test (brief 4.1, handout Stage 2)")


@TODO
def test_weak_password_refused(): ...


@TODO
def test_duplicate_email_different_case_refused(): ...


@TODO
def test_duplicate_username_different_case_refused(): ...


@TODO
def test_wrong_password_and_unknown_email_look_the_same(): ...


@TODO
def test_reset_token_works_once_then_fails(): ...


@TODO
def test_expired_reset_token_fails(): ...


@TODO
def test_old_sessions_die_after_reset(): ...


@TODO
def test_stored_password_is_argon2_hash_without_password(): ...


@TODO
def test_change_password_needs_current_password(): ...


@TODO
def test_delete_account_removes_player_and_board_rows(): ...
