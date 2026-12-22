from django import forms
from prayer.models import PrayerGroup, Person, PrayerMessage, Permissions


class NewGroupForm(forms.ModelForm):
    """ """

    class Meta:
        model = PrayerGroup
        fields = [
            "name",
            "short_description",
            "long_description",
        ]


class NewPersonForm(forms.ModelForm):
    """ """

    class Meta:
        model = Person
        fields = [
            "first_name",
            "last_name",
            "phone_number",
            "email",
            "sms_consent",
            "notify_on_inbound_sms",
        ]


class NewMessageForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["direct_recipients"].queryset = Person.objects.filter(approved=True)

    class Meta:
        model = PrayerMessage
        fields = [
            "name",
            "subject",
            "message",
            "groups",
            "direct_recipients",
        ]
        widgets = {
            "groups": forms.CheckboxSelectMultiple(),
            "direct_recipients": forms.CheckboxSelectMultiple(),
        }


class NewPrayerRequestForm(forms.ModelForm):
    """Form used on the public Prayer Requests page to collect requests."""

    class Meta:
        model = PrayerMessage
        fields = [
            "subject",
            "message",
        ]
        labels = {
            "subject": "Subject",
            "message": "Prayer request",
        }


class PublicSignupForm(forms.ModelForm):
    """Request SMS updates for the signed-in user."""

    consent = forms.BooleanField(
        label="I consent to receive SMS messages from the prayer group.",
        help_text="Reply STOP at any time to unsubscribe.",
    )

    class Meta:
        model = Person
        fields = [
            "first_name",
            "last_name",
            "phone_number",
            "email",
        ]
        help_texts = {
            "phone_number": "After admin approval, updates can go to this number. Standard messaging rates may apply.",
            "email": "Optional - for account recovery purposes only.",
        }
        labels = {
            "phone_number": "Mobile Phone Number",
            "email": "Email Address (Optional)",
        }

    def clean_phone_number(self):
        """Validate that phone number is provided and not empty."""
        phone_number = self.cleaned_data.get("phone_number")
        if not phone_number or not phone_number.strip():
            raise forms.ValidationError(
                "Phone number is required to receive SMS messages."
            )
        return phone_number.strip()


class PermissionsForm(forms.ModelForm):
    """ """

    class Meta:
        model = Permissions
        fields = [
            "may_send_emails",
            "may_send_sms",
        ]
