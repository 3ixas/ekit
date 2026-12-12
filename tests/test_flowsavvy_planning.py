"""Offline behaviour checks for the planning skill's FlowSavvy helper. No test touches the network."""
import copy
import http.client
import io
import datetime as dt
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parents[1]
SCRIPT = ROOT / "skills/knowledge-and-productivity/planning/scripts/flowsavvy_planning.py"
FIXTURES = ROOT / "tests/fixtures/flowsavvy_planning"
spec = importlib.util.spec_from_file_location("flowsavvy_planning", SCRIPT)
fp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fp)

KEY = "sk-test-secret-value"


def account_fixture():
    return json.loads((FIXTURES / "account.json").read_text())


def model_fixture():
    return fp.load_model(FIXTURES / "vault/99 System/registry.md")


class FakeApi:
    """In-memory stand-in for the FlowSavvy API that records every call."""

    def __init__(self, open_rows=None, lists=None, hours=None, by_id_override=None, pages=None, statuses=None):
        data = account_fixture()
        self.rows = {r["id"]: r for r in (open_rows if open_rows is not None else data["items"]["open"])}
        self.lists = lists or data["lists"]
        self.hours = hours or data["scheduling_hours"]
        self.by_id_override = by_id_override or {}
        self.pages = pages
        self.statuses = list(statuses or [])
        self.calls = []
        self.puts = []
        self.mutate_on_put = None

    def __call__(self, method, url, headers, body):
        parsed = urllib.parse.urlparse(url)
        query = dict(urllib.parse.parse_qsl(parsed.query))
        self.calls.append((method, parsed.path, query, headers))
        if self.statuses:
            status, extra = self.statuses.pop(0)
            if status != 200:
                return status, extra, b""
        path = parsed.path
        if method == "GET" and path == "/api/items":
            if self.pages is not None:
                page = self.pages[query.get("pageToken", "")]
                return 200, {}, json.dumps(page).encode()
            return 200, {}, json.dumps({"items": list(copy.deepcopy(self.rows).values())}).encode()
        if method == "GET" and path.startswith("/api/items/"):
            item_id = path.rsplit("/", 1)[1]
            row = self.by_id_override.get(item_id) or self.rows.get(item_id)
            return (200, {}, json.dumps(row).encode()) if row else (404, {}, b"")
        if method == "GET" and path == "/api/lists":
            return 200, {}, json.dumps(self.lists).encode()
        if method == "GET" and path == "/api/scheduling-hours":
            return 200, {}, json.dumps(self.hours).encode()
        if method == "PUT" and path.startswith("/api/tasks/"):
            item_id = path.rsplit("/", 1)[1]
            sent = json.loads(body)
            self.puts.append((item_id, query, sent))
            stored = {k: v for k, v in self.rows[item_id].items() if k in fp.READ_ONLY}
            stored.update(sent)
            if self.mutate_on_put:
                self.mutate_on_put(stored)
            self.rows[item_id] = stored
            return 200, {}, json.dumps(stored).encode()
        return 404, {}, b""


def client_for(api, clock=None, sleeps=None):
    sleeps = [] if sleeps is None else sleeps
    tick = clock or [0.0]

    def sleep(seconds):
        sleeps.append(seconds)
        tick[0] += seconds
    return fp.Client(KEY, transport=api, sleep=sleep, clock=lambda: tick[0])


class ReadTests(unittest.TestCase):
    def test_items_follow_every_page_at_the_maximum_page_size(self):
        pages = {"": {"items": [{"id": "1"}], "nextPageToken": "a"},
                 "a": {"items": [{"id": "2"}], "nextPageToken": "b"},
                 "b": {"items": [{"id": "3"}]}}
        api = FakeApi(pages=pages)
        rows = client_for(api).items(itemType="task", completed=False)
        self.assertEqual([r["id"] for r in rows], ["1", "2", "3"])
        self.assertTrue(all(q["limit"] == "200" and q["itemType"] == "task" and q["completed"] == "false"
                            for _m, p, q, _h in api.calls))

    def test_a_repeated_page_token_is_incomplete_coverage(self):
        api = FakeApi(pages={"": {"items": [], "nextPageToken": "a"}, "a": {"items": [], "nextPageToken": "a"}})
        with self.assertRaisesRegex(fp.PlanningError, "coverage is incomplete"):
            client_for(api).items()

    def test_item_reads_are_spaced_to_thirty_a_minute(self):
        pages = {"": {"items": [], "nextPageToken": "a"}, "a": {"items": [], "nextPageToken": "b"}, "b": {"items": []}}
        sleeps = []
        client_for(FakeApi(pages=pages), sleeps=sleeps).items()
        self.assertEqual(sleeps, [2.0, 2.0])

    def test_rate_limit_backs_off_then_succeeds_or_stops(self):
        api = FakeApi(statuses=[(429, {"Retry-After": "7"}), (429, {}), (200, {})])
        sleeps = []
        client_for(api, sleeps=sleeps).lists()
        self.assertEqual(sleeps, [7.0, 4.0])
        api = FakeApi(statuses=[(429, {})] * 10)
        with self.assertRaisesRegex(fp.PlanningError, "rate limited"):
            client_for(api).lists()

    def test_schedule_is_split_into_31_day_windows(self):
        seen = []

        def transport(method, url, headers, body):
            seen.append(dict(urllib.parse.parse_qsl(urllib.parse.urlparse(url).query)))
            return 200, {}, b'{"scheduleItems": []}'
        fp.Client(KEY, transport=transport).schedule(dt.date(2026, 1, 1), dt.date(2026, 3, 5))
        self.assertEqual([(s["startDate"], s["endDate"]) for s in seen],
                         [("2026-01-01", "2026-01-31"), ("2026-02-01", "2026-03-03"), ("2026-03-04", "2026-03-05")])


    def test_null_rows_mean_none_but_a_wrong_shape_stops(self):
        api = FakeApi(pages={"": {"items": None}})
        self.assertEqual(client_for(api).items(), [])
        for bad in ({"items": {}}, {"items": {"id": "1"}}, {"items": ["1"]}, []):
            with self.assertRaisesRegex(fp.PlanningError, "unexpected shape"):
                client_for(FakeApi(pages={"": bad})).items()

        def transport(body):
            return lambda method, url, headers, payload: (200, {}, json.dumps(body).encode())
        day = dt.date(2026, 1, 1)
        self.assertEqual(fp.Client(KEY, transport=transport({"scheduleItems": None})).schedule(day, day), [])
        with self.assertRaisesRegex(fp.PlanningError, "unexpected shape"):
            fp.Client(KEY, transport=transport({"scheduleItems": {}})).schedule(day, day)

    def test_a_redirect_is_refused_and_never_followed(self):
        api = FakeApi(statuses=[(302, {"Location": "https://elsewhere.example/"})])
        with self.assertRaisesRegex(fp.PlanningError, "redirect"):
            client_for(api).lists()
        self.assertEqual(len(api.calls), 1)

    def test_the_real_transport_never_sends_the_key_to_a_redirect_target(self):
        """Drives urllib_transport through the production opener over a fake connection (no network)."""
        sent = []

        class FakeSocket:
            def __init__(self, raw):
                self.raw = raw

            def makefile(self, mode):
                return io.BytesIO(self.raw)

        class FakeConnection:
            def __init__(self, host, timeout=None, **_kwargs):
                self.host, self.sock = host, None

            def set_debuglevel(self, _level):
                pass

            def request(self, method, url, body=None, headers=None, **_kwargs):
                sent.append((self.host, method, url, dict(headers or {})))

            def getresponse(self):
                raw = (b"HTTP/1.1 302 Found\r\nLocation: https://elsewhere.example/steal\r\n"
                       b"Content-Length: 0\r\n\r\n") if self.host == "api.example" else (
                       b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 2\r\n\r\n{}")
                response = http.client.HTTPResponse(FakeSocket(raw), method="GET")
                response.begin()
                return response

            def close(self):
                pass

        # proxy_bypass keeps a configured HTTPS_PROXY from routing the request through a tunnel.
        with mock.patch.object(http.client, "HTTPSConnection", FakeConnection), \
                mock.patch.object(urllib.request, "proxy_bypass", lambda _host: True):
            with self.assertRaisesRegex(fp.PlanningError, "redirect"):
                fp.Client(KEY, base_url="https://api.example").lists()
        self.assertEqual([host for host, *_ in sent], ["api.example"])
        self.assertFalse(any(KEY in str(headers) for host, _m, _u, headers in sent if host != "api.example"))

    def test_a_key_a_header_cannot_carry_is_refused_without_echoing_it(self):
        for bad in ("", "sk-test\nInjected: 1", "sk test", "sk-\x00"):
            with self.assertRaises(fp.PlanningError) as caught:
                fp.Client(bad, transport=FakeApi())
            self.assertNotIn("sk", str(caught.exception).replace("check the stored key", ""))


class WriteTests(unittest.TestCase):
    def test_update_sends_the_whole_task_without_read_only_fields_and_reads_back(self):
        api = FakeApi()
        before = copy.deepcopy(api.rows["9012"])
        result = fp.update_task(client_for(api), "9012", {"priority": "high"})
        self.assertTrue(result["verified"])
        item_id, query, sent = api.puts[0]
        self.assertEqual(query, {})
        self.assertFalse(set(sent) & fp.READ_ONLY)
        expected = {k: v for k, v in before.items() if k not in fp.READ_ONLY}
        expected["priority"] = "high"
        self.assertEqual(sent, expected)
        self.assertEqual([c[0] for c in api.calls], ["GET", "PUT", "GET"])

    def test_read_back_mismatch_stops(self):
        api = FakeApi()
        api.mutate_on_put = lambda stored: stored.update(schedulingHoursId="h2")
        with self.assertRaisesRegex(fp.PlanningError, "write to 9012 was applied, but its read-back differs .*schedulingHoursId"):
            fp.update_task(client_for(api), "9012", {"priority": "high"})

    def test_a_read_back_of_another_item_stops(self):
        api = FakeApi()
        other = copy.deepcopy(api.rows["9013"])
        reads = []

        def transport(method, url, headers, body):
            if method == "GET" and urllib.parse.urlparse(url).path == "/api/items/9012":
                reads.append(url)
                if len(reads) == 2:
                    return 200, {}, json.dumps(other).encode()
            return api(method, url, headers, body)
        with self.assertRaisesRegex(fp.PlanningError, "read-back is not that task"):
            fp.update_task(fp.Client(KEY, transport=transport), "9012", {"priority": "high"})

    def test_a_read_back_must_be_a_task(self):
        body = {"priority": "high"}
        fp._compare(body, {**body, "id": "9012"}, "9012")
        fp._compare(body, {**body, "id": "9012", "itemType": "task"}, "9012")
        for item_type in (None, "event"):
            with self.assertRaisesRegex(fp.PlanningError, "read-back is not that task"):
                fp._compare(body, {**body, "id": "9012", "itemType": item_type}, "9012")
        for missing, requested in (({}, "None"), ({"id": None}, "None"), ({"id": True}, "True"),
                                   ({"id": 9012}, "9012"), ({"id": ""}, "")):
            with self.assertRaisesRegex(fp.PlanningError, "read-back is not that task"):
                fp._compare(body, {**body, **missing}, requested)
        with self.assertRaisesRegex(fp.PlanningError, "not found as a repeating row"):
            fp.series_row([{"recurrenceRule": "FREQ=DAILY", "parentItemId": None}], "None")

    def test_update_refuses_series_unknown_fields_and_bad_levels(self):
        api = FakeApi()
        with self.assertRaisesRegex(fp.PlanningError, "series edit"):
            fp.update_task(client_for(api), "9001", {"priority": "high"})
        with self.assertRaisesRegex(fp.PlanningError, "not a writable"):
            fp.update_task(client_for(api), "9012", {"completed": True})
        with self.assertRaisesRegex(fp.PlanningError, "priority must be"):
            fp.update_task(client_for(api), "9012", {"priority": "urgent"})
        self.assertEqual(api.puts, [])

    def test_series_edit_uses_the_list_row_and_never_a_read_by_id(self):
        occurrence = copy.deepcopy(FakeApi().rows["9004"])
        occurrence["id"] = "9001"  # what GET /api/items/{id} can return in place of the series
        api = FakeApi(by_id_override={"9001": occurrence})
        result = fp.series_edit(client_for(api), "9001", {"priority": "high"})
        self.assertNotIn("/api/items/9001", [p for _m, p, _q, _h in api.calls])
        item_id, query, sent = api.puts[0]
        self.assertEqual(query, {"scope": "thisAndFutureOccurrences", "occurrenceDate": "2026-12-01"})
        self.assertTrue(sent["isAutoScheduled"])
        self.assertIsNone(sent["startDateTime"])
        self.assertEqual(sent["dueDateTime"], "2026-12-01T21:00:00")
        self.assertFalse(sent["isAutoIgnored"])
        self.assertEqual(result["occurrenceDate"], "2026-12-01")

    def test_fixed_time_series_anchors_on_its_start_date(self):
        api = FakeApi()
        fp.series_edit(client_for(api), "9002", {"priority": "low"})
        self.assertEqual(api.puts[0][1]["occurrenceDate"], "2026-12-06")

    def test_series_edit_refuses_an_edited_occurrence_or_a_one_off(self):
        api = FakeApi()
        for target in ("9004", "9012"):
            with self.assertRaisesRegex(fp.PlanningError, "not found as a repeating row"):
                fp.series_edit(client_for(api), target, {"priority": "low"})
        self.assertEqual(api.puts, [])

    def test_promotion_sets_list_hours_and_priority_in_one_write(self):
        api = FakeApi()
        api.rows["9023"]["schedulingHoursId"] = "h2"
        result = fp.promote(client_for(api), model_fixture(), "9023", "Study", "normal")
        self.assertEqual(len(api.puts), 1)
        sent = api.puts[0][2]
        self.assertEqual((sent["listId"], sent["schedulingHoursId"], sent["priority"]), ("l2", "h1", "normal"))
        self.assertTrue(result["verified"])
        with self.assertRaisesRegex(fp.PlanningError, "not in the Inbox"):
            fp.promote(client_for(api), model_fixture(), "9012", "Study", "normal")

    def test_promotion_falls_back_to_the_registry_hours_and_warns_on_mismatch(self):
        lists = account_fixture()["lists"]
        lists["lists"][1]["schedulingHoursId"] = None
        api = FakeApi(lists=lists)
        fp.promote(client_for(api), model_fixture(), "9023", "Study", "high")
        self.assertEqual(api.puts[0][2]["schedulingHoursId"], "h1")
        lists["lists"][1]["schedulingHoursId"] = "h2"
        api = FakeApi(lists=lists)
        result = fp.promote(client_for(api), model_fixture(), "9023", "Study", "high")
        self.assertEqual(api.puts[0][2]["schedulingHoursId"], "h2")
        self.assertTrue(result["warnings"])

    def test_a_repeating_series_is_never_put_in_the_inbox(self):
        api = FakeApi()
        with self.assertRaisesRegex(fp.PlanningError, "never parked in the Inbox"):
            fp.series_edit(client_for(api), "9001", {"listId": "inbox"})
        with self.assertRaisesRegex(fp.PlanningError, "never parked in the Inbox"):
            fp._guard_inbox(api.rows["9003"], {"listId": "inbox"})
        with self.assertRaisesRegex(fp.PlanningError, "never parked in the Inbox"):
            fp.update_task(client_for(api), "9012", {"listId": "inbox", "recurrenceRule": "FREQ=WEEKLY"})
        self.assertEqual(api.puts, [])

    def test_operations_stop_at_the_first_failure(self):
        api = FakeApi()
        ops = [{"op": "park", "id": "9013", "priority": "low"}, {"op": "series", "id": "9003", "changes": {"listId": "inbox"}},
               {"op": "update", "id": "9012", "changes": {"priority": "high"}}]
        with self.assertRaises(fp.PlanningError) as caught:
            fp.run_operations(client_for(api), model_fixture(), ops)
        report = json.loads(str(caught.exception))
        self.assertEqual(report["stopped_at"], "9003")
        self.assertEqual([r["verified"] for r in report["results"]], [True, False])
        self.assertEqual([p[0] for p in api.puts], ["9013"])


class KeyTests(unittest.TestCase):
    def run_result(self, code, out=""):
        return lambda *a, **k: subprocess.CompletedProcess(a[0], code, stdout=out, stderr="")

    def test_keychain_first_then_private_file(self):
        self.assertEqual(fp.read_api_key(self.run_result(0, KEY + "\n"), {}, "darwin"), KEY)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "key"
            path.write_text(KEY)
            os.chmod(path, 0o600)
            env = {fp.KEY_FILE_ENV: str(path)}
            self.assertEqual(fp.read_api_key(self.run_result(44), env, "darwin"), KEY)
            self.assertEqual(fp.read_api_key(self.run_result(0, "ignored"), env, "linux"), KEY)
            os.chmod(path, 0o644)
            with self.assertRaisesRegex(fp.PlanningError, "other users can read"):
                fp.read_api_key(self.run_result(44), env, "darwin")

    def test_missing_key_names_the_item_not_a_value(self):
        with self.assertRaisesRegex(fp.PlanningError, "flowsavvy-api-key") as caught:
            fp.read_api_key(self.run_result(44), {}, "darwin")
        self.assertNotIn(KEY, str(caught.exception))

    def test_the_key_never_appears_in_errors_or_representations(self):
        api = FakeApi(statuses=[(500, {})])
        client = client_for(api)
        with self.assertRaises(fp.PlanningError) as caught:
            client.lists()
        self.assertNotIn(KEY, str(caught.exception))
        self.assertNotIn(KEY, repr(client))
        self.assertEqual(api.calls[0][3]["Authorization"], f"Bearer {KEY}")


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.vault = Path(self.temp.name) / "vault"
        shutil.copytree(FIXTURES / "vault", self.vault)
        self.config_path = self.vault / "99 System/system-config.json"

    def tearDown(self):
        self.temp.cleanup()

    def test_each_config_key_is_required(self):
        base = json.loads(self.config_path.read_text())
        for key in fp.CONFIG_KEYS:
            config = copy.deepcopy(base)
            del config["planning_workflow"][key]
            self.config_path.write_text(json.dumps(config))
            with self.assertRaisesRegex(fp.PlanningError, f"missing {key}"):
                fp.load_config(self.vault)

    def test_a_todoist_authority_is_refused(self):
        config = json.loads(self.config_path.read_text())
        config["planning_workflow"]["task_authority"] = "Todoist"
        self.config_path.write_text(json.dumps(config))
        with self.assertRaisesRegex(fp.PlanningError, "not FlowSavvy"):
            fp.load_config(self.vault)

    def test_registry_model_keys_are_required_with_no_built_in_values(self):
        text = (self.vault / "99 System/registry.md").read_text()
        model = fp.parse_registry(text)
        for key in fp.MODEL_KEYS:
            broken = {k: v for k, v in model.items() if k != key}
            with self.assertRaisesRegex(fp.PlanningError, f"missing {key}"):
                fp.validate_model(broken)
        for key in fp.BUDGET_KEYS:
            broken = copy.deepcopy(model)
            del broken["budget"][key]
            with self.assertRaisesRegex(fp.PlanningError, f"missing {key}"):
                fp.validate_model(broken)
        broken = copy.deepcopy(model)
        del broken["lists"][0]["counted"]
        with self.assertRaisesRegex(fp.PlanningError, "missing counted"):
            fp.validate_model(broken)

    def test_registry_block_must_sit_under_its_heading(self):
        with self.assertRaisesRegex(fp.PlanningError, "no \"Machine-readable model\" heading|Machine-readable model\" heading"):
            fp.parse_registry("# Notes\n\n```json\n{}\n```\n")
        with self.assertRaisesRegex(fp.PlanningError, "no ```json block"):
            fp.parse_registry("## Machine-readable model\n\nText.\n\n## Next\n\n```json\n{}\n```\n")
        with self.assertRaisesRegex(fp.PlanningError, "not closed"):
            fp.parse_registry("## Machine-readable model\n\n```json\n{}\n")


class StateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "Planning" / "state.json"
        self.path.parent.mkdir()
        shutil.copy(FIXTURES / "vault/99 System/Planning/review-state.json", self.path)

    def tearDown(self):
        self.temp.cleanup()

    def test_version_0_migrates_on_first_write_without_losing_entries(self):
        seed = json.loads(self.path.read_text())
        before = self.path.read_bytes()
        state = fp.read_state(self.path)
        self.assertEqual(self.path.read_bytes(), before, "reading never writes")
        fp.update_state(self.path, [{"op": "home", "id": "9024", "home": "l1"}])
        saved = json.loads(self.path.read_text())
        self.assertEqual(saved["version"], 1)
        self.assertEqual(set(saved["inbox"]), set(seed["inbox"]))
        for task_id, entry in seed["inbox"].items():
            self.assertEqual((saved["inbox"][task_id]["entered"], saved["inbox"][task_id]["level"]),
                             (entry["entered"], entry["level"]))
        self.assertEqual(saved["inbox"]["9024"]["home"], "l1")
        self.assertEqual(saved["active"], {k: {**v, "since": seed["seeded"]} for k, v in seed["active"].items()})
        self.assertEqual(saved["last_review"]["date"], seed["seeded"])
        for task_id, level in seed["repeatLevels"].items():
            self.assertEqual(saved["last_review"]["levels"][task_id], level)
        self.assertEqual(state["active"], saved["active"])
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(Path(str(self.path) + ".lock").stat().st_mode & 0o777, 0o600)

    def test_version_0_with_a_malformed_bucket_is_refused(self):
        seed = json.loads(self.path.read_text())
        for bucket in ("inbox", "active", "repeatLevels"):
            for bad in ([], None, "x"):
                broken = {**seed, bucket: bad}
                with self.assertRaisesRegex(fp.PlanningError, f"version 0 {bucket} is not an object"):
                    fp.migrate_v0(broken)

    def test_malformed_state_is_never_overwritten(self):
        for bad in ('{"version": 1, "inbox": {}}', "not json", '{"version": 0, "inbox": {}, "titles": []}'):
            self.path.write_text(bad)
            with self.assertRaises(fp.PlanningError):
                fp.update_state(self.path, [{"op": "forget", "id": "1"}])
            self.assertEqual(self.path.read_text(), bad)

    def test_state_holds_no_titles_or_free_text(self):
        with self.assertRaises(fp.PlanningError):
            fp.update_state(self.path, [{"op": "park", "id": "9013", "entered": "2026-12-13", "level": "low", "home": "Sort cables"}])
        with self.assertRaises(fp.PlanningError):
            fp.validate_state({**fp.empty_state(), "inbox": {"1": {"entered": "2026-12-13", "level": "low", "home": None, "title": "x"}}})

    def test_review_operations(self):
        ops = [
            {"op": "park", "id": "9013", "entered": "2026-12-13", "level": "low", "home": "l1"},
            {"op": "promote", "id": "9021", "level": "normal", "date": "2026-12-13"},
            {"op": "rollover", "id": "9012"},
            {"op": "keep", "id": "9022", "date": "2026-12-13"},
            {"op": "raise", "id": "9014", "date": "2026-12-09", "from": "normal", "to": "asap"},
        ]
        state = fp.update_state(self.path, ops)
        self.assertEqual(state["inbox"]["9013"], {"entered": "2026-12-13", "level": "low", "home": "l1"})
        self.assertNotIn("9013", state["active"])
        self.assertEqual(state["active"]["9021"], {"level": "normal", "rollovers": 0, "since": "2026-12-13"})
        self.assertEqual(state["active"]["9012"]["rollovers"], 2)
        self.assertEqual(state["inbox"]["9022"]["entered"], "2026-12-13")
        self.assertEqual(len(state["raises"]), 1)
        state = fp.update_state(self.path, [{"op": "close-review", "date": "2026-12-13", "levels": {"9001": "high"},
                                             "budget": {"under_streak": 1, "full_streak": 0}}])
        self.assertEqual(state["raises"], [])
        self.assertEqual(state["last_review"], {"date": "2026-12-13", "levels": {"9001": "high"}})
        self.assertEqual(state["budget"]["under_streak"], 1)

    def test_a_promotion_is_never_counted_as_a_raise(self):
        fp.update_state(self.path, [{"op": "park", "id": "9013", "entered": "2026-12-13", "level": "low", "home": "l1"}])
        self.assertEqual(fp.read_state(self.path)["last_review"]["levels"]["9013"], "low")
        state = fp.update_state(self.path, [{"op": "promote", "id": "9013", "level": "normal", "date": "2026-12-14"}])
        self.assertNotIn("9013", state["last_review"]["levels"])
        with self.assertRaisesRegex(fp.PlanningError, "name Inbox tasks"):
            fp.update_state(self.path, [{"op": "close-review", "date": "2026-12-13", "levels": {"9021": "asap"}}])

    def test_a_failed_operation_leaves_the_file_unchanged(self):
        fp.update_state(self.path, [])
        before = self.path.read_bytes()
        with self.assertRaises(fp.PlanningError):
            fp.update_state(self.path, [{"op": "promote", "id": "9021", "level": "normal", "date": "2026-12-13"},
                                        {"op": "rollover", "id": "404"}])
        with self.assertRaises(fp.PlanningError):
            fp.update_state(self.path, [{"op": "raise", "id": "9014", "date": "2026-12-09", "from": "high", "to": "low"}])
        self.assertEqual(self.path.read_bytes(), before)


class ReviewTests(unittest.TestCase):
    today = dt.date(2026, 12, 13)

    def review(self, data=None, state=None, backing=(), model=None):
        data = data or account_fixture()
        client = fp.Client(KEY, transport=fp.fixture_transport(data), sleep=lambda _s: None)
        state = state or fp.read_state(FIXTURES / "vault/99 System/Planning/review-state.json")
        monday, sunday, last_monday = fp.week_bounds(self.today)
        account = fp.Account(client, model or model_fixture(), completed_since=last_monday)
        review = fp.build_review(account, state, client.schedule(last_monday, monday - dt.timedelta(days=1)),
                                 client.schedule(monday, sunday), self.today, set(backing))
        return review, client

    def test_proposal_stays_within_planned_hours_in_the_agreed_order(self):
        review, client = self.review()
        proposal = review["proposal"]
        self.assertTrue(proposal["within_plan"])
        self.assertLessEqual(proposal["total_hours"], proposal["planned_hours"])
        self.assertEqual([r["category"] for r in proposal["rows"]],
                         ["repeats", "deadline", "deadline", "unfinished", "added midweek", "unfinished", "inbox"])
        self.assertEqual(proposal["rows"][0]["hours"], 3.5, "only counted, auto-scheduled repeats")
        self.assertEqual([r["id"] for r in proposal["returns"]], ["9013"])
        self.assertTrue(all(m == "GET" for m, _p in client.calls), "the dry run never writes")

    def test_report_inputs(self):
        report = self.review()[0]["report"]
        self.assertEqual(report["completed_hours"], {"counted": 3.5, "work": 2.0, "outside_count": 1.5, "unmapped": 0.0})
        self.assertEqual([r["id"] for r in report["reserve_spent_on"]], ["9041"])
        self.assertEqual([(r["id"], r["to"]) for r in report["raises"]], [("9014", "asap")])
        self.assertEqual(report["asap_over_age"], [], "raised since the review with no date: age unknown")
        self.assertEqual([r["id"] for r in report["auto_ignore_on"]], ["9003"])
        self.assertEqual([(r["id"], r["rule"]) for r in report["repeat_levels_off_rule"]],
                         [("9001", "personal repeat expected at high")])
        self.assertEqual([(f["id"], f["flag"]) for f in report["work"]["flags"]], [("9031", "overdue")])
        self.assertEqual(report["low_completed"], 1)

    def test_judgement_calls_and_dated_inbox_sweep(self):
        review = self.review()[0]
        self.assertEqual([r["id"] for r in review["judgement_calls"]["at_rollover_limit"]], ["9012"])
        self.assertEqual([r["id"] for r in review["judgement_calls"]["inbox_over_age"]], ["9022"])
        self.assertEqual([r["id"] for r in review["inbox"]["file_now"]], ["9024"])
        self.assertEqual([r["id"] for r in review["inbox"]["stays"]], ["9025"])
        self.assertEqual(review["inbox"]["untracked"], ["9023"])

    def test_dated_inbox_window_edges(self):
        data = account_fixture()
        rows = {r["id"]: r for r in data["items"]["open"]}
        rows["9025"]["canBeStartedAt"] = "2026-12-27T00:00:00"  # exactly 14 days ahead
        rows["9024"]["canBeStartedAt"] = "2026-12-28T00:00:00"  # 15 days ahead
        sweep = self.review(data)[0]["inbox"]
        self.assertEqual([r["id"] for r in sweep["file_now"]], ["9025"])
        self.assertEqual([r["id"] for r in sweep["stays"]], ["9024"])

    def test_a_series_found_in_the_inbox_is_flagged(self):
        data = account_fixture()
        next(r for r in data["items"]["open"] if r["id"] == "9003")["listId"] = "inbox"
        self.assertEqual([r["id"] for r in self.review(data)[0]["inbox"]["refused_series"]], ["9003"])

    def test_overflow_is_shown_rather_than_hidden(self):
        data = account_fixture()
        big = copy.deepcopy(next(r for r in data["items"]["open"] if r["id"] == "9011"))
        big.update(id="9099", durationMinutes=300)
        data["items"]["open"].append(big)
        proposal = self.review(data)[0]["proposal"]
        self.assertFalse(proposal["within_plan"])
        self.assertEqual(proposal["overflow_hours"], 4.0)
        self.assertNotIn("inbox", [r["category"] for r in proposal["rows"]])

    def test_milestone_backing_claims_before_the_inbox_ladder(self):
        proposal = self.review(backing={"9022"})[0]["proposal"]
        self.assertIn(("milestone", "9022"), [(r["category"], r["id"]) for r in proposal["rows"]])

    def test_do_asap_age_uses_the_recorded_raise_or_creation(self):
        state = fp.read_state(FIXTURES / "vault/99 System/Planning/review-state.json")
        state["raises"] = [{"id": "9014", "date": "2026-12-10", "from": "normal", "to": "asap"}]
        self.assertEqual([r["asap_since"] for r in self.review(state=state)[0]["report"]["asap_over_age"]], ["2026-12-10"])
        state["raises"] = [{"id": "9014", "date": "2026-12-11", "from": "normal", "to": "asap"}]
        self.assertEqual(self.review(state=state)[0]["report"]["asap_over_age"], [])
        del state["last_review"]["levels"]["9014"]
        del state["active"]["9014"]  # untracked: created straight into a list as Do ASAP
        state["raises"] = []
        self.assertEqual([r["asap_since"] for r in self.review(state=state)[0]["report"]["asap_over_age"]], ["2026-12-08"])

    def test_asap_age_of_a_task_that_went_active_since_the_review(self):
        state = fp.read_state(FIXTURES / "vault/99 System/Planning/review-state.json")
        del state["last_review"]["levels"]["9014"]
        # promoted at Normal on 12-10, later set to Do ASAP with no recorded raise: age unknown, even if captured long ago
        state["active"]["9014"] = {"level": "normal", "rollovers": 0, "since": "2026-12-10"}
        self.assertEqual(self.review(state=state)[0]["report"]["asap_over_age"], [])
        # captured after the review (12-08) and promoted at Do ASAP on 12-12: aged from the promotion, not the capture
        state["active"]["9014"] = {"level": "asap", "rollovers": 0, "since": "2026-12-12"}
        self.assertEqual(self.review(state=state)[0]["report"]["asap_over_age"], [])
        # activated at Do ASAP on 12-09: over the two-day limit on 12-13
        state["active"]["9014"] = {"level": "asap", "rollovers": 0, "since": "2026-12-09"}
        self.assertEqual([r["asap_since"] for r in self.review(state=state)[0]["report"]["asap_over_age"]], ["2026-12-09"])

    def test_unexpected_priority_is_refused_at_the_read(self):
        data = account_fixture()
        data["items"]["open"][5]["priority"] = "urgent"
        with self.assertRaisesRegex(fp.PlanningError, "unexpected priority"):
            self.review(data)

    def test_work_tasks_never_enter_the_proposal_even_as_milestone_backing(self):
        rows = self.review(backing={"9031"})[0]["proposal"]["rows"]
        self.assertNotIn("9031", [r["id"] for r in rows])

    def test_room_next_week(self):
        room = self.review()[0]["room_next_week"]
        # Evenings: 5 x 4 h weekdays + Sunday 12 h (Saturday overridden to none) = 32 h; fixed inside: 2 h + 1 h
        self.assertEqual(room, {"window_hours": 32.0, "fixed_hours_in_windows": 3.0, "free_hours": 29.0,
                                "plan_hours": 10, "short_by": 0})

    def test_room_edges(self):
        data = account_fixture()
        friday = data["scheduling_hours"]["schedulingHours"][0]["recurringHours"]
        friday["friday"] = [{"startTime": "18:00", "endTime": "00:00"}]  # "00:00" ends at midnight
        data["scheduling_hours"]["schedulingHours"][0]["dateOverrides"]["2026-12-17"] = None  # null: weekly hours
        data["lists"]["lists"][1]["schedulingHoursId"] = None  # falls back to the registry's named hours
        base = {"itemType": "event", "allDay": False, "thisPartCompleted": False, "isAutoScheduled": False}
        data["schedule"] += [
            {**base, "itemId": "7002", "startTime": "2026-12-15T17:00:00", "endTime": "2026-12-15T19:00:00"},  # 1 h inside
            {**base, "itemId": "7003", "startTime": "2026-12-18T23:00:00", "endTime": "2026-12-19T01:00:00"},  # 1 h inside
            {**base, "itemId": "7004", "startTime": "2026-12-17T00:00:00", "endTime": "2026-12-18T00:00:00", "allDay": True},
        ]
        review = self.review(data)[0]
        room = review["room_next_week"]
        self.assertFalse(any("could not be resolved" in w for w in review["warnings"]), "the registry fallback resolved")
        self.assertEqual(room, {"window_hours": 34.0, "fixed_hours_in_windows": 5.0, "free_hours": 29.0,
                                "plan_hours": 10, "short_by": 0})

    def test_room_with_unresolved_hours_warns_instead_of_reporting_a_shortfall(self):
        data = account_fixture()
        for entry in data["lists"]["lists"]:
            entry["schedulingHoursId"] = None
        model = model_fixture()
        for entry in model["lists"]:
            entry["default_hours"] = "Missing"
        review = self.review(data, model=model)[0]
        self.assertIsNone(review["room_next_week"]["short_by"])
        self.assertTrue(any("could not be resolved" in w for w in review["warnings"]))

    def test_correction_rule(self):
        state = fp.read_state(FIXTURES / "vault/99 System/Planning/review-state.json")
        state["budget"]["under_streak"] = 1
        status = self.review(state=state)[0]["report"]["personal_completed"]
        self.assertEqual(status["under_streak_after"], 2)
        self.assertIn("lower the weekly budget to 10", status["correction"])
        model = model_fixture()
        model["budget"]["lower_after_weeks_under_planned"] = 3
        status = self.review(state=state, model=model)[0]["report"]["personal_completed"]
        self.assertIsNone(status["correction"], "the lower rule uses its own week count")

    def test_correction_rule_raise_branch(self):
        data = account_fixture()
        for day in (7, 8, 9, 10):  # 4 x 3 h completed: 12 + 3.5 + 1 >= 12.5 weekly hours
            data["schedule"].append({"itemId": "9012", "itemType": "task", "startTime": f"2026-12-{day:02d}T18:00:00",
                                     "endTime": f"2026-12-{day:02d}T21:00:00", "allDay": False,
                                     "thisPartCompleted": True, "isAutoScheduled": True})
        state = fp.read_state(FIXTURES / "vault/99 System/Planning/review-state.json")
        state["budget"]["full_streak"] = 1
        status = self.review(data, state=state)[0]["report"]["personal_completed"]
        self.assertEqual((status["full_streak_after"], status["under_streak_after"]), (2, 0))
        self.assertIn("may be raised", status["correction"])
        model = model_fixture()
        model["budget"]["raise_allowed_after_weeks_at_weekly"] = 3
        self.assertIsNone(self.review(data, state=state, model=model)[0]["report"]["personal_completed"]["correction"])

    def test_tomorrow(self):
        data = account_fixture()
        data["schedule"].append({"itemId": "9012", "itemType": "task", "startTime": "2026-12-15T19:00:00",
                                 "endTime": "2026-12-15T20:00:00", "allDay": False, "thisPartCompleted": False,
                                 "isAutoScheduled": True})
        client = fp.Client(KEY, transport=fp.fixture_transport(data), sleep=lambda _s: None)
        state = fp.read_state(FIXTURES / "vault/99 System/Planning/review-state.json")
        today = dt.date(2026, 12, 14)
        account = fp.Account(client, model_fixture())
        result = fp.build_tomorrow(account, state, client.schedule(today, today + dt.timedelta(days=6)), today)
        self.assertEqual({b["id"] for b in result["unticked_today"]}, {"9001", "9011"})
        self.assertEqual({b["id"] for b in result["placed_tomorrow"]}, {"9001", "9012"})
        self.assertEqual(result["reserve_room_hours"], 6.0)  # 12.5 - (3.5 repeats + 2 + 1)
        self.assertEqual([c["id"] for c in result["inbox_offers"]][:2], ["9021", "9022"])


class CliTests(unittest.TestCase):
    def run_cli(self, *args, stdin=None, vault=None):
        return subprocess.run([sys.executable, str(SCRIPT), *args, "--vault", str(vault or FIXTURES / "vault")],
                              input=stdin, text=True, capture_output=True, env={**os.environ, "FLOWSAVVY_API_KEY_FILE": ""})

    def test_dry_run_against_fixtures_writes_nothing(self):
        state_file = FIXTURES / "vault/99 System/Planning/review-state.json"
        before = state_file.read_bytes()
        result = self.run_cli("dry-run", "--fixture", str(FIXTURES / "account.json"), "--today", "2026-12-13")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertLessEqual(json.loads(result.stdout)["proposal"]["total_hours"], 10)
        markdown = self.run_cli("dry-run", "--fixture", str(FIXTURES / "account.json"), "--today", "2026-12-13", "--markdown")
        self.assertIn("| 2 | deadline | Pay deposit |", markdown.stdout)
        self.assertEqual(state_file.read_bytes(), before)
        self.assertFalse(Path(str(state_file) + ".lock").exists())

    def test_state_show_and_update(self):
        with tempfile.TemporaryDirectory() as temp:
            vault = Path(temp) / "vault"
            shutil.copytree(FIXTURES / "vault", vault)
            shown = self.run_cli("state", "show", vault=vault)
            self.assertEqual(json.loads(shown.stdout)["version"], 1)
            updated = self.run_cli("state", "update", vault=vault, stdin='[{"op": "forget", "id": "9013"}]')
            self.assertEqual(updated.returncode, 0, updated.stderr)
            self.assertNotIn("9013", json.loads((vault / "99 System/Planning/review-state.json").read_text())["active"])
            bad = self.run_cli("state", "update", vault=vault, stdin='[{"op": "park"}]')
            self.assertEqual(bad.returncode, 1)
            self.assertIn("missing field", bad.stderr)


if __name__ == "__main__":
    unittest.main()
