
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Day13"))

from unittest.mock import patch, Mock
from requests.exceptions import Timeout, ConnectionError
from services import get_user, create_post, get_all_users


def test_get_user_success():

    fake_user = {
        "id": 1,
        "name": "Om Kumar",
        "email": "om@example.com"
    }

    fake_response = Mock()
    fake_response.json.return_value = fake_user

    with patch("services.session.get") as mock_get:
        mock_get.return_value = fake_response

        result = get_user(1)

        assert result == fake_user
        mock_get.assert_called_once()


def test_get_user_timeout():

    with patch("services.session.get") as mock_get:
        mock_get.side_effect = Timeout

        result = get_user(1)

        assert result is None
        mock_get.assert_called_once()


def test_get_user_connection_error():

    with patch("services.session.get") as mock_get:
        mock_get.side_effect = ConnectionError

        result = get_user(1)

        assert result is None
        mock_get.assert_called_once()


def test_create_post():

    with patch("services.session.post") as mock_post:

        create_post("Python", "Learning Python", 1)

        mock_post.assert_called_once_with(
            "https://jsonplaceholder.typicode.com/posts",
            json={
                "title": "Python",
                "body": "Learning Python",
                "userId": 1
            },
            timeout=5
        )


def test_get_all_users():

    fake_users = [
        {"id": 1, "name": "Om Kumar"},
        {"id": 2, "name": "Rahul"}
    ]

    fake_response = Mock()
    fake_response.json.return_value = fake_users

    with patch("services.session.get") as mock_get:
        mock_get.return_value = fake_response

        result = get_all_users()

        assert result == fake_users
        mock_get.assert_called_once()

def test_create_post_timeout():

    with patch("services.session.post") as mock_post:
        mock_post.side_effect = Timeout

        result = create_post("Python", "Learning Python", 1)

        assert result is None
        mock_post.assert_called_once()


def test_get_all_users_connection_error():

    with patch("services.session.get") as mock_get:
        mock_get.side_effect = ConnectionError

        result = get_all_users()

        assert result is None
        mock_get.assert_called_once()        

