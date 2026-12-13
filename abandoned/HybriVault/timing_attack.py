# Source - https://stackoverflow.com/a/74397701
# Posted by Lorenz Hetterich, modified by community. See post 'Timeline' for change history
# Retrieved 2026-12-09, License - CC BY-SA 4.0

"""Ataque de timing para recuperar password con verify_password vulnerable."""
import time
import string
from 

# We want to leak this
stored_pwd = "S3cret"

def verify_password(entered_pwd: str) -> bool:
    """Compara password de forma vulnerable a timing attack."""
    if len(stored_pwd) != len(entered_pwd):
        return False
    for i in range(len(stored_pwd)):
        if stored_pwd[i] != entered_pwd[i]:
            return False
    return True

possibleChars = string.printable
MEASUREMENTS = 2000  # works even with numbers as small as 20 (for me)

def find_char(prefix: str, len_pwd: int) -> str:
    """Encuentra un caracter por tiempo de respuesta."""
    tmr = {i: 9999999999 for i in possibleChars}
    for i in possibleChars:
        # j no se usa, solo repite -> _
        for _ in range(MEASUREMENTS):
            entered_pwd = prefix + i + i * (len_pwd - len(prefix) - 1)
            st = time.perf_counter_ns()
            verify_password(entered_pwd)
            endTime = time.perf_counter_ns() - st
            tmr[i] = min(endTime, tmr[i])
    return max(tmr.items(), key=lambda x: x[1])[0]

def find_length(max_length: int = 100) -> int:
    """Encuentra la longitud del password por tiempo."""
    # i no se usa en la lista, solo repite -> _
    tmr = [99999999 for _ in range(max_length + 1)]
    for i in range(max_length + 1):
        # j no se usa, solo repite -> _
        for _ in range(MEASUREMENTS):
            st = time.perf_counter_ns()
            verify_password("X" * i)
            endTime = time.perf_counter_ns() - st
            tmr[i] = min(endTime, tmr[i])
    return max(enumerate(tmr), key=lambda x: x[1])[0]

length = find_length()
print(f"password length: {length}")

recovered_password = ""
# i no se usa, solo repite length veces -> _
for _ in range(length):
    recovered_password += find_char(recovered_password, length)
    print(f"{recovered_password}{'?' * (length - len(recovered_password))}")

print(f"Password: {recovered_password}")
