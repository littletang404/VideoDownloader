from __future__ import annotations

import json
import tempfile
import unittest
from unittest import mock
import sys
from pathlib import Path

import yt_dlp

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from VideoDownloader.core.cookie_manager import CookieManager
from VideoDownloader.core.douyin_compat import apply_douyin_compat
from VideoDownloader.core.downloader import DownloadTask, Downloader
from VideoDownloader.core.link_parser import LinkParser
from VideoDownloader.core.runtime import (
    build_js_runtime_args,
    build_js_runtime_config,
    summarize_process_error,
)
from VideoDownloader.core.task_manager import TaskManager, TaskRecord
from VideoDownloader.utils import clean_filename


class LinkParserTests(unittest.TestCase):
    def setUp(self):
        self.parser = LinkParser()

    def test_platform_detection_and_generic_fallback(self):
        self.assertEqual(
            self.parser.identify_platform("https://youtu.be/example"),
            "youtube",
        )
        self.assertEqual(
            self.parser.identify_platform("https://www.bilibili.com/video/BV1"),
            "bilibili",
        )
        self.assertEqual(
            self.parser.identify_platform(
                "https://www.douyin.com/jingxuan?modal_id=1234567890123456789"
            ),
            "douyin",
        )
        self.assertEqual(
            self.parser.identify_platform("https://v.douyin.com/example/"),
            "douyin",
        )
        self.assertEqual(
            self.parser.identify_platform("https://cdn.example.com/a.m3u8?token=1"),
            "m3u8",
        )
        self.assertEqual(
            self.parser.identify_platform("https://example.com/video/123"),
            "generic",
        )
        self.assertIsNone(self.parser.identify_platform("not a url"))

    def test_douyin_jingxuan_normalization(self):
        self.assertEqual(
            self.parser.normalize_url(
                "https://www.douyin.com/jingxuan?modal_id=1234567890123456789"
            ),
            "https://www.douyin.com/video/1234567890123456789",
        )
        self.assertEqual(
            self.parser.normalize_url(
                "https://www.douyin.com/jingxuan/film?modal_id=1234567890123456789"
            ),
            "https://www.douyin.com/video/1234567890123456789",
        )
        unchanged = "https://www.douyin.com/jingxuan?foo=bar"
        self.assertEqual(self.parser.normalize_url(unchanged), unchanged)

    def test_available_heights_are_unique_and_descending(self):
        formats = [
            {"height": 1080, "vcodec": "h264"},
            {"height": 2160, "vcodec": "av1"},
            {"height": 1080, "vcodec": "vp9"},
            {"height": 0, "vcodec": "none"},
        ]
        self.assertEqual(self.parser.available_heights(formats), [2160, 1080])


class RuntimeTests(unittest.TestCase):
    def test_douyin_compat_signs_detail_request_and_adds_referer(self):
        class Cookie:
            def __init__(self, value):
                self.value = value

        class LegacyDouyinIE:
            def __init__(self):
                self.queries = []
                self.cookies = {
                    "passport_csrf_token": Cookie("csrf"),
                    "ttwid": Cookie("ttwid"),
                    "UIFID": Cookie("uifid-value"),
                }

            def _match_id(self, _url):
                return "1234567890123456789"

            def _get_cookies(self, _url):
                return self.cookies

            def _download_json(self, _url, _video_id, *_args, **kwargs):
                query = kwargs["query"]
                self.queries.append(query)
                if "x-secsdk-web-signature" not in query:
                    return None
                return {"aweme_detail": {"aweme_id": "1234567890123456789"}}

            def _parse_aweme_video_app(self, detail):
                return {"id": detail["aweme_id"]}

        self.assertTrue(apply_douyin_compat(LegacyDouyinIE))
        self.assertFalse(apply_douyin_compat(LegacyDouyinIE))
        with mock.patch(
            "VideoDownloader.core.douyin_compat.time.time",
            return_value=1_765_296_000,
        ):
            result = LegacyDouyinIE()._real_extract(
                "https://www.douyin.com/video/1234567890123456789"
            )
        self.assertEqual(result["id"], "1234567890123456789")
        self.assertEqual(result["http_headers"]["Referer"], "https://www.douyin.com/")

    def test_douyin_compat_skips_newer_upstream_extractor(self):
        class CurrentDouyinIE:
            def _sign_query(self, query):
                return query

        self.assertFalse(apply_douyin_compat(CurrentDouyinIE))

    def test_deno_cli_uses_current_combined_syntax(self):
        args = build_js_runtime_args("C:/tools/deno.exe")
        self.assertEqual(args[0], "--js-runtimes")
        self.assertTrue(args[1].startswith("deno:"))
        self.assertNotIn("--js-deno-path", args)

    def test_deno_api_config(self):
        config = build_js_runtime_config("C:/tools/deno.exe")
        self.assertIn("path", config["deno"])
        self.assertEqual(build_js_runtime_config(None), {"deno": {}})

    def test_bilibili_412_has_actionable_message(self):
        message = summarize_process_error(
            "ERROR: [BiliBili] Unable to download JSON metadata: "
            "HTTP Error 412: Precondition Failed"
        )
        self.assertIn("Bilibili", message)
        self.assertIn("HTTP 412", message)
        self.assertIn("Cookie", message)


    def test_douyin_fresh_cookie_error_is_localized(self):
        message = summarize_process_error(
            "ERROR: [Douyin] 123: Fresh cookies (not necessarily logged in) are needed"
        )
        self.assertIn("抖音", message)
        self.assertIn("Cookie", message)

class CookieManagerTests(unittest.TestCase):
    def test_json_cookie_import_and_validation(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            manager = CookieManager(temp_dir)
            payload = json.dumps(
                [
                    {
                        "domain": ".youtube.com",
                        "path": "/",
                        "secure": True,
                        "expirationDate": 2_000_000_000,
                        "name": "SID",
                        "value": "test-value",
                    }
                ]
            )
            self.assertTrue(manager.import_from_text("youtube", payload))
            self.assertTrue(manager.is_cookie_valid("youtube"))
            content = manager.load_cookie("youtube")
            self.assertIn("# Netscape HTTP Cookie File", content)
            self.assertIn("\tSID\ttest-value", content)


    def test_douyin_cookie_platform(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            manager = CookieManager(temp_dir)
            payload = json.dumps([
                {
                    "domain": ".douyin.com",
                    "path": "/",
                    "secure": True,
                    "name": "ttwid",
                    "value": "fresh-test-cookie",
                }
            ])
            self.assertTrue(manager.import_from_text("douyin", payload))
            self.assertEqual(
                manager.auto_detect_platform(
                    "https://www.douyin.com/jingxuan?modal_id=1234567890"
                ),
                "douyin",
            )
            self.assertIsNotNone(manager.get_cookie_path_for_yt_dlp("douyin"))

class DownloaderTests(unittest.TestCase):
    def test_bilibili_download_switches_to_fallback_after_ssl_error(self):
        attempts = []

        class FakeYoutubeDL:
            def __init__(self, options):
                self.options = options

            def __enter__(self):
                return self

            def __exit__(self, *_args):
                return False

            def download(self, _urls):
                attempts.append(self.options)
                if len(attempts) == 1:
                    raise yt_dlp.utils.DownloadError(
                        "SSL: UNEXPECTED_EOF_WHILE_READING"
                    )
                return 0

        with tempfile.TemporaryDirectory() as temp_dir:
            downloader = Downloader()
            task = DownloadTask(
                "task_1",
                "https://www.bilibili.com/video/BV1",
                "bestvideo*+bestaudio/best",
                str(Path(temp_dir) / "video.%(ext)s"),
                platform="bilibili",
            )
            downloader.tasks[task.task_id] = task
            with mock.patch(
                "VideoDownloader.core.downloader.yt_dlp.YoutubeDL",
                FakeYoutubeDL,
            ):
                downloader._download_thread(task.task_id, None)

        self.assertEqual(task.state.value, "completed")
        self.assertEqual(attempts[0]["retries"], 2)
        self.assertEqual(
            attempts[1]["format"],
            "bestvideo*+bestaudio[url!*=mcdn.bilivideo.cn]/best",
        )
        self.assertTrue(attempts[1]["continuedl"])
        self.assertFalse(attempts[1]["overwrites"])
        self.assertEqual(attempts[1]["retries"], 10)
    def test_bilibili_network_error_uses_non_mcdn_audio_fallback(self):
        task = DownloadTask(
            "task_1",
            "https://www.bilibili.com/video/BV1",
            "bestvideo*+bestaudio/best",
            "video.%(ext)s",
            platform="bilibili",
        )
        self.assertEqual(
            Downloader._bilibili_fallback_format(task),
            "bestvideo*+bestaudio[url!*=mcdn.bilivideo.cn]/best",
        )
        self.assertTrue(
            Downloader._is_network_download_error(
                "SSL: UNEXPECTED_EOF_WHILE_READING"
            )
        )
        self.assertFalse(
            Downloader._is_network_download_error("Fresh cookies are needed")
        )
    def test_duplicate_download_error_lines_are_collapsed(self):
        message = "[download] Got error: SSL EOF"
        details = Downloader._combine_error_details(
            ["ERROR:", message],
            RuntimeError(f"ERROR:\n{message}"),
        )
        self.assertEqual(details, message)

    def test_download_policy_preserves_or_overwrites_existing_files(self):
        resume = Downloader._download_policy(False)
        overwrite = Downloader._download_policy(True)
        self.assertTrue(resume["continuedl"])
        self.assertFalse(resume["overwrites"])
        self.assertEqual(resume["retries"], 10)
        self.assertFalse(overwrite["continuedl"])
        self.assertTrue(overwrite["overwrites"])

    def test_find_existing_outputs_matches_only_exact_title_prefix(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)
            expected = {
                folder / "sample.mp4",
                folder / "sample.f100.mp4",
                folder / "sample.f100.mp4.part",
            }
            for path in expected | {folder / "sample extra.mp4"}:
                path.write_bytes(b"test")
            found = Downloader.find_existing_outputs(
                str(folder / "sample.%(ext)s")
            )
            self.assertEqual(set(found), expected)

    def test_progress_hook_payload(self):
        payload = Downloader._progress_payload(
            {
                "status": "downloading",
                "downloaded_bytes": 50,
                "total_bytes": 100,
                "speed": 1024,
                "eta": 65,
            }
        )
        self.assertEqual(payload["progress"], 50)
        self.assertEqual(payload["eta"], "1:05")
        self.assertIn("/s", payload["speed"])


class TaskManagerTests(unittest.TestCase):
    def test_remove_single_history_keeps_other_records_and_video_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)
            history_path = str(folder / "history.json")
            video_path = folder / "kept-video.mp4"
            video_path.write_bytes(b"video")
            manager = TaskManager(history_path)
            first = TaskRecord(
                url="https://example.com/first",
                title="First",
                platform="generic",
                format_id="best",
                output_path=str(video_path),
                status="completed",
            )
            second = TaskRecord(
                url="https://example.com/second",
                title="Second",
                platform="generic",
                format_id="best",
                output_path=str(folder / "second.mp4"),
                status="completed",
            )
            manager.add_record(first)
            manager.add_record(second)

            self.assertTrue(manager.remove_record(first))
            self.assertFalse(manager.remove_record(first))
            self.assertTrue(video_path.exists())
            reloaded = TaskManager(history_path)
            self.assertEqual(
                [record.url for record in reloaded.get_history()],
                ["https://example.com/second"],
            )
    def test_history_round_trip(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            history_path = str(Path(temp_dir) / "history.json")
            manager = TaskManager(history_path)
            manager.add_record(
                TaskRecord(
                    url="https://example.com/video",
                    title="Example",
                    platform="generic",
                    format_id="best",
                    output_path=str(Path(temp_dir) / "video.mp4"),
                    status="completed",
                )
            )
            loaded = TaskManager(history_path)
            self.assertEqual(len(loaded.get_history()), 1)
            self.assertEqual(loaded.get_history()[0].title, "Example")
            self.assertEqual(
                loaded.get_history()[0].url,
                "https://example.com/video",
            )
            self.assertEqual(
                loaded.get_history()[0].output_path,
                str(Path(temp_dir) / "video.mp4"),
            )


class UtilityTests(unittest.TestCase):
    def test_clean_filename(self):
        self.assertEqual(clean_filename('a:/b*?"<>|'), "a__b______")

    def test_clean_filename_removes_windows_control_characters(self):
        title = (
            "样例3D模型？ 第一段，\n"
            "第二段，\r\n"
            "第三段，\t示例。\x01结束"
        )
        cleaned = clean_filename(title)
        self.assertEqual(
            cleaned,
            "样例3D模型？ 第一段， "
            "第二段， 第三段， "
            "示例。_结束",
        )
        self.assertFalse(any(ord(char) < 32 for char in cleaned))

    def test_clean_filename_handles_reserved_names_and_utf16_length(self):
        self.assertEqual(clean_filename("CON"), "_CON")
        self.assertEqual(clean_filename("lpt1.txt"), "_lpt1.txt")
        cleaned = clean_filename("😀" * 200 + ". ")
        self.assertLessEqual(len(cleaned.encode("utf-16-le")) // 2, 180)
        self.assertFalse(cleaned.endswith((".", " ")))

    def test_cleaned_douyin_title_can_be_created_on_windows(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            title = clean_filename("示例标题\n第二行\r\n第三行")
            output = Path(temp_dir) / f"{title}.mp4.part"
            output.write_bytes(b"test")
            self.assertTrue(output.is_file())


if __name__ == "__main__":
    unittest.main()
