from yt.sync_state import merge


def test_both_jobs_records_are_kept():
    ours = {"videos": {"038": {"platforms": {"instagram": {"status": "published", "updated": "2"}}},
                       "036": {"platforms": {"facebook": {"status": "failed", "updated": "9"}}}}}
    theirs = {"videos": {"036": {"platforms": {"facebook": {"status": "published", "updated": "1"}}},
                         "039": {"platforms": {"youtube": {"status": "published"}}}}}
    m = merge(ours, theirs)["videos"]
    assert set(m) == {"036", "038", "039"}
    assert m["036"]["platforms"]["facebook"]["status"] == "published"     # a publish is never lost
    assert m["038"]["platforms"]["instagram"]["status"] == "published"
