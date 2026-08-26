from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


JS = Path("app/static/js/app.js").read_text(encoding="utf-8")


def test_ui_uses_explicit_salta_timezone_and_art_label():
    assert "America/Argentina/Salta" in JS
    assert "new Intl.DateTimeFormat" in JS
    assert "timeZone: ARGENTINA_TIME_ZONE" in JS
    assert "ART`" in JS


def test_naive_mysql_iso_timestamp_is_explicitly_interpreted_as_utc():
    assert "timestamp += 'Z'" in JS
    utc_value = datetime.fromisoformat("2026-08-25T20:39:00").replace(tzinfo=timezone.utc)
    local_value = utc_value.astimezone(ZoneInfo("America/Argentina/Salta"))
    assert local_value.strftime("%d/%m/%Y %H:%M:%S") == "25/08/2026 17:39:00"
    assert local_value.utcoffset().total_seconds() == -3 * 3600


def test_visible_timestamps_do_not_use_utc_string_slicing():
    assert ".toISOString().replace" not in JS
    assert "formatTime(item.timestamp).slice" not in JS
    assert "formatTime(alerts.sort" in JS


def test_static_timezone_labels_are_art():
    home = Path("app/templates/home.html").read_text(encoding="utf-8")
    soc = Path("app/templates/soc.html").read_text(encoding="utf-8")
    assert "UTC —" not in home + soc
    assert "UTC TIMESTAMP" not in soc
    assert "ART —" in home + soc
    assert "ART TIMESTAMP" in soc
