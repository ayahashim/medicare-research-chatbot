
from app.services.text_cleaner import clean_policy_text


def test_clean_encoded_html():

    raw_text = (
        "&lt;p&gt;Medicare covers this procedure.&lt;/p&gt;"
        "&lt;p&gt;The patient must meet clinical criteria.&lt;/p&gt;"
    )

    result = clean_policy_text(raw_text)
    print(result)

    assert result == (
        "Medicare covers this procedure.\n"
        "The patient must meet clinical criteria."
    )


def test_decode_html_entities():

    raw_text = (
        "&lt;p&gt;The patient&#39;s symptoms "
        "&amp; clinical findings.&lt;/p&gt;"
    )

    result = clean_policy_text(raw_text)

    assert result == (
        "The patient's symptoms & clinical findings."
    )


def test_remove_unnecessary_whitespace():

    raw_text = (
        "&lt;p&gt;   Medicare   covers   this   "
        "procedure.   &lt;/p&gt;"
    )

    result = clean_policy_text(raw_text)

    assert result == "Medicare covers this procedure."


def test_remove_script_and_style():

    raw_text = (
        "&lt;p&gt;Coverage information.&lt;/p&gt;"
        "&lt;script&gt;unwanted_script()&lt;/script&gt;"
        "&lt;style&gt;body { color: red; }&lt;/style&gt;"
    )

    result = clean_policy_text(raw_text)

    assert result == "Coverage information."


def test_empty_input():

    assert clean_policy_text(None) == ""
    assert clean_policy_text("") == ""


def test_plain_text():

    raw_text = "Medicare coverage requirements."

    assert clean_policy_text(raw_text) == raw_text

def test_table_input():
    raw_text = """
    <h2>Coverage Requirements</h2>

    <p>The following services are covered:</p>

    <table>
        <tr>
            <th>HCPCS Code</th>
            <th>Description</th>
            <th>Coverage</th>
        </tr>
        <tr>
            <td>12345</td>
            <td>Ambulatory monitoring</td>
            <td>Covered</td>
        </tr>
        <tr>
            <td>67890</td>
            <td>Diagnostic procedure</td>
            <td>Not covered</td>
        </tr>
    </table>

    <p>Additional documentation is required.</p>
    """

    result = clean_policy_text(raw_text)
    print(result)

    assert result == ( "Coverage Requirements\n"
                      "The following services are covered:\n"
                      "TABLE:\n"
                      "HCPCS Code: 12345 | Description: Ambulatory monitoring | Coverage: Covered\n"
                      "HCPCS Code: 67890 | Description: Diagnostic procedure | Coverage: Not covered\n"
                      "Additional documentation is required.")


