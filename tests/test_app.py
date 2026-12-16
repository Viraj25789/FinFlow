import unittest
import re
import uuid
from datetime import date

from werkzeug.security import generate_password_hash

from app import SavingsGoal, User, ai_categorize, app, csv_safe_cell, db, parse_date, parse_positive_amount, valid_username


class FinFlowHelperTests(unittest.TestCase):
    @staticmethod
    def csrf_token(client):
        response = client.get('/login')
        match = re.search(rb'name="_csrf_token" value="([^"]+)"', response.data)
        if not match:
            raise AssertionError("CSRF token was not rendered in the login form")
        return match.group(1).decode()

    @classmethod
    def setUpClass(cls):
        app.config.update(
            TESTING=True,
            SECRET_KEY="test-secret-key",
            SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
        )
        with app.app_context():
            db.create_all()

    @classmethod
    def tearDownClass(cls):
        with app.app_context():
            db.session.remove()
            db.drop_all()

    def setUp(self):
        with app.app_context():
            db.drop_all()
            db.create_all()

    def test_username_validation(self):
        self.assertTrue(valid_username("viraj_257"))
        self.assertFalse(valid_username("ab"))
        self.assertFalse(valid_username("bad name"))
        self.assertFalse(valid_username("name/other"))

    def test_positive_amount_validation_rejects_invalid_values(self):
        self.assertEqual(parse_positive_amount("125.50"), 125.50)
        for value in ("0", "-1", "nan", "inf", "not-a-number", None):
            self.assertIsNone(parse_positive_amount(value))

    def test_csv_formula_injection_is_neutralized(self):
        self.assertEqual(csv_safe_cell("=1+1"), "'=1+1")
        self.assertEqual(csv_safe_cell("  @SUM(A1:A2)"), "'  @SUM(A1:A2)")
        self.assertEqual(csv_safe_cell("Groceries"), "Groceries")

    def test_parse_date_accepts_iso_date(self):
        self.assertEqual(parse_date("2026-11-20"), date(2026, 11, 20))

    def test_parse_date_returns_none_for_invalid_input(self):
        self.assertIsNone(parse_date("20/11/2026"))
        self.assertIsNone(parse_date(""))

    def test_keyword_categorization(self):
        self.assertEqual(ai_categorize("Monthly groceries shopping"), "Food")
        self.assertEqual(ai_categorize("Petrol refill"), "Transport")
        self.assertEqual(ai_categorize("Unrecognized purchase"), "Other")

    def test_savings_goal_progress_is_bounded(self):
        goal = SavingsGoal(title="Emergency fund", target=1000, saved=1250)
        self.assertEqual(goal.percent, 100)
        self.assertEqual(goal.remaining, 0)

    def test_savings_goal_handles_zero_target(self):
        goal = SavingsGoal(title="New goal", target=0, saved=0)
        self.assertEqual(goal.percent, 0)
        self.assertEqual(goal.remaining, 0)

    def test_private_routes_redirect_anonymous_users_to_login(self):
        app.config.update(TESTING=True)
        client = app.test_client()
        for path in ("/", "/expense", "/income", "/api/summary"):
            response = client.get(path)
            self.assertEqual(response.status_code, 302, path)
            self.assertIn("/login", response.headers["Location"])

    def test_logout_requires_post(self):
        response = app.test_client().get('/logout')
        self.assertEqual(response.status_code, 405)

    def test_post_without_csrf_token_is_rejected(self):
        response = app.test_client().post('/login', data={
            "username": "nobody", "password": "wrong-password"
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn(b"CSRF token", response.data)

    def test_first_registration_requires_server_bootstrap_token(self):
        app.config['ADMIN_BOOTSTRAP_TOKEN'] = 'test-bootstrap-secret'
        client = app.test_client()
        token = self.csrf_token(client)
        client.post('/register', data={
            '_csrf_token': token, 'username': 'first_admin',
            'password': 'long-enough-password', 'admin_bootstrap_token': 'wrong-token',
        })
        with app.app_context():
            self.assertEqual(User.query.count(), 0)

    def test_first_registration_with_token_creates_admin(self):
        app.config['ADMIN_BOOTSTRAP_TOKEN'] = 'test-bootstrap-secret'
        client = app.test_client()
        token = self.csrf_token(client)
        response = client.post('/register', data={
            '_csrf_token': token, 'username': 'first_admin',
            'password': 'long-enough-password', 'admin_bootstrap_token': 'test-bootstrap-secret',
        })
        self.assertEqual(response.status_code, 302)
        with app.app_context():
            first_user = User.query.filter_by(username='first_admin').first()
            self.assertIsNotNone(first_user)
            self.assertTrue(first_user.is_admin)
        app.config.pop('ADMIN_BOOTSTRAP_TOKEN', None)

    def test_non_admin_cannot_open_admin_panel_or_delete_users(self):
        app.config.update(TESTING=True)
        username = f"role_test_{uuid.uuid4().hex}"
        with app.app_context():
            user = User(
                username=username,
                password_hash=generate_password_hash("test-password"),
                is_admin=False,
            )
            db.session.add(user)
            db.session.commit()
            user_id = user.id

        try:
            client = app.test_client()
            token = self.csrf_token(client)
            login_response = client.post(
                "/login",
                data={"_csrf_token": token, "username": username, "password": "test-password"},
            )
            self.assertEqual(login_response.status_code, 302)
            self.assertEqual(client.get("/admin").status_code, 403)
            self.assertEqual(
                client.post("/admin/delete_user/1", data={"_csrf_token": token}).status_code, 403
            )
        finally:
            with app.app_context():
                test_user = db.session.get(User, user_id)
                if test_user is not None:
                    db.session.delete(test_user)
                    db.session.commit()
                db.session.remove()


if __name__ == "__main__":
    unittest.main()
