
import html
import re
from html.parser import HTMLParser


class PolicyHTMLParser(HTMLParser):
    """
    Extract readable text from HTML while preserving
    paragraphs, lists, headings, and table relationships.
    """

    BLOCK_TAGS = {
        "p", "div", "br",
        "h1", "h2", "h3", "h4",
        "ul", "ol", "li",
    }

    INLINE_SPACING_TAGS = {
        "strong", "b", "em", "i", "span", "a"
    }

    def __init__(self):
        super().__init__(convert_charrefs=True)

        self.text_parts = []
        self.skip_content = 0

        self.in_table = False
        self.table_rows = []
        self.current_row = None
        self.current_cell = None
        self.current_cell_tag = None

    def handle_starttag(self, tag, attrs):

        if tag in {"script", "style"}:
            self.skip_content += 1
            return

        if self.skip_content:
            return

        if tag == "table":
            if not self.in_table:
                self.in_table = True
                self.table_rows = []
                self.text_parts.append("\n")
            return

        if self.in_table:

            if tag == "tr":
                self.current_row = []

            elif tag in {"td", "th"}:
                self.current_cell = []
                self.current_cell_tag = tag

            elif self.current_cell is not None:
                if tag in self.BLOCK_TAGS or tag in self.INLINE_SPACING_TAGS:
                    self.current_cell.append(" ")

            return

        if tag == "li":
            self.text_parts.append("\n- ")

        elif tag in self.BLOCK_TAGS:
            self.text_parts.append("\n")

        elif tag in self.INLINE_SPACING_TAGS:
            self.text_parts.append(" ")

    def handle_endtag(self, tag):

        if tag in {"script", "style"}:
            self.skip_content = max(0, self.skip_content - 1)
            return

        if self.skip_content:
            return

        if self.in_table:

            if tag in {"td", "th"}:
                if self.current_cell is not None and self.current_row is not None:

                    cell_text = self._clean_cell(
                        "".join(self.current_cell)
                    )

                    self.current_row.append(
                        (self.current_cell_tag, cell_text)
                    )

                    self.current_cell = None
                    self.current_cell_tag = None

            elif tag == "tr":
                if self.current_row is not None:
                    self.table_rows.append(self.current_row)

                self.current_row = None

            elif tag == "table":
                self._append_table()
                self.in_table = False

            return

        if tag in self.BLOCK_TAGS:
            self.text_parts.append("\n")

        elif tag in self.INLINE_SPACING_TAGS:
            self.text_parts.append(" ")

    def handle_data(self, data):

        if self.skip_content:
            return

        if self.in_table:
            if self.current_cell is not None:
                self.current_cell.append(data)
            return

        self.text_parts.append(data)

    @staticmethod
    def _clean_cell(text):
        return re.sub(r"\s+", " ", text).strip()

    def _append_table(self):

        if not self.table_rows:
            return

        header_index = next(
            (
                i for i, row in enumerate(self.table_rows)
                if any(tag == "th" for tag, _ in row)
            ),
            None,
        )

        # If no <th> elements exist, assume the first row contains headers.
        if header_index is None and len(self.table_rows) > 1:
            header_index = 0

        headers = []

        if header_index is not None:
            headers = [
                text for _, text in self.table_rows[header_index]
            ]

       

        output = ["TABLE:"]

        for i, row in enumerate(self.table_rows):

            if i == header_index:
                continue

            cells = [text for _, text in row]

            fields = []

            for j, value in enumerate(cells):

                if j < len(headers) and headers[j]:
                    label = headers[j]
                else:
                    label = f"Column {j + 1}"

                fields.append(
                    f"{label}: {value or 'Not specified'}"
                )

            if fields:
                
                output.append("\n".join(fields))
                output.append("---")

        if len(output) == 1 and headers:
            output.append("Headers: " + " | ".join(headers))

        self.text_parts.append(
            "\n" + "\n".join(output) + "\n"
        )

    def get_clean_text(self):

        text = "".join(self.text_parts)

        lines = [
            re.sub(r"\s+", " ", line).strip()
            for line in text.splitlines()
        ]

        cleaned_lines = [
            line for line in lines if line
        ]

        return "\n".join(cleaned_lines)


def clean_policy_text(raw_text: str | None) -> str:
    """
    Decode HTML entities and extract readable policy text.
    """

    if not raw_text:
        return ""

    decoded_html = html.unescape(raw_text)

    parser = PolicyHTMLParser()
    parser.feed(decoded_html)
    parser.close()

    return parser.get_clean_text()
