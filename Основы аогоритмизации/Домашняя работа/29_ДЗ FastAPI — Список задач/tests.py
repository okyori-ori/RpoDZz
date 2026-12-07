import unittest
from fastapi.testclient import TestClient
from main import app, tasks


class TasksTest(unittest.TestCase):
    def setUp(self):
        tasks.clear()
        self.client = TestClient(app)

    def test_create_list_and_validation(self):
        self.assertEqual(self.client.get("/").json(), {"message":"Мой список задач"})
        self.assertEqual(self.client.get("/tasks").json(), [])
        first = self.client.post("/tasks", json={"title":"Изучить FastAPI"})
        self.assertEqual(first.status_code, 201)
        self.assertEqual(first.json(), {"title":"Изучить FastAPI", "completed":False})
        second = self.client.post("/tasks", json={"title":"Сдать ДЗ", "completed":True})
        self.assertEqual(second.status_code, 201)
        self.assertEqual(len(self.client.get("/tasks").json()), 2)
        for data in [{"title":""}, {"title":"a"*101}, {}, {"title":123}]:
            self.assertEqual(self.client.post("/tasks", json=data).status_code, 422)
        self.assertEqual(len(self.client.get("/tasks").json()), 2)
        self.assertEqual(self.client.get("/docs").status_code, 200)


if __name__ == "__main__":
    unittest.main()
