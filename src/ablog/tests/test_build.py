from datetime import datetime

import lxml
import pytest

POST_DATETIME_FMT = "%Y-%m-%dT%H:%M:%S%z"


@pytest.mark.sphinx("html", testroot="build")  # using roots/test-build
def test_build(app, status, warning):
    app.build()

    assert app.statuscode == 0
    assert (app.outdir / "index.html").exists()
    assert (app.outdir / "blog/archive.html").exists()
    assert (app.outdir / "post.html").exists()


@pytest.mark.sphinx("html", testroot="build")  # using roots/test-build
def test_feed(app, status, warning):
    """
    Atom syndication feeds are built correctly.
    """
    app.build()
    assert app.statuscode == 0

    feed_path = app.outdir / "blog/atom.xml"
    assert (feed_path).exists()

    with feed_path.open() as feed_opened:
        feed_tree = lxml.etree.parse(feed_opened)
    entries = feed_tree.findall("{http://www.w3.org/2005/Atom}entry")
    assert len(entries) == 2

    entry = entries[0]
    title = entry.find("{http://www.w3.org/2005/Atom}title")
    assert title.text == "Foo Post Title"
    summary = entry.find("{http://www.w3.org/2005/Atom}summary")
    assert summary.text == "Foo post description with link."
    categories = entry.findall("{http://www.w3.org/2005/Atom}category")
    assert len(categories) == 2
    assert categories[0].attrib["label"] == "BarTag"
    assert categories[0].attrib["term"] == "BarTag"
    assert categories[1].attrib["label"] == "Foo Tag"
    assert categories[1].attrib["term"] == "FooTag"
    content = entry.find("{http://www.w3.org/2005/Atom}content")
    assert "Foo post content." in content.text
    update_time = entry.find("{http://www.w3.org/2005/Atom}updated")
    first_entry_date = datetime.strptime(update_time.text, POST_DATETIME_FMT)

    empty_entry = entries[1]
    title = empty_entry.find("{http://www.w3.org/2005/Atom}title")
    assert title.text == "Foo Empty Post"
    summary = empty_entry.find("{http://www.w3.org/2005/Atom}summary")
    assert summary is None
    categories = empty_entry.findall("{http://www.w3.org/2005/Atom}category")
    assert len(categories) == 0
    content = empty_entry.find("{http://www.w3.org/2005/Atom}content")
    assert 'id="foo-empty-post"' in content.text
    update_time = empty_entry.find("{http://www.w3.org/2005/Atom}updated")
    second_entry_date = datetime.strptime(update_time.text, POST_DATETIME_FMT)

    # check order of post based on their dates
    assert first_entry_date > second_entry_date

    social_path = app.outdir / "blog/social.xml"
    assert (social_path).exists()

    with social_path.open() as social_opened:
        social_tree = lxml.etree.parse(social_opened)
    social_entries = social_tree.findall("{http://www.w3.org/2005/Atom}entry")
    assert len(social_entries) == len(entries)

    social_entry = social_entries[0]
    title = social_entry.find("{http://www.w3.org/2005/Atom}title")
    assert title.text == "Foo Post Title"
    summary = social_entry.find("{http://www.w3.org/2005/Atom}summary")
    assert summary.text == "Foo post description with link."
    categories = social_entry.findall("{http://www.w3.org/2005/Atom}category")
    assert len(categories) == 2
    assert categories[0].attrib["label"] == "BarTag"
    assert categories[1].attrib["label"] == "Foo Tag"
    content = social_entry.find("{http://www.w3.org/2005/Atom}content")
    assert "Foo Post Title" in content.text


@pytest.mark.sphinx("html", testroot="field-list")
def test_field_list_before_post_directive(app):
    """
    A page matched by ``blog_post_pattern`` that starts with a field list and
    uses the post directive should not register a duplicate post or hang.
    """
    app.build()

    assert app.statuscode == 0
    assert (app.outdir / "posts/one.html").exists()
    posts = app.env.ablog_posts["posts/one"]
    assert len(posts) == 1
    assert posts[0]["title"] == "Title"


@pytest.mark.sphinx("html", testroot="always-section")
def test_post_at_document_root_with_post_always_section(app):
    """
    A post directive without a containing section should fall back to the
    document instead of looping forever when ``post_always_section`` is set.
    """
    app.build()

    assert app.statuscode == 0
    assert (app.outdir / "posts/one.html").exists()
    posts = app.env.ablog_posts["posts/one"]
    assert len(posts) == 1
    assert posts[0]["title"] == "Title"
