from shs_registration.db import connection
from shs_registration.models.account_model import AccountModel


class MainController:
    def __init__(self):
        # pass the connection provider to models so they can obtain connections
        self.account_model = AccountModel(connection.get_connection)

    def test_db(self):
        ok, msg = connection.test_connection()
        return ok, msg

    # small helper to create account (used by smoke tests)
    def create_account(self, username: str, password_hash: str, role: str = 'registrar') -> int:
        return self.account_model.create(username, password_hash, role)

    def get_account(self, account_id: int):
        return self.account_model.get_by_id(account_id)

