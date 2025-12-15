from typing import Optional
from shs_registration.models.base_model import BaseModel


class AccountModel(BaseModel):
    def create(self, username: str, password_hash: str, role: str) -> int:
        query = """INSERT INTO accounts (username, password_hash, role) VALUES (%s, %s, %s)"""
        return self._execute(query, (username, password_hash, role))

    def get_by_id(self, account_id: int) -> Optional[dict]:
        query = "SELECT * FROM accounts WHERE id = %s"
        return self._fetchone(query, (account_id,))

    def get_by_username(self, username: str) -> Optional[dict]:
        query = "SELECT * FROM accounts WHERE username = %s"
        return self._fetchone(query, (username,))

    def delete(self, account_id: int) -> None:
        query = "DELETE FROM accounts WHERE id = %s"
        self._execute(query, (account_id,))

