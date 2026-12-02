# tests/unit/test_basic.py
# flake8: noqa: E402
import os
import sys
from unittest.mock import AsyncMock, patch

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

import bot
from app.sources import read_response_json


async def run_inline(function, *args, **kwargs):
    """Keep mock client calls on the test loop; these tests target refinement."""
    return function(*args, **kwargs)

build_inline_search_shortcuts = bot.build_inline_search_shortcuts
build_inline_track_result = bot.build_inline_track_result
build_unsupported_url_message = bot.build_unsupported_url_message
clean_soundcloud_title = bot.clean_soundcloud_title
clean_youtube_music_artist = bot.clean_youtube_music_artist
clean_youtube_music_track = bot.clean_youtube_music_track
classify_music_url = bot.classify_music_url
extract_yandex_track_ref = bot.extract_yandex_track_ref
extract_apple_music_song_url = bot.extract_apple_music_song_url
build_caption = bot.build_caption
build_inline_description = bot.build_inline_description
build_inline_search_shortcuts = bot.build_inline_search_shortcuts
build_inline_track_result = bot.build_inline_track_result
generate_keyboard = bot.generate_keyboard
get_cached_track = bot.get_cached_track
handle_channel_music_post = bot.handle_channel_music_post
is_suspicious_yandex_label = bot.is_suspicious_yandex_label
parse_apple_music = bot.parse_apple_music
parse_yandex_music = bot.parse_yandex_music
parse_music_url = bot.parse_music_url
process_music_message = bot.process_music_message
query_contains_cyrillic = bot.query_contains_cyrillic
parse_soundcloud = bot.parse_soundcloud
parse_youtube = bot.parse_youtube
parse_youtube_music = bot.parse_youtube_music
search_multisource_tracks = bot.search_multisource_tracks
set_cached_track = bot.set_cached_track
should_auto_delete = bot.should_auto_delete
should_send_error_feedback = bot.should_send_error_feedback
get_sender_display = bot.get_sender_display

def test_math_addition():
    """Пример самого простого юнит-теста."""
    assert 2 + 3 == 5


@pytest.mark.asyncio
async def test_read_response_json_reads_all_stream_chunks():
    class Content:
        async def iter_chunked(self, _chunk_size):
            yield b'{"label": "Anju'
            yield b'nadeep"}'

    response = type("Response", (), {"content_length": None, "content": Content()})()

    assert await read_response_json(response) == {"label": "Anjunadeep"}


def test_extract_apple_music_song_url():
    assert (
        extract_apple_music_song_url(
            "https://music.apple.com/us/album/the-light-remixes-single/1811230937?i=1811230938"
        )
        == "https://music.apple.com/us/song/1811230938"
    )
    assert (
        extract_apple_music_song_url(
            "https://music.apple.com/us/song/without-hesitation-live-feat-marlene-lamb/1811230938"
        )
        == "https://music.apple.com/us/song/1811230938"
    )


def test_string_contains():
    """Проверка строки."""
    s = "spotify bot"
    assert "bot" in s


@pytest.mark.parametrize("text, expected", [
    ("HELLO".lower(), "hello"),
    ("Bot".capitalize(), "Bot"),
])
def test_parametrized(text, expected):
    assert text == expected


@pytest.mark.asyncio
async def test_parse_apple_music():
    """Тест парсинга Apple Music через ld+json song page."""
    with patch('app.sources.aiohttp.ClientSession.get') as mock_get:
        mock_resp = AsyncMock()
        mock_resp.status = 200
        mock_resp.text = AsyncMock(return_value='''
        <html>
        <head>
        <meta property="og:image" content="https://example.com/image.jpg">
        <script id="schema:song" type="application/ld+json">
        {
          "@context": "http://schema.org",
          "@type": "MusicComposition",
          "name": "Song Name",
          "datePublished": "2023-04-22",
          "audio": {
            "@type": "MusicRecording",
            "name": "Song Name",
            "datePublished": "2023-04-22",
            "image": "https://example.com/image.jpg",
            "byArtist": [
              {"@type": "MusicGroup", "name": "Artist Name"}
            ],
            "inAlbum": {
              "@type": "MusicAlbum",
              "name": "Album Name"
            }
          }
        }
        </script>
        <meta property="og:image" content="https://example.com/image.jpg">
        </head>
        </html>
        ''')
        mock_get.return_value.__aenter__.return_value = mock_resp

        result = await parse_apple_music("https://music.apple.com/us/album/song/id123")
        assert result["artist"] == "Artist Name"
        assert result["track"] == "Song Name"
        assert result["album"] == "Album Name"
        assert result["release_date"] == "22.04.2023"


@pytest.mark.asyncio
async def test_parse_apple_music_falls_back_to_meta_tags():
    with patch('app.sources.aiohttp.ClientSession.get') as mock_get:
        mock_resp = AsyncMock()
        mock_resp.status = 200
        mock_resp.text = AsyncMock(return_value='''
        <html>
        <head>
        <meta name="apple:title" content="Song Name">
        <meta name="apple:description" content="Listen to Song Name by Artist Name on Apple Music. 2023. Duration: 3:00">
        <meta property="og:image" content="https://example.com/image.jpg">
        </head>
        </html>
        ''')
        mock_get.return_value.__aenter__.return_value = mock_resp

        result = await parse_apple_music("https://music.apple.com/us/song/song-name/123")
        assert result["artist"] == "Artist Name"
        assert result["track"] == "Song Name"
        assert result["label"] == "Apple Music"


@pytest.mark.asyncio
async def test_parse_soundcloud():
    """Тест парсинга SoundCloud (mock)."""
    with patch('bot.aiohttp.ClientSession.get') as mock_get:
        mock_resp = AsyncMock()
        mock_resp.status = 200
        mock_resp.text = AsyncMock(return_value='''
        <html>
        <head>
        <meta property="og:title" content="Artist - Track">
        <meta property="og:image" content="https://example.com/image.jpg">
        </head>
        </html>
        ''')
        mock_get.return_value.__aenter__.return_value = mock_resp

        result = await parse_soundcloud("https://soundcloud.com/artist/track")
        assert result["artist"] == "Artist"
        assert result["track"] == "Track"


@pytest.mark.asyncio
async def test_parse_soundcloud_cleans_premiere_title():
    with patch('bot.aiohttp.ClientSession.get') as mock_get:
        mock_resp = AsyncMock()
        mock_resp.status = 200
        mock_resp.text = AsyncMock(return_value='''
        <html>
        <head>
        <meta property="og:title" content="PREMIERE: Jonas Saalbach - A Piece Of The Sun [Radikon]">
        <meta property="og:image" content="https://example.com/image.jpg">
        </head>
        </html>
        ''')
        mock_get.return_value.__aenter__.return_value = mock_resp

        result = await parse_soundcloud("https://soundcloud.com/artist/track")
        assert result["artist"] == "Jonas Saalbach"
        assert result["track"] == "A Piece Of The Sun"


@pytest.mark.asyncio
async def test_parse_youtube_music_from_oembed():
    with patch('app.sources.aiohttp.ClientSession.get') as mock_get:
        mock_resp = AsyncMock()
        mock_resp.status = 200
        mock_resp.json = AsyncMock(return_value={
            "title": "Follow Me",
            "author_name": "Nox Vahn - Topic",
            "thumbnail_url": "https://i.ytimg.com/vi/example/hqdefault.jpg",
        })
        mock_get.return_value.__aenter__.return_value = mock_resp

        result = await parse_youtube_music("https://music.youtube.com/watch?v=abc123")
        assert result["artist"] == "Nox Vahn"
        assert result["track"] == "Follow Me"
        assert result["label"] == "YouTube Music"
        assert result["source"] == "youtube_music"


@pytest.mark.asyncio
async def test_parse_youtube_parses_probable_track_upload():
    with patch('app.sources.aiohttp.ClientSession.get') as mock_get:
        mock_resp = AsyncMock()
        mock_resp.status = 200
        mock_resp.json = AsyncMock(return_value={
            "title": "Lane 8 - Woman",
            "author_name": "Lane 8",
            "thumbnail_url": "https://i.ytimg.com/vi/example/hqdefault.jpg",
        })
        mock_get.return_value.__aenter__.return_value = mock_resp

        result = await parse_youtube("https://www.youtube.com/watch?v=abc123")
        assert result["artist"] == "Lane 8"
        assert result["track"] == "Woman"
        assert result["label"] == "YouTube"
        assert result["source"] == "youtube"


@pytest.mark.asyncio
async def test_parse_youtube_ignores_non_music_video():
    with patch('app.sources.aiohttp.ClientSession.get') as mock_get:
        mock_resp = AsyncMock()
        mock_resp.status = 200
        mock_resp.json = AsyncMock(return_value={
            "title": "My Vacation In Spain",
            "author_name": "Travel Vlog Channel",
            "thumbnail_url": "https://i.ytimg.com/vi/example/hqdefault.jpg",
        })
        mock_get.return_value.__aenter__.return_value = mock_resp

        result = await parse_youtube("https://www.youtube.com/watch?v=abc123")
        assert result is None


@pytest.mark.asyncio
async def test_parse_yandex_music():
    """Тест парсинга Яндекс.Музыки через yandex-music client."""
    album = type(
        "Album",
        (),
        {
            "title": "Album Name",
            "year": 2024,
            "release_date": "2024-01-01T00:00:00+03:00",
            "labels": [{"name": "Anjunadeep"}],
        },
    )()
    artist_one = type("Artist", (), {"name": "Artist One"})()
    artist_two = type("Artist", (), {"name": "Artist Two"})()
    track = type(
        "Track",
        (),
        {
            "title": "Track Name",
            "cover_uri": "avatars.yandex.net/get-music-content/12345/%%",
            "artists": [artist_one, artist_two],
            "albums": [album],
        },
    )()

    client = type("Client", (), {"tracks": lambda self, refs: [track]})()
    with patch("app.sources.get_yandex_client", return_value=client):
        result = await parse_yandex_music("https://music.yandex.ru/album/1/track/123")
        assert result["artist"] == "Artist One, Artist Two"
        assert result["track"] == "Track Name"
        assert result["album"] == "Album Name"
        assert result["release_date"] == "01.01.2024"
        assert result["label"] == "Anjunadeep"
        assert result["image"] == "https://avatars.yandex.net/get-music-content/12345/400x400"


@pytest.mark.asyncio
async def test_parse_yandex_music_with_empty_albums():
    """Пустой список альбомов не должен ронять парсер."""
    artist = type("Artist", (), {"name": "Artist One"})()
    track = type(
        "Track",
        (),
        {
            "title": "Track Name",
            "cover_uri": None,
            "artists": [artist],
            "albums": [],
        },
    )()

    client = type("Client", (), {"tracks": lambda self, refs: [track]})()
    with patch("app.sources.get_yandex_client", return_value=client):
        result = await parse_yandex_music("https://music.yandex.ru/album/1/track/123")
        assert result["artist"] == "Artist One"
        assert result["album"] == "Unknown Album"
        assert result["release_date"] == "Unknown Date"
        assert result["label"] == "Яндекс.Музыка"


def test_extract_yandex_track_ref():
    assert extract_yandex_track_ref("https://music.yandex.ru/album/1/track/123") == "123:1"
    assert extract_yandex_track_ref("https://music.yandex.ru/track/123") == "123"
    assert extract_yandex_track_ref("https://example.com") is None


@pytest.mark.asyncio
async def test_yandex_kz_track_link_reaches_yandex_parser():
    url = "https://music.yandex.kz/album/5152780/track/36202599?utm_source=web&utm_medium=copy_link"
    payload = {"track": "Example"}
    with patch("app.sources.get_cached_track", return_value=None), \
            patch("app.sources.set_cached_track"), \
            patch("app.sources.parse_yandex_music", new_callable=AsyncMock, return_value=payload) as parser:
        assert await parse_music_url(url) == payload
        parser.assert_awaited_once_with(url)
    assert extract_yandex_track_ref(url) == "36202599:5152780"
    assert not classify_music_url("https://music.yandex.kz.example.com/track/36202599")["supported"]


def test_classify_music_url_recognizes_supported_track_links():
    assert classify_music_url("https://open.spotify.com/track/abc123") == {
        "service": "spotify",
        "kind": "track",
        "supported": True,
    }
    assert classify_music_url("https://music.apple.com/us/song/life/1488790382") == {
        "service": "apple_music",
        "kind": "track",
        "supported": True,
    }
    assert classify_music_url("https://music.yandex.ru/album/1/track/123") == {
        "service": "yandex_music",
        "kind": "track",
        "supported": True,
    }
    assert classify_music_url("https://soundcloud.com/artist/track") == {
        "service": "soundcloud",
        "kind": "track",
        "supported": True,
    }
    assert classify_music_url("https://music.youtube.com/watch?v=abc123") == {
        "service": "youtube_music",
        "kind": "track",
        "supported": True,
    }


def test_classify_music_url_recognizes_unsupported_types():
    assert classify_music_url("https://soundcloud.com/artist/sets/live-set") == {
        "service": "soundcloud",
        "kind": "set",
        "supported": False,
    }
    assert classify_music_url("https://music.apple.com/us/album/album-name/123456") == {
        "service": "apple_music",
        "kind": "album",
        "supported": False,
    }
    assert classify_music_url("https://on.soundcloud.com/abc123") == {
        "service": "soundcloud_shortlink",
        "kind": "shortlink",
        "supported": True,
    }
    assert classify_music_url("https://music.youtube.com/playlist?list=abc123") == {
        "service": "youtube_music",
        "kind": "playlist",
        "supported": False,
    }


def test_classify_music_url_recognizes_youtube_track_candidates():
    assert classify_music_url("https://www.youtube.com/watch?v=abcdef") == {
        "service": "youtube",
        "kind": "video",
        "supported": True,
    }


def test_build_unsupported_url_message_is_human_readable():
    soundcloud_message = build_unsupported_url_message(
        {"service": "soundcloud", "kind": "set", "supported": False}
    )
    youtube_message = build_unsupported_url_message(
        {"service": "youtube", "kind": "video", "supported": False}
    )

    assert "не ссылка на трек" in soundcloud_message
    assert "сет" in soundcloud_message
    assert "YouTube" in youtube_message


def test_clean_soundcloud_title_removes_editorial_noise():
    assert (
        clean_soundcloud_title("PREMIERE: Jonas Saalbach - A Piece Of The Sun [Radikon]")
        == "Jonas Saalbach - A Piece Of The Sun"
    )


def test_clean_youtube_music_helpers():
    assert clean_youtube_music_artist("Nox Vahn - Topic") == "Nox Vahn"
    assert clean_youtube_music_track("Follow Me (Official Audio)") == "Follow Me"
    assert (
        clean_youtube_music_track(
            "Rick Astley - Never Gonna Give You Up (Official Video) (4K Remaster)"
        )
        == "Rick Astley - Never Gonna Give You Up"
    )


def test_build_caption_hides_generic_soundcloud_label():
    caption = build_caption(
        "Artist",
        "Track",
        "Album",
        "01.01.2024",
        "SoundCloud",
        "soundcloud",
    )
    assert "Label:" not in caption


def test_build_caption_hides_generic_youtube_labels():
    youtube_caption = build_caption(
        "Artist",
        "Track",
        "Album",
        "01.01.2024",
        "YouTube",
        "youtube",
    )
    youtube_music_caption = build_caption(
        "Artist",
        "Track",
        "Album",
        "01.01.2024",
        "YouTube Music",
        "youtube_music",
    )

    assert "Label:" not in youtube_caption
    assert "Label:" not in youtube_music_caption


def test_is_suspicious_yandex_label():
    assert is_suspicious_yandex_label("Креатив-ИН") is True
    assert is_suspicious_yandex_label("Anjunadeep") is False


def test_build_caption_hides_generic_yandex_label():
    caption = build_caption(
        "Artist",
        "Track",
        "Album",
        "01.01.2024",
        "Яндекс.Музыка",
        "yandex_music",
    )
    assert "Label:" not in caption


def test_build_caption_hides_generic_apple_music_label():
    caption = build_caption(
        "Artist",
        "Track",
        "Album",
        "01.01.2024",
        "Apple Music",
        "apple_music",
    )
    assert "Label:" not in caption


def test_build_caption_hides_suspicious_yandex_label():
    caption = build_caption(
        "Artist",
        "Track",
        "Album",
        "01.01.2024",
        "Креатив-ИН",
        "yandex_music",
    )
    assert "Label:" not in caption


def test_build_inline_description_hides_generic_yandex_label():
    assert build_inline_description("Album", "Яндекс.Музыка", "yandex_music") == "Album"


def test_build_inline_description_hides_generic_apple_music_label():
    assert build_inline_description("Album", "Apple Music", "apple_music") == "Album"


def test_build_caption_hides_unknown_album_and_date():
    caption = build_caption(
        "Artist",
        "Track",
        "Unknown Album",
        "Unknown Date",
        "YouTube Music",
        "youtube_music",
    )
    assert "Unknown Album" not in caption
    assert "Release date:" not in caption


def test_build_caption_escapes_text_for_telegram_html():
    caption = build_caption(
        "Artist <Live>",
        "Track & Remix",
        "Album > EP",
        "01.01.2024 & 2025",
        "Label </b>",
        "spotify",
        sender_display="@user_name <3",
    )

    assert caption.splitlines() == [
        "<code>Artist &lt;Live&gt; — Track &amp; Remix</code>",
        "<b>Album &gt; EP</b>",
        "",
        "Release date: 01.01.2024 &amp; 2025",
        "Label: Label &lt;/b&gt;",
        "",
        "<i>from @user_name &lt;3</i>",
    ]


def test_build_inline_description_hides_unknown_album():
    assert build_inline_description("Unknown Album", "YouTube Music", "youtube_music") == ""


def test_chat_feedback_rules(monkeypatch):
    private_chat = type("Chat", (), {"type": "private"})()
    group_chat = type("Chat", (), {"type": "group"})()
    channel_chat = type("Chat", (), {"type": "channel"})()
    monkeypatch.setattr("app.telegram_app.AUTO_DELETE_DELAY", 30)

    assert should_send_error_feedback(private_chat) is True
    assert should_send_error_feedback(group_chat) is False
    assert should_send_error_feedback(channel_chat) is False
    assert should_auto_delete(channel_chat) is True


def test_build_inline_search_shortcuts_returns_multiple_sources():
    results = build_inline_search_shortcuts("lane 8 woman")

    assert len(results) == 4
    titles = [result.title for result in results]
    assert "🎵 YouTube Music search" in titles
    assert "▶️ YouTube search" in titles
    assert "☁️ SoundCloud search" in titles
    assert "🎶 Яндекс.Музыка search" in titles


def test_build_inline_track_result_uses_source_metadata():
    result = build_inline_track_result(
        result_id="spotify-1",
        artist="Lane 8",
        track="Woman",
        album="Childish",
        image_url="https://example.com/image.jpg",
        label="This Never Happened",
        release_date="2022",
        source="spotify",
        source_url="https://open.spotify.com/track/example",
    )

    assert result.title == "Lane 8 — Woman"
    assert result.description == "Childish | This Never Happened"


def test_build_inline_track_result_passes_sender_to_message_text():
    result = build_inline_track_result(
        result_id="spotify-1",
        artist="Lane 8",
        track="Woman",
        album="Childish",
        image_url="https://example.com/image.jpg",
        label="This Never Happened",
        release_date="2022",
        source="spotify",
        source_url="https://open.spotify.com/track/example",
        sender_display="@alex_music",
    )

    assert result.input_message_content.parse_mode == "HTML"
    assert result.input_message_content.message_text.endswith("<i>from @alex_music</i>")


@pytest.mark.asyncio
@pytest.mark.parametrize("with_photo", [True, False])
async def test_process_music_message_sends_html_for_both_senders(with_photo, monkeypatch):
    url = "https://open.spotify.com/track/example"
    image_url = "https://example.com/image.jpg" if with_photo else None
    payload = {
        "artist": "GHEIST",
        "track": "Warriors",
        "album": "Warriors",
        "image": image_url,
        "label": "Embassy One",
        "release_date": "27.11.2026",
        "source": "spotify",
        "source_url": url,
    }
    chat = type("Chat", (), {"id": 123, "type": "group"})()
    monkeypatch.setattr("app.telegram_app.AUTO_DELETE_DELAY", 0)

    with patch("app.telegram_app.parse_music_url", return_value=payload) as parse_url, \
            patch("app.telegram_app.bot.send_photo", new_callable=AsyncMock) as send_photo, \
            patch("app.telegram_app.bot.send_message", new_callable=AsyncMock) as send_message:
        send = send_photo if with_photo else send_message
        text_field = "caption" if with_photo else "text"
        for username in ("testuser", "test_usr"):
            user = type("User", (), {"username": username})()
            message = type("Message", (), {"text": url, "chat": chat, "from_user": user})()
            await process_music_message(message)
            parse_url.assert_awaited_with(url)
            assert send.call_args.kwargs["parse_mode"] == "HTML"
            assert send.call_args.kwargs[text_field].endswith(f"<i>from @{username}</i>")
        assert send.await_count == 2


def test_get_sender_display_prefers_username():
    user = type("User", (), {"username": "alex_music", "full_name": "Alex Music"})()

    assert get_sender_display(user) == "@alex_music"


def test_get_sender_display_falls_back_to_full_name():
    user = type("User", (), {"username": None, "full_name": "Alex Music"})()

    assert get_sender_display(user) == "Alex Music"


def test_query_contains_cyrillic():
    assert query_contains_cyrillic("Луна Бутылочка") is True
    assert query_contains_cyrillic("Lane 8 Woman") is False


@pytest.mark.asyncio
async def test_search_multisource_tracks_prioritizes_russian_queries():
    spotify_payloads = [{"source": "spotify", "artist": "A", "track": "T", "album": "", "image": None, "label": "", "release_date": "", "source_url": "s"}]
    yandex_payloads = [{"source": "yandex_music", "artist": "B", "track": "U", "album": "", "image": None, "label": "", "release_date": "", "source_url": "y"}]
    apple_payloads = [{"source": "apple_music", "artist": "C", "track": "V", "album": "", "image": None, "label": "", "release_date": "", "source_url": "a"}]

    with patch("app.sources.search_spotify_track_payloads", new_callable=AsyncMock, return_value=spotify_payloads), \
         patch("app.sources.search_yandex_music_tracks", new_callable=AsyncMock, return_value=yandex_payloads), \
         patch("app.sources.search_apple_music_tracks", new_callable=AsyncMock, return_value=apple_payloads):
        results = await search_multisource_tracks("Луна Бутылочка")
        assert [item["source"] for item in results] == ["spotify", "yandex_music", "apple_music"]


@pytest.mark.asyncio
async def test_search_multisource_tracks_prioritizes_foreign_queries():
    spotify_payloads = [{"source": "spotify", "artist": "A", "track": "T", "album": "", "image": None, "label": "", "release_date": "", "source_url": "s"}]
    yandex_payloads = [{"source": "yandex_music", "artist": "B", "track": "U", "album": "", "image": None, "label": "", "release_date": "", "source_url": "y"}]
    apple_payloads = [{"source": "apple_music", "artist": "C", "track": "V", "album": "", "image": None, "label": "", "release_date": "", "source_url": "a"}]

    with patch("app.sources.search_spotify_track_payloads", new_callable=AsyncMock, return_value=spotify_payloads), \
         patch("app.sources.search_yandex_music_tracks", new_callable=AsyncMock, return_value=yandex_payloads), \
         patch("app.sources.search_apple_music_tracks", new_callable=AsyncMock, return_value=apple_payloads):
        results = await search_multisource_tracks("Lane 8 Woman")
        assert [item["source"] for item in results] == ["spotify", "apple_music", "yandex_music"]


def test_generate_keyboard_does_not_duplicate_apple_music_button():
    keyboard = generate_keyboard(
        "Track",
        "Artist",
        "https://music.apple.com/us/song/example/123",
        "apple_music",
    )
    button_texts = [
        button.text
        for row in keyboard.inline_keyboard
        for button in row
    ]

    assert button_texts.count("🍎 Apple Music") == 1
    assert button_texts[0] == "🍎 Apple Music"
    assert button_texts.count("🎧 Spotify") == 1


def test_generate_keyboard_does_not_duplicate_soundcloud_button():
    keyboard = generate_keyboard(
        "Track",
        "Artist",
        "https://soundcloud.com/artist/track",
        "soundcloud",
    )
    button_texts = [
        button.text
        for row in keyboard.inline_keyboard
        for button in row
    ]

    assert button_texts.count("☁️ SoundCloud") == 1
    assert button_texts[0] == "☁️ SoundCloud"
    assert button_texts.count("🎧 Spotify") == 1


def test_generate_keyboard_does_not_duplicate_spotify_button():
    keyboard = generate_keyboard(
        "Track",
        "Artist",
        "https://open.spotify.com/track/example",
        "spotify",
    )
    button_texts = [
        button.text
        for row in keyboard.inline_keyboard
        for button in row
    ]

    assert button_texts.count("🎧 Spotify") == 1
    assert button_texts[0] == "🎧 Spotify"


def test_build_inline_description_keeps_normal_label():
    assert build_inline_description("Album", "Anjunadeep", "yandex_music") == "Album | Anjunadeep"


@pytest.mark.asyncio
async def test_parse_yandex_music_prefers_canonical_candidate():
    base_album = type(
        "Album",
        (),
        {
            "title": "Prospect EP",
            "year": 2019,
            "release_date": "2019-10-01T00:00:00+03:00",
            "labels": [{"name": "Креатив-ИН"}],
        },
    )()
    canonical_album = type(
        "Album",
        (),
        {
            "title": "Prospect EP",
            "year": 2019,
            "release_date": "2019-05-28T00:00:00+03:00",
            "labels": [{"name": "Anjunadeep"}],
        },
    )()

    base_track = type(
        "Track",
        (),
        {
            "title": "Follow Me",
            "cover_uri": "avatars.yandex.net/get-music-content/base/%%",
            "artists": [type("Artist", (), {"name": "Nox Vahn & Marsh feat. Mimi Page"})()],
            "albums": [base_album],
        },
    )()
    canonical_track = type(
        "Track",
        (),
        {
            "title": "Follow Me",
            "cover_uri": "avatars.yandex.net/get-music-content/canonical/%%",
            "artists": [
                type("Artist", (), {"name": "Nox Vahn"})(),
                type("Artist", (), {"name": "Marsh"})(),
                type("Artist", (), {"name": "Mimi Page"})(),
            ],
            "albums": [canonical_album],
        },
    )()

    tracks_result = type("TracksResult", (), {"results": [canonical_track]})()
    search_result = type("SearchResult", (), {"tracks": tracks_result})()
    client = type(
        "Client",
        (),
        {
            "tracks": lambda self, refs: [base_track],
            "search": lambda self, query: search_result,
        },
    )()

    with patch("app.sources.get_yandex_client", return_value=client), \
            patch("app.sources.asyncio.to_thread", new=run_inline):
        result = await parse_yandex_music("https://music.yandex.ru/album/1/track/123")
        assert result["artist"] == "Nox Vahn, Marsh, Mimi Page"
        assert result["album"] == "Prospect EP"
        assert result["label"] == "Anjunadeep"
        assert result["release_date"] == "28.05.2019"


@pytest.mark.asyncio
async def test_parse_yandex_music_keeps_specific_base_label_when_refined_is_generic():
    base_album = type(
        "Album",
        (),
        {
            "title": "Prospect EP",
            "year": 2019,
            "release_date": "2019-10-01T00:00:00+03:00",
            "labels": [{"name": "Креатив-ИН"}],
        },
    )()
    refined_album = type(
        "Album",
        (),
        {
            "title": "Prospect EP",
            "year": None,
            "release_date": None,
            "labels": [],
        },
    )()

    base_track = type(
        "Track",
        (),
        {
            "title": "Follow Me",
            "cover_uri": "avatars.yandex.net/get-music-content/base/%%",
            "artists": [type("Artist", (), {"name": "Nox Vahn & Marsh feat. Mimi Page"})()],
            "albums": [base_album],
        },
    )()
    refined_track = type(
        "Track",
        (),
        {
            "title": "Follow Me",
            "cover_uri": "avatars.yandex.net/get-music-content/refined/%%",
            "artists": [
                type("Artist", (), {"name": "Nox Vahn"})(),
                type("Artist", (), {"name": "Marsh"})(),
                type("Artist", (), {"name": "Mimi Page"})(),
            ],
            "albums": [refined_album],
        },
    )()

    tracks_result = type("TracksResult", (), {"results": [refined_track]})()
    search_result = type("SearchResult", (), {"tracks": tracks_result})()
    client = type(
        "Client",
        (),
        {
            "tracks": lambda self, refs: [base_track],
            "search": lambda self, query: search_result,
        },
    )()

    with patch("app.sources.get_yandex_client", return_value=client), \
            patch("app.sources.asyncio.to_thread", new=run_inline):
        result = await parse_yandex_music("https://music.yandex.ru/album/1/track/123")
        assert result["label"] == "Креатив-ИН"
        assert result["release_date"] == "01.10.2019"


@pytest.mark.asyncio
async def test_parse_music_url_uses_cache():
    """Повторный вызов должен брать данные из кеша без запроса в сеть."""
    url = "https://music.apple.com/us/album/song/id123"
    payload = {
        "artist": "Cached Artist",
        "track": "Cached Track",
        "album": "Cached Album",
        "image": None,
        "label": "Apple Music",
        "release_date": "2025",
        "source": "apple_music",
        "source_url": url,
    }
    set_cached_track(url, payload)

    with patch('app.sources.parse_apple_music', new_callable=AsyncMock) as mock_parser:
        result = await parse_music_url(url)
        assert result == payload
        mock_parser.assert_not_called()
        assert get_cached_track(url) == payload


@pytest.mark.asyncio
async def test_parse_music_url_skips_unsupported_classified_links():
    with patch("app.sources.parse_soundcloud", new_callable=AsyncMock) as mock_parser:
        result = await parse_music_url("https://soundcloud.com/artist/sets/live-set")
        assert result is None
        mock_parser.assert_not_called()
