
import pytest
from playwright.sync_api import expect
from pages.contact_page import ContactPage


@pytest.mark.regression
@pytest.mark.ui
def test_b4_ai_contact_subject_required(page):
    """Verify exact validation message when Subject is empty."""
    contact = ContactPage(page).open()

    contact.first_name.fill("Automation")
    contact.last_name.fill("Tester")
    contact.email.fill("tester@example.com")
    contact.message.fill(
        "This is an automated test for contact subject validation."
    )

    # Verify the precondition before submitting.
    expect(contact.subject).to_have_value("")

    contact.submit()

    # Verify the exact validation message.
    subject_error = contact.errors.filter(
        has_text="Subject is required"
    )

    expect(subject_error).to_be_visible()
    expect(subject_error).to_have_text("Subject is required")
