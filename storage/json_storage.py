import json
import os
from typing import List, Optional
from core.models import OTPAccount
from .base import StorageInterface

class JSONStorage(StorageInterface):
    """JSON file-based storage for CLI"""
    
    def __init__(self, file_path: str = "accounts.json"):
        self.file_path = file_path
        self._ensure_storage_file()
    
    def _ensure_storage_file(self):
        """Create storage file if it doesn't exist"""
        if not os.path.exists(self.file_path):
            with open(self.file_path, 'w') as f:
                json.dump({"accounts": {}}, f, indent=2)
    
    def _load_data(self) -> dict:
        """Load all data from JSON file"""
        with open(self.file_path, 'r') as f:
            return json.load(f)
    
    def _save_data(self, data: dict):
        """Save data to JSON file"""
        with open(self.file_path, 'w') as f:
            json.dump(data, f, indent=2)
    
    def save_account(self, account: OTPAccount) -> None:
        data = self._load_data()
        data['accounts'][account.id] = account.to_dict()
        self._save_data(data)
    
    def get_account(self, account_id: str) -> Optional[OTPAccount]:
        data = self._load_data()
        account_data = data['accounts'].get(account_id)
        return OTPAccount.from_dict(account_data) if account_data else None
    
    def get_all_accounts(self) -> List[OTPAccount]:
        data = self._load_data()
        return [OTPAccount.from_dict(acc_data) for acc_data in data['accounts'].values()]
    
    def delete_account(self, account_id: str) -> bool:
        data = self._load_data()
        if account_id in data['accounts']:
            del data['accounts'][account_id]
            self._save_data(data)
            return True
        return False
    
    def update_account(self, account: OTPAccount) -> None:
        self.save_account(account)
    
    def account_exists(self, account_id: str) -> bool:
        data = self._load_data()
        return account_id in data['accounts']