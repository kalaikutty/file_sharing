import argparse
import io
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import server


class NetworkDiscoveryTests(unittest.TestCase):
    def test_wifi_without_default_route(self):
        with patch("server.socket.socket") as sock, patch(
            "server.socket.getaddrinfo",
            return_value=[(socket.AF_INET, 0, 0, "", ("192.168.1.25", 0))],
        ):
            sock.return_value.__enter__.return_value.connect.side_effect = OSError("No route")
            self.assertEqual(server.get_lan_ips(), ["192.168.1.25"])

    def test_multiple_adapters_are_deduplicated_and_localhost_is_excluded(self):
        addresses = ["127.0.0.1", "0.0.0.0", "224.0.0.1", "192.168.1.25", "10.0.0.2"]
        with patch("server.socket.socket") as sock, patch(
            "server.socket.getaddrinfo",
            return_value=[(socket.AF_INET, 0, 0, "", (ip, 0)) for ip in addresses],
        ):
            sock.return_value.__enter__.return_value.getsockname.return_value = ("10.0.0.2", 0)
            self.assertEqual(server.get_lan_ips(), ["10.0.0.2", "192.168.1.25"])

    def test_no_network_does_not_advertise_localhost(self):
        with patch("server.socket.socket") as sock, patch(
            "server.socket.getaddrinfo", side_effect=socket.gaierror("No address")
        ), self.assertLogs(server.app.logger, level="WARNING"):
            sock.return_value.__enter__.return_value.connect.side_effect = OSError("No route")
            self.assertEqual(server.get_lan_ips(), [])

    def test_explicit_address_must_be_assigned_to_pc(self):
        with patch("server.socket.socket") as sock:
            self.assertEqual(server.local_ipv4("192.168.1.25"), "192.168.1.25")
            sock.return_value.__enter__.return_value.bind.assert_called_once_with(
                ("192.168.1.25", 0)
            )
            sock.return_value.__enter__.return_value.bind.side_effect = OSError("Not assigned")
            with self.assertRaises(argparse.ArgumentTypeError):
                server.local_ipv4("192.168.1.26")
        for value in ["example.com", "::1", "127.0.0.1", "0.0.0.0", "224.0.0.1"]:
            with self.subTest(value=value), self.assertRaises(argparse.ArgumentTypeError):
                server.local_ipv4(value)


class WifiSharingTests(unittest.TestCase):
    def setUp(self):
        self.urls = ["http://10.0.0.2:8080", "http://192.168.1.25:8080"]
        self.state = patch.multiple(
            server, CONNECTION_URLS=self.urls, BASE_URL=self.urls[0], MODE="lan",
            EXPIRY_MIN=0, SERVER_IP="",
        )
        self.state.start()
        self.addCleanup(self.state.stop)
        self.pc = server.app.test_client()
        self.phone = server.app.test_client()

    def test_startup_prefers_explicit_wifi_address_and_custom_port(self):
        with patch("sys.argv", ["server.py", "--ip", "192.168.1.25", "--port", "8080"]), patch(
            "server.local_ipv4", return_value="192.168.1.25"
        ), patch("server.get_lan_ips", return_value=["10.0.0.2", "192.168.1.25"]), patch(
            "server.app.run"
        ) as run, patch("threading.Timer"), patch("atexit.register"), patch(
            "signal.signal"
        ), patch("builtins.print"):
            server.main()
        self.assertEqual(server.CONNECTION_URLS, list(reversed(self.urls)))
        self.assertEqual(server.BASE_URL, self.urls[1])
        run.assert_called_once_with(
            host="0.0.0.0", port=8080, debug=False, use_reloader=False, threaded=True
        )

    def test_qr_selects_wifi_url_and_preserves_receiving_interface(self):
        with patch("server.make_qr_b64", side_effect=lambda url: "qr:" + url):
            desktop = self.pc.get("/qr").get_json()
            self.assertEqual(desktop["url"], self.urls[0])
            self.assertEqual(desktop["urls"], self.urls)
            selected = self.pc.get("/qr", query_string={"url": self.urls[1]}).get_json()
            self.assertEqual(selected["url"], self.urls[1])
            self.assertEqual(selected["qr"], "qr:" + self.urls[1])
            phone = self.phone.get("/qr", base_url=self.urls[1]).get_json()
            self.assertEqual(phone["url"], self.urls[1])

    def test_qr_rejects_unadvertised_url_and_untrusted_host(self):
        response = self.pc.get("/qr", query_string={"url": "https://example.com"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())
        with patch("server.make_qr_b64", return_value=""):
            response = self.pc.get("/qr", base_url="http://example.com").get_json()
        self.assertEqual(response["url"], self.urls[0])

    def test_no_network_shows_warning_instead_of_localhost_qr(self):
        with patch.multiple(server, CONNECTION_URLS=[], BASE_URL="http://127.0.0.1:8080"):
            data = self.pc.get("/qr").get_json()
        self.assertEqual(data["url"], "")
        self.assertEqual(data["qr"], "")
        self.assertEqual(data["urls"], [])
        self.assertIn("No network address", data["warning"])

    def test_hotspot_credentials_are_preserved(self):
        with patch("server.MODE", "hotspot"), patch("server.make_qr_b64", return_value=""):
            data = self.pc.get("/qr").get_json()
        self.assertEqual(data["mode"], "hotspot")
        self.assertEqual(data["ssid"], server.HOTSPOT_SSID)
        self.assertEqual(data["pass"], server.HOTSPOT_PASS)

    def test_two_devices_share_files_text_and_live_events(self):
        with tempfile.TemporaryDirectory() as directory, patch.multiple(
            server, UPLOAD_DIR=Path(directory), META_FILE=Path(directory) / ".meta.json",
            _shared_text={"text": "", "revision": 0},
        ):
            events = self.phone.get("/events", buffered=False)
            try:
                stream = iter(events.response)
                self.assertIn(b"connected", next(stream))
                response = self.pc.post(
                    "/upload", data={"files": (io.BytesIO(b"wifi file"), "wifi.txt")}
                )
                self.assertEqual(response.status_code, 200)
                self.assertIn(b'"type": "uploaded"', next(stream))
                files = self.phone.get("/files").get_json()
                self.assertEqual(len(files), 1)
                downloaded = self.phone.get("/download/" + files[0]["filename"])
                try:
                    self.assertEqual(downloaded.data, b"wifi file")
                finally:
                    downloaded.close()
                self.assertEqual(self.phone.post("/text", json={"text": "over Wi-Fi"}).status_code, 200)
                self.assertIn(b'"type": "text"', next(stream))
                self.assertEqual(self.pc.get("/text").get_json()["text"], "over Wi-Fi")
                self.assertEqual(self.phone.delete("/files/" + files[0]["filename"]).status_code, 200)
                self.assertIn(b'"type": "deleted"', next(stream))
                self.assertEqual(self.pc.get("/files").get_json(), [])
            finally:
                events.close()


if __name__ == "__main__":
    unittest.main()
