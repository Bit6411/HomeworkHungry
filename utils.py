import string
import random

from fastapi import UploadFile

def create_invite_code():
    """Generate a random invite code consisting of [A-Z][0-9]."""
    
    chars = string.ascii_uppercase + string.digits

    invite_code = ''.join(random.choice(chars) for _ in range(6))
    return invite_code

def get_file_size(file: UploadFile) -> int:
    """Get the file size of a file uploaded in an endpoint."""

    # file.seek(offset, from_what)
    # from_what = 0 : reference point at beginning of file
    # from_what = 1 : reference point at current file position
    # from_what = 2 : reference point at end of file
    # from_what defaults to 0

    # Move file pointer to end of file
    file.file.seek(0, 2)

    # Return current position in file stream
    file_size = file.file.tell()

    # Reset file pointer to beginning of file
    file.file.seek(0, 0)

    return file_size