import unittest

from txwatcher import TxWatcher


class TxWatcherPython3CompatTests(unittest.TestCase):
    def test_import_and_init_under_python3(self):
        watcher = TxWatcher(["addr_1"])
        self.assertEqual(watcher.addresses, {"addr_1"})

    def test_on_message_dispatches_parsed_payload(self):
        watcher = TxWatcher()
        received = []
        watcher.on_tx += received.append

        watcher.on_message(None, '{"op":"utx","x":{"hash":"abc"}}')

        self.assertEqual(received[0]["op"], "utx")


if __name__ == "__main__":
    unittest.main()
