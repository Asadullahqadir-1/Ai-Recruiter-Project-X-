import smtplib
import sys
from datetime import datetime, timedelta
from unittest.mock import MagicMock

import pandas as pd
import pytest

import main
from utils import email_automation
from utils.candidate_sourcing import source_candidates
from utils.interview_booking import book_interviews
from utils.resume_parser import parse_resumes


def people(*rows):
    return pd.DataFrame(rows, columns=["name", "email", "experience", "skills", "location"])


def test_filters_on_skill_experience_and_location():
    resumes = people(
        ("Asma", "asma@example.com", 5, "SQL, python", "remote "),
        ("Bilal", "bilal@example.com", 5, "JavaScript", "Remote"),
        ("Hina", "hina@example.com", 1, "Python", "Remote"),
        ("Omar", "omar@example.com", 9, "Java", "Lahore"),
        ("Sara", "sara@example.com", 9, None, "Remote"),
    )
    assert list(source_candidates(resumes)["name"]) == ["Asma"]


def test_no_match_is_explained():
    with pytest.raises(ValueError, match="No candidates"):
        source_candidates(people(("Omar", "omar@example.com", 9, "Go", "Remote")))


def test_reads_every_file_and_skips_repeats(tmp_path):
    (tmp_path / "a.csv").write_text("name,email,years_of_experience,skills,location\nAsma,a@example.com,5,Python,Remote\n")
    (tmp_path / "b.csv").write_text("name,email,experience,skills,location\nAsma,a@example.com,5,Python,Remote\n"
                                    "Omar,o@example.com,unknown,Go,Remote\n")
    resumes = parse_resumes(tmp_path)
    assert list(resumes["name"]) == ["Asma", "Omar"]
    assert resumes["experience"].isna().tolist() == [False, True]


def test_missing_column_is_named(tmp_path):
    (tmp_path / "a.csv").write_text("name,email\nAsma,a@example.com\n")
    with pytest.raises(ValueError, match="experience"):
        parse_resumes(tmp_path)


def test_interviews_skip_weekends_and_never_overlap():
    group = people(*[(f"P{n}", f"p{n}@example.com", n, "Python", "Remote") for n in range(1, 10)])
    booked = book_interviews(group, datetime(2027, 1, 8, 15, 0), minutes=45)  # a Friday afternoon
    assert booked["name"].iloc[0] == "P9"
    times = [t.to_pydatetime() for t in booked["interview"]]
    assert times[:2] == [datetime(2027, 1, 8, 15, 0), datetime(2027, 1, 11, 10, 0)]
    assert all(later - earlier >= timedelta(minutes=45) for earlier, later in zip(times, times[1:]))
    assert all(t.weekday() < 5 and 10 <= t.hour < 16 for t in times)


ARGUMENTS = ["main.py", "--start", "2099-01-05T10:00", "--company", "Example Ltd", "--position", "Developer", "--from-name", "Asma"]


@pytest.fixture
def server(monkeypatch):
    fake = MagicMock()
    fake.return_value.__enter__.return_value = fake
    monkeypatch.setattr(email_automation.smtplib, "SMTP", fake)
    return fake


def test_nothing_is_sent_without_the_send_option(server, monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ARGUMENTS)
    main.main()
    assert "none sent" in capsys.readouterr().out
    server.assert_not_called()


def test_send_needs_the_email_settings(server, monkeypatch):
    monkeypatch.delenv("SMTP_USER", raising=False)
    monkeypatch.delenv("SMTP_PASSWORD", raising=False)
    monkeypatch.setattr(sys, "argv", [*ARGUMENTS, "--send"])
    with pytest.raises(ValueError, match="SMTP_USER and SMTP_PASSWORD"):
        main.main()
    server.assert_not_called()


def test_one_bad_address_does_not_stop_the_others(server, monkeypatch, capsys, tmp_path):
    people(("Alice", "alice@example.com", 9, "Python", "Remote"),
           ("Omar", "omar@example.com", 5, "Java", "Remote")).to_csv(tmp_path / "cvs.csv", index=False)
    monkeypatch.setenv("SMTP_USER", "hr@example.com")
    monkeypatch.setenv("SMTP_PASSWORD", "test")
    server.send_message.side_effect = [smtplib.SMTPRecipientsRefused({}), None]
    monkeypatch.setattr(sys, "argv", [*ARGUMENTS, "--resumes", str(tmp_path), "--send"])
    with pytest.raises(SystemExit, match="Not sent: alice"):
        main.main()
    assert "Sent 1 of 2" in capsys.readouterr().out


def test_the_interview_list_is_saved_once(server, monkeypatch, tmp_path):
    people(("Alice", "alice@example.com", 9, "Python", "Remote")).to_csv(tmp_path / "cvs.csv", index=False)
    output = tmp_path / "out" / "list.csv"
    output.parent.mkdir()
    monkeypatch.setattr(sys, "argv", [*ARGUMENTS, "--resumes", str(tmp_path), "--save", str(output)])
    main.main()
    assert pd.read_csv(output).iloc[0].tolist() == ["2099-01-05 10:00", "Alice", "alice@example.com", 9, "Python"]
    with pytest.raises(FileExistsError):
        main.main()
