from pathlib import Path
from datetime import date, timedelta
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

import psycopg

import database as db


class DatabaseTests(unittest.TestCase):
    def setUp(self):
        url_patch = patch.object(db, "DATABASE_URL", "")
        url_patch.start()
        self.addCleanup(url_patch.stop)
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        path_patch = patch.object(db, "DB_PATH", str(Path(temporary.name) / "test.db"))
        path_patch.start()
        self.addCleanup(path_patch.stop)
        db.init_db()

    def test_failed_transaction_rolls_back_all_writes(self):
        with self.assertRaises(RuntimeError):
            with db.get_conn() as conn:
                conn.execute(
                    "INSERT INTO users (name, email, password_hash, role, created_at) "
                    "VALUES (%s, %s, %s, %s, %s)",
                    ("Member", "rollback@example.test", "unused", "employee", "2026-09-19"),
                )
                raise RuntimeError("abort")
        self.assertIsNone(db.get_user_by_email("rollback@example.test"))

    def test_project_membership_duplicate_is_ignored_but_invalid_user_is_rejected(self):
        manager = db.create_user("Manager", "pm@example.test", "unused", "pm")
        project = db.create_project("Project", "", manager)
        db.add_project_member(project, manager)
        db.add_project_member(project, manager)
        self.assertEqual(len(db.get_project_members(project)), 1)
        with self.assertRaises(db.INTEGRITY_ERRORS):
            db.add_project_member(project, manager + 100)

    def test_parameter_values_are_not_rewritten(self):
        name = "O'Brien? %s @ \\"
        user = db.create_user(name, "parameter@example.test", "unused", "employee")
        self.assertEqual(db.get_user_by_id(user)["name"], name)

    def test_postgres_connection_failure_never_opens_sqlite(self):
        with patch.object(db, "DATABASE_URL", "postgresql://example.invalid/postgres"):
            with patch.object(db, "_pool", None), patch.object(db, "ConnectionPool") as pool_class:
                pool_class.return_value.connection.side_effect = psycopg.OperationalError("offline")
                with patch.object(db.sqlite3, "connect") as sqlite_connect:
                    with self.assertRaises(psycopg.OperationalError):
                        with db.get_conn():
                            self.fail("Connection must fail")
                    sqlite_connect.assert_not_called()

    def test_postgres_reuses_pool_and_rolls_back_on_error(self):
        with patch.object(db, "DATABASE_URL", "postgresql://example.invalid/postgres"):
            with patch.object(db, "_pool", None), patch.object(db, "ConnectionPool") as pool_class:
                pool = pool_class.return_value
                with db.get_conn() as first:
                    pass
                with self.assertRaisesRegex(RuntimeError, "abort"):
                    with db.get_conn() as conn:
                        self.assertIs(conn, first)
                        raise RuntimeError("abort")
                pool_class.assert_called_once()
                self.assertEqual(pool.connection.call_count, 2)
                self.assertEqual(pool_class.call_args.kwargs["kwargs"]["sslmode"], "require")
                self.assertEqual(pool_class.call_args.kwargs["kwargs"]["connect_timeout"], 10)
                self.assertIs(pool.connection.return_value.__exit__.call_args.args[0], RuntimeError)
                db.close_pool()
                pool.close.assert_called_once()

    def test_overdue_items_can_use_already_loaded_action_items(self):
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        rows = [
            {"id": 1, "status": "Pending", "deadline": yesterday},
            {"id": 2, "status": "Completed", "deadline": yesterday},
            {"id": 3, "status": "Pending", "deadline": None},
        ]
        with patch.object(db, "get_conn", side_effect=AssertionError("Unexpected query")):
            self.assertEqual(db.get_overdue_items(rows), [rows[0]])

    def test_invalid_database_url_does_not_select_sqlite(self):
        with patch.object(db, "DATABASE_URL", "https://example.invalid"):
            with self.assertRaisesRegex(ValueError, "PostgreSQL connection URL"):
                with db.get_conn():
                    self.fail("Invalid URL must fail")

    def test_missing_database_url_does_not_recreate_old_sqlite_database(self):
        with patch.object(db, "DB_PATH", None):
            with patch.object(db.sqlite3, "connect") as connect:
                with self.assertRaisesRegex(ValueError, "Set DATABASE_URL"):
                    with db.get_conn():
                        self.fail("Missing configuration must fail")
                connect.assert_not_called()
