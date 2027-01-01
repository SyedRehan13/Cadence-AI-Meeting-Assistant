import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi import FastAPI
from fastapi.testclient import TestClient

import database as db
from deps import get_current_user
from routers.action_items import router


class ManagerFollowupTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        for name, value in [('DATABASE_URL', ''), ('DB_PATH', str(Path(temporary.name) / 'test.db'))]:
            patcher = patch.object(db, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        db.init_db()
        manager_id = db.create_user('Manager', 'manager@example.test', 'unused', 'pm')
        employee_id = db.create_user('Employee', 'employee@example.test', 'unused', 'employee')
        meeting_id = db.add_meeting('Planning', '', '', manager_id)
        approved_id = db.add_action_item(meeting_id, 'Ship release', 'Employee', '2027-01-10', 'High', '', employee_id)
        unapproved_id = db.add_action_item(meeting_id, 'Draft task', 'Employee', '2027-01-11', 'Low', '', employee_id)
        db.approve_action_item(approved_id)
        self.followup_id = db.add_followup(approved_id, 'Email', 'Please update me', manager_id, employee_id)
        db.add_followup(unapproved_id, 'Email', 'Hidden draft', manager_id, employee_id)
        self.user = {'id': manager_id, 'role': 'pm'}
        app = FastAPI()
        app.include_router(router)
        app.dependency_overrides[get_current_user] = lambda: self.user
        self.client = TestClient(app)

    def test_manager_gets_approved_followups_with_task_details(self):
        response = self.client.get('/action-items/followups')
        self.assertEqual(response.status_code, 200)
        rows = response.json()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['id'], self.followup_id)
        self.assertEqual(rows[0]['task'], 'Ship release')
        self.assertEqual(rows[0]['meeting_title'], 'Planning')
        self.assertEqual(rows[0]['employee_name'], 'Employee')

    def test_employee_cannot_read_manager_followups(self):
        self.user['role'] = 'employee'
        response = self.client.get('/action-items/followups')
        self.assertEqual(response.status_code, 403)


if __name__ == '__main__':
    unittest.main()
