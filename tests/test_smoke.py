def test_app_package_is_importable() -> None:
    import app

    assert app is not None
