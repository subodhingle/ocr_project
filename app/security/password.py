"""Password hashing utilities using hashlib and secrets."""
import hashlib
import secrets


def hash_password(password: str) -> str:
    """
    Hash a password using SHA-256 with salt.
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password with salt
    """
    # Generate a random salt
    salt = secrets.token_hex(16)
    
    # Hash the password with the salt
    pwd_hash = hashlib.sha256((password + salt).encode()).hexdigest()
    
    # Return salt:hash format
    return f"{salt}:{pwd_hash}"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a hash.
    
    Args:
        plain_password: Plain text password to verify
        hashed_password: Hashed password to compare against (salt:hash format)
        
    Returns:
        True if password matches, False otherwise
    """
    try:
        # Split salt and hash
        salt, pwd_hash = hashed_password.split(':')
        
        # Hash the provided password with the same salt
        test_hash = hashlib.sha256((plain_password + salt).encode()).hexdigest()
        
        # Compare hashes
        return test_hash == pwd_hash
    except Exception:
        return False
