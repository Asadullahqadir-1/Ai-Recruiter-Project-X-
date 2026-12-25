from datetime import datetime, timedelta

import pandas as pd
import pytest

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
