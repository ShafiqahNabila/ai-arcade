import pytest

TODO = pytest.mark.skip(reason="write this test (brief 4.2-4.4, handout Stages 3 and 7)")


@TODO
def test_sixth_wrong_password_gets_429_with_retry_after(): ...


@TODO
def test_login_works_again_after_wait(): ...


@TODO
def test_tampered_token_refused(): ...


@TODO
def test_alg_none_token_refused(): ...


@TODO
def test_revoked_token_refused(): ...


@TODO
def test_expired_token_refused(): ...


@TODO
def test_reused_refresh_token_revokes_family(): ...


@TODO
def test_signed_out_game_call_returns_401(): ...


@TODO
def test_game_service_without_internal_secret_returns_403(): ...


@TODO
def test_page_cannot_post_a_score(): ...


@TODO
def test_each_board_shows_only_its_own_game(): ...


@TODO
def test_no_response_contains_secrets(): ...


@TODO
def test_cookie_flags_secure_httponly_samesite(): ...
