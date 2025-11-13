from abc import ABC, abstractmethod
from typing import List, Optional
from core.models import OTPAccount

class StorageInterface(ABC):
    """Abstract base class for storage implementations"""
    
    @abstractmethod
    def save_account(self, account: OTPAccount) -> None:
        pass
    
    @abstractmethod
    def get_account(self, account_id: str) -> Optional[OTPAccount]:
        pass
    
    @abstractmethod
    def get_all_accounts(self) -> List[OTPAccount]:
        pass
    
    @abstractmethod
    def delete_account(self, account_id: str) -> bool:
        pass
    
    @abstractmethod
    def update_account(self, account: OTPAccount) -> None:
        pass
    
    @abstractmethod
    def account_exists(self, account_id: str) -> bool:
        pass