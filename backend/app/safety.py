from __future__ import annotations
import re

BLOCKED_KEYWORDS = [
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE",
    "TRUNCATE", "EXEC", "EXECUTE", "ATTACH", "DETACH",
    "REINDEX", "REPLACE", "ROLLBACK", "VACUUM", "PRAGMA",
]

DANGEROUS_FUNCTIONS = [
    "writefile", "load_extension", "readfile", "fileio",
]

MAX_RESULT_ROWS = 2000


class SafetyError(Exception):
    pass


def validate_query(sql: str) -> str:
    raw = sql.strip()
    if not raw:
        raise SafetyError("Query is empty")
    if raw.count(";") > 1:
        raise SafetyError("Multiple statements are not allowed")
    if raw.upper().startswith(";") or raw.count(";") == 1 and not raw.rstrip().endswith(";"):
        raise SafetyError("Only a single statement is allowed")

    upper = raw.upper().strip().rstrip(";").strip()
    if not (upper.startswith("SELECT") or upper.startswith("WITH")):
        raise SafetyError("Only SELECT queries are allowed")

    for kw in BLOCKED_KEYWORDS:
        pattern = r"\b" + re.escape(kw) + r"\b"
        if re.search(pattern, upper):
            raise SafetyError(f"Keyword '{kw}' is not allowed (read-only mode)")

    for fn in DANGEROUS_FUNCTIONS:
        if fn.lower() in raw.lower():
            raise SafetyError(f"Function '{fn}' is not allowed")

    if "SELECT" not in upper:
        raise SafetyError("Query must contain SELECT")

    if "LIMIT" not in upper:
        clean = raw.rstrip().rstrip(";")
        raw = clean + f" LIMIT {MAX_RESULT_ROWS}"

    return raw
