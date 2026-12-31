from aiogram.methods.base import Response
from aiogram.types import RichBlockExpandableBlockQuotation, Update


def test_get_updates_accepts_expandable_quote_and_following_message():
    """A rich Telegram message must not block the entire polling batch."""
    chat = {"id": 12345, "type": "private"}
    response = Response[list[Update]].model_validate({
        "ok": True,
        "result": [
            {
                "update_id": 100,
                "message": {
                    "message_id": 1,
                    "date": 1798734000,
                    "chat": chat,
                    "rich_message": {
                        "blocks": [{
                            "type": "expandable_blockquote",
                            "blocks": [{"type": "paragraph", "text": "Example quotation"}],
                        }],
                    },
                },
            },
            {
                "update_id": 101,
                "message": {
                    "message_id": 2,
                    "date": 1798734001,
                    "chat": chat,
                    "text": "Example following message",
                },
            },
        ],
    })
    assert response.result is not None
    quote = response.result[0].message.rich_message.blocks[0]
    assert isinstance(quote, RichBlockExpandableBlockQuotation)
    assert response.result[1].message.text == "Example following message"
