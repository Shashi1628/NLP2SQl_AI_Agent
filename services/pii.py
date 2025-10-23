"""
PII masking utilities
"""
import re
import hashlib
from typing import Dict, List, Any, Optional


class PIIEngine:
    """PII masking engine"""
    
    def __init__(self):
        # Regex patterns for common PII
        self.patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',
            'pan': r'\b[0-9]{4}[-\s]?[0-9]{4}[-\s]?[0-9]{4}[-\s]?[0-9]{4}\b',
            'ssn': r'\b[0-9]{3}-[0-9]{2}-[0-9]{4}\b'
        }
    
    async def mask_data(
        self, 
        data: List[Dict[str, Any]], 
        policy: str = "none"
    ) -> List[Dict[str, Any]]:
        """Mask PII data according to policy"""
        if policy == "none":
            return data
        
        masked_data = []
        for row in data:
            masked_row = {}
            for key, value in row.items():
                if isinstance(value, str):
                    masked_row[key] = self._mask_string(value, policy)
                else:
                    masked_row[key] = value
            masked_data.append(masked_row)
        
        return masked_data
    
    def _mask_string(self, text: str, policy: str) -> str:
        """Mask PII in a string"""
        if policy == "last4":
            return self._mask_last4(text)
        elif policy == "hash":
            return self._mask_hash(text)
        else:
            return text
    
    def _mask_last4(self, text: str) -> str:
        """Mask with last 4 digits/characters visible"""
        # Email masking
        email_match = re.search(self.patterns['email'], text)
        if email_match:
            email = email_match.group()
            local, domain = email.split('@')
            if len(local) > 4:
                masked_local = '*' * (len(local) - 4) + local[-4:]
            else:
                masked_local = '*' * len(local)
            text = text.replace(email, f"{masked_local}@{domain}")
        
        # Phone masking
        phone_match = re.search(self.patterns['phone'], text)
        if phone_match:
            phone = phone_match.group()
            # Keep last 4 digits
            digits = re.sub(r'[^\d]', '', phone)
            if len(digits) >= 4:
                masked_phone = '*' * (len(digits) - 4) + digits[-4:]
                text = text.replace(phone, masked_phone)
        
        # PAN masking
        pan_match = re.search(self.patterns['pan'], text)
        if pan_match:
            pan = pan_match.group()
            digits = re.sub(r'[^\d]', '', pan)
            if len(digits) >= 4:
                masked_pan = '*' * (len(digits) - 4) + digits[-4:]
                text = text.replace(pan, masked_pan)
        
        # SSN masking
        ssn_match = re.search(self.patterns['ssn'], text)
        if ssn_match:
            ssn = ssn_match.group()
            masked_ssn = '***-**-' + ssn[-4:]
            text = text.replace(ssn, masked_ssn)
        
        return text
    
    def _mask_hash(self, text: str) -> str:
        """Mask with hash"""
        # Email masking
        email_match = re.search(self.patterns['email'], text)
        if email_match:
            email = email_match.group()
            hashed = hashlib.sha256(email.encode()).hexdigest()[:8]
            text = text.replace(email, f"email_{hashed}")
        
        # Phone masking
        phone_match = re.search(self.patterns['phone'], text)
        if phone_match:
            phone = phone_match.group()
            hashed = hashlib.sha256(phone.encode()).hexdigest()[:8]
            text = text.replace(phone, f"phone_{hashed}")
        
        # PAN masking
        pan_match = re.search(self.patterns['pan'], text)
        if pan_match:
            pan = pan_match.group()
            hashed = hashlib.sha256(pan.encode()).hexdigest()[:8]
            text = text.replace(pan, f"pan_{hashed}")
        
        # SSN masking
        ssn_match = re.search(self.patterns['ssn'], text)
        if ssn_match:
            ssn = ssn_match.group()
            hashed = hashlib.sha256(ssn.encode()).hexdigest()[:8]
            text = text.replace(ssn, f"ssn_{hashed}")
        
        return text
    
    def detect_pii(self, text: str) -> Dict[str, List[str]]:
        """Detect PII in text"""
        detected = {}
        
        for pii_type, pattern in self.patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                detected[pii_type] = matches
        
        return detected
    
    def get_masking_policies(self) -> List[str]:
        """Get available masking policies"""
        return ["none", "last4", "hash"]


