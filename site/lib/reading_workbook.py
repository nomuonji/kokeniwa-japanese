"""The existing Japanese reading workbook and its US marketplace link."""

READING_BOOK = {
    "title": "Japanese Reading Training: 200 Questions",
    "subtitle": "Read Japanese Through Grammar, Context, and Nuance",
    "author": "Kokeniwa Japanese",
    "price": "$4.99",
    "asin": "B0H8WJ25GS",
    "cover": "/static/covers/japanese-reading.jpg",
}


def reading_workbook_link():
    """Link directly to the publisher's existing listing, without a JP tag."""
    return (f'<a class="follow-btn" href="https://www.amazon.com/dp/{READING_BOOK["asin"]}" '
            f'rel="noopener" target="_blank">View {READING_BOOK["title"]} on Amazon.com ↗</a>')
