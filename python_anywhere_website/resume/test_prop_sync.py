from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from .prop_sync import READINGS, PropSyncForm


class PropSyncComparisonTests(SimpleTestCase):
    def evaluate(self, **data):
        posted = {
            "configuration": "1719-3",
            "current_reference_confirmed": "on",
            **{
                reading.key + "_unit": "ohm"
                for reading in READINGS
                if reading.kind != "voltage"
            },
            **data,
        }
        form = PropSyncForm(posted)
        self.assertTrue(form.is_valid(), form.errors.as_text())
        rows, phase = form.results()
        return {row["reading"].key: row for row in rows}, phase

    def test_inclusive_ica_boundaries_and_equivalent_units(self):
        for value, unit, expected in [
            ("52", "ohm", "Within stated interval"),
            ("68", "ohm", "Within stated interval"),
            ("51999", "milliohm", "Outside stated interval"),
            ("0.068001", "kilohm", "Outside stated interval"),
            ("0.000052", "megaohm", "Within stated interval"),
        ]:
            with self.subTest(value=value, unit=unit):
                rows, _ = self.evaluate(rh_pickup=value, rh_pickup_unit=unit)
                self.assertEqual(rows["rh_pickup"]["status"], expected)

    def test_both_coil_variants_are_side_specific_and_have_inclusive_edges(self):
        rows, _ = self.evaluate(
            right_coil_type="standard",
            left_coil_type="early",
            rh_coil="28.8",
            lh_coil="64",
        )
        self.assertEqual(rows["rh_coil"]["status"], "Within stated interval")
        self.assertEqual(rows["lh_coil"]["status"], "Within stated interval")
        rows, _ = self.evaluate(
            right_coil_type="standard",
            left_coil_type="early",
            rh_coil="35.2",
            lh_coil="54",
        )
        self.assertEqual(rows["rh_coil"]["status"], "Within stated interval")
        self.assertEqual(rows["lh_coil"]["status"], "Within stated interval")
        rows, _ = self.evaluate(right_coil_type="early", rh_coil="32", lh_coil="32")
        self.assertEqual(rows["rh_coil"]["status"], "Outside stated interval")
        self.assertEqual(rows["lh_coil"]["status"], "Variant not confirmed")

    def test_thresholds_are_not_inferred_from_small_or_large_finite_readings(self):
        rows, _ = self.evaluate(
            ground="2",
            ground_unit="milliohm",
            power_off="5",
            power_off_unit="megaohm",
        )
        self.assertEqual(rows["ground"]["value"], "0.002 Ω")
        self.assertEqual(rows["ground"]["status"], "Nonzero reading — review")
        self.assertEqual(rows["power_off"]["value"], "5000000 Ω")
        self.assertEqual(rows["power_off"]["status"], "Finite reading — review")
        rows, _ = self.evaluate(
            ground="2",
            ground_unit="milliohm",
            ground_tolerance="0.002",
            power_off="5",
            power_off_unit="megaohm",
            open_tolerance="5000000",
        )
        for key in ("ground", "power_off"):
            self.assertEqual(rows[key]["status"], "Meets entered worksheet threshold")
            self.assertIn("not a manufacturer-defined tolerance", rows[key]["detail"])
        self.assertIn("0 Ω", rows["ground"]["expected"])
        self.assertIn("∞ Ω", rows["power_off"]["expected"])
        rows, _ = self.evaluate(
            ground="3",
            ground_unit="milliohm",
            ground_tolerance="0.002",
            power_off="4",
            power_off_unit="megaohm",
            open_tolerance="5000000",
        )
        for key in ("ground", "power_off"):
            self.assertEqual(rows[key]["status"], "Outside entered worksheet threshold")

    def test_open_indication_and_ground_zero_are_distinct(self):
        rows, _ = self.evaluate(ground="0", power_off="OL", rh_pickup="OL")
        self.assertEqual(rows["ground"]["status"], "Matches stated reading")
        self.assertEqual(rows["power_off"]["status"], "Meter indicates open")
        self.assertIn("overrange", rows["power_off"]["detail"])
        self.assertEqual(rows["rh_pickup"]["status"], "Meter indicates open — review")
        self.assertEqual(rows["lh_pickup"]["status"], "Not recorded")

    def test_nominal_power_value_is_never_given_a_pass_result(self):
        for volts in ("15", "28", "50"):
            rows, _ = self.evaluate(power_on=volts)
            self.assertEqual(rows["power_on"]["status"], "Reference only")

    def test_missing_configuration_or_confirmation_does_not_evaluate(self):
        for option in ({"configuration": ""}, {"current_reference_confirmed": ""}):
            rows, _ = self.evaluate(rh_pickup="60", **option)
            self.assertEqual(rows["rh_pickup"]["status"], "Reference not confirmed")

    def test_1406_1_lamp_is_not_applicable(self):
        rows, _ = self.evaluate(configuration="1406-1", lamp="0")
        self.assertEqual(rows["lamp"]["status"], "Not applicable")

    def test_phase_sweep_cannot_be_proved_by_an_endpoint_or_continuity_flag(self):
        rows, phase = self.evaluate(
            phase_low="0", phase_high="50", phase_high_unit="kilohm"
        )
        self.assertEqual(rows["phase_low"]["status"], "Within stated span")
        self.assertEqual(rows["phase_high"]["status"], "Within stated span")
        self.assertIn("not proof", phase)
        rows, phase = self.evaluate(
            phase_low="10", phase_high="5", phase_observation="intermittent"
        )
        self.assertIn("Intermittent", phase)
        rows, phase = self.evaluate(phase_low="10", phase_high="5")
        self.assertIn("exceeds", phase)

    def test_reject_invalid_readings_and_forged_units(self):
        for value in ("-1", "NaN", "Infinity", "1e999999", "abc"):
            form = PropSyncForm({"rh_pickup": value, "rh_pickup_unit": "ohm"})
            self.assertFalse(form.is_valid(), value)
        for data in (
            {"rh_pickup": "52", "rh_pickup_unit": "bogus"},
            {"rh_pickup": "52"},
            {"power_on": "OL"},
            {"ground_tolerance": "0.1", "open_tolerance": "0.01"},
            {"open_tolerance": "0"},
        ):
            self.assertFalse(PropSyncForm(data).is_valid(), data)

    def test_precision_not_rounded_to_boundary(self):
        rows, _ = self.evaluate(rh_pickup="0.000051999999", rh_pickup_unit="megaohm")
        self.assertEqual(rows["rh_pickup"]["status"], "Outside stated interval")


class PropSyncViewTests(TestCase):
    def test_public_worksheet_and_navigation(self):
        url = reverse("resume:prop-sync")
        response = self.client.get(url)
        self.assertContains(response, "Prop sync reference worksheet")
        self.assertContains(response, "Drawing 2548")
        self.assertContains(response, "not maintenance instructions")
        self.assertContains(
            response,
            "https://www.ramaircraft.com/instructions-for-continued-airworthiness",
        )
        self.assertContains(response, 'name="rh_pickup"')
        self.assertContains(response, 'name="rh_pickup_unit"')
        self.assertContains(response, 'name="current_reference_confirmed"')
        for page in ("resume:aviation", "resume:tech", "start_here"):
            self.assertContains(self.client.get(reverse(page)), url)

    def test_submit_retain_measurements_results_and_print(self):
        response = self.client.post(
            reverse("resume:prop-sync"),
            {
                "configuration": "1719-3",
                "current_reference_confirmed": "on",
                "rh_pickup": "60",
                "rh_pickup_unit": "ohm",
                "ground": "2",
                "ground_unit": "milliohm",
                "ground_tolerance": "0.005",
                "power_off": "3",
                "power_off_unit": "megaohm",
                "open_tolerance": "1000000",
            },
        )
        self.assertContains(response, "Within stated interval")
        self.assertContains(response, "Meets entered worksheet threshold", count=2)
        self.assertContains(response, "0.002 Ω")
        self.assertContains(response, "3000000 Ω")
        self.assertContains(response, 'id="print-prop-sync"')
        self.assertContains(response, 'value="60"')
        self.assertContains(response, "not a serviceability or airworthiness finding")

    def test_invalid_submission_renders_errors_and_no_comparisons(self):
        response = self.client.post(
            reverse("resume:prop-sync"),
            {"rh_pickup": "-1", "rh_pickup_unit": "ohm"},
        )
        self.assertContains(response, "Some entries need correction")
        self.assertNotContains(response, "Comparison complete")
        self.assertNotContains(response, 'id="print-prop-sync"')
