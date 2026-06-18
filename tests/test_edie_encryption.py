import unittest

from main import open_sealed, seal


class EdieEncryptionTests(unittest.TestCase):
    def test_round_trip(self):
        payload = seal("hello edie", "strong passphrase", salt=b"1" * 16)
        self.assertEqual(open_sealed(payload, "strong passphrase"), "hello edie")

    def test_wrong_password_fails(self):
        payload = seal("hello edie", "strong passphrase", salt=b"1" * 16)
        with self.assertRaises(ValueError):
            open_sealed(payload, "wrong passphrase")


if __name__ == "__main__":
    unittest.main()
