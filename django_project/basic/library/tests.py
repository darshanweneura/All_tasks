from django.test import TestCase


class LibraryTest(TestCase):

    def test_example(self):

        result = 10 + 20

        self.assertEqual(result, 30)