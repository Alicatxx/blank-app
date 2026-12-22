import json
import os
from pathlib import Path


_INITIALIZED_DATABASE_URLS = set()


class PersistentStorageError(OSError):
    pass


def _psycopg():
    try:
        import psycopg
    except ImportError as error:
        raise PersistentStorageError(
            "Supabase persistence requires psycopg. Install the project dependencies."
        ) from error
    return psycopg


def ensure_supabase_table(database_url):
    if database_url in _INITIALIZED_DATABASE_URLS:
        return
    psycopg = _psycopg()
    try:
        with psycopg.connect(database_url, connect_timeout=10) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS public.app_state (
                    key text PRIMARY KEY,
                    payload jsonb NOT NULL,
                    updated_at timestamptz NOT NULL DEFAULT now()
                )
                """
            )
        _INITIALIZED_DATABASE_URLS.add(database_url)
    except Exception as error:
        raise PersistentStorageError(
            f"Could not initialize Supabase persistent storage: {error}"
        ) from error


def _load_supabase_payload(database_url, storage_key):
    psycopg = _psycopg()
    try:
        with psycopg.connect(database_url, connect_timeout=10) as connection:
            row = connection.execute(
                "SELECT payload FROM public.app_state WHERE key = %s",
                (storage_key,)
            ).fetchone()
    except Exception as error:
        raise PersistentStorageError(
            f"Could not load {storage_key} from Supabase: {error}"
        ) from error

    if row is None:
        return False, None
    payload = row[0]
    if isinstance(payload, str):
        payload = json.loads(payload)
    return True, payload


def _save_supabase_payload(database_url, storage_key, payload, default_serializer):
    psycopg = _psycopg()
    try:
        serialized_payload = json.dumps(
            payload,
            ensure_ascii=False,
            default=default_serializer
        )
        with psycopg.connect(database_url, connect_timeout=10) as connection:
            connection.execute(
                """
                INSERT INTO public.app_state (key, payload)
                VALUES (%s, %s::jsonb)
                ON CONFLICT (key)
                DO UPDATE SET payload = EXCLUDED.payload, updated_at = now()
                """,
                (storage_key, serialized_payload)
            )
    except Exception as error:
        raise PersistentStorageError(
            f"Could not save {storage_key} to Supabase: {error}"
        ) from error


def load_json_payload(file_path, *, database_url="", storage_key=""):
    file_path = Path(file_path)
    if database_url and storage_key:
        found, payload = _load_supabase_payload(database_url, storage_key)
        if found:
            return True, payload

    if not file_path.exists():
        return False, None

    with file_path.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    if database_url and storage_key:
        _save_supabase_payload(database_url, storage_key, payload, None)
    return True, payload


def save_json_payload(
    file_path,
    payload,
    *,
    database_url="",
    storage_key="",
    default_serializer=None
):
    file_path = Path(file_path)
    if database_url and storage_key:
        _save_supabase_payload(
            database_url,
            storage_key,
            payload,
            default_serializer
        )

    file_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = file_path.with_suffix(f"{file_path.suffix}.tmp")
    with temp_path.open("w", encoding="utf-8") as file:
        json.dump(
            payload,
            file,
            ensure_ascii=False,
            indent=2,
            default=default_serializer
        )
        file.flush()
        os.fsync(file.fileno())
    temp_path.replace(file_path)
    try:
        dir_fd = os.open(str(file_path.parent), os.O_RDONLY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    except OSError:
        pass
