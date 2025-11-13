from dataclasses import dataclass
from datetime import datetime
from typing import Optional
import json

@dataclass
class OTPAccount:
    id: str
    name: str
    issuer: str
    secret: str
    algorithm: str = "SHA1"
    digits: int = 6
    period: int = 30
    icon: Optional[str] = None
    created_at: datetime = None
    last_used: Optional[datetime] = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
    
    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'name': self.name,
            'issuer': self.issuer,
            'secret': self.secret,
            'algorithm': self.algorithm,
            'digits': self.digits,
            'period': self.period,
            'icon': self.icon,
            'created_at': self.created_at.isoformat(),
            'last_used': self.last_used.isoformat() if self.last_used else None
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'OTPAccount':
        # Handle last_used which might be a float timestamp or ISO string
        last_used = None
        if data.get('last_used'):
            if isinstance(data['last_used'], (int, float)):
                # Convert timestamp to datetime
                last_used = datetime.fromtimestamp(data['last_used'])
            else:
                # Assume ISO format string
                last_used = datetime.fromisoformat(data['last_used'])
        
        # Handle created_at which should always be ISO string in storage
        created_at = datetime.fromisoformat(data['created_at'])
        
        return cls(
            id=data['id'],
            name=data['name'],
            issuer=data['issuer'],
            secret=data['secret'],
            algorithm=data.get('algorithm', 'SHA1'),
            digits=data.get('digits', 6),
            period=data.get('period', 30),
            icon=data.get('icon'),
            created_at=created_at,
            last_used=last_used
        )

@dataclass
class OTPCode:
    account_id: str
    code: str
    valid_for: int  # seconds remaining
    valid: bool
    generated_at: datetime = None
    
    def __post_init__(self):
        if self.generated_at is None:
            self.generated_at = datetime.now()