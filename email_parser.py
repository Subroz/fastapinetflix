import re
from typing import Optional


class NetflixEmailParser:
    HOUSEHOLD_PATTERNS = [
        r'(?:household|TV)\s*(?:verification\s*)?code[:\s]+(\d{4,6})',
        r'(?:code|Code)[:\s]+(\d{4,6})',
        r'(\d{4,6})\s*(?:is your|is the)',
        r'enter\s+(?:the\s+)?code[:\s]+(\d{4,6})',
        r'(\d\s*\d\s*\d\s*\d(?:\s*\d)?(?:\s*\d)?)',
    ]

    SIGNIN_PATTERNS = [
        r'sign[\s-]*in\s*code[:\s]+(\d{4,6})',
        r'(?:temporary\s+)?access\s+code[:\s]+(\d{4,6})',
        r'verification\s+code[:\s]+(\d{4,6})',
        r'code[:\s]+(\d{4,6})',
        r'Enter\s+this\s+code[^\d]*(\d\s*\d\s*\d\s*\d(?:\s*\d)?(?:\s*\d)?)',
        r'sign\s*in[^\d]*(\d\s*\d\s*\d\s*\d(?:\s*\d)?(?:\s*\d)?)',
        r'(\d\s+\d\s+\d\s+\d(?:\s+\d)?(?:\s+\d)?)',
    ]

    RESET_PATTERNS = [
        r'href="(https?://www\.netflix\.com/password[^"]*)"',
        r'href=["\'](https?://[^"\']*netflix[^"\']*password[^"\']*)["\']',
        r'(https?://www\.netflix\.com/password\?[^\s<>"\']+)',
        r'(https?://[^\s<>"]+password[^\s<>"]*)',
        r'(https?://[^\s<>"]+reset[^\s<>"]*)',
    ]

    HOUSEHOLD_LINK_PATTERNS = [
        r'href="(https?://www\.netflix\.com/account/travel/verify[^"]*)"',
        r'href=["\'](https?://[^"\']*netflix[^"\']*account/travel[^"\']*)["\']',
        r'href="(https?://www\.netflix\.com/[^"]*temporaryaccess[^"]*)"',
        r'href=["\'](https?://[^"\']*netflix[^"\']*temporaryaccess[^"\']*)["\']',
        r'(https?://www\.netflix\.com/account/travel/verify[^\s<>"\']+)',
        r'(https?://www\.netflix\.com/[^\s<>"\']*temporaryaccess[^\s<>"\']+)',
    ]

    @staticmethod
    def _clean_code(code: str) -> str:
        return re.sub(r'\s+', '', code)

    @staticmethod
    def parse_household_code(body: str) -> Optional[str]:
        for pattern in NetflixEmailParser.HOUSEHOLD_PATTERNS:
            match = re.search(pattern, body, re.IGNORECASE)
            if match:
                code = NetflixEmailParser._clean_code(match.group(1))
                if len(code) >= 4 and code.isdigit():
                    return code
        return None

    @staticmethod
    def parse_signin_code(body: str) -> Optional[str]:
        for pattern in NetflixEmailParser.SIGNIN_PATTERNS:
            match = re.search(pattern, body, re.IGNORECASE | re.DOTALL)
            if match:
                code = NetflixEmailParser._clean_code(match.group(1))
                if len(code) >= 4 and code.isdigit():
                    return code
        return None

    @staticmethod
    def parse_reset_link(body: str) -> Optional[str]:
        for pattern in NetflixEmailParser.RESET_PATTERNS:
            match = re.search(pattern, body, re.IGNORECASE)
            if match:
                return match.group(1)
        return None

    @staticmethod
    def parse_household_link(body: str) -> Optional[str]:
        for pattern in NetflixEmailParser.HOUSEHOLD_LINK_PATTERNS:
            match = re.search(pattern, body, re.IGNORECASE)
            if match:
                return match.group(1)
        return None
