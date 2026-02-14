"""RSA key lifecycle and encryption/decryption helpers."""

from __future__ import annotations

from base64 import b64decode, b64encode
from dataclasses import dataclass

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa


@dataclass(slots=True)
class RSAKeyMetadata:
    """Human-readable metadata used by the demo UI."""

    key_size: int
    modulus_bits: int
    public_exponent: int
    classical_security_level: str
    industry_note: str
    modulus_preview: str


class RSAEngine:
    """Manage RSA key generation and OAEP encrypt/decrypt operations."""

    def __init__(self) -> None:
        self._private_key: rsa.RSAPrivateKey | None = None
        self._public_key: rsa.RSAPublicKey | None = None

    @property
    def has_keypair(self) -> bool:
        return self._private_key is not None and self._public_key is not None

    def generate_keypair(self, key_size: int) -> RSAKeyMetadata:
        """Generate an RSA keypair and return presentation metadata."""
        if key_size not in (512, 1024, 2048, 4096):
            raise ValueError("Unsupported key size for this demo.")

        self._private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=key_size,
        )
        self._public_key = self._private_key.public_key()

        numbers = self._public_key.public_numbers()
        security_level, note = self.get_security_profile(key_size)
        modulus_hex = f"{numbers.n:x}"
        preview = f"{modulus_hex[:18]}...{modulus_hex[-10:]}"

        return RSAKeyMetadata(
            key_size=key_size,
            modulus_bits=numbers.n.bit_length(),
            public_exponent=numbers.e,
            classical_security_level=security_level,
            industry_note=note,
            modulus_preview=preview,
        )

    def encrypt_message(self, message: str) -> str:
        """Encrypt UTF-8 plaintext and return Base64 ciphertext."""
        if not self._public_key:
            raise ValueError("Generate an RSA key first.")

        plaintext = message.encode("utf-8")
        ciphertext = self._public_key.encrypt(
            plaintext,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        return b64encode(ciphertext).decode("ascii")

    def decrypt_message(self, ciphertext_b64: str) -> str:
        """Decrypt Base64 ciphertext and return plaintext."""
        if not self._private_key:
            raise ValueError("Generate an RSA key first.")

        try:
            ciphertext = b64decode(ciphertext_b64.encode("ascii"), validate=True)
        except Exception as exc:  # pragma: no cover - user-input dependent
            raise ValueError("Ciphertext must be valid Base64.") from exc

        try:
            plaintext = self._private_key.decrypt(
                ciphertext,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None,
                ),
            )
        except Exception as exc:  # pragma: no cover - backend dependent
            raise ValueError("Decryption failed. Verify key and ciphertext.") from exc

        return plaintext.decode("utf-8", errors="replace")

    def get_public_numbers(self) -> tuple[int, int]:
        """Return (n, e) for display and educational explanation."""
        if not self._public_key:
            raise ValueError("Generate an RSA key first.")
        numbers = self._public_key.public_numbers()
        return numbers.n, numbers.e

    @staticmethod
    def get_security_profile(key_size: int) -> tuple[str, str]:
        """Summit-friendly classical security messaging by key size."""
        profiles = {
            512: (
                "Broken / Educational only",
                "No modern industry usage. Included to demonstrate weakness.",
            ),
            1024: (
                "Legacy / Deprecated (~80-bit classical)",
                "Rare in regulated environments; migration strongly recommended.",
            ),
            2048: (
                "Current baseline (~112-bit classical)",
                "Common in TLS, PKI, and enterprise infrastructure today.",
            ),
            4096: (
                "High assurance (~150-bit classical equivalent)",
                "Used where longer classical margin is required.",
            ),
        }
        return profiles.get(
            key_size,
            ("Unknown profile", "No profile available for this key size."),
        )
