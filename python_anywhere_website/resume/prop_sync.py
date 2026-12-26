"""Reference-only comparison of entered measurements against RAM 2548 Rev C.

No aircraft control, test procedure, fault diagnosis, or airworthiness decision.
All displayed electrical values are attributed to Figure 2 (page 10).
"""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation, localcontext

from django import forms

ICA_URL = "https://www.ramaircraft.com/instructions-for-continued-airworthiness"
ICA_PDF = (
    "https://static1.squarespace.com/static/5f58085796ef754bd711bcc5/"
    "t/5f877bc8cca7d452be09cbc5/1602714568945/2548%2BC.pdf"
)
UNITS = (
    ("ohm", "Ω"),
    ("milliohm", "mΩ"),
    ("kilohm", "kΩ"),
    ("megaohm", "MΩ"),
)
MULTIPLIERS = {
    "ohm": Decimal("1"),
    "milliohm": Decimal("0.001"),
    "kilohm": Decimal("1000"),
    "megaohm": Decimal("1000000"),
}
COILS = {
    "standard": (Decimal("28.8"), Decimal("35.2")),
    "early": (Decimal("54"), Decimal("64")),
}
DEFAULT_GROUND = Decimal("0.5")
DEFAULT_OPEN = Decimal("1000000")
NEAR_MARGIN = Decimal("0.05")  # Worksheet warning band only; never an ICA tolerance.

COIL_CHOICES = (
    ("", "Not confirmed"),
    ("standard", "28.8–35.2 Ω — standard"),
    ("early", "54–64 Ω — early variant"),
)


@dataclass(frozen=True)
class Reading:
    key: str
    section: str
    label: str
    reference: str
    kind: str
    side: str = ""


READINGS = (
    Reading("ground", "Aircraft wiring", "Airframe ground", "TP5 / airframe", "ground"),
    Reading(
        "power_off",
        "Aircraft wiring",
        "Power circuit (master off)",
        "TP5 / TP11",
        "open",
    ),
    Reading(
        "power_on",
        "Aircraft wiring",
        "Power supply (master on, breaker set)",
        "TP5 / TP11",
        "voltage",
    ),
    Reading(
        "rh_pickup_ground",
        "Speed pickup",
        "Right pickup isolation",
        "TP5 / TP1",
        "open",
    ),
    Reading(
        "pickup_common_ground",
        "Speed pickup",
        "Common pickup isolation",
        "TP5 / TP2",
        "open",
    ),
    Reading(
        "lh_pickup_ground", "Speed pickup", "Left pickup isolation", "TP5 / TP3", "open"
    ),
    Reading(
        "rh_pickup", "Speed pickup", "Right pickup resistance", "TP1 / TP2", "pickup"
    ),
    Reading(
        "lh_pickup", "Speed pickup", "Left pickup resistance", "TP2 / TP3", "pickup"
    ),
    Reading(
        "rh_coil_ground_1",
        "Governor control coil",
        "Right coil isolation 1",
        "TP5 / TP7",
        "open",
    ),
    Reading(
        "rh_coil_ground_2",
        "Governor control coil",
        "Right coil isolation 2",
        "TP5 / TP10",
        "open",
    ),
    Reading(
        "lh_coil_ground_1",
        "Governor control coil",
        "Left coil isolation 1",
        "TP5 / TP9",
        "open",
    ),
    Reading(
        "lh_coil_ground_2",
        "Governor control coil",
        "Left coil isolation 2",
        "TP5 / TP12",
        "open",
    ),
    Reading(
        "rh_coil",
        "Governor control coil",
        "Right coil resistance",
        "TP7 / TP10",
        "coil",
        "right",
    ),
    Reading(
        "lh_coil",
        "Governor control coil",
        "Left coil resistance",
        "TP9 / TP12",
        "coil",
        "left",
    ),
    Reading(
        "lamp",
        "Other indications",
        "Indicator circuit (lamp removed)",
        "TP5 / TP8",
        "lamp",
    ),
    Reading(
        "phase_low",
        "Phasing control",
        "Lowest recorded resistance",
        "TP4 / TP6",
        "phase",
    ),
    Reading(
        "phase_high",
        "Phasing control",
        "Highest recorded resistance",
        "TP4 / TP6",
        "phase",
    ),
)


class MeasurementField(forms.CharField):
    """An exact nonnegative decimal or a distinct meter OL/open indication."""

    def __init__(self, **kwargs):
        super().__init__(required=False, max_length=32, **kwargs)
        self.widget.attrs.update({"class": "form-control", "autocomplete": "off"})

    def clean(self, value):
        value = super().clean(value)
        if not value:
            return None
        if value.casefold() in {"ol", "open", "overrange", "∞"}:
            return "open"
        try:
            number = Decimal(value)
        except InvalidOperation as exc:
            raise forms.ValidationError("Enter a nonnegative number or OL.") from exc
        if not number.is_finite() or number < 0 or number > Decimal("1e12"):
            raise forms.ValidationError(
                "Enter a finite nonnegative reading up to 10¹²."
            )
        # Bound decimal exponent as well as magnitude to prevent pathological inputs.
        if number.as_tuple().exponent < -12 or number.as_tuple().exponent > 12:
            raise forms.ValidationError(
                "Use a reading with no more than 12 decimal places."
            )
        return number


class PropSyncForm(forms.Form):
    configuration = forms.ChoiceField(
        label="Installation",
        choices=(
            ("", "Not confirmed"),
            ("1719-3", "RAM 1719-3 / McCauley MC-1"),
            ("1406-1", "RAM 1406-1 wiring installation"),
        ),
        required=False,
    )
    left_coil_type = forms.ChoiceField(
        label="Left governor coil variant",
        choices=COIL_CHOICES,
        initial="standard",
        required=False,
    )
    right_coil_type = forms.ChoiceField(
        label="Right governor coil variant",
        choices=COIL_CHOICES,
        initial="standard",
        required=False,
    )
    ground_tolerance = forms.DecimalField(
        label="Ground screening maximum (Ω)",
        initial=DEFAULT_GROUND,
        min_value=Decimal("0"),
        max_value=Decimal("1e12"),
        max_digits=25,
        decimal_places=12,
        required=False,
    )
    open_tolerance = forms.DecimalField(
        label="Open screening minimum (Ω)",
        initial=DEFAULT_OPEN,
        min_value=Decimal("0"),
        max_value=Decimal("1e12"),
        max_digits=25,
        decimal_places=12,
        required=False,
    )
    phase_observation = forms.ChoiceField(
        label="Phase sweep observation, if independently recorded",
        choices=(
            ("", "Not recorded"),
            ("continuous", "Continuous variation observed"),
            ("intermittent", "Discontinuous variation observed"),
            ("uncertain", "Indeterminate"),
        ),
        required=False,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for reading in READINGS:
            self.fields[reading.key] = MeasurementField(label=reading.label)
            if reading.kind != "voltage":
                self.fields[reading.key + "_unit"] = forms.ChoiceField(
                    label=f"{reading.label} unit",
                    choices=UNITS,
                    initial="ohm",
                    required=False,
                )
        for field in self.fields.values():
            if isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            elif isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "form-check-input"
            else:
                field.widget.attrs["class"] = "form-control"
        self.fields["open_tolerance"].widget.attrs["step"] = "any"
        self.fields["ground_tolerance"].widget.attrs["step"] = "any"

    def clean(self):
        data = super().clean()
        for key, default in (
            ("ground_tolerance", DEFAULT_GROUND),
            ("open_tolerance", DEFAULT_OPEN),
        ):
            if key not in self.data:
                data[key] = default
        low = data.get("ground_tolerance")
        high = data.get("open_tolerance")
        if high is not None and (high <= 0 or (low is not None and high <= low)):
            self.add_error(
                "open_tolerance",
                "Open threshold must be positive and greater than the ground threshold.",
            )
        for reading in READINGS:
            if reading.kind == "voltage" and data.get(reading.key) == "open":
                self.add_error(
                    reading.key, "Enter a voltage reading, not an open indication."
                )
            if (
                reading.kind != "voltage"
                and isinstance(data.get(reading.key), Decimal)
                and not data.get(reading.key + "_unit")
            ):
                self.add_error(reading.key + "_unit", "Select the unit of the reading.")
        return data

    def normalized(self, reading):
        raw = self.cleaned_data.get(reading.key)
        if isinstance(raw, Decimal) and reading.kind != "voltage":
            with localcontext() as context:
                context.prec = 50
                return raw * MULTIPLIERS[self.cleaned_data[reading.key + "_unit"]]
        return raw

    def results(self):
        """Call only after validation; no result is an airworthiness decision."""
        data = self.cleaned_data
        eligible = bool(data.get("configuration"))
        rows = []
        for reading in READINGS:
            value = self.normalized(reading)
            expected = expected_reading(reading, data)
            if reading.kind == "lamp" and data.get("configuration") == "1406-1":
                result = (
                    "Not applicable",
                    "TP8 is not connected on the identified installation.",
                )
            elif value is None:
                result = ("Not recorded", "")
            elif not eligible:
                result = (
                    "Reference not confirmed",
                    "Select the installed configuration.",
                )
            else:
                result = compare(reading, value, data)
            rows.append(
                {
                    "reading": reading,
                    "expected": expected,
                    "value": display_value(value, reading.kind),
                    "status": result[0],
                    "detail": result[1],
                    "tone": result_tone(reading, value, data, result[0]),
                }
            )
        phase_values = [
            self.normalized(reading) for reading in READINGS if reading.kind == "phase"
        ]
        if data.get("phase_observation") == "intermittent":
            phase_detail = "Intermittent or discontinuous variation recorded; review the source instructions."
        elif all(isinstance(value, Decimal) for value in phase_values):
            if phase_values[0] > phase_values[1]:
                phase_detail = (
                    "Lowest reading exceeds highest reading; review the entries."
                )
            else:
                phase_detail = (
                    "Recorded endpoints are not proof of full-range travel; "
                    "the sweep observation and current manufacturer procedure must be reviewed."
                )
        else:
            phase_detail = "Both endpoint readings are needed to summarize the sweep."
        return rows, phase_detail


def display_value(value, kind):
    if value is None:
        return "—"
    if value == "open":
        return "OL/open indication"
    number = format(value, "f")
    if "." in number:
        number = number.rstrip("0").rstrip(".")
    if value == 0:
        number = "0"
    return f"{number} {'V DC' if kind == 'voltage' else 'Ω'}"


def expected_reading(reading, data):
    if reading.kind == "ground":
        return "0 Ω (stated ground reading)"
    if reading.kind in {"open", "lamp"}:
        if reading.kind == "lamp" and data.get("configuration") == "1406-1":
            return "Not connected on RAM 1406-1"
        return "Open circuit (∞ Ω)"
    if reading.kind == "voltage":
        return "28 V DC (nominal; no tolerance specified in Fig. 2)"
    if reading.kind == "coil":
        bounds = COILS.get(data.get(reading.side + "_coil_type"))
        if bounds:
            return f"{bounds[0]}–{bounds[1]} Ω"
        return "28.8–35.2 Ω or 54–64 Ω; confirm variant"
    if reading.kind == "pickup":
        return "52–68 Ω"
    return "0–50,000 Ω, variable across the range"


def compare(reading, value, data):
    kind = reading.kind
    if kind == "voltage":
        return (
            "Reference only",
            "Nominal reference; no ICA tolerance specified.",
        )
    if kind in {"open", "lamp"}:
        if value == "open":
            return (
                "Meter indicates open",
                "OL may mean overrange; verify meter range.",
            )
        tolerance = data.get("open_tolerance")
        if tolerance is None:
            return (
                "Finite reading — review",
                "The ICA states open; no finite threshold is specified.",
            )
        return threshold_status(value >= tolerance)
    if value == "open":
        return (
            "Meter indicates open — review",
            "A finite numeric reading is required for comparison.",
        )
    if kind == "ground":
        if value == 0:
            return (
                "Matches stated reading",
                "0 Ω as entered.",
            )
        tolerance = data.get("ground_tolerance")
        if tolerance is None:
            return (
                "Nonzero reading — review",
                "The ICA states 0 Ω; no nonzero tolerance is specified.",
            )
        return threshold_status(value <= tolerance)
    if kind == "coil":
        bounds = COILS.get(data.get(reading.side + "_coil_type"))
        if not bounds:
            return (
                "Variant not confirmed",
                "Do not select a variant from the measured resistance alone.",
            )
    elif kind == "pickup":
        bounds = (Decimal("52"), Decimal("68"))
    else:
        bounds = (Decimal("0"), Decimal("50000"))
    if bounds[0] <= value <= bounds[1]:
        if kind == "phase":
            return (
                "Within stated span",
                "Endpoint only; full sweep must be reviewed separately.",
            )
        return ("Within stated interval", "")
    if kind == "coil":
        other = (
            "early"
            if data.get(reading.side + "_coil_type") == "standard"
            else "standard"
        )
        if COILS[other][0] <= value <= COILS[other][1]:
            return (
                "Possible coil variant mismatch",
                f"Fits the {other} interval ({COILS[other][0]}–{COILS[other][1]} Ω), not the selected variant. Verify the installed part.",
            )
    return (
        "Outside stated interval",
        "Review the recorded value and applicable reference.",
    )


def threshold_status(matches):
    return (
        (
            "Meets entered worksheet threshold"
            if matches
            else "Outside entered worksheet threshold"
        ),
        "This is your chosen screening threshold, not a manufacturer-defined tolerance.",
    )


def result_tone(reading, value, data, status):
    """Visual worksheet triage, not a prediction of function or airworthiness."""
    if status in {
        "Not recorded",
        "Not applicable",
        "Reference not confirmed",
        "Variant not confirmed",
    }:
        return "neutral"
    if status in {
        "Within stated interval",
        "Within stated span",
        "Matches stated reading",
    }:
        return "good"
    if status in {
        "Meter indicates open — review",
        "Outside entered worksheet threshold",
    }:
        return "bad"
    if status == "Outside stated interval":
        bounds = (
            COILS.get(data.get(reading.side + "_coil_type"))
            if reading.kind == "coil"
            else (
                (Decimal("52"), Decimal("68"))
                if reading.kind == "pickup"
                else (Decimal("0"), Decimal("50000"))
            )
        )
        if bounds and bounds[0] * (1 - NEAR_MARGIN) <= value <= bounds[1] * (
            1 + NEAR_MARGIN
        ):
            return "caution"
        return "bad"
    return "caution"
