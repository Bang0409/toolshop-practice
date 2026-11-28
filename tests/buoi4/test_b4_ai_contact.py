
import pytest
from playwright.sync_api import expect
from pages.contact_page import ContactPage


@pytest.mark.regression
@pytest.mark.ui
def test_b4_ai_contact_subject_required(page):
    """Verify that Subject is required when submitting the contact form."""
    contact = ContactPage(page).open()

    contact.first_name.fill("Automation")
    contact.last_name.fill("Tester")
    contact.email.fill("tester@example.com")
    contact.message.fill(
        "This is an automated test for contact subject validation."
    )

    # Leave Subject unselected.
    contact.submit()

    expect(
        contact.errors.filter(has_text="Subject is required")
    ).to_be_visible()
