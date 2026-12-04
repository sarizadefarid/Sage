from app.api.main import app


def test_user_chat_api_routes_are_not_mounted():
    paths = {route.path for route in app.routes}
    assert "/chat" not in paths
    assert "/chat/history" not in paths
